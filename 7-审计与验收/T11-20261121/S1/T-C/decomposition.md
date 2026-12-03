# S1-T-C · 残差分块分解（r2 · 两趟 + 两级划分）

    task_id: S1-T-C   round: 2   status: FROZEN
    source_built_from: 3d45d0a4587ebcc0489f97835dd874781648d9c4561bbe0e044ad8e197cbd1e6
    x_V0: 7,184,546（V0 digest 1b815094…c868e7d8）
    passA = 7,707,436（r1 原样，未重跑）  passB = 6,505,088（r2 重跑一次）
    三份 console 归一化 digest 全 = 1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8

## 0 结论

* **passB closure_before = 0.998379，closure_after = 0.997395，unattributed = 0.16%** —— 三项全部达标（≥0.98、≤1.00、≤2%）。
* 顶层划分只用 3 个块 + 1 个单列的未归属：`generate_prologue` 100,235 + `step_loop` 6,302,361 + `dump_printf` 91,949 + `unattributed` 10,543 = 6,505,088 = S_instr（恒等式在 results.json `checks.identity` 中机器校验）。
* `step_loop` 内部再做第二级划分（20 个块 + `loop_call_overhead`），和同样精确闭合到 `step_loop`：6,188,003 + 114,358 = 6,302,361。
* **`quantize` 仍是最大单块：2,228,145 cycles / 142 次 / 单次 15691.16 / 占 34.25%**（r1 结论原样保留；r2 数值随落位略有变化，见 §6）。

### 0.1 passA 正式降级（planner 已同意：单趟 passB 为唯一闸门）

* **passA 未达标，其分块数字不得用于任何 S2 决策。**
* passA `closure_before = 0.940764`、`closure_after = 0.937262`（均 < 0.98，**未达门**）；
* passA `S_instr = 7,707,436`（相对 V0 **+7.28%**，超过 `overhead_vs_V0 ≤ 0.05` 阈值）。
* 按 lead 指令 **r2 未重跑 passA**，上述数字与 r1 完全一致、原样保留、仅作对照，不删不改。

## 1 第一级：顶层划分（closure 用的就是这一级）

| block_id | cycles | share % | 说明 |
|---|---|---|---|
| generate_prologue | 100,235 | 1.54 | nano.c:147→162：入参校验、`memset(result,0,sizeof)`、workspace 指针别名（探针 id 28，1 次） |
| step_loop（外包） | 6,302,361 | 96.88 | nano.c:163→212 整个 step 循环（裸 mcycle 时间戳对，不参与 depth 守卫） |
| dump_printf | 91,949 | 1.41 | nano.c:212 尾部一次性 dump（探针 id 27） |
| **Σ 顶层** | **6,494,545** | **99.84** | = closure_before 分子 |
| **unattributed（单列）** | **10,543** | **0.16** | 见 note，三项可指认 |

## 2 第二级：`step_loop` 内部（20 个块 + 1 个具名残差）

| block_id | cycles | share % (of S_instr) | calls | per_call | 探针位置 nano.c |
|---|---|---|---|---|---|
| mm_ckv | 53,365 | 0.82 | 13 | 4105.00 | 39+ / 45+ |
| mm_kpe | 27,407 | 0.42 | 13 | 2108.23 | 39+ / 45+ |
| mm_index_k | 54,027 | 0.83 | 13 | 4155.92 | 39+ / 45+ |
| mm_q_nope | 53,377 | 0.82 | 13 | 4105.92 | 39+ / 45+ |
| mm_q_pe | 27,366 | 0.42 | 13 | 2105.08 | 39+ / 45+ |
| mm_index_q | 53,875 | 0.83 | 13 | 4144.23 | 39+ / 45+ |
| mm_attn_out | 76,203 | 1.17 | 13 | 5861.77 | 39+ / 45+ |
| router_topk | 16,373 | 0.25 | 26 | 629.73 | 39+ / 45+ 与 193+ / 194+ |
| lm_head | 608,186 | 9.35 | 5 | 121637.20 | 39+ / 45+ |
| logits_argmax | 94,883 | 1.46 | 5 | 18976.60 | 202+ / 209+ |
| embed | 67,296 | 1.03 | 13 | 5176.62 | 168+ / 169+ |
| norm | 640,243 | 9.84 | 31 | 20653.00 | 47+ / 52+ |
| rope | 208,267 | 3.20 | 26 | 8010.27 | 54+ / 69+ |
| quantize | 2,228,145 | 34.25 | 142 | 15691.16 | 26+ / 34+ |
| p3_expert0 | 144,193 | 2.22 | 3 | 48064.33 | 122+ / 142+ |
| p3_expert1 | 478,990 | 7.36 | 10 | 47899.00 | 122+ / 142+ |
| p3_expert2 | 633,874 | 9.74 | 13 | 48759.54 | 122+ / 142+ |
| attn_p1_prefill | 284,999 | 4.38 | 1 | 284999.00 | 77+ / 115+ |
| attn_p2_decode | 293,492 | 4.51 | 4 | 73373.00 | 77+ / 115+ |
| loop_residual | 143,442 | 2.21 | 72 | 1992.25 | 164+/166+ … 209+/210+（8 对） |
| **Σ 内层** | **6,188,003** | **95.13** | 442 | — | — |
| **loop_call_overhead** | **114,358** | **1.76** | — | — | = step_loop − Σ内层（具名残差，不是"其他"） |

