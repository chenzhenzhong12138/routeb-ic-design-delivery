# T11 · S1 报告（一页）

> run `20261121T0820Z-s1-measure` · 交付根 `7-审计与验收/T11-20261121/S1/` · 四个包全部冻结。

tester 独立验收：T-A PASS、T-B PASS、T-C PASS（R3 复验后由 FAIL 改判）。
T-D 未经独立 tester —— 其可信度来自实现者自检（公式复算 12/12、封存变体 4/4、`console_sha256` 12/12、三方一致 12/12）与主控对 `parent-12.csv` 的逐行复核；**这是自检+复核，不是独立验收**。

**范围（一句话）**：S1 只做测量 —— 核对 `operator_cycles` 的产生口径、测"仅代码落位不同"时的端到端周期散布、把 73.55% 的残差按 `mcycle` 分块拆开、给父版 `stride_rne15` 记 12 题逐题台账。未改 RTL、未做物理/PPA、未新增认证收据、未更新 HTML。

## 1. 三个数

### 1.1 σ_layout = 5.7484 pp → 触发 SC3

| 口径 | 值 | 是否闸门 | 定义 |
|---|---:|---|---|
| **`σ_core`** | **5.7484 pp** | **是** | 全部 LAYOUT 且 `sim_rom_init` 两两不同，`n_layout = 8`；μ = 6,862,279.25、`σ_cycles` = 412,994.48、分母 x_V0 = 7,184,546 |
| `σ_trim5` | 1.6768 pp | 否 | 剔上尾 3 个样本的敏感性统计量，仅供对照，不参与落档 |
| `R_pp` | 16.8941 | 否 | 极差描述量 |

- **闸门为什么是 `σ_core`**：ROUTE §4 的判据是"语义等价、只改落位时的端到端散布"，样本必须是 **ROM 真的变了**的变体。`n_build = 17` → NOOP 7（`sim_rom_init` 与 V0 逐字节相同，改动被编译器吃掉）、LAYOUT 9（其中 8 个 ROM 两两不同）、VOID 0（全部 bit-exact）。
- **机制证据**：17 个 build 的 `instructions` 恒为 3,987,658（同一指令流），`ibus_bytes` 从 2,556,800 降到 943,168，session 跨 6.17M–7.38M。**同一份指令、不同的取指失效模式**，是纯落位效应。
- **事故记录（保留）**：r1 那版 `σ = 0.0000` **无效** —— 6 个被判"合格"的变体 `bios_bin_sha256` 全等于 V0，`n_eff` 实为 1 幅镜像。
- **落档**：5.7484 > 2.0 → `SC3：停止后续优化，列受影响的历史结论`。清单见 `S1/T-B/affected-conclusions.md`。

### 1.2 残差分块：最大单块是 `quantize`（34.25%）

| 项 | 值 |
|---|---:|
| `S_instr`（插桩版自身 session，闸门分母） | 6,505,088 |
| 相对 V0 7,184,546 | −9.46%（落位漂移，非计算改变） |
| `closure_before` / `closure_after` | 0.998379 / 0.997395（∈[0.98, 1.00]，≤1.00 故无重复计数） |
| **最大单块 `quantize`** | **2,228,145 cycles / 34.25% / 142 次 / 15,691.2 cycles 每次** |
| `unattributed`（正解） | 10,543 / 0.1621% |

**对 S2 的决策含义**：`quantize` 34.25%，是 P3 份额（17.6%）的 **1.95 倍**。P3 之外还有一个更大的单点，且它由 142 次调用构成（每次 15,691.2 cycles），不是矩阵乘的算法量级。S2 若继续只打 P3，天花板仍是 17.6%；若改打 `quantize`，可动面积是 34.25%。

出处：`S1/T-C/decomposition.md`、`S1/T-C/results.json`。

### 1.3 父版 12 题：12/12 齐备（只采集，不下结论）

| 项 | 结果 |
|---|---|
| 行数 / 身份 | 12/12，全部 `variant=stride_rne15`、`candidate_sha256=b3ccf5cb…8225b` |
| 校验 | 公式复算 12/12 + 4/4 封存变体（误差 0.000000）；`console_sha256` 12/12 逐字节相符；TOKEN / OPERATOR / logical counters 三方一致 12/12 |
| 分组 | 按输出 token 序列分 4 组：00–02 / 03–05 / 06–08 / 09–11；12 道题面互不相同（12 个不同 `question_sha256`） |

G4 判读的两条警示：

1. 组内 session 差异**不是不确定性**，是题面长度导致的 prefill 差异：00「你好呀」`instructions=2,590,568` vs 02「嗨」`2,098,584`。**G4 的逐题回退必须同题配对比较，不得跨题比较，也不得对 12 题取平均。**
2. 同一 `bios_sha256` 的 00 / 01 两题 `instructions` 仍差 7,556（0.29%），说明存在**数据相关控制流**（top-k / argmax 分支）；G4 的阈值判读要留这条底噪。

补充：`dma_bytes` 恒 0 是封存值，不是占位。

出处：`S1/T-D/parent-12.csv`、`S1/T-D/COLLECT.md`（采集口径 + 三类校验结果 + 异常清单）、`S1/T-D/derive-metrics.md`（公式复算）。

## 2. 计数口径（T-A，闸门）

T-A 已证 `残差 = session − Σop` 是**代数恒等**（Σop 为互不相交区间之并，不存在嵌套重复计数），故 **`EVIDENCE.md §3` 残差表可直接引用**，不需重算。tester `VERDICT: PASS`；其指出的 4 处表述不实（`rounded` 调用点 7 处、stride 行未标目录、`depth_in_scope` 自定义口径、探针自测开销未量化）均不改变结论。

出处：`S1/T-A/COUNTER-AUDIT.md`、`S1/T-A/counter-sites.csv`。

## 3. 判停

`σ_core = 5.7484 pp > 2.0 pp` → 触发 `SC3`：**停止后续优化包，先修测量**。受影响的历史结论（stride / rne15 / stride_rne15 / 2×2 交互项）逐条列在 `S1/T-B/affected-conclusions.md`，每条给"是否需重测"与重测最小运行数。

S1 到此收口，不进入 S2 的优化动作。S2 是否继续按 ROUTE 打 P3、是否改打 `quantize`，见 `S1-HANDOFF.md` 的第一条输入。

## 4. 未做的事

- 未改任何 `.sv` / `.v`；未跑 synth / place / route / STA；未新建硬件身份。
- 未重跑或重封存任何已有证据；未写 `验收结论.json`；未更新任何 HTML。
- 未用 WSL 的 verilator 5.020 重建 Vsim（全部运行复用归档 Vsim `aab301bb…`）。
- `passA` 未达标（closure 0.940764 / 0.937262、`S_instr` +7.28%），已正式降级为"已跑未达标"，其分块数字不得用于任何 S2 决策。
- 未改 `T11/INDEX.md`（不在本 run 允许改动范围，待主控更新）。
- **越界改动已登记**：planner 在执行中另外改动了 `WORKFLOW.md` 与 `relay/` 下三张角色卡（纯流程文本，**不含任何数值/阈值**）。清单、mtime 与裁定选项见 `S1/_relay/housekeeping.md` §2。
- **构建暂存已移出交付树**：原 `S1/work/` 目录（9.09 GB litex 构建中间件，已移走）已移到 `D:\BaiduNetdiskDownload\_可删除_20261121\01-S1构建垃圾\T11-20261121-S1-work\work\`，S1 现为 1.33 MB；移动理由（E4 体积上限 1.2 GiB）与恢复命令见 `S1/_relay/housekeeping.md` §1。
