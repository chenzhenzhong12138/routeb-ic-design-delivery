# A/current-state.md · S12 父版 decode 的 P2 现状（已测 / 空白）

> 写于 2026-11-30T14:59+08:00（本机 Get-Date 14:59:53），task `s14g1`，**全程静态**：未启动 Vsim / native_nano / 任何 GPU 仿真，未改任何 `.cu`/`.sv`/`.v`/`.h`。
> 数据来源只有两处（只读引用）：`S12-GPU/20261127T075018Z-t11-s12-gpu-attention/A/locate.md`、同目录 `B/gate.md`；源码只读 `D:/RouteB-work/T11-S12-GPU-20261127T075018Z-t11-s12-gpu-attention/src/cand/cand_q02_s12.cu`（= S12 A 冻结件，逐字未改）。

## 1 已测到的（可直接当起点，不重跑）

| # | 事实 | 数值 | 出处 |
|---|---|---|---|
| M1 | q02 无插桩整题 | 4,983,099 cyc / 507,538 insn / 4 步 | gate.md B-G1、§0 |
| M2 | q06 无插桩整题 | 17,286,552 cyc / 1,747,803 insn / 11 步 | 同上 |
| M3 | q02 decode 三段 | scores 105,212 / softmax 233,111 / out 497,129 = 835,452，Σcyc_total 846,007 | locate.md §1 合计行 |
| M4 | q06 decode 三段 | scores 598,477 / softmax 1,454,286 / out 684,812 = 2,737,575，Σcyc_total 2,761,858 | locate.md §2、§3 |
| M5 | q06 未归段残差 | 24,283 cyc = 0.88%（入口 + row 循环层：ids 填充、循环控制、rdcycle 读间隙） | locate.md §3 末 |
| M6 | decode 可见长度集合 | q02 {5,6,7}，q06 {12,…,21}；decode 每步 rows=1、count=visible | locate.md §2 |
| M7 | 探针扰动 | q02 +0.203% cyc、q06 +0.158%；探针臂只用于定位 | locate.md §4 |
| M8 | 确定性与噪声 | 同一二进制复跑 cycles 逐位相同（16 次运行极差 0）；唯一已知噪声是代码落位 | gate.md B-G3 披露 |
| M9 | S12 已落的一刀 | `if(prefill)` 包住打分筛选，decode 不再算 index score（+7/−7，1 hunk） | B/onecut-vs-s11.diff |
| M10 | 运行墙钟 | q02 37.1–37.9 s、q06 119.2–126.2 s（host_s） | gate.md §0 |
| M11 | 访存实测口径 | ramulator YAML 真实统计（读/写/other/mem_cycles），运行时写出，非 profiling | gate.md B-G4 |

## 2 仍是空白的（本包不补，留给拿到名额的下一轮）

| # | 空白 | 为什么现在补不了 | 补它需要什么 |
|---|---|---|---|
| G1 | 每个 `rne_div` 调用的**实测单价** | 只能用设备周期反推（段总÷调用数 = 上限），静态给不出 | 微内核（S11-A 的做法）或段内计数器；1 次 GPU 运行 |
| G2 | `old==32768` 的**实际命中率** | 依赖每步 12 维打分的大小顺序，静态算不出；本包只给随机序下的期望 81%（见 candidates §2） | 设备上计数器（或 Δinstrs ÷ 9 反推）；1 次运行 |
| G3 | `cyc_out` 里 8 次 64 位除法 vs float 换算各占多少 | 段太粗（每行 68,481 cyc / 8 lane = 8,560 cyc/lane，无法再分） | 段内二分插桩 |
| G4 | prefill 与 decode 在同一段里的分摊 | locate.md 已分列，但 `cyc_softmax` 合计未拆到 prefill/decode（本包按调用数做过推算，见 callcount.csv） | 已有探针加一段即可 |
| G5 | TTFT / 每 token decode | S12 的 PERF 行没有这两个字段 | 保持「未测 + 复核命令」口径，见 measure-plan §3 |
| G6 | 候选臂 / 填充臂（PAD）的 Δ | 本包禁止仿真 | 下一轮 12 腿，见 measure-plan |
| G7 | 编译器是否已把 /65536.0f 折成乘 | **本包已用反汇编答掉**（是，已折成 `fmul.s ×2^-16`，见 B/prototype/static-count.md §3） | — |

## 3 本包只做的一件事

把 G6 之前的所有东西备齐：候选表（A/candidates.md）、最小可测原型补丁与静态计数（B/prototype/）、对照与测量方案（C/measure-plan.md）、一页结论（C/plan.md）。**不产生候选、不冻结、不写收益。**