`loop_call_overhead` = 114,358 cycles（1.76%）：step_loop 内**没有被任何内层探针圈住**的部分，
由 442 次探针事件的**调用点入口/出口**（prologue/epilogue、实参布置）、row/step 循环头、以及 8 对 `loop_residual` 探针之间的缝隙构成。
它是**具名分块**，不计入 `unattributed`，也不摊派给任何具名块。

## 3 闭合算式（数字代入）

    passB  closure_before = (prologue + step_loop + dump) / S_instr
                          = (100,235 + 6,302,361 + 91,949) / 6,505,088
                          = 0.998379
           probe_cost    = c_read × 2 × N = 7.212891 × 2 × 444 = 6,405
           closure_after = (6,494,545 − 6,405) / 6,505,088 = 0.997395
           unattributed  = 6,505,088 − 6,494,545 = 10,543 = 0.16%

    passA  closure_before = 7,250,877 / 7,707,436 = 0.940764
           probe_cost    = 7.212891 × 2 × 1871 = 26,991
           closure_after = (7,250,877 − 26,991) / 7,707,436 = 0.937262

### 3.1 两种读法的未归属占比（tester 要求写死）

* `step_loop = 6,302,361` 是**实测外包时间戳**（nano.c:163+ / 212+，裸 mcycle 对），比 `S_instr = 6,505,088` 小 **202,727**；
  差额由 `generate_prologue(100,235) + dump_printf(91,949) + unattributed(10,543)` **恰好填满**（100,235 + 91,949 + 10,543 = 202,727，results.json `unattributed_readings.step_loop_identity.gap_check = true`）。
* 因此 `loop_call_overhead(114,358)` **已经装在 step_loop 内**，不能再并进未归属——并进去就是双算。
* 两种读法：
  * **(a) 当独立分块 = 10,543 / 6,505,088 = 0.1621%** —— 这是正解，即“分段之和与 session 之差”；
  * **(b) 当残差桶 = 124,901 / 6,505,088 = 1.9201%** —— 把 step_loop 内的 `loop_call_overhead` 并入残差桶，仅供对照。
  * 两者都 ≤ 2%，但只有 (a) 不违反“不重复计数”。

## 4 探针自测开销与 c_read 标定

* `empty` build：全程序 1 个最外层探针 + 256 对空探针微基准；`PROBE_TC5 bench_pairs=256 cycles=3693` → **c_read = 7.212891** cycles/read，一对 enter+exit = 14.43 cycles。
* 任务书模板 `(S_empty − x_V0)/2` = -137,561 —— **负值**：ROM 46,020→47,004 B 的落位漂移使 S_empty 比 V0 低 275,122 cycles（−3.83%），远超两次 mcycle 读的量级，分辨率不足，故改用同 build 直接微基准（本 run 结论：模板公式在落位漂移下不可用）。
* `probe_cost`：passA 26,991（0.35%，1871 事件）；passB 6,405（0.10%，444 事件）。
* 非 mcycle 读的插桩开销：dump printf 91,949（passB，已单列为 `dump_printf` 块，占 1.41%）。

## 5 最大单块（四数）

**`quantize`：绝对 2,228,145 cycles，占 S_instr 34.25%（占 V0 31.01%），调用 142 次，单次 15691.16 cycles。**
它覆盖 nano.c:26–34 的 `quantize()` 全体（每 row 7 次 matmul 入口的 16/8 元素输入量化 + 每 step 4 次序列量化 + expert 前 1 次）。
次大：`lm_head` 608,186（5 次，单次 121637.20），第三 `norm` 640,243（31 次）。

