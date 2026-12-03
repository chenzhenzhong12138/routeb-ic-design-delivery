# S3-A · P3 分段探针（instrumentation）

**探针 build 的 cycles 一律不作为交付数值。** 本文件只回答一个问题：哪一段值得动。

## 0. 两个必须先说的实测事实

1. **任务书指名的 `course_w8a8_expert`（`operator_scalar.c` 末尾）在整个会话里被调用 0 次。** 探针在该函数入口加了计数器，26 次 P3 调用之后 `w8a8_calls = 0`。
2. `op=3` 真正被调用 26 次的函数是 `student_mini_native_nano.c` 的 `mini_native_scalar_expert`（session 的 `expert()` 包装器直接调它）。它同样是「gate/up/down 三个 16×16 int8 点积」，但权重按 `w[k*16+j]`（k 主序、j 连续）索引，不是 `row*input_dim+col`。

=> 改写 `course_w8a8_expert` 不可能移动 `op3`。本轮按真实热路径实现（偏离说明见 candidate/notes.md §0）。

## 1. 探针实现

前缀 `S3PROBE`（不以 `STUDENT_NATIVE_` 开头，故不进 `bit-exact-v1` 摘要），计数器取自 `csrr mcycle/mcycleh`（与 session 同一计数器，64 位拼接并重读高字）。每次 expert 调用输出一行、空格分隔：

    S3PROBE <call> <gateup> <silu_requant> <down> <total> <sub_scale> <sub_silu> <sub_requant> <w8a8_calls>

为把三段切开，探针 build 把原来「逐行：点积→量化」的单层循环重排为三段顺序循环（int32 累加次序不变、浮点表达式一字未改，逐位等价：digest 与 CB0 相同）。该重排被保留进正式候选 V2。

## 2. 控制组 CB0（原始 combo 源）三段占比 — 26 次调用

| 段 | 合计 cycles | 占三段和 | 单次调用 | 内容 |
|---|---|---|---|---|
| gateup | 175,304 | 14.07% | 6,742 | gate+up 两个点积，512 次 MAC，步长 16 的字节取数 |
| silu+requant | 776,206 | 62.30% | 29,854 | 每行 2 次 q5.11 缩放 + silu LUT + q22 反量化 |
| down | 294,447 | 23.63% | 11,324 | down 点积 256 次 MAC + 16 次 int→float→mul→bf16 |
| 合计 | 1,245,957 | 100% | 47,921 | |

`silu+requant` 内部再分（每行 3 个探针，同一 run）：

| 子段 | 单次调用 cycles | 占三段和 |
|---|---|---|
| `course_int32_scale_to_q5_11` ×2/行（32 次/调用） | 14,673 | 30.6% |
| `course_silu_q11`（q11→q6 舍入 + LUT） | 2,950 | 6.2% |
| `course_q22_requantize_int8`（RNE 除法 + 饱和） | 11,373 | 23.7% |

`w8a8_calls` 合计 = **0**。

## 3. 探针自身开销估计

- 单次 `s3_cyc()` ≈ 3 条 `csrr~ + 64 位拼接，按 `mcycle` 差值计 **6~10 cycles**。控制组每调用 3 个段探针 + 每行 3 个（16 行）= **51 次读/调用**，合计 **约 500~800 cycles/调用**，占三段和的 **1.0%~1.7%**；该偏置按行落在被细分的 `silu+requant`，故其占比略被高估。
- `printf` 位于 `t3`（down 结束）之后，**不计入任何一段，但计入 op3**（session 的 op3 包住整个函数调用）。探针 build 的 op3 因此比同名非探针 build 高约 27k cycles/调用，故探针 build 的 op3 一律不采用。
- 交叉校验：非探针 V1 的 `op3/26 = 39,337`；探针 V1P 的三段和/26 = **38,841**（差值即 printf 与 51 次读数）。

## 4. 控制组 vs V1（同一探针口径，单次调用 cycles）

| 段 | 控制组 PB1 | V1P | 变化 |
|---|---|---|---|
| gateup | 6,742 | 7,178 | +436 |
| silu+requant | 29,854 | 23,084 | −6,770 |
| down | 11,324 | 8,578 | −2,746 |
| 合计 | 47,921 | 38,841 | −9,080（−18.9%） |

结论：`silu+requant` 独大（62.3%），其中「两次 q5.11 缩放 + 一次 q22 反量化」合计 54.3%；`down` 23.6%；`gateup` 仅 14.1%。改写顺序必须从大到小。本轮 V1 正是在最大段上把 64 位除法换成移位/倒数乘法，**实测为负收益**（单独换 helper 的 V1H 使 op3 反而 +11.5%），已回退。
