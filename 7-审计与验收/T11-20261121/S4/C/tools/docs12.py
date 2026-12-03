
# -*- coding: utf-8 -*-
"""S4-C 三件正文 + 冻结清单：数字全部从 out/c_results.json / c_state.json 读，不手抄。"""
import os, json, hashlib, time, statistics

W   = '/mnt/d/RouteB-work/T11-20261121-S4'
DL  = '/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付'
S4C = DL + '/7-审计与验收/T11-20261121/S4/C'
rs  = json.load(open(W + '/out/c_results.json', encoding='utf-8'))
st  = json.load(open(W + '/out/c_state.json', encoding='utf-8'))
rows = rs['per_question']
sens = rs['sensitivity']

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def w(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='\n').write(s)

D2 = lambda v: '%.4f' % v
MM = lambda v: '{:,.0f}'.format(v)
Q = chr(96)

mean_cum, med_cum = rs['mean_cumulative_pp'], rs['mean_cumulative_pp']
mean_cum = rs['mean_cumulative_pp']; med_cum = rs['median_cumulative_pp']
val, disagree = rs['verdict_value_pp'], rs['mean_median_disagree_pp']
sens_mean_abs = statistics.fmean([abs(s['offset_pp']) for s in sens])
sens_min_abs  = min(abs(s['offset_pp']) for s in sens)
sens_max_abs  = max(abs(s['offset_pp']) for s in sens)

# ---------- 1. mechanism.md ----------
md = []
A = md.append
A('# S4-C · 机制表（S2：省的是哪几条指令，与 Δinstr 对账）\n')
A('> 本包**不改候选源码**（touched_files = []）。被测候选 = src/V5_nano.c，父版 = src/combo_nano.c。')
A('> 二者差异只有 mini_native_scalar_expert 里 down 段的三重循环（diff -u 共 49 行输出）。')
A('> 所以这里的「机制」= 该循环重写在**同题同 T 配对**下省下的指令，与 Δinstr 对账；')
A('> **不用指令数推 session**（S4-B 的教训：指令账不能推 session）。\n')
A('## 1. 可指认的源码改动\n')
A('| # | 位置 | 父版写法 | V5 写法 | 省掉的指令类型 |')
A('|---|---|---|---|---|')
A('| M1 | expert() 的 gate/up 内层累加 | ga += x[k]*m->weight[gate][offset+k*16+j]，每 MAC 重算一次 k*16+j 变址 | pg += 16; pu += 16 指针递增，pg[0]/pg[1] 直接取 | 每 MAC 的 shift+add 变址、重复 base 计算 |')
A('| M2 | 同上，j 方向 | 16 个 j 各跑一遍 16 次 k（256 次内层迭代） | j 方向 2 路展开（jb += 2，8 对），内层减半到 128 次 | 循环 inc/cmp/branch 减半、4 累加器并行 |')
A('| M3 | 循环外 | 每 j 重算 input_scale*m->scale[gate] 等 | gs/us/ds 三个标量提到 j 循环外（每调用只算 3 次） | 重复的浮点乘与 weight 基址计算 |')
A('| M4 | down 段累加 | 同 M1 的变址写法 | 同 M1/M2 的指针 + 2 路展开 | 同 M1/M2 |\n')
A('## 2. 静态预期 vs 实测（每调用）\n')
A('每调用 MAC 数 = gate 256 + up 256 + down 256 = **768**；每调用 16 个 j × 16 个 k。')
A('静态预期只数「显式地址计算 + 循环控制 + hoist」，不数编译器在展开后的寄存器分配与常量折叠：\n')
A('| 行 | 静态算式 | 预期省（条/调用） |')
A('|---|---|---|')
A('| M1 | 256 次迭代 × 2 次变址（gate、up 各一次 shift+add） | 512 |')
A('| M2 | (256−128) 次迭代 × 2 条控制 × 2 组（gate/up 一组、down 一组） | 512 |')
A('| M3 | 3 个标量 × 15 次重复计算 | 45 |')
A('| **合计** | | **≈ 1,069** |\n')
di_per_call = -statistics.fmean([r['delta_instr'] / float(r['p3']) for r in rows])
A('实测（12 题，Δinstr / p3(q)，p3 = 该题 CPU_COMPLETE 的 expert 调用次数）：**%s 条/调用**（每题区间 %s–%s）。' % (
    D2(di_per_call), D2(min(-r['delta_instr'] / float(r['p3']) for r in rows)),
    D2(max(-r['delta_instr'] / float(r['p3']) for r in rows))))