## 6 与 EVIDENCE.md §3 残差 5,283,976 的对账

| 项 | V0（未插桩） | passB（插桩 r2） |
|---|---|---|
| session / S_instr | 7,184,546 | 6,505,088 |
| attention（op1+op2） | 635,614 | attn_p1+attn_p2 = 578,491 |
| expert（op3） | 1,264,956 | p3_expert0+1+2 = 1,257,057 |
| 其余（残差） | 5,283,976 | 4,658,997（含 prologue/dump/loop_overhead） |
| 未归属 | 从未分解 | 10,543 |

三处口径差必须记住：(a) 插桩版 session 比 V0 低 679,458 cycles（−9.46%，落位主导，见 T-B σ_layout=5.75 pp）；(b) V0 的 op1/2/3 是 session.c 的 `counter(0)` 包裹（含调用/返回），本次探针在被调函数体内；(c) dump printf 91,949 在 V0 无对应项。

## 7 9 个 matmul 调用点（Pass A 绝对量）与 Pass B 对照（只对照，不相加）

| id | 调用点 | Pass A cycles | calls | per_call | 占 passB S_instr % |
|---|---|---|---|---|---|
| mm1 | nano.c:171 | 69,841 | 13 | 5372.38 | 1.07 |
| mm2 | nano.c:172 | 36,465 | 13 | 2805.00 | 0.56 |
| mm3 | nano.c:174 | 69,915 | 13 | 5378.08 | 1.07 |
| mm4 | nano.c:175 | 70,221 | 13 | 5401.62 | 1.08 |
| mm5 | nano.c:176 | 36,127 | 13 | 2779.00 | 0.56 |
| mm6 | nano.c:178 | 70,092 | 13 | 5391.69 | 1.08 |
| mm7 | nano.c:190 | 107,218 | 13 | 8247.54 | 1.65 |
| mm8 | nano.c:193 | 19,774 | 13 | 1521.08 | 0.30 |
| mm9 | nano.c:202 | 790,631 | 5 | 158126.20 | 12.15 |

两 build 同名 9 个 id 合计：passA 1,270,284，passB 970,179；差 300,105 cycles 是**落位差**（ROM 48348 vs 48644 B），不得相加或折算。

## 7.1 passA 叶块表（**未达门，仅供对照，不得用于任何 S2 决策**）

| block_id | cycles | calls | 占 passA S_instr % | probe_id |
|---|---|---|---|---|
| logits_argmax | 93,449 | 5 | 1.21 | 10 |
| embed | 82,941 | 13 | 1.08 | 11 |
| norm | 607,839 | 31 | 7.89 | 12 |
| rope | 193,626 | 26 | 2.51 | 13 |
| quantize | 3,134,812 | 142 | 40.67 | 14 |
| silu_requant | 658,613 | 416 | 8.55 | 21 |
| expert_gateup | 196,731 | 416 | 2.55 | 22 |
| expert_down | 241,061 | 416 | 3.13 | 23 |
| attn_scores | 242,329 | 195 | 3.14 | 24 |
| hidden_add | 133,165 | 26 | 1.73 | 25 |
| softmax | 396,027 | 76 | 5.14 | 26 |

（passA `closure_before = 0.940764 / closure_after = 0.937262` < 0.98，`S_instr = 7,707,436` 相对 V0 +7.28%；`callsites.md` 同时给出 9 个 matmul 调用点。
results.json 的 `passA.leaf_blocks` 11 条均已带 `id`，与上表逐行一一对应。）

## 8 硬边界自查（r2）

* 只重跑 **passB 一趟**（一次 rebuild、一次 Vsim，20.2 s）；passA 未重跑，其交付源码 sha 仍 = `10cf48832ed5e3c4…`（与 r1 运行一致）。
* 只用归档 Vsim（aab301bb…f224cf），未重建；未改 .sv/.v；未跑 synth/place/route/STA。
* `pgrep -c Vsim` 运行前 0 / 运行后 0；`PROBE_OVERLAP = 0`（console grep 0 行）。
* digest 仍 = 1b815094…（token/hidden/logits 与 V0 逐位一致）。
* 未写 `验收结论.json`、未更新 HTML、未删文件、未改 `sources/**` 与 `8-本轮实验/**`。
