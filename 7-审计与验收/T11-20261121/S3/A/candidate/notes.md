# S3-A · P3 权重驻留候选（V2）· notes

**BLOCKED(S3-SC1)：按任务书原文不可行 —— 任务书指名的 `course_w8a8_expert` 在整条链里被调用 0 次，改写它不可能移动 `op3`；真实 P3 热路径上能拿到的最大降幅实测 15.43%，低于 20% 门。**
（任务书 §4 分档：r < 20% → `BLOCKED(S3-SC1)`，要写清三段占比与试过什么。三段占比见 `A/instrumentation.md`，试过什么见本文 §3。）

## 0. 与任务书的偏离（先读这一节）

- 任务书 §1/§2 假定 `course_w8a8_expert` 是「P3 唯一的计算函数」。**实测不是**：探针在该函数入口加计数器，26 次 P3 调用之后 `w8a8_calls = 0`。`op=3` 的 26 次调用来自 `student_mini_native_session.c` 的 `expert()` 包装器 → `mini_native_scalar_expert`（`student_mini_native_nano.c`）。它同样是「gate/up/down 三个 16×16 int8 点积」，但权重按 `w[k*16+j]`（k 主序、j 连续）索引，不是 `row*input_dim+col`。
- 为了让被测量的指标（`op3`）真的会动，候选只改 1 个文件：`course/software/student_mini_native_nano.c`。**`operator_scalar.c` 与 combo 控制组逐字节相同**（`p3-weight-stationary.patch` 里该文件 diff 为空；`course_w8a8_expert` 一字未改）。
- 该偏离是否接受由 planner / tester 判定；改动只落在 `mini_native_scalar_expert` 一个函数体内，没有顺手重构。

## 1. 改了什么（行级，`mini_native_scalar_expert`）

1. **权重驻留 + 基址指针**：三个 16×16 权重块各求一次基址（`wg/wu/wd`），块内按 `+k*16` 递推，不再逐元素重算 `m->weight[id][offset+k*16+j]` 的三级索引。
2. **标量不变量外提**：`gs=input_scale*m->scale[gate]`、`us=...`、`ds=0x1p-6f*m->scale[down]` 各算一次（原来每行一次，down 每行 16 次）。
3. **gate/up 改 k 主序 + 16 路展开**：gate 一遍、up 一遍；内层 j=0..15 全展开，`x[k]` 每 k 只取一次、`w[k*16+j]` 连续命中。
4. **down 改 k 主序 + 16 路展开**：`acc[16]` 作输出行累加器，`intermediate[k]` 每 k 取一次，`wd[k*16+j]` 连续。
5. **三段顺序化**：点积段 / 量化段 / down 段拆成三个顺序块（原为「逐行点积→逐行量化」交错）。签名、错误码、VLA（runtime `intermediate_dim` 未写死 16）全部不变。

## 2. 为什么逐位不变

- **整数和**：每个输出行 j 的累加仍是 k = 0,1,…,15 依次加 `x[k]*w[k*16+j]`，只把外层从 j 换成 k；对同一 j 的求和次序完全相同。`(int32_t)x[k]*m->weight[...]` 与 `xk*pg[j]` 都是 int 提升后的同一 32 位乘积，无溢出差异。
- **浮点顺序未动**：`gs` 就是原来每行算的 `input_scale*m->scale[gate]`（同表达式、同舍入，只是算一次）；`(float)acc[j]*ds` 与 `(float)acc*(0x1p-6f*m->scale[down])` 同值同序，`-ffp-contract=off` 下无融合；`(silu*up)/intermediate_scale`、`course_silu_q11`、`course_q22_requantize_int8` 的调用与参数一字未改。
- **没被改的东西**：`course_w8a8_expert`、`exp_approx`、`rne_saturate_i8`、`course_int32_scale_to_q5_11`、`course_q22_requantize_int8` 全保持控制组原文（V1 曾改前两个 helper，实测负收益，已回退，见 §3）。
- **端到端证据**：`console.norm` SHA256 = `1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8`，与冻结锚点逐位相同；`CPU_COMPLETE count=5 p1=1 p2=4 p3=26`。

## 3. 自测数据（全部 bit-exact，digest 均等于锚点）

| 变体 | 改了什么 | op3 | r = 1 − op3/base | 结论 |
|---|---|---|---|---|
| CB0（控制组，裸建 combo 源） | — | 1,157,677 | 0.00% | 锚点复现；会话 6,763,770 cycles，instr 3,760,700 |
| V1H | 只换两个 helper：q5.11 的 64 位 RNE 除法→移位 RNE；q22 的 64/24 位除法→缓存倒数乘 + 一次修正 | 1,290,384 | **−11.46%** | **负结果，已回退**：本核上 64 位除法比「倒数乘 + 逐行修正」更快 |
| V1 | V1H + §1 的重构 | 1,022,754 | 11.65% | 被 V1H 的负收益拖累 |
| **V2（候选）** | 只做 §1 的重构，helper 保持原文 | **979,071** | **15.43%** | 本轮最好，仍 < 20% 门 |

辅助证据（独立 build，全部 bit-exact）：

- `Δinstr = +186,967`（3,760,700 → 3,947,667）、`Δibus = +467,648`、`Δdbus = +86,404`（V2 vs CB0）：指令数上升而 op3 下降，说明改善主要来自访问/取指局部性。
- **必须报警的异常**：`op1/op2`（attention，源码未改）从 CB0 的 199,371 / 157,522 变成 V2 的 286,784 / 331,357（约 2 倍），整会话 6,763,770 → **7,223,401（更慢）**。同一现象在探针 build、V1H、V1 都可复现，且与改动文件无关 —— 这套 SoC 的取指对 BIOS 布局高度敏感（`ibus_bytes` 同步变化）。因此**即使 op3 降 15.4%，端到端仍是负收益**，这是不能把它当成果冻结的第二个理由。
- 三段占比（控制组单次调用）：gateup 6,742（14.07%）、silu+requant 29,854（62.30%）、down 11,324（23.63%）；silu+requant 内部：两次 q5.11 缩放 14,673（30.6%）、silu LUT 2,950（6.2%）、q22 反量化 11,373（23.7%）。

## 4. 给下一轮的最小可行建议

1. 先在 ROUTE/brief 层修掉「`course_w8a8_expert` 是死代码」这件事，否则任何按原任务书实现的 task 只能得到 r = 0。
2. op3 的 62% 在 3 个标量 helper 上，每次带 1 次 64 位除法；但「除法→乘法」的替换在本核实测为负（V1H），要动必须先做同布局的微基准，否则会被取指噪声吞掉。
3. 动 op3 之前先治布局噪声：源码不变的 build 之间 op1/op2 能翻倍，任何 op3 改善都必须配一次会话级对照。