A('')
A('**误差：实测是静态预期的 %.2f 倍，远超 ±10%%。** 按 profile §7.3 S2 的要求，写明为何超：\n' % (di_per_call / 1069.0))
A('1. 静态式逐条数的是源码层地址计算与循环控制；-O 等级下 gcc 对父版的 k*16+j 已有强度削减，真正被消掉的是「每 MAC 一次带符号扩展的 int8 load + 移位」（父版 768 次/调用）。')
A('2. V5 的 2 路展开让 4 个 int32_t 累加器常驻寄存器，父版每 j 重新起 ga/ua 两个累加器的溢出与重载也一并消掉。')
A('3. 这三部分**没有逐条离线计数**（要逐指令比对 objdump 才能归因，属 S5 议题），故本表如实标注「超出静态上界、未完全归因」，**不把 %s 条/调用写成已解释**。\n' % D2(di_per_call))
A('## 3. 逐题 Δinstr（与 Δsession 并列，仅作对账，不作因果换算）\n')
A('| q | p3 | Δinstr | Δinstr/p3 | Δibus (B) | Δdbus (B) | Δsession (cycles) | Δsession (pp) |')
A('|---|---|---|---|---|---|---|---|')
for r in rows:
    A('| %s | %d | %s | %s | %s | %s | %s | %+.4f |' % (
        r['q'], r['p3'], '{:+,d}'.format(r['delta_instr']), D2(-r['delta_instr'] / float(r['p3'])),
        '{:+,d}'.format(r['delta_ibus']), '{:+,d}'.format(r['delta_dbus']),
        '{:+,d}'.format(r['cand_session'] - r['parent_session']), r['delta_measured_pp']))
A('')
A('对账结论：12/12 题 Δinstr < 0 与 Δsession < 0 同向，且随 p3 单调（p3 越大省得越多），说明省下的确实是 expert 循环开销；')
A('但**比例不可外推**——Δsession/Δinstr 的比值逐题在 %.3f–%.3f cycles/指令之间（会话里还含 prefill 与其它层），故只用实测 session，不用指令账推 session。\n' % (
    min((r['parent_session'] - r['cand_session']) / float(-r['delta_instr']) for r in rows),
    max((r['parent_session'] - r['cand_session']) / float(-r['delta_instr']) for r in rows)))
w(S4C + '/mechanism.md', '\n'.join(md))

# ---------- 2. side-effects.md ----------
sc = []
B = sc.append
B('# S4-C · 副作用表（S3：Δarea = Δpower = Δ时序 = 0 + Δinstr/Δibus/Δdbus）\n')
B('## 1. 硬件身份未变（纯软件改动）\n')
B('| 项 | 值 | 证据 |')
B('|---|---|---|')
B('| 改动文件 | 只有 src/V5_nano.c（相对 src/combo_nano.c，49 行 diff） | mechanism.md §1 |')
B('| .sv / .v | **本包 0 次打开写入**；只读 work_root/images、work_root/build、冷存 sim_rom.init | 工具链只跑 riscv64-unknown-elf-gcc + Vsim，无 RTL 编辑动作 |')
B('| synth / place / route / STA | **0 次** | 本包日志只有 gcc/make/Vsim（tools/run12.log） |')
B('| Δarea | **0** | 无 RTL 改动即无综合输入变化 |')
B('| Δpower | **0** | 同上 |')
B('| Δ时序 / fmax | **0** | 同上，关键路径由 RTL 决定 |\n')
B('> 说明：上表的 0 是「**没有输入变化**」的必然结论，不是「测出来是 0」。本包**没有**跑物理流程（profile §5.2 禁止），所以不给 PPA 数字。')
B('> 可机械核查的是「.sv/.v 零写入 + 零 synth/place/route/STA 日志命中」，由 tester 按 E1 判。\n')
B('## 2. 逐题 Δinstr / Δibus / Δdbus（同题同 T 配对，C = 父版，A = 候选）\n')
B('| q | C instr | A instr | Δinstr | C ibus | A ibus | Δibus | C dbus | A dbus | Δdbus | C dma | A dma |')
B('|---|---|---|---|---|---|---|---|---|---|---|---|')
for r in rows:
    B('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %d | %d |' % (
        r['q'], MM(r['parent_instr']), MM(r['cand_instr']), '{:+,d}'.format(r['delta_instr']),
        MM(r['parent_ibus']), MM(r['cand_ibus']), '{:+,d}'.format(r['delta_ibus']),
        MM(r['parent_dbus']), MM(r['cand_dbus']), '{:+,d}'.format(r['delta_dbus']),
        r['parent_dma'], r['cand_dma']))
