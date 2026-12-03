#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S4-C 单脚本串行驱动：2 次 T 构建 + 2 次 T' 构建 + 裸建父版自检 + 30 次串行 Vsim 运行 + 逐题出数。

口径（profile §3 冻结，不得改）：
  X0 = 7,184,546；T = 46,228（主）；T' = 46,436（只用于 q03/q08 敏感度）
  成员：C = combo_nano.c（父版，裸建 45,996 → comp 232 = 58 words）
        A = V5_nano.c（候选，裸建 46,132 → comp 96  = 24 words）
  锚点 norm，K = 96 B = 24 words；差分 136 B = 34 words 打在 expert 首行
  逐题 rom：符号 student_mini_native_session 内 2 条 addi a1/a2,zero,N，N = len(prompt_tokens)，
            末尾 4 B = crc32(bios[:-4]) 小端
  完成判据：STUDENT_NATIVE_CPU_COMPLETE → 立即 terminate（不等满 timeout）
"""
import os, sys, json, shutil, subprocess, hashlib, time, struct, zlib, statistics

W    = '/mnt/d/RouteB-work/T11-20261121-S4'
PF   = W + '/preflight'
DL   = '/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付'
S4C  = DL + '/7-审计与验收/T11-20261121/S4/C'
ARCH = DL + '/8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703'
OUT  = W + '/out'
X0   = 7184546
T_MAIN = 46228
T_ALT  = 46436
S2_CUM = 4.5235
BASE_PT = 9                      # 构建时 COURSE_NANO_PROMPT_TOKENS
CAP = 180

sys.path.insert(0, W + '/tools')
from norm_console import norm

os.makedirs(OUT, exist_ok=True)
for d in ('tools', 'roms', 'runs'):
    os.makedirs(S4C + '/' + d, exist_ok=True)

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def jdump(obj, p, indent=1):
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=indent)

def pgrep():
    r = subprocess.run(['pgrep', '-x', '-c', 'Vsim'], capture_output=True, text=True)
    s = (r.stdout or '').strip()
    return s if s else '0'

# ---------- 1. 构建 ----------
# A2 已冻结的 SHA（必须自己重建后比对，不许直接引用）
A2_SHA = {'C-T': '5976ad616e975ffccb423b34f85f26be7352099367caca7e2e1a939835699388',
          'A-T': '6577c9d31f0df9ae8b684537a7c41a1a93eceb265138e892abb2d69b674959e9',
          'C-bare': '026855f44d763dc68b8db1af2666a915f9da50cdc6d4427844bad39a1909f248'}
# 上一棒（异常终止）留下的 T2 json 值：用来验证「重建是否确定性地复现它」，不复用其数字
PREV_JSON_SHA = {'C-T2': 'ee925cf5de2484c56253eb4f387d62cb9987c7bd71c0b47c8f480f7957e12074',
                 'A-T2': '6651c2d477a3fb748e03d9143cadc533e696df565a29919e62e750cd27f766be'}

def _finish(j, src, anchor, comp_words, wall, reused, reason=None):
    j['member'] = 'C' if 'combo' in src else 'A'
    j['src_rel'] = src
    j['anchor'] = anchor
    j['comp_words'] = comp_words
    j['wall_s'] = wall
    j['reused_existing_build'] = reused
    j['rebuild_reason'] = reason
    return j

def build(bid, src, anchor=None, comp_words=0, expect_rom=None, expect_sha=None):
    """已存在且可验证的 build 一律复用（第 2 次派发的硬要求：SHA 对得上就不许重建）。
    只有缺失 / 尺寸不符 / 已知 SHA 对不上才重建，并在 notes 里写明重建原因。"""
    bios = W + '/build/' + bid + '/software/bios/bios.bin'
    js = W + '/out/build_' + bid + '.json'
    reason = None
    if os.path.isfile(bios) and os.path.isfile(js):
        j = json.load(open(js, encoding='utf-8'))
        s = sha(bios)
        n = os.path.getsize(bios)
        if (expect_rom is None or n == expect_rom) and (expect_sha is None or s == expect_sha):
            j['bios_sha256'] = s
            j['rom_bytes'] = n
            print('REUSE %-7s rom=%d sha=%s' % (bid, n, s[:12]), flush=True)
            return _finish(j, src, anchor, comp_words, 0.0, True)
        reason = ('size %d != %s' % (n, expect_rom)) if (expect_rom and n != expect_rom) else ('sha %s != %s' % (s[:12], (expect_sha or '')[:12]))
    else:
        reason = 'bios.bin missing' if not os.path.isfile(bios) else 'out json missing'
    print('REBUILD %-7s reason=%s' % (bid, reason), flush=True)
    cmd = ['python3', W + '/tools/s4a_build.py', '--root', W, '--src', src, '--bid', bid]
    if anchor:
        cmd += ['--anchor', anchor, '--comp-words', str(comp_words)]
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=W)
    if r.returncode != 0:
        raise SystemExit('BUILD FAIL %s\n%s\n%s' % (bid, r.stdout[-2500:], r.stderr[-2500:]))
    j = json.load(open(W + '/out/build_' + bid + '.json', encoding='utf-8'))
    return _finish(j, src, anchor, comp_words, round(time.time() - t0, 1), False, reason)

BARE_P = 'C-bare'
B_MAIN = {'C': 'C-T', 'A': 'A-T'}
B_ALT  = {'C': 'C-T2', 'A': 'A-T2'}
comp_main = {'C': T_MAIN - 45996, 'A': T_MAIN - 46132}   # 232 / 96
comp_alt  = {'C': T_ALT  - 45996, 'A': T_ALT  - 46132}   # 440 / 304
assert comp_main['C'] % 4 == 0 and comp_main['A'] % 4 == 0
assert comp_alt['C'] % 4 == 0 and comp_alt['A'] % 4 == 0

builds = {}
builds[BARE_P]      = build(BARE_P,      'src/combo_nano.c', expect_rom=45996, expect_sha=A2_SHA['C-bare'])
builds[B_MAIN['C']] = build(B_MAIN['C'], 'src/combo_nano.c', 'norm', comp_main['C'] // 4, expect_rom=T_MAIN, expect_sha=A2_SHA['C-T'])
builds[B_MAIN['A']] = build(B_MAIN['A'], 'src/V5_nano.c',    'norm', comp_main['A'] // 4, expect_rom=T_MAIN, expect_sha=A2_SHA['A-T'])
builds[B_ALT['C']]  = build(B_ALT['C'],  'src/combo_nano.c', 'norm', comp_alt['C'] // 4,  expect_rom=T_ALT)
builds[B_ALT['A']]  = build(B_ALT['A'],  'src/V5_nano.c',    'norm', comp_alt['A'] // 4,  expect_rom=T_ALT)
print('BUILDS', {k: (v['rom_bytes'], v['bios_sha256'][:8]) for k, v in builds.items()}, flush=True)
assert builds[BARE_P]['rom_bytes'] == 45996, builds[BARE_P]['rom_bytes']
assert builds[B_MAIN['C']]['rom_bytes'] == T_MAIN and builds[B_MAIN['A']]['rom_bytes'] == T_MAIN
assert builds[B_ALT['C']]['rom_bytes'] == T_ALT and builds[B_ALT['A']]['rom_bytes'] == T_ALT
sha_match = {k: (builds[k]['bios_sha256'] == v) for k, v in A2_SHA.items()}
print('A2_SHA_MATCH', sha_match, flush=True)

def nm_range(elf, sym='student_mini_native_session'):
    o = subprocess.run(['riscv64-unknown-elf-nm', '-S', elf], capture_output=True, text=True).stdout
    for ln in o.splitlines():
        p = ln.split()
        if len(p) == 4 and p[3] == sym:
            return int(p[0], 16), int(p[1], 16)
    raise SystemExit('symbol not found: ' + sym)

def nm_syms(bid):
    elf = W + '/build/' + bid + '/software/bios/bios.elf'
    o = subprocess.run(['riscv64-unknown-elf-nm', '-n', '-S', '--defined-only', elf],
                       capture_output=True, text=True).stdout
    out = []
    for ln in o.splitlines():
        p = ln.split()
        if len(p) == 4:
            out.append({'addr': int(p[0], 16), 'size': int(p[1], 16), 'type': p[2], 'name': p[3]})
    return out

def symcmp(sa, sb):
    ma = {s['name']: (s['addr'], s['size']) for s in sa if s['type'] in 'tT'}
    mb = {s['name']: (s['addr'], s['size']) for s in sb if s['type'] in 'tT'}
    common = sorted(n for n in ma if n in mb)
    ad = [n for n in common if ma[n][0] != mb[n][0]]
    sd = [n for n in common if ma[n][1] != mb[n][1]]
    return {'n_text_a': len(ma), 'n_text_b': len(mb), 'n_common': len(common),
            'addr_diff': len(ad), 'size_diff': len(sd),
            'addr_diff_names': ad, 'size_diff_names': sd}

# ---------- 2. 逐题 rom ----------
def locate_sites(bios, elf):
    start, size = nm_range(elf)
    hits = []
    for off in range(start, start + size - 3, 4):
        w = struct.unpack('<I', bios[off:off + 4])[0]
        op = w & 0x7F; funct3 = (w >> 12) & 7; rd = (w >> 7) & 0x1F
        rs1 = (w >> 15) & 0x1F; imm = (w >> 20) & 0xFFF
        if op == 0x13 and funct3 == 0 and rs1 == 0 and rd in (11, 12) and imm == BASE_PT:
            hits.append({'off': off, 'rd': rd, 'imm': imm})
    assert len(hits) == 2, ('site count != 2', hits)
    assert sorted(h['rd'] for h in hits) == [11, 12], hits
    assert all(h['imm'] == BASE_PT for h in hits), ('base imm != %d' % BASE_PT, hits)
    return start, size, hits

def patch(bios, sites, n):
    b = bytearray(bios)
    assert zlib.crc32(bytes(b[:-4])) & 0xffffffff == struct.unpack('<I', bytes(b[-4:]))[0], 'CRC trailer mismatch (input)'
    for h in sites:
        w = struct.unpack('<I', bytes(b[h['off']:h['off'] + 4]))[0]
        w2 = (w & 0x000FFFFF) | ((n & 0xFFF) << 20)
        b[h['off']:h['off'] + 4] = struct.pack('<I', w2)
    b[-4:] = struct.pack('<I', zlib.crc32(bytes(b[:-4])) & 0xffffffff)
    out = bytes(b)
    assert struct.unpack('<I', out[-4:])[0] == zlib.crc32(out[:-4]) & 0xffffffff
    return out

def to_init(data):
    return ''.join('%08x\n' % struct.unpack('<I', data[i:i + 4])[0] for i in range(0, len(data), 4))

def decode_init(p):
    b = bytearray()
    for ln in open(p):
        ln = ln.strip()
        if ln:
            b += struct.pack('<I', int(ln, 16))
    return bytes(b)

def load_bios(bid):
    return open(W + '/build/' + bid + '/software/bios/bios.bin', 'rb').read()

pt = {}
for q in range(12):
    m = json.load(open('%s/%02d/image-manifest.json' % (ARCH, q), encoding='utf-8'))
    pt[q] = len(m['prompt_tokens'])

# 2.1 自检：裸建父版 + 12 题 patch == 归档 rom（逐字节）
bare_bios = load_bios(BARE_P)
bare_elf = W + '/build/' + BARE_P + '/software/bios/bios.elf'
_, _, bare_sites = locate_sites(bare_bios, bare_elf)
selfcheck = []
for q in range(12):
    arch = decode_init('%s/images/q%02d/sim_rom.init' % (W, q))   # 冷存逐题 rom（A2 按 SHA 复制：103,491 B → 45,996 B）
    got = patch(bare_bios, bare_sites, pt[q])
    selfcheck.append((q, len(arch), got == arch))
print('SELFCHECK_bare_parent_12of12:', all(e for _, _, e in selfcheck), selfcheck, flush=True)
assert all(e for _, _, e in selfcheck), 'bare parent patch != archive rom'

# 2.2 五个构建各自的定位点与逐题 rom
bios = {b: load_bios(b) for b in builds}
elf = {b: W + '/build/' + b + '/software/bios/bios.elf' for b in builds}
sites = {}
for b in builds:
    st, sz, hs = locate_sites(bios[b], elf[b])
    sites[b] = {'start': st, 'size': sz,
                'sites': [{'off': h['off'], 'rel': h['off'] - st, 'rd': h['rd'], 'imm': h['imm']} for h in hs]}

rom_meta = {}
def emit_rom(bid, member, q, outdir):
    data = patch(bios[bid], sites[bid]['sites'], pt[q])
    os.makedirs(outdir, exist_ok=True)
    p = outdir + '/sim_rom.init'
    with open(p, 'w', newline='\n') as f:
        f.write(to_init(data))
    h = sha(p)
    with open(outdir + '/sha256.txt', 'w', newline='\n') as f:
        f.write(h + '  sim_rom.init\n')
    meta = {'q': 'q%02d' % q, 'member': member, 'build_id': bid, 'rom_bytes': len(data),
            'prompt_tokens': pt[q], 'sim_rom_init_sha256': h,
            'crc_tail': data[-4:][::-1].hex(),
            'patch_sites': [{'rel': s['rel'], 'rd': s['rd'], 'imm_from': s['imm'], 'imm_to': pt[q]} for s in sites[bid]['sites']]}
    jdump(meta, outdir + '/meta.json')
    return meta

for q in range(12):
    for member, bid in B_MAIN.items():
        rom_meta['q%02d/%s' % (q, member)] = emit_rom(bid, member, q, '%s/roms/q%02d/%s' % (S4C, q, member))
for q in (3, 8):
    for member, bid in B_ALT.items():
        rom_meta['q%02d/%s/T2' % (q, member)] = emit_rom(bid, member, q, '%s/roms/q%02d/%s-T2' % (S4C, q, member))
print('ROMS emitted', len(rom_meta), flush=True)

# ---------- 3. 运行 ----------
def mkdir_from_pf(rd):
    if os.path.isdir(rd):
        shutil.rmtree(rd)
    os.makedirs(rd)
    for fn in os.listdir(PF):
        s = os.path.join(PF, fn)
        if os.path.isdir(s):
            shutil.copytree(s, os.path.join(rd, fn))
        else:
            shutil.copy2(s, os.path.join(rd, fn))
    os.chmod(rd + '/Vsim', 0o755)

MEMF = ('sim_mem.init', 'sim_mem_1.init', 'sim_mem_2.init', 'sim_mem_3.init', 'sim_mem_4.init', 'sim_sram.init')

def parse(raw):
    ex = {'steps': [], 'ops': {}, 'cpu': None, 'complete': None, 'complete_line': None}
    for ln in raw.splitlines():
        if ln.startswith('STUDENT_NATIVE_TOKEN '):
            d = dict(x.split('=', 1) for x in ln.split()[1:])
            ex['steps'].append({'step': int(d['step']), 'token': int(d['token']),
                                'elapsed': int(d['elapsed_cycles'].split(':')[-1])})
        elif ln.startswith('STUDENT_NATIVE_OPERATOR '):
            d = dict(x.split('=', 1) for x in ln.split()[1:])
            ex['ops'][d['op']] = int(d['cycles'].split(':')[-1])
        elif ln.startswith('STUDENT_NATIVE_CPU_COMPLETE '):
            ex['complete_line'] = ln.strip()
            ex['complete'] = dict(x.split('=', 1) for x in ln.split()[1:])
        elif ln.startswith('STUDENT_NATIVE_CPU '):
            d = dict(x.split('=', 1) for x in ln.split()[1:])
            ex['cpu'] = {k: int(v.split(':')[-1]) for k, v in d.items()}
    ex['steps'].sort(key=lambda s: s['step'])
    return ex

def run_once(rd, rom, memq, cap=CAP):
    shutil.copy2(rom, rd + '/sim_rom.init')
    if memq is not None:
        for fn in MEMF:
            shutil.copy2('%s/images/%s/%s' % (W, memq, fn), rd + '/' + fn)
    pre = pgrep()
    with open(rd + '/pgrep_before.txt', 'w', newline='\n') as f:
        f.write(pre + '\n')
    if int(pre) > 0:
        raise SystemExit('Vsim already running before %s: %s' % (rd, pre))
    log = rd + '/console.log'
    t0 = time.time()
    with open(log, 'wb') as fo:
        p = subprocess.Popen(['./Vsim'], cwd=rd, stdin=subprocess.DEVNULL, stdout=fo, stderr=subprocess.STDOUT)
        while time.time() - t0 < cap:
            time.sleep(0.5)
            try:
                txt = open(log, encoding='utf-8', errors='replace').read()
            except Exception:
                txt = ''
            if 'STUDENT_NATIVE_CPU_COMPLETE' in txt:
                time.sleep(1.5)
                break
            if p.poll() is not None:
                break
        p.terminate()
        try:
            p.wait(timeout=20)
        except Exception:
            p.kill()
    wall = round(time.time() - t0, 1)
    post = pgrep()
    with open(rd + '/pgrep_after.txt', 'w', newline='\n') as f:
        f.write(post + '\n')
    raw = open(log, encoding='utf-8', errors='replace').read().replace('\r', '')
    body, nt, nh, nl, an = norm(raw)
    dig = hashlib.sha256(body.encode()).hexdigest()
    ex = parse(raw)
    ex.update({'wall_s': wall, 'pgrep_before': pre, 'pgrep_after': post, 'digest': dig,
               'n_token': nt, 'n_hidden': nh, 'n_logits': nl, 'anomaly': an,
               'readmem_notfound': raw.count('$readmem file not found'),
               'tokens': [[s['step'], s['token']] for s in ex['steps']]})
    return ex, body, raw

def store(rd_dst, body, raw, ex):
    os.makedirs(rd_dst, exist_ok=True)
    with open(rd_dst + '/console.norm', 'w', encoding='utf-8', newline='\n') as f:
        f.write(body)
    with open(rd_dst + '/console.norm.digest', 'w', newline='\n') as f:
        f.write(ex['digest'] + '\n')
    with open(rd_dst + '/pgrep_before.txt', 'w', newline='\n') as f:
        f.write(ex['pgrep_before'] + '\n')
    with open(rd_dst + '/pgrep_after.txt', 'w', newline='\n') as f:
        f.write(ex['pgrep_after'] + '\n')

def do_run(rd, rom, memq, dst, cap=CAP, attempt=1):
    ex, body, raw = run_once(rd, rom, memq, cap)
    ok = ex['complete'] is not None
    if not ok and attempt == 1:
        print('RETRY (no CPU_COMPLETE)', dst, flush=True)
        return do_run(rd, rom, memq, dst, cap, 2)
    os.makedirs(dst, exist_ok=True)
    shutil.copy2(rd + '/console.log', dst + '/console.log')
    store(dst, body, raw, ex)
    jdump(ex, dst + '/run.json')
    return ex

RD = {k: W + '/runs/' + k for k in ('c-main', 'a-main', 'c-t2', 'a-t2', 'c-single', 'a-single')}
for k, rd in RD.items():
    mkdir_from_pf(rd)
print('RUN DIRS ready', flush=True)

runs = {}
runlog = []
# 3.1 单会话 bit-exact（T 两件，preflight 自身 mem）
for member, k in (('C', 'c-single'), ('A', 'a-single')):
    bid = B_MAIN[member]
    ex = do_run(RD[k], W + '/build/' + bid + '/sim_rom.init', None,
                '%s/runs/single/%s' % (S4C, member))
    runs['single/' + member] = ex
    runlog.append({'run': 'single/' + member, 'member': member, 'build_id': bid, 'q': 'single-session',
                   'wall_s': ex['wall_s'], 'pgrep_before': ex['pgrep_before'], 'pgrep_after': ex['pgrep_after'],
                   'complete': ex['complete_line'], 'digest': ex['digest']})
    print('SINGLE', member, ex['digest'][:16], ex['complete_line'], ex['wall_s'], flush=True)
    assert ex['digest'] == '1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8', ('digest mismatch', member, ex['digest'])

# 3.2 24 次主测 + 4 次敏感度
for q in range(12):
    for member, k in (('C', 'c-main'), ('A', 'a-main')):
        rom = '%s/roms/q%02d/%s/sim_rom.init' % (S4C, q, member)
        ex = do_run(RD[k], rom, 'q%02d' % q, '%s/runs/q%02d/%s' % (S4C, q, member))
        runs['q%02d/%s' % (q, member)] = ex
        runlog.append({'run': 'q%02d/%s' % (q, member), 'member': member, 'build_id': B_MAIN[member],
                       'q': 'q%02d' % q, 'wall_s': ex['wall_s'], 'pgrep_before': ex['pgrep_before'],
                       'pgrep_after': ex['pgrep_after'], 'complete': ex['complete_line'], 'digest': ex['digest']})
        print('RUN q%02d %s' % (q, member), ex['wall_s'], ex['cpu'], (ex['complete'] or {}), flush=True)
        if q == 0:
            print('SMOKE q00 %s tokens=%s' % (member, ex['tokens']), flush=True)
        jdump({'builds': {k2: {kk: vv for kk, vv in v.items() if kk != 'sym'} for k2, v in builds.items()},
               'sites': sites, 'roms': rom_meta, 'runs': runs, 'runlog': runlog,
               'selfcheck_bare': selfcheck, 'sha_match': sha_match, 'pt': pt},
              OUT + '/c_state.json')
for q in (3, 8):
    for member, k in (('C', 'c-t2'), ('A', 'a-t2')):
        rom = '%s/roms/q%02d/%s-T2/sim_rom.init' % (S4C, q, member)
        ex = do_run(RD[k], rom, 'q%02d' % q, '%s/runs/q%02d/%s-T2' % (S4C, q, member))
        runs['q%02d/%s/T2' % (q, member)] = ex
        runlog.append({'run': 'q%02d/%s/T2' % (q, member), 'member': member, 'build_id': B_ALT[member],
                       'q': 'q%02d' % q, 'wall_s': ex['wall_s'], 'pgrep_before': ex['pgrep_before'],
                       'pgrep_after': ex['pgrep_after'], 'complete': ex['complete_line'], 'digest': ex['digest']})
        print('T2 q%02d %s' % (q, member), ex['wall_s'], ex['cpu'], (ex['complete'] or {}), flush=True)
print('ALL RUNS DONE', len(runs), flush=True)

state = {'builds': builds, 'sites': sites, 'roms': rom_meta, 'runs': runs, 'runlog': runlog,
         'selfcheck_bare': selfcheck, 'sha_match': sha_match, 'pt': pt,
         'sym_main': symcmp(nm_syms(B_MAIN['C']), nm_syms(B_MAIN['A'])),
         'sym_alt': symcmp(nm_syms(B_ALT['C']), nm_syms(B_ALT['A'])),
         'T': T_MAIN, 'T_alt': T_ALT, 'X0': X0}
jdump(state, OUT + '/c_state.json')

# ---------- 4. 归档 token 序列 ----------
arch = {}
for q in range(12):
    raw = open('%s/%02d/console.log' % (ARCH, q), encoding='utf-8', errors='replace').read().replace('\r', '')
    e = parse(raw)
    e['tokens'] = [[s['step'], s['token']] for s in e['steps']]
    arch[q] = {'tokens': e['tokens'], 'complete': e['complete'], 'complete_line': e['complete_line'],
               'cpu': e['cpu'], 'ops': e['ops'], 'pt': pt[q]}

def metrics(ex):
    steps = ex['steps']
    ttft = steps[0]['elapsed'] if steps else None
    if len(steps) >= 2:
        d = [steps[i]['elapsed'] - steps[i - 1]['elapsed'] for i in range(1, len(steps))]
        dec = sum(d) / float(len(d))
        dec_min, dec_max = min(d), max(d)
    else:
        dec = dec_min = dec_max = None
    return ttft, dec, dec_min, dec_max

rows = []
voided = []
for q in range(12):
    a = arch[q]
    ec, ea = runs['q%02d/C' % q], runs['q%02d/A' % q]
    f1_c = ec['tokens'] == a['tokens']
    f1_a = ea['tokens'] == a['tokens']
    f1 = f1_c and f1_a
    p3 = int(ec['complete']['p3']) if ec['complete'] else None
    p3a = int(ea['complete']['p3']) if ea['complete'] else None
    ko_main = 100.0 * 3 * (comp_main['C'] / 4.0) * p3 / X0 if p3 else None
    ko_strict = 100.0 * 3 * ((comp_main['C'] - comp_main['A']) / 4.0) * p3 / X0 if p3 else None
    sc, sa = ec['cpu']['cycles'], ea['cpu']['cycles']
    dm = 100.0 * (sc - sa) / X0
    da = dm - ko_main
    cum = S2_CUM + da
    regress = 100.0 * (sa - sc) / sc
    ttc, decc, dminc, dmaxc = metrics(ec)
    tta, deca, dmina, dmaxa = metrics(ea)
    row = {'q': 'q%02d' % q, 'prompt_tokens': pt[q], 'p3': p3, 'p3_cand': p3a,
           'count_parent': ec['complete']['count'] if ec['complete'] else None,
           'count_cand': ea['complete']['count'] if ea['complete'] else None,
           'arch_count': a['complete']['count'] if a['complete'] else None,
           'tokens': ' '.join(str(t) for _, t in ec['tokens']),
           'f1_parent_eq_archive': f1_c, 'f1_cand_eq_archive': f1_a, 'f1': f1,
           'parent_session': sc, 'cand_session': sa,
           'delta_measured_pp': dm, 'known_offset_main_pp': ko_main, 'known_offset_strict_pp': ko_strict,
           'delta_adjusted_pp': da, 'cumulative_pp': cum,
           'ttft_parent': ttc, 'ttft_cand': tta, 'decode_parent': decc, 'decode_cand': deca,
           'decode_min_parent': dminc, 'decode_max_parent': dmaxc,
           'decode_min_cand': dmina, 'decode_max_cand': dmaxa,
           'regress_pct': regress,
           'parent_instr': ec['cpu']['instructions'], 'cand_instr': ea['cpu']['instructions'],
           'delta_instr': ea['cpu']['instructions'] - ec['cpu']['instructions'],
           'parent_ibus': ec['cpu']['ibus_bytes'], 'cand_ibus': ea['cpu']['ibus_bytes'],
           'delta_ibus': ea['cpu']['ibus_bytes'] - ec['cpu']['ibus_bytes'],
           'parent_dbus': ec['cpu']['dbus_bytes'], 'cand_dbus': ea['cpu']['dbus_bytes'],
           'delta_dbus': ea['cpu']['dbus_bytes'] - ec['cpu']['dbus_bytes'],
           'parent_dma': ec['cpu']['dma_bytes'], 'cand_dma': ea['cpu']['dma_bytes'],
           'parent_ops': ec['ops'], 'cand_ops': ea['ops'],
           'parent_complete_line': ec['complete_line'], 'cand_complete_line': ea['complete_line'],
           'arch_complete_line': a['complete_line'],
           'wall_parent_s': ec['wall_s'], 'wall_cand_s': ea['wall_s'],
           'parent_digest': ec['digest'], 'cand_digest': ea['digest']}
    if not f1:
        verdict = 'VOID(F1)'
        voided.append({'q': 'q%02d' % q, 'reason': 'F1 token mismatch',
                       'parent_eq_archive': f1_c, 'cand_eq_archive': f1_a,
                       'parent_tokens': ' '.join(str(t) for _, t in ec['tokens']),
                       'cand_tokens': ' '.join(str(t) for _, t in ea['tokens']),
                       'arch_tokens': ' '.join(str(t) for _, t in a['tokens'])})
    elif regress > 5.0:
        verdict = 'FAIL(F4)'
    elif regress < -0.0:
        verdict = 'PASS'
    else:
        verdict = 'PASS'
    row['verdict'] = verdict
    rows.append(row)

good = [r for r in rows if r['verdict'].startswith('PASS')]
cums = [r['cumulative_pp'] for r in good]
deltas = [r['delta_adjusted_pp'] for r in good]
mean_cum = statistics.fmean(cums) if cums else None
med_cum = statistics.median(cums) if cums else None
spread = (max(cums) - min(cums)) if cums else None
disagree = abs(mean_cum - med_cum) if cums else None
value = None
basis = None
if cums:
    if disagree >= 0.2:
        value = min(mean_cum, med_cum); basis = 'lower_of_mean_median(disagree>=0.2)'
    else:
        value = mean_cum; basis = 'mean(disagree<0.2)'

# 敏感度
sens = []
for q in (3, 8):
    d1 = next(r for r in rows if r['q'] == 'q%02d' % q)['delta_measured_pp']
    ec2, ea2 = runs['q%02d/C/T2' % q], runs['q%02d/A/T2' % q]
    d2 = 100.0 * (ec2['cpu']['cycles'] - ea2['cpu']['cycles']) / X0
    sens.append({'q': 'q%02d' % q, 'p3': int(ec2['complete']['p3']),
                 'parent_session_T46228': next(r for r in rows if r['q'] == 'q%02d' % q)['parent_session'],
                 'cand_session_T46228': next(r for r in rows if r['q'] == 'q%02d' % q)['cand_session'],
                 'parent_session_T46436': ec2['cpu']['cycles'],
                 'cand_session_T46436': ea2['cpu']['cycles'],
                 'delta_T46228': d1, 'delta_T46436': d2, 'offset_pp': d2 - d1})

res = {'schema_version': 1, 'task_id': 'S4-C', 'generated': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
       'X0': X0, 'T': T_MAIN, 'T_alt': T_ALT, 'anchor': 'norm', 'K_words': 24,
       'members': {'C': {'src': 'src/combo_nano.c', 'bare_bytes': 45996, 'comp_bytes': comp_main['C']},
                   'A': {'src': 'src/V5_nano.c', 'bare_bytes': 46132, 'comp_bytes': comp_main['A']}},
       'n_questions': len(rows), 'n_voided': len(voided),
       'mean_cumulative_pp': mean_cum, 'median_cumulative_pp': med_cum,
       'spread_cumulative_pp': spread, 'mean_median_disagree_pp': disagree,
       'verdict_value_pp': value, 'verdict_basis': basis,
       'mean_delta_measured_pp': statistics.fmean([r['delta_measured_pp'] for r in good]) if good else None,
       'mean_known_offset_main_pp': statistics.fmean([r['known_offset_main_pp'] for r in good]) if good else None,
       'mean_known_offset_strict_pp': statistics.fmean([r['known_offset_strict_pp'] for r in good]) if good else None,
       'mean_delta_adjusted_pp': statistics.fmean(deltas) if deltas else None,
       'median_delta_adjusted_pp': statistics.median(deltas) if deltas else None,
       'max_regress_pct': max(r['regress_pct'] for r in rows),
       'signature_constant_pp': S2_CUM,
       'sensitivity': sens,
       'verdict': ('TIER2_CANDIDATE' if value is not None and value >= 10.0 else 'NOT_CROSSED'),
       'f1_all_ok': all(r['f1'] for r in rows),
       'per_question': rows,
       'voided': voided}
jdump(res, OUT + '/c_results.json')
jdump(state, OUT + '/c_state.json')
print(json.dumps({k: v for k, v in res.items() if k not in ('sensitivity',)}, ensure_ascii=False, indent=1), flush=True)
print('SENS', sens, flush=True)
print('DONE_ALL', flush=True)
