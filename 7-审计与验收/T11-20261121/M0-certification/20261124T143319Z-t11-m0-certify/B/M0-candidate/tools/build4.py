#!/usr/bin/env python3
"""S7F-A 唯一构建入口（由 s4a_build.py 改写；配方不变）。

必改四件事（见 A/self-check.md）：
 1) 删除 shutil.rmtree(b)：已存在则改名为 build/<bid>.superseded-<ts>（移动，不删）。
 2) DL/IMG 显式常量 + 存在性断言。
 3) .o/.d 清理只限 build/<bid>/software/bios/ 下的 *.o/*.d，逐条落盘。
 4) 构建后断言 course/software/student_mini_native_nano.c 的 SHA == 传入源文本 SHA。
 5) nm 类型列取第 3 列（p[2]），断言表 >100 行且热函数存在。
"""
import os, sys, json, shutil, subprocess, hashlib, time, argparse

LP  = '/usr/local/lib/python3.12/dist-packages'
SOC = LP + '/litex/soc'
DL  = '/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付'
IMG = DL + '/8-本轮实验/nano-fixedrom-baseline-1794284177187099883/image'

ANCH = {'matmul': 'static void matmul(', 'norm': 'static void norm(', 'rope': 'static void rope('}
K_WORDS = 24
HOT = ['student_mini_native_session', 'mini_native_scalar_expert', 'matmul', 'quantize']

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def pad_src_text(text, anchor_pref, k_words, k_extra):
    lines = text.split('\n')
    def find(pref):
        for i, l in enumerate(lines):
            if l.startswith(pref): return i
        raise SystemExit('signature not found: ' + pref)
    def body(i0):
        j = i0
        while not lines[j].rstrip().endswith('{'): j += 1
        return j
    ins = {}
    if k_words > 0: ins.setdefault(body(find(anchor_pref)), []).append(k_words)
    if k_extra > 0: ins.setdefault(body(find('int mini_native_scalar_expert(')), []).append(k_extra)
    out = []
    for i, l in enumerate(lines):
        out.append(l)
        for words in ins.get(i, []):
            out.append('    __asm__ __volatile__(".rept %d\n .word 0x00000013\n .endr");' % words)
    return '\n'.join(out)

def nm_table(b, elf):
    o = subprocess.run(['riscv64-unknown-elf-nm', '-n', '-S', '--defined-only', elf],
                       capture_output=True, text=True).stdout
    syms = []
    for ln in o.splitlines():
        p = ln.split()
        if len(p) == 4:
            syms.append({'addr': int(p[0], 16), 'size': int(p[1], 16), 'type': p[2], 'name': p[3]})
    return syms