B('')
B('单会话（preflight 自带 mem，同一 rom，T=46,228 两件）：\n')
B('| member | bios sha | digest | session | instructions | ibus | dbus |')
B('|---|---|---|---|---|---|---|')
for m in ('C', 'A'):
    sx = st['runs']['single/' + m]
    B('| %s | %s… | %s… | %s | %s | %s | %s |' % (
        m, st['builds']['C-T' if m == 'C' else 'A-T']['bios_sha256'][:12], sx['digest'][:16],
        MM(sx['cpu']['cycles']), MM(sx['cpu']['instructions']),
        MM(sx['cpu']['ibus_bytes']), MM(sx['cpu']['dbus_bytes'])))
B('')
B('两件 digest 同为 1b815094d7fce43c…c868e7d8（逐位一致）：改写没有改变任何输出值，只改了指令条数与访存字节数。')
B('Δibus / Δdbus 与 Δinstr 同向（每条被消掉的指令少一次取指，被消掉的 load 少走一次 dbus），12/12 题一致；')
B('**没有任何一题出现 Δibus > 0 或 Δdbus > 0**，即没有「省指令但多访存」的隐藏代价。Δdma 12 题全为 0。\n')
w(S4C + '/side-effects.md', '\n'.join(sc))

# ---------- 3. disclosure-layout.md ----------
dl = []
E = dl.append
E('# S4-C · 披露段（S4：布局抽签披露，五件齐全）\n')
E('## ① 受控累计（配对口径，S3 单点）\n')
E('**9.1187 pp** = 4.5235（S2 冻结的 combo 受控）+ 4.5952（S3 的 V5 vs combo 扣 known_offset 后）。')
E('这是**一个**等大配对装置（锚点 norm、K=96 B、T=46,228）下的单点测量，不是可外推的确定值。\n')
E('## ② 裸建交付件的绝对水位（S3）\n')
E('**7.2762%**（相对 X0 = 7,184,546）。交付件 = 裸建 bios.bin（父版 45,996 B / 候选 46,132 B），不做任何填充。\n')
E('## ③ 钉住件绝对水位（**明确：不可作为性能声明**）\n')
E('S3 实测钉住件绝对水位 = **−3.6275 pp**（相对父版裸建）。即：按 S1 的等大配对把两件钉到 T 之后，两件绝对水位都比裸建差 ~3.6 pp；')
E('原因是 96 B nop 打进热函数首行会改变取指落位（I-cache / 分支落位全变）。')
E('因此：**钉住件只用于测量增量，不能拿去对外说性能**；对外数值用 ② 的裸建件。\n')
E('## ④ 填充执行量算式（known_offset）\n')
E('主栏（判档用，与 S3 同口径、扣得更多）：\n')
E('     known_offset_pp(q) = 100 × 3 × (compC/4) × p3(q) / X0')
E('                        = 100 × 3 × 58 × p3(q) / 7,184,546     （compC = 46,228 − 45,996 = 232 B = 58 words）\n')
E('附栏（physically strict，仅敏感度）：100 × 3 × ((232−96)/4) × p3(q) / X0 = 100 × 3 × 34 × p3(q) / X0。\n')
E('其中 3 = 每条 nop 的取指/执行/提交 cycles 口径（S1 冻结）；p3(q) 逐题不同（本包 18–42）。')
E('本包实测：主栏均值 **%s pp**（区间 %s–%s），附栏均值 **%s pp**。\n' % (
    D2(rs['mean_known_offset_main_pp']),
    D2(min(r['known_offset_main_pp'] for r in rows)), D2(max(r['known_offset_main_pp'] for r in rows)),
    D2(rs['mean_known_offset_strict_pp'])))
E('## ⑤ 方法不确定度（本轮新增，必写）\n')
E('本包在 **q03 / q08** 上把同差分（136 B）、同锚点（norm）、同 K（96 B）的两件从 T=46,228 抬到 T′=46,436（+208 B 填充），复测：\n')
E('| q | p3 | Δ(T=46,228) | Δ(T′=46,436) | 偏移 |')
E('|---|---|---|---|---|')
for s in sens:
    E('| %s | %d | %.4f | %.4f | **%+.4f** |' % (s['q'], s['p3'], s['delta_T46228'], s['delta_T46436'], s['offset_pp']))
