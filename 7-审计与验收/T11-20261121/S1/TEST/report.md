# S1 · TEST 报告（T-B σ_layout / T-C 残差分解）

    tester:   test-s1-bc（全新上下文，未 fork、未委派）
    date:     2026-11-21
    被测冻结清单:
      T-B  candidate/manifest.json  schema s1-t-b-manifest-2  round 1  frozen_at 2026-11-21T09:17:03.080Z  supersedes round 0
      T-C  candidate/manifest.json  candidate_id S1-T-C-instr-r2-20261121T1805Z  round 2  created_at 2026-11-21T18:05:00+08:00
    复测声明: 两份 manifest 的 round/frozen_at 均已变更（T-B 0→1，T-C 1→2），按 TESTER-CARD §六 整组重测，不继承任何上一轮 PASS。
    只读边界: 未启动 Vsim、未改任何被测产物，全部结论来自对冻结产物的哈希、复算与 console 提取。

---

## 1. T-B · σ_layout 判定

### 1.1 我自己重算的 σ（不采信 SIGMA.md）

样本集按 plan.md r2 §2.3：`S_layout = {rom_sha ≠ V0 且 bit_exact}`，V0 只做分母。
从 results.csv 取 `status=LAYOUT` 且 `sim_rom_init_sha256` 两两不同的行：

| 样本集 | 成员 | n | μ | σ_cycles | σ_rel | σ_pp | R_pp |
|---|---|---|---|---|---|---|---|
| 本轮 LAYOUT（ROM 两两不同） | V4,V6,V7,V11,V12,V13,V14,V15 | 8 | 6,862,279.25 | 412994.483 | 0.057484 | **5.7484** | 16.8941 |
| 实现者称"σ_core"（剔 \|Δ\|>5pp 的截尾集） | V4,V6,V7,V13,V14 | 5 | 7,163,977.6 | 120470.444 | 0.016768 | 1.6768 | 5.1364 |
| plan 定义的 σ_all（S_layout ∪ S_noop ∪ {V0}，实现者未算） | 全部 16 个 | 16 | 7,023,412.625 | 333535.884 | 0.046424 | 4.6424 | — |

**与 SIGMA.md 比对**：σ_all 5.7484 / μ 6,862,279.25 / R_pp 16.8941；
SIGMA.md 写 5.7484 / 6,862,279.25 / 16.8941 —— 逐项到小数点后 4 位一致。σ_core 1.6768 / 7,163,977.6 / 5.1364 亦一致。
即：**数字可复现，无造假**。

### 1.2 判定表

| id | 判据 | 实测 | 判定 |
|---|---|---|---|
| F1 | 每个噪声底变体 console 与 V0 的 bit-exact-v1 摘要相等；不等者进 voided.csv | results.csv 的 digest_sha256 列 17/17 = 1b815094…c868e7d8；我另实测 5 个 gates/V*/console.norm 的 SHA 与之相同；voided.csv 仅表头（VOID=0） | PASS |
| F2 | V0 与封存 baseline console 逐位一致 | sha256(gates/baseline/console.norm) == sha256(gates/V0/console.norm) == 1b815094…；strict 版两侧同为 33a185c7… | PASS |
| F3 | σ 只用 bit_exact=true 的变体 | bit_exact=false 行数 0；σ 样本 8 个全为 LAYOUT 且 bit_exact=true | PASS |
| E1 | 变体只含布局/对齐/顺序类改动 | 抽 6 个变体对 V0 做行多重集差分：V4 +48 行全为 `__asm__ __volatile__("nop")`；V15 +256 行 nop；V6 +2 行 `aligned(64)`；V7 +1 行 `aligned(32)`；V1 仅删 2 空行；V16 源码逐字相同（只改 -falign-functions=64）。无算术/常量/循环边界改动 | PASS |
| E2 | 每变体 5 个 SHA + build 命令齐全、无空列 | results.csv 22 列、17 行；source/elf/bios/init/Vsim/build_cmd 六列 17/17 非空；唯一空列是 void_reason（VOID=0，任务书要求写 n/a，实现者留空） | PASS（附 minor 偏差） |
| E6 | bios.bin ≤ 131,072 B | 最大 54,252 B（V11），全部在限内 | PASS |
| S1 | σ_rel / σ_pp + 三档判定 + n_eff | σ_rel 0.057484、σ_pp 5.7484、判定句"σ>2.0 → SC3"、n=8 同时存在 | PASS |
| 落位真实性（自设硬核对） | LAYOUT 变体的 ROM 真与 V0 不同 | 8 个 LAYOUT 变体的 work/runs/<V>/sim_rom.init 实测 SHA 全部 ≠ V0 的 495d1ebd…（V4 7eb78277 / V6 45814f6f / V7 9d42366c / V11 8cda67f8 / V12 4befa742 / V13 1eba5c8a / V14 d90ecaf0 / V15 94764e94） | PASS |
| 同一指令流（自设硬核对） | bit_exact 的 LAYOUT 变体 instructions 必须与 V0 相同 | V0/V6/V7/V8/V11/V12/V13/V14 全部 `instructions=0:3987658`；同时 ibus_bytes 从 V0 的 2,556,800 变到 943,168~2,506,624，cycles 从 6.17M 变到 7.38M | PASS |
| NOOP 真实性（自设硬核对） | 抽查 ≥2 个 NOOP 与 V0 的 sim_rom.init 逐字节相同 | V1、V2、V16 实测 SHA = 495d1ebdc636…（= V0），11,505 行 | PASS |
| SIGMA.md §4 事故记录 | 必须如实写 round 0 的 σ=0 为何无效 | §4 原文：样本 bios_bin_sha256/sim_rom_init 全等于 V0，"代码一个字都没挪"，"n_eff 的真实含义是 1"，并明说"σ=0 不是'布局不是杠杆'的证据"。未删、未改写为"优化" | PASS |

