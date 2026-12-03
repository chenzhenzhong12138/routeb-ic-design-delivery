# C/measure-plan.md · 拿到 GPU 名额后的对照与测量方案（P2-A）

> 本文件只写「怎么测」与「什么算数」。**不写任何预期收益结论**；推算值一律标「推算」并附区间来源。

## 1 臂（4 条，同一构建树、同一 `cucc` 命令行、只换源码名/输出名）

| 臂 | 源码 | 二进制 | 用途 |
|---|---|---|---|
| **PARENT** | `cand_q02_s12.cu`（S12 冻结件，sha `2ee4f6db…6a102`） | 复跑核锚点用现成 `bin/b/cand_s12_q{02,06}`（sha `d4336ea4…`），见 S12 `B/build.csv` | 对照基线；**必须先命中锚点** |
| **CAND** | 父版 + `p2-a-rne-pow2-identity.patch`（1 hunk，+9 −2） | 新编，`bin/p2a/cand_p2a_q{02,06}` | 被测候选 |
| **PAD** | 父版源 + 与 CAND `.text` 等长的未执行填充 | 新编 | 落位带宽地板 `δ_PAD` |
| （可选）**MICRO** | S11-A 式小内核，按长度 L=1,2,…,32 调 attention | 新编 | 把 `rne_div` 单价从区间收敛到点值（本包唯一的推算常数） |

S12 已证明「同源码同命令、二进制非逐字节可复现」（gate.md B-G1 末），故 **PARENT 直接用 S12 现成二进制**、CAND/PAD 用新一轮构建树；三臂一起记录 `bin_sha256`。

## 2 输入与条件

- 题面：q02（prompt_count=4，token `23|52|109|4`）、q06（prompt_count=11，token `67|69|84|97|90|56|71|51|82|8|4`）。脚本沿用 S12 `B/scripts/s12b_run*.sh` 的写法（**只读复制到 W，不改原件**）。
- decode 覆盖的长度集合（决定命中率是否被充分采样）：q02 {5,6,7}、q06 {12..21}；**边界 1、2、32 只在 MICRO 臂里出现**。
- 模型/LUT：冻结；LUT 由宿主侧 `native_copy(course_exp_q15_q6_lut,1025)` 拷入（`student_mini_native_host.inc`），**换 LUT 就是换身份，禁止**。

## 3 指标与口径

| 指标 | 取法 | 缺字段时 |
|---|---|---|
| **session（无插桩 device cycles）** | `run.log` 的 `PERF:` 行 `cycles` | 不可缺；缺即 BLOCKED |
| instrs | 同行 `instrs` | 同上 |
| host_s | `hosttime.txt` | 记「未测」 |
| 访存 | `ramulator.stats.log` 真实 YAML → 读/写/other/mem_cycles | 若脚本又把文件截断，按 S12 R-B1 的教训用 `cp -p` 留档，不许 `>` 覆盖 |
| 逐位 | `tokenlines.txt` sha256 + 逐步 token/hidden/logits/status | 锚点：q02 `b506fb8b…ac56b`、q06 `e9f4b104…f9055`（gate.md B-G1） |
| TTFT / 每 token decode | **本输出无此二字段** ⇒ 按 WORKFLOW §5 记 **「未测」**，复核命令 `grep -a "PERF:" run.log` | 明确写「未测 + 原因：PERF 行只有 instrs/cycles/IPC」 |
| Δinstrs 的第二个用途 | 反推命中数：`命中数 ≈ Δinstrs ÷ (9 × 每次库调用指令数)`，分母在同一设备二进制上 objdump 数 | 若数不出来，命中率记「未测」 |

## 4 串行与预算

- **单实例**：每腿前后 `pgrep -x -c native_nano` 必须为 0，留原始输出；GPU 仿真与 CPU 的 `Vsim` **共享全局唯一名额**，时段由 planner 排，本包不申请。
- 每腿墙钟（实测，gate.md §0）：q02 37.1–37.9 s、q06 119.2–126.2 s；单腿 CAP 180 s。
- 12 腿（3 臂 × 2 题 × 2 次重复）≈ 4×37 + 8×125 ≈ **16.5 min**；3 次编译 ≈ 2 min；序列检查与留档 ≈ 2 min ⇒ **≈ 21 min**，落在 45 min 单次派发内。
- 若再加 MICRO 臂（长度 1..32 × 2 重复）：按 S11 实测「小内核 40 s/腿」量级 ⇒ +2 腿 ≈ 1.5 min，可同包做。

## 5 判据（逐条，写死不许改）

| id | 判据 | 阈值 |
|---|---|---|
| G1 | PARENT 复跑命中锚点 | q02 4,983,099 / q06 17,286,552 cyc 且 tokenlines sha 逐字相同；**否则停止比较周期**，报 BLOCKED 先查身份 |
| G2 | CAND 逐位 | 与 PARENT 的 tokenlines sha 逐字相同（q02/q06 各 1 次即可，重复用于确认） |
| G3 | 可区分 | `Δ = PARENT − CAND > 0` 且 `|Δ| ≥ 10×|δ_PAD|` |
| G4 | 回退护栏 | 任一题 session/instrs 回退 > 5%（父版 ×1.05）⇒ 候选退出 |
| G5 | 结构佐证 | `Δinstrs` 与「删掉的库调用体内的指令数 × 命中数」同量级（不要求 10×，只要同量级） |
| G6 | 抗噪 | 确定性在本平台同样成立（S12：16 次运行极差 0）⇒ 同臂重复必须逐位相同；不同则不登记，先查环境 |

## 6 什么结果让我们放弃这个方向（写死在测量前，防止事后挪判据）

1. `|Δ| < 10×|δ_PAD|` 或 `|Δ|` 与 `δ_PAD` 同量级 ⇒ 判「未能判定」，**不登记收益**；此时要么换更窄的对照（同长度、同落位的 PAD），要么收口本方向。
2. `Δ(q06) < 100,000 cyc`（< 0.6% 整题）⇒ 说明单价远低于 400 cyc 或命中率远低于 81%，本方向判「不值得再投一轮」。
3. Δinstrs 反推的命中率 < 40% ⇒ 命中率模型失效；先看打分排序是否单调（数据特性，不是代码问题），再决定是否保留候选。
4. PAD 臂做不出来（等长填充与 CAND 落位差太远）⇒ 按 profile §4 噪声口径判「未能判定」，不许用 S13 的 CTRL 退化值顶替。
5. 编译环境（`cucc` 路径 / WSL 发行版 / 父版源码 sha）任一不符 ⇒ BLOCKED(env)，附命令原文与退出码，**不许换未验证工具链**。

## 7 与 CPU 主线的关系

GPU 名额排在 `s14c1` 之后；本方案的 12 腿全部是 GPU `native_nano`，与 CPU 的 `Vsim` 互斥。planner 只需给一个「GPU 独占时段 ≥25 min」，本方案即可一次跑完并出逐题原始值表。