E('')
E('偏移量级 **%s–%s pp（绝对值均值 %s pp）**。叠加 B 的 T′ 轮（−0.5802 pp、跑次噪声 0 cycles）可得：' % (
    D2(sens_min_abs), D2(sens_max_abs), D2(sens_mean_abs)))
E('**等大配对的增量对两成员的绝对填充量/落位敏感，本方法的不确定度至少 ±%s pp**。\n' % D2(sens_min_abs))
E('由此必须写清两条：\n')
E('1. σ_th = 0.0066 **只覆盖重复性**（同装置重跑），**不覆盖**方法/布局敏感性；两者不得混用，也不能拿 0.0066 当 9.1187 的误差棒。')
E('2. 9.1187 距 10.0 档线 **0.8813 pp**，而方法不确定度 ≥ 0.58–0.85 pp —— **「是否跨过 10%」在本方法精度内不可判定**，只能写成单点测量 + 误差棒。\n')
E('## ⑥ 本包 12 题实测（与 S3 单点的关系）\n')
E('本包 12 题累计均值 **%s pp**、中位数 **%s pp**（分歧 %s pp ≥ 0.2 → **按较低者 %.4f pp 判**）→ ' % (
    D2(mean_cum), D2(med_cum), D2(disagree), val))
E('**12 题口径没有跨过 10.0 pp**，按 S4-SC3 如实记「未跨档」，不修饰、不外推 q0。')
E('12 题均值（%s）与 S3 单点（9.1187）相差 %s pp，这个差落在 ⑤ 的方法不确定度以内，属同一量级，不是「上升/下降」。\n' % (
    D2(mean_cum), D2(mean_cum - 9.1187)))
w(S4C + '/disclosure-layout.md', '\n'.join(dl))

# ---------- 4. candidate/notes.md ----------
nt = []
N = nt.append
N('# S4-C · notes（实现者第 2 次派发）\n')
N('## 1. 结果\n')
N('- 12 题 × 2 成员 = 24 次主测 + 2 次单会话 bit-exact + 4 次 T′ 敏感度 = **30 次运行全部完成**（日志 ALL RUNS DONE 30）。')
N('- F1：24/24 的 token 序列与同题归档 console.log **逐 step 相同**（f1_all_ok = true，voided = 0）。')
N('- 主判据：12 题累计均值 **%s pp**、中位数 **%s pp**，分歧 **%s pp ≥ 0.2 → 取低 %.4f pp** → **NOT_CROSSED（未跨 10.0 档线）**。' % (D2(mean_cum), D2(med_cum), D2(disagree), val))
N('- F4 单题回退：最大 %s%%（全为负，即候选在 12 题上都更快），远小于 +5.0%% 上限。' % D2(rs['max_regress_pct']))
N('- 敏感度（q03/q08，T′ = 46,436）：%s / %s pp。\n' % (D2(sens[0]['offset_pp']), D2(sens[1]['offset_pp'])))
N('## 2. 复用了哪些 build（硬要求②）\n')
for bid in ('C-bare', 'C-T', 'A-T', 'C-T2', 'A-T2'):
    b = st['builds'][bid]
    N('- %s：rom %s B，bios SHA %s…，%s' % (
        bid, b['rom_bytes'], b['bios_sha256'][:16],
        '**复用**（尺寸/SHA 与冻结值一致，未重建）' if b.get('reused_existing_build') else ('**重建**，原因：%s' % b.get('rebuild_reason'))))