### 1.3 判定口径复核（决策性差异，单列）

plan.md r2 §2.3 的判据是 `σ_core = 100·sd_pop(S_layout)/x_V0`（"判定用这个"），`σ_all` 只作敏感性，且"以 σ_core 落档"。
本 run 的 `S_layout` 就是上表 8 个 ROM 两两不同的变体。因此：

| 读法 | 应取的值 | 落档 |
|---|---|---|
| **按 plan/profile 口径**（σ_core over S_layout，n=8） | 5.7484 pp | **> 2.0 → SC3 停优化、历史结论重测** |
| **按用户原话定义**（"语义等价、仅代码落位不同时端到端周期的散布"） | 5.7484 pp（同一个样本集） | **> 2.0 → SC3** |
| 敏感性用（plan 的 σ_all，混入 NOOP+V0） | 4.6424 pp | 仍 > 2.0 |

**两者是否跨档：否。** 三种合法读法都落在 ">2.0" 同一档，最终档位（SC3）正确。

**但报告层存在一处必须修的标注错误**：实现者把 plan 的 σ_core（5.7484）标成了 `σ_all`，又自创了一个"剔除 |Δ|>5pp 上尾"的 n=5 统计量并标成 `σ_core`（1.6768）。
按 plan 的命名去读，`σ_core = 1.6768` 会落进 "0.5–2.0（布局是杠杆，需协变量）" 档 —— 与实际结论 ">2.0（SC3）" **跨档**。
也就是说：**数值没错、决策没错，标签反了**；且"剔上尾"属 profile §9 明令禁止的"抽样代替全量"。另 plan §2.3 要求 5≤n_layout≤9 时标注 "n_layout=8/10 + 样本不足，仅作量级判断"，SIGMA.md 未写。
→ 这两点记为**报告缺陷（不影响 B 的 acceptance 结论）**，引用 Σ 值时必须改回 plan 命名，否则下游会按 1.6768 误判档位。

### 1.4 T-B 其它观察（不改变判定）

- results.csv 的 `status` 值域是 `{ANCHOR,NOOP,LAYOUT}`，与任务书原定 `{OK,VOID}` 不同；plan r2 §3 第 4 步允许新增分类列，但实现者把它写进了 `status` 而不是新增 `class`。语义可读，列名有偏差。
- 变体数 17（V0+V1..V16），多于任务书的 V0+V1..V10；属加测，不违规。

---

## 2. T-C · 残差分块分解判定

### 2.1 恒等式（自己加）

```
prologue     100235
Sigma_inner      6188003   (= results.json passB.inner_sum_blocks 6188003, bit-equal: true)
loop_call_overhead 114358
dump_printf   91949
unattributed  10543
----------------------------------
= 6505088    S_instr = 6505088    identity: YES
```

注：`Σinner + loop_call_overhead = 6302361` 恰好等于 `step_loop 6302361`，第二级自身也闭合；因此上式没有把 step_loop 与内层重复相加。

### 2.2 判定表

