#!/usr/bin/env python3
"""从 ctrl(父版) 与 cand(候选) 两份源生成消融臂源，只按 hunk 取舍，不改一个字节的语义。
块顺序按文件位置：M4(91) / M1(236-237) / M2(249-251) / M3(262)。"""
import difflib, hashlib, pathlib

E = pathlib.Path('/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S13-CPU/20261128T0800Z-t11-s13c1')
AB = pathlib.Path('/mnt/d/RouteB-work/T11-S13-CPU-20261128T0800Z/ablation')

ctrl = (E / 'src/ctrl/student_mini_native_nano.c').read_text(encoding='utf-8').splitlines(keepends=True)
cand = (E / 'src/candidate/student_mini_native_nano.c').read_text(encoding='utf-8').splitlines(keepends=True)

def sha(b):
    return hashlib.sha256(b.encode('utf-8')).hexdigest()

print('ctrl_sha', sha(''.join(ctrl)), 'cand_sha', sha(''.join(cand)))
print('ctrl_lines', len(ctrl), 'cand_lines', len(cand))

sm = difflib.SequenceMatcher(None, ctrl, cand, autojunk=False)
blocks = [b for b in sm.get_opcodes() if b[0] != 'equal']
print('CHANGE_BLOCKS', len(blocks))
for i, b in enumerate(blocks):
    tag, i1, i2, j1, j2 = b
    print('  block%d %s ctrl[%d:%d] cand[%d:%d]' % (i, tag, i1, i2, j1, j2))
    print('    -first_ctrl: ' + (ctrl[i1].rstrip()[:100] if i1 < len(ctrl) else ''))
    print('    +first_cand: ' + (cand[j1].rstrip()[:100] if j1 < len(cand) else ''))
assert len(blocks) == 5, 'change blocks != 5: ' + str(len(blocks))
# block2/block3 同属 M2：diff 把它拆成「删 matmul 两行」与「删 float s=quantize 一行」两块
NAMES = ['M4', 'M1', 'M2', 'M2', 'M3']

def build(keep):
    out, bi = [], 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            out += ctrl[i1:i2]
        else:
            out += (cand[j1:j2] if NAMES[bi] in keep else ctrl[i1:i2])
            bi += 1
    assert bi == len(NAMES), 'block count mismatch'
    return ''.join(out)

all_keep = build(set(NAMES))
none_keep = build(set())
assert all_keep == ''.join(cand), 'keep-all != cand'
assert none_keep == ''.join(ctrl), 'keep-none != ctrl'
print('IDENTITY_OK keep-all==cand keep-none==ctrl')

ARMS = {'A1': {'M1'}, 'A2': {'M1', 'M2'}, 'A3': {'M1', 'M2', 'M3'}, 'AL': set()}
for arm, keep in ARMS.items():
    txt = build(keep)
    p = AB / 'src' / (arm + '.c')
    p.write_text(txt, encoding='utf-8', newline='\n')
    print('%s kept=%s sha=%s bytes=%d lines=%d' % (arm, ','.join(sorted(keep)) or '(none)', sha(txt), len(txt.encode()), txt.count(chr(10))))

# 每个臂相对候选"缺了哪些 hunk"，写一份机器可读清单
import json
json.dump({a: sorted(k) for a, k in ARMS.items()}, open(str(AB / 'src' / 'arm-hunks.json'), 'w'), indent=1)