def build(root, bid, src_text, src_path_decl, anchor, comp_words):
    b = root + '/build/' + bid
    superseded = None
    if os.path.isdir(b):
        superseded = b + '.superseded-' + time.strftime('%Y%m%dT%H%M%SZ')
        os.rename(b, superseded)          # 移动，不删（profile §9-19）
    os.makedirs(b)
    shutil.copytree(root + '/chain/software', b + '/software')
    shutil.copytree(root + '/course', b + '/course')
    sys.path.insert(0, root + '/tools')
    from s3_one import VARS
    with open(b + '/software/include/generated/variables.mak', 'w') as f:
        f.write(VARS.format(soc=SOC, lp=LP, b=b))
    shutil.copy2(root + '/chain/Makefile.course', b + '/software/bios/Makefile')
    with open(b + '/course/software/student_mini_native_nano.c', 'w', newline='\n') as f:
        f.write(src_text)
    shutil.copy2(root + '/src/pristine_operator.c', b + '/course/software/operator_scalar.c')
    # 断言：编译进去的源 == 本次传入的源（含 pad 后文本）
    compiled = b + '/course/software/student_mini_native_nano.c'
    compiled_sha = sha(compiled)
    src_text_sha = hashlib.sha256(src_text.encode()).hexdigest()
    assert compiled_sha == src_text_sha, ('COMPILED_SRC_SHA_MISMATCH', compiled_sha, src_text_sha)
    # .o/.d 清理（仅 bios 目录、仅本次构建的副本；逐条落盘）
    bios = b + '/software/bios'
    removed = []
    for fn in sorted(os.listdir(bios)):
        if fn.endswith('.d') or fn.endswith('.o'):
            os.remove(os.path.join(bios, fn))
            removed.append(fn)
    t0 = time.time()
    r = subprocess.run('make -j8 COURSE_ROOT="%s" COURSE_NATIVE_IMAGE_DIR="%s"' % (b + '/course', IMG),
                       cwd=bios, shell=True, capture_output=True, text=True)
    open(b + '/make.log', 'w').write(r.stdout + '\n---STDERR---\n' + r.stderr)
    binp = bios + '/bios.bin'
    if not os.path.exists(binp):
        return {'bid': bid, 'member': bid[0], 'error': 'BUILD FAIL', 'log': (r.stdout + r.stderr)[-4000:]}
    init = b + '/sim_rom.init'
    subprocess.run('python3 ' + root + '/tools/gen_init.py %s %s' % (binp, init), shell=True,
                   capture_output=True, text=True, check=True)
    elf = bios + '/bios.elf'
    sym = nm_table(b, elf)
    names = {s['name'] for s in sym if s['type'] in 'tT'}
    assert len(sym) > 100, ('SYMTAB_TOO_SMALL', len(sym))
    missing = [n for n in HOT if n not in names]
    assert not missing, ('HOT_SYMBOL_MISSING', missing)
    if bid in ('Q0', 'M0'):
        # GCC 把 matmul_q 常量化成 clone：名称为 matmul_q.constprop.0，按前缀判
        mq = sorted(n for n in names if n == 'matmul_q' or n.startswith('matmul_q.'))
        assert mq, 'MATMUL_Q_MISSING'
    return {'bid': bid, 'member': bid[0], 'src': src_path_decl, 'src_sha': sha(root + '/' + src_path_decl),
            'rom_bytes': os.path.getsize(binp), 'bios_sha256': sha(binp), 'init_sha256': sha(init),
            'build_s': round(time.time() - t0, 1), 'compiled_src_sha': compiled_sha,
            'anchor': anchor, 'comp_words': comp_words,
            'built_at': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
            'bios_path': binp, 'init_path': init, 'elf_path': elf,
            'od_removed_count': len(removed), 'od_removed': removed,
            'superseded': superseded, 'n_sym': len(sym),
            'matmul_q_syms': sorted(n for n in names if n == 'matmul_q' or n.startswith('matmul_q.')), 'error': None}

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True)
    ap.add_argument('--src', required=True)
    ap.add_argument('--bid', required=True)
    ap.add_argument('--anchor', default=None)
    ap.add_argument('--comp-words', type=int, default=0)
    ap.add_argument('--workroot', default=DL, help='交付 workroot（默认归档值）')
    ap.add_argument('--image', required=True, help='nano-fixedrom 基线 image 目录（不随包提供）')
    a = ap.parse_args()
    DL = a.workroot; IMG = a.image
    if not os.path.isdir(os.path.join(a.root, 'chain')):
        sys.exit('build4.py 需要完整源树（chain/ course/ src/ tools/s3_one.py gen_init.py），不在本包内；'
                 '本包只提供固定产物与运行入口。见 env/requirements.md 的重新构建说明。')
    assert os.path.isdir(DL), 'DL missing: ' + DL
    assert os.path.isdir(IMG), 'IMG missing: ' + IMG
    src_text = open(a.src if a.src.startswith('/') else a.root + '/' + a.src, encoding='utf-8').read()
    k_extra = 0
    if a.anchor:
        if a.comp_words < K_WORDS:
            raise SystemExit('comp-words must be >= %d' % K_WORDS)
        k_extra = a.comp_words - K_WORDS
        src_text = pad_src_text(src_text, ANCH[a.anchor], K_WORDS, k_extra)
    elif a.comp_words:
        raise SystemExit('--comp-words requires --anchor')
    os.makedirs(a.root + '/out', exist_ok=True)
    res = build(a.root, a.bid, src_text, a.src, a.anchor, a.comp_words)
    if res.get('error'):
        print(json.dumps(res, ensure_ascii=False)[:3000]); sys.exit(1)
    json.dump(res, open(a.root + '/out/build_' + a.bid + '.json', 'w'), ensure_ascii=False)
    print(json.dumps({k: res[k] for k in ('bid','rom_bytes','bios_sha256','init_sha256','build_s','compiled_src_sha','od_removed_count','n_sym')}, ensure_ascii=False))