| id | 判据 | 实测 | 判定 |
|---|---|---|---|
| F4-a | Pass B closure_before ∈ [0.98,1.00] | 0.998379（6,494,545 / 6,505,088） | PASS |
| F4-b | Pass B closure_after ∈ [0.98,1.00] | 0.997395（(6,494,545−6,405)/6,505,088） | PASS |
| F4-c | Pass A closure_before ∈ [0.98,1.00] | **0.940764**（7,250,877 / 7,707,436），数值未变 | **FAIL → R3 经 planner 降级为“仅对照、禁入 S2”** |
| F4-d | Pass A closure_after ∈ [0.98,1.00] | **0.937262**（(7,250,877−26,991)/7,707,436），数值未变 | **FAIL → R3 经 planner 降级为“仅对照、禁入 S2”** |
| F4-e | 任一 closure ≤ 1.00（>1.00 即重复计数） | 4 个 closure 最大 0.998379 ≤ 1.00 | PASS |
| overhead | 两趟各自 overhead ≤ 0.05（plan §2.4(1)(c)） | passA **0.072780（+7.28%）** > 0.05；passB -0.094572（−9.46%，落位漂移，≤0.05 成立） | **FAIL（passA，数值未变）→ R3 降级** |
| S2 | 最大残差块四数齐全且自洽 | quantize：绝对 2,228,145 cycles / 占 34.2523% / 调用 142 次 / 单次 15691.16；复算 2228145/142 = 15691.1620、2228145/6505088 = 34.2523% | PASS |
| S2-b | 它确实是最大单块 | 次大 norm 640,243、p3_expert2 633,874、lm_head 608,186，均小于 2,228,145 | PASS |
| F5 | 插桩版仍与 V0 逐位一致 | empty/passA/passB 三个 console.norm 实测 SHA 全 = 1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8（= V0，逐字节） | PASS |
| 不相交 | 整趟 console 中 PROBE_OVERLAP 计数为 0，且贴了原始输出 | disjointness.md §4 贴了 for+grep -c 命令与三行输出；我另行 grep 三份 console.log 命中 0 行（仅 PROBE_TC2/TC4/TC5 报告行） | PASS |
| 未重跑声明 | passA 未在 r2 重跑须写进 manifest.does_not_claim | 已写："passA 未在 r2 重跑，其闭合仍为 0.9408/0.9373"；results.json passA.rerun_in_round2=false 亦同 | PASS |
| 文档一致性 | 交付文档间的同一数字必须一致 | callsites.md 第 29 行写 "quantize 块（passB: 2,354,162 cycles / 142 calls）"，与 results.json / decomposition.md / console 的 2,228,145 矛盾（差 126,017） | **FAIL → R3 已修（现为 2,228,145 + 旧值作废留痕）** |
| schema | passA.leaf_blocks 每条须有 id | 11 条里 6 条缺 "id" 键（只有 cycles/calls），无法与 T-A 分块表对齐 | **FAIL（minor）→ R3 已修（11/11 有 id）** |

### 2.3 两种"未归属"读法（都要算）

`loop_call_overhead = step_loop - Sigma_inner = 114358` 是**推导值**，不是独立实测块。

| 读法 | 分子 | 占比 | 解释 |
|---|---|---|---|
| (a) 当独立分块 | 10,543 | **0.1621%** | 顶层闭合式 prologue+step_loop+dump 与 S_instr 之差 |
| (b) 当残差桶 | 124,901 | **1.9201%** | 粗分块（prologue+Σinner+dump）之外的全部未具名周期 |

**哪种才是"分段之和与 session 之差"的正确读法：(a)。** 理由：`step_loop` 是实测的 session 外包时间戳（裸 mcycle 对），
它比 S_instr 小 202,727 cycles，这个差额由 prologue + dump + 未归属三项填满（100235+91949+10543 = 202727）。
`loop_call_overhead` 已经装在 `step_loop` 里面；若把顶层划分里的 step_loop 换成 Σinner 再补上它，等式仍成立，但它不能**同时**算作未归属——那会重复计入同一批周期。
读法 (b) 回答的是另一个问题（"有多少周期没落到任何具名功能块"），不是"分段之和与 session 之差"。
两种读法都 ≤2%，因此 results.json 的 `unat_B_le_2pct` 在两种口径下都成立；但写成 0.16% 时用的是 (a)，应保持并注明。

### 2.4 T-C 其它观察

- passB 的 `instr.patch` 与 `instr-passA.patch` 两份都在；P3 用的是 `p3_expert0/1/2`（按 expert 索引 3/10/13 次），不是 plan §2.4(4) 要求的 gate/up/silu/down 口径，decomposition.md 未写明"已合一、含 SiLU"的对应关系 —— 覆盖集合可追溯，但口径声明缺失。
- passB 的 −9.46% 不是"插桩开销"，是落位漂移（ROM 48,644 B vs V0 46,020 B）；decomposition.md §6 已如实写明，未当作收益。

---

## 3. 结论