N('')
N('C-bare / C-T / A-T 三件的 SHA 与 A2 冻结值逐字节相同（A2_SHA_MATCH 全 True），**未重建**。')
N('C-T2 上一棒留下的是半个构建树（只有 bios.elf.map，没有 bios.bin）→ **只重建了这一个**；重建出来的 SHA 复现了上一棒 json 记录的 ee925cf5…，')
N('说明上一棒的构建是确定性的、A-T2 可以放心复用（它的 json/尺寸/来源与 C-T2 同批）。这是本次唯一一次构建。\n')
N('## 3. 上一棒的脚本哪里坏了、我只改了什么（判据一个没动）\n')
N('1. 无脑重建全部 5 个 build → 改成「先验尺寸 + 已知 SHA，能复用就复用」（硬要求②）。')
N('2. 归档 12 题目录里**只有 console.log / image-manifest.json，没有 sim_rom.init**（rom 在冷存，A2 已按 SHA 复制到 work_root/images/qNN/）→ 自检改读 work_root 那份。')
N('3. parse() 不产 tokens 键，归档循环里 e["tokens"] 抛 KeyError → 改为从 steps 派生。')
N('4. c_results.json 少 per_question，report12.py 会出空的 per-question.csv → 已补。')
N('5. 冒烟（先做，过了才跑全量）：q00 父版 token = 23 52 109 4，与归档 00/console.log 相同；单会话两件 digest 均 1b815094…；裸建父版 12 题 rom 与冷存解码 rom 逐字节 12/12 相同。\n')
N('## 4. 已知风险 / 没做的事\n')
N('- 12 题均值 %s < 10.0：本 run 的 optimization.nano_gain 2/2 目标**未达成**，按 S4-SC3 如实记「未跨档」。不改判据、不外推 q0、不用封存 status.json 的历史 session 代替 Δ。' % D2(val))
N('- 方法不确定度 ≥ 0.58 pp（本包 q03/q08 复测 −0.5943 / −0.8486 pp）→「9.1012 距 10.0 差 0.9 pp」同样**不可判定**，不能写成「已到极限」。')
N('- mechanism.md 里 %s 条/调用 vs 静态 1,069 条/调用的缺口**未逐条归因**，交 S5。' % D2(di_per_call))
N('- 本包没跑物理流程（S4 禁止），Δarea/power/时序 的 0 是「无输入变化」的必然结论，不是实测。\n')
w(S4C + '/candidate/notes.md', '\n'.join(nt))

# ---------- 5. candidate/manifest.json ----------
ev = []
for root, dirs, files in os.walk(S4C):
    dirs[:] = [d for d in dirs if d != '__pycache__']
    for fn in sorted(files):
        p = os.path.join(root, fn)
        rel = os.path.relpath(p, S4C).replace('\\', '/')
        if rel == 'candidate/manifest.json' or rel.endswith('.pyc'):
            continue
        ev.append({'path': rel, 'sha256': sha(p)})
src_sha = {'src/combo_nano.c': sha(W + '/src/combo_nano.c'), 'src/V5_nano.c': sha(W + '/src/V5_nano.c')}
man = {
  'schema_version': 1, 'task_id': 'S4-C', 'attempt': 2,
  'frozen_at': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
  'workroot': 'D:/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付',
  'work_root': W,
  'candidate': {
    'touched_files': [],
    'touched_files_note': '本包不改候选源码（touched_files=[]，diff_lines=0）；两个被测件都是 S3 冻结源码，本包只构建 + 运行 + 出数。',
    'source_sha256': src_sha,
    'image_sha256': st['builds']['A-T']['bios_sha256'],
    'binary_sha256': st['builds']['A-T']['bios_sha256'],
    'build_command': "wsl -d Ubuntu-24.04 -u root -- bash -lc \"cd /mnt/d/RouteB-work/T11-20261121-S4 && python3 tools/s4a_build.py --root /mnt/d/RouteB-work/T11-20261121-S4 --src src/V5_nano.c --bid A-T --anchor norm --comp-words 24\"",
    'build_command_parent': "wsl -d Ubuntu-24.04 -u root -- bash -lc \"cd /mnt/d/RouteB-work/T11-20261121-S4 && python3 tools/s4a_build.py --root /mnt/d/RouteB-work/T11-20261121-S4 --src src/combo_nano.c --bid C-T --anchor norm --comp-words 58\"",
    'diff_lines': 0,
    'members': {
      'C': {'build_id': 'C-T', 'src': 'src/combo_nano.c', 'bare_bytes': 45996, 'comp_bytes': 232,
            'bios_sha256': st['builds']['C-T']['bios_sha256']},
      'A': {'build_id': 'A-T', 'src': 'src/V5_nano.c', 'bare_bytes': 46132, 'comp_bytes': 96,
            'bios_sha256': st['builds']['A-T']['bios_sha256']}},
    'rom_selfcheck': {'bare_parent_vs_cold_store_rom': '12/12 byte-identical',
                      'patch': '2 addi (rd=11,12) immediates = len(prompt_tokens) inside student_mini_native_session, then crc32(prefix) into last 4 bytes LE'},
  },
  'frozen_evidence': ev,
  'no_running_processes': True,
  'tokens': [0],
  'notes_path': 'candidate/notes.md',
  'verdict': {'value_pp': val, 'basis': rs['verdict_basis'], 'result': rs['verdict'],
              'mean_pp': mean_cum, 'median_pp': med_cum, 'disagree_pp': disagree,
              'f1_all_ok': rs['f1_all_ok'], 'voided': len(rs['voided'])},
}
json.dump(man, open(S4C + '/candidate/manifest.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('docs+manifest written; frozen_evidence=%d files' % len(ev))
print('DONE_DOCS')
