#!/usr/bin/env python3
"""逐题 ROM 生成入口（S7F-A；逻辑照 S4/A2/binding-recipe.md §1，参数真实生效）。

usage: rom12.py --root <Win构建根> --bid <C0|Q0|A0|M0> --questions 02,06 --out <目录>

定位：session 符号范围内 4 字节对齐扫描 OP-IMM/addi/rs1=x0/rd in {a1,a2}，命中必须恰为 2 且 rd 恰为 {a1,a2}；
把两个 imm 改成该题 prompt_tokens（从归档 image-manifest.json 读，禁硬编码）；重算尾 4B CRC32；
写 sim_rom.init（每行 8 hex）；落盘后立刻回读自校验。
"""
import os, sys, json, hashlib, zlib, argparse, subprocess, re

DL  = '/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付'
# 数据源：归档 12 题题面（包内唯一允许的硬编码路径；可用 --arch 覆盖）
DEFAULT_ARCH = DL + '/8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703'
ARCH = DEFAULT_ARCH
MAN  = ARCH + '/QQ/image-manifest.json'
A1, A2 = 11, 12

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def nm_syms(elf):
    o = subprocess.run(['riscv64-unknown-elf-nm', '-n', '-S', '--defined-only', elf],
                       capture_output=True, text=True).stdout
    out = []
    for ln in o.splitlines():
        p = ln.split()
        if len(p) == 4:
            out.append({'addr': int(p[0], 16), 'size': int(p[1], 16), 'type': p[2], 'name': p[3]})
    return out

def scan(data, lo, hi, imm_filter=None):
    hits = []
    for off in range(lo, hi - 3, 4):
        w = int.from_bytes(data[off:off+4], 'little')
        if (w & 0x7f) != 0x13: continue
        if ((w >> 12) & 7) != 0: continue
        if ((w >> 15) & 0x1f) != 0: continue
        rd = (w >> 7) & 0x1f
        if rd not in (A1, A2): continue
        imm = (w >> 20) & 0xfff
        if imm & 0x800: imm -= 0x1000
        if imm_filter is not None and imm != imm_filter: continue
        hits.append({'off': off, 'words': w, 'rd': rd, 'imm': imm})
    return hits

def to_init(data):
    assert len(data) % 4 == 0
    return ''.join('%08x\n' % int.from_bytes(data[i:i+4], 'little') for i in range(0, len(data), 4))

def from_init(path):
    out = bytearray()
    for ln in open(path):
        ln = ln.strip()
        if ln: out += int(ln, 16).to_bytes(4, 'little')
    return bytes(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True)
    ap.add_argument('--bid', required=True)
    ap.add_argument('--questions', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--arch', default=DEFAULT_ARCH, help='归档 12 题题面目录')
    ap.add_argument('--bios-dir', default=None, help='默认 <root>/bin/<bid>')
    a = ap.parse_args()
    global ARCH; ARCH = a.arch
    # 12 题 prompt_tokens 真源：每题目录下的 image-manifest.json（逐题一份，禁硬编码）
    def n_tokens(qq):
        p = '%s/%s/image-manifest.json' % (ARCH, qq)
        assert os.path.exists(p), 'manifest missing: ' + p
        toks = json.load(open(p, encoding='utf-8'))['prompt_tokens']
        return len(toks) if not isinstance(toks, int) else toks
    bd = a.bios_dir or os.path.join(a.root, 'bin', a.bid)
    elf = bd + '/bios.elf'
    bios0 = bd + '/bios.bin'
    data = open(bios0, 'rb').read()
    syms = nm_syms(elf)
    ses = [s for s in syms if s['name'] == 'student_mini_native_session']
    assert len(ses) == 1, ('SESSION_SYMBOL_NOT_UNIQUE', len(ses))
    lo, sz = ses[0]['addr'], ses[0]['size']
    hi = lo + sz
    base_hits = scan(data, lo, hi, None)
    if len(base_hits) != 2:
        base_hits = scan(data, lo, hi, 9)
    assert len(base_hits) == 2, ('IMM_HITS_NE_SESSION', len(base_hits), [(h['off'], h['rd'], h['imm']) for h in base_hits])
    assert sorted(h['rd'] for h in base_hits) == [A1, A2], ('RD_NOT_A1A2', [h['rd'] for h in base_hits])
    base_imm = base_hits[0]['imm']
    assert base_hits[0]['imm'] == base_hits[1]['imm'], 'two imm differ'
    os.makedirs(a.out, exist_ok=True)
    rows = []
    for q in [x.strip() for x in a.questions.split(',') if x.strip()]:
        key = 'q' + q if not q.startswith('q') else q
        n = n_tokens(q)
        d = bytearray(data)
        for h in base_hits:
            w = h['words'] & 0x000FFFFF
            w |= (n & 0xfff) << 20
            d[h['off']:h['off']+4] = w.to_bytes(4, 'little')
        d = bytes(d)
        crc = zlib.crc32(d[:-4]) & 0xffffffff
        d = d[:-4] + crc.to_bytes(4, 'little')
        outp = os.path.join(a.out, key + '.init')
        open(outp, 'w', newline='\n').write(to_init(d))
        # 自校验 1：回读 init 后重扫 imm
        back = from_init(outp)
        vh = scan(back, lo, hi, n)
        ok_imm = (len(vh) == 2 and sorted(h['rd'] for h in vh) == [A1, A2])
        # 自校验 2：CRC 自洽
        ok_crc = int.from_bytes(back[-4:], 'little') == (zlib.crc32(back[:-4]) & 0xffffffff)
        archp = '%s/images/%s/sim_rom.init' % (a.root, key)
        arch_eq = os.path.exists(archp) and open(archp, 'rb').read() == open(outp, 'rb').read()
        rows.append({'q': key, 'member': a.bid, 'prompt_tokens': n, 'rom_bytes': len(back),
                     'crc32': '%08x' % crc, 'imm_hits': len(vh), 'selfcheck_imm': ok_imm,
                     'selfcheck_crc': ok_crc, 'arch_equal': arch_eq,
                     'init_sha256': sha(outp), 'base_imm': base_imm,
                     'imm_offsets': [h['off'] for h in base_hits], 'session_addr': lo, 'session_size': sz})
        print(json.dumps(rows[-1], ensure_ascii=False), flush=True)
    json.dump(rows, open(os.path.join(a.out, 'bind_%s.json' % a.bid), 'w'), ensure_ascii=False, indent=1)
    assert all(r['selfcheck_imm'] and r['selfcheck_crc'] for r in rows), 'ROM SELFCHECK FAIL'

if __name__ == '__main__':
    main()