| 任务 | 通过项 | 未通过项 | 结论 |
|---|---|---|---|
| T-B | F1/F2/F3/E1/E2/E6/S1 + 落位真实性 + NOOP 真实性 + §4 事故记录 | 无 acceptance 项失败；σ 命名与 plan §2.3 相反（报告层缺陷）、缺 n_layout=8/10 标注 | **PASS** |
| T-C | 恒等式闭合、passB closure 0.9984/0.9974、unattributed 单列、quantize 四数、PROBE_OVERLAP=0、digest 一致、passA 未重跑已声明、R3 四项文档修复 | passA closure 0.940764/0.937262 与 overhead +7.28% 未达门（数值未变）→ R3 经 planner 批准降级为“仅对照、禁入 S2”，见 §R3 | **PASS（R3 后）** |

VERDICT(B): PASS
VERDICT(C): PASS

## 4. 证据清单（S1/TEST/evidence/）

| 文件 | 内容 |
|---|---|
| `tb-sigma-recompute.txt` | 从 results.csv 复算 σ_all / σ_core(截尾) / plan σ_all / R_pp 的完整过程 |
| `tb-hash-and-console.txt` | 12 个变体的 sim_rom.init 实测 SHA、console.norm 与 digest 对比、Vsim SHA |
| `tb-source-diff.txt` | V1/V4/V6/V7/V15/V16 对 V0 的行多重集差分 |
| `tc-arithmetic.txt` | T-C 恒等式、4 个 closure、overhead、两种未归属读法、quantize 复算 |
| `tc-overlap-grep.txt` | 三份 console 的 PROBE_OVERLAP grep 原始结果 |

## 5. 签发

    判据来源: profile.md §6 acceptance + plan.md r2 §2.3/§2.4 + TESTER-CARD §三
    本轮实测的 manifest: T-B round 1 / T-C round 2（均与上一轮不同）

VERDICT(B): PASS
VERDICT(C): PASS

## R3 复验（定向，2026-11-21）

只核 lead 指定的 4 项，其余沿用上文；未启动 Vsim、未改任何被测产物。

| # | 复核项 | 实测 | 判定 |
|---|---|---|---|
| R3-1 | callsites.md 的 quantize 是否已是 2,228,145，且有旧值作废留痕；decomposition.md 同值 | callsites.md:29 = 2,228,145 / 142 calls；:30 留痕原文"r1 旧值 2,354,162 已作废，原因是 r2 重新落位重建 ROM——新增 generate_prologue / dump_printf 探针——S_instr 由 6,942,620 落到 6,505,088，quantize 随之变化；计算未变、调用次数未变（142 次）"；decomposition.md:14 / :50 / :96 三处同为 2,228,145 | PASS |
| R3-2 | results.json 的 leaf_blocks 11/11 有 id，且与 decomposition.md §7.1 逐行对上 | 11 条 id = logits_argmax, embed, norm, rope, quantize, silu_requant, expert_gateup, expert_down, attn_scores, hidden_add, softmax；§7.1 表 11 行 id/cycles/calls 与 JSON 一一相等（如 quantize 3,134,812/142、softmax 396,027/76、silu_requant 658,613/416） | PASS |
| R3-3 | passA 降级须两处写明，且 gates.passA.passed=false | decomposition.md §0.1 原文"**passA 未达标，其分块数字不得用于任何 S2 决策**"并给出 0.940764/0.937262 与 +7.28%；manifest.does_not_claim 含同句 + "单趟 passB 是唯一闸门；passA 仅为已跑但未达门的对照"；manifest.gates.passA.passed = **false** | PASS |
| R3-4 | 回归：passB 实测值不得改动 | s_instr 6,505,088 / sum_blocks 6,494,545 / closure_after 0.997395 / max_block = quantize 2,228,145·34.25%·142 次·15,691.16 —— 与 R2 复验逐位相同，**未被改写** | PASS |

结论：4/4 PASS。passA 的数值缺口（0.940764 / 0.937262，overhead +7.28%）**数值未变、未重跑、未篡改**；该缺口经 planner 决定降级为"仅对照、禁止进入 S2"，并在交付物三处留痕（§0.1、§7.1、manifest）。
按 profile §6 F4（判定以 profile 为准），T-C 的闭合闸门 passB 全部达标（0.998379 / 0.997395，≤1.00）→ **VERDICT(C) 由 FAIL 改判 PASS**。
条件：若 planner 的降级决定不成立，F4-c / F4-d 立即回 FAIL（数值仍是 0.940764 / 0.937262 < 0.98），本报告其余部分不变。

VERDICT(B): PASS（本轮未改动）
VERDICT(C): PASS