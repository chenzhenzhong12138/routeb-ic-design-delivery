# T8 · 任务包 C 独立验收（C-ACCEPTANCE）

- 日期：2026-11-20 21:42–22:02（+08:00）
- 角色：**独立验收员（非实现者）**
- 范围：任务包 C「12 题 RTLSIM 正确性回归」及其 [C-TABLE.md](C-TABLE.md) / [C-REPORT.md](C-REPORT.md)
- 方法：**只读静态复算**。未启动任何 `native_nano` / 仿真 / GPU 进程；未执行 [compare-lines.py](compare-lines.py)（它会重写 `C/lines-diff.json`，属修改既有文件），改用等价脚本从 stdin 复算；本轮唯一新建文件为本文件
- 证据根：[C](.)；冻结期望：[completion.json](../../../8-本轮实验/Nano冻结问题双端验收-20261108/completion.json)；冻结 SimX 日志：`8-本轮实验/Nano冻结问题双端验收-20261108/<NN>/gpu-console.log`
- 复核脚本一律经 `wsl -d Ubuntu-24.04 -- bash -lc 'echo <base64> | base64 -d | python3 -'` 从 stdin 执行（不落盘），核心逻辑见 §6

## 结论：**ACCEPT_WITH_NOTES**

12 题的数据本身**自洽、可独立复算、与冻结记录闭合**：81 步、**132,644,823** 周期、13,302,241 指令、81 行 hidden/logits **逐字节相同**，全部由我从磁盘原文重算，与 C 的声称**差值 0**。

但 [C-REPORT.md](C-REPORT.md) 有 **2 处会被下游直接引用的数字错误**（缓存命中数、每步周期区间），另有 11 处次要瑕疵（§4）。这些错误不影响 12 次运行的有效性，但 D 包/总报告若照抄会被带偏，因此不能给 ACCEPT。

| # | 检查项 | 判定 | 一句话依据 |
|---|---|---|---|
| C1 | 12 题 token/步数 vs completion.json | **PASS** | 12/12 逐项相同；Σ步数 = 81 = `total_compared_steps` |
| C2 | PERF 独立复算 | **PASS** | Σcycles = 132,644,823（差 0）、Σinstrs = 13,302,241；12 题 run.log 与 result.json 全等 |
| C3 | 日志/资产身份 | **PASS** | 12 份 run.log 非空；meta 的 bin/img SHA 与磁盘实际 12/12 相同，img 与 completion 12/12 相同 |
| C4 | hidden/logits 逐字节 | **PASS** | 81/81 行相同；1,296 hidden + 20,736 logits；GPU/COMPLETE 行也相同 |
| C5 | A 复用与 C 同 runner | **PASS** | 三处 `run_question.py` 同为 `5fc75958…c69e0d`；交付 60/60 文件与 `~/t8/out` 原件字节相同 |
| C6 | 交付未改 | **PASS** | 交付 pocl.icd 仍 `dcf1af22…`；GPU 目标树 168 文件，11-20 写入 0 |
| C7 | 表内路径可达 | **PASS** | 12 条主表链接 + 2 条报告链接全部可解析；SHA 表路径写法有瑕疵（F6） |
| C8 | 找瑕疵 | **完成（有发现）** | 2 处事实性偏差 + 11 处次要瑕疵，见 §4 |

## 1. 复算总表（我从原文重算，不抄 C 表）

| 题 | 问题 | 步 | cycles | instrs | cycles/步 | 缓存 | 墙钟 s | 来源 |
|---|---|---:|---:|---:|---:|:--:|---:|---|
| q0 | 你好呀 | 4 | 6,689,926 | 672,329 | 1,672,482 | 命中 | 51.006 | A 复用 |
| q1 | 早上好 | 4 | 6,678,083 | 671,069 | 1,669,521 | 命中 | 52.547 | C 本轮 |
| q2 | 嗨 | 4 | 5,370,739 | 540,238 | 1,342,685 | 未命中 | 43.028 | C 本轮 |
| q3 | 你叫什么 | 7 | 10,558,041 | 1,059,540 | 1,508,292 | 未命中 | 75.070 | A 复用 |
| q4 | 你是谁呀 | 7 | 10,550,332 | 1,058,758 | 1,507,190 | 命中 | 76.719 | C 本轮 |
| q5 | 介绍自己 | 7 | 10,554,498 | 1,059,161 | 1,507,785 | 命中 | 76.065 | C 本轮 |
| q6 | 今天天气怎么样？ | 11 | 18,484,680 | 1,849,833 | 1,680,425 | 未命中 | 130.287 | C 本轮 |
| q7 | 今天会下雨吗？ | 11 | 17,609,044 | 1,763,410 | 1,600,822 | 未命中 | 123.590 | C 本轮 |
| q8 | 现在冷不冷？ | 11 | 16,792,560 | 1,681,833 | 1,526,596 | 未命中 | 120.589 | C 本轮 |
| q9 | 一加一等于几？ | 5 | 10,474,240 | 1,050,872 | 2,094,848 | 命中 | 80.201 | C 本轮 |
| q10 | 1+1是多少？ | 5 | 10,494,628 | 1,052,998 | 2,098,926 | 命中 | 77.295 | C 本轮 |
| q11 | 一加一？ | 5 | 8,388,052 | 842,200 | 1,677,610 | 命中 | 61.880 | C 本轮 |
| **合计** | 12 题 | **81** | **132,644,823** | **13,302,241** | 均值 1,637,590 | **7 命中 / 5 未命中** | **968.277** | — |

- 12 段运行窗口互不重叠：A 21:19:21–21:21:27（q0、q3），C 21:22:52–21:37:12（q6 探针 + 9 题批跑）。
- 墙钟合计 968.277 s = **16.14 min**（不是 C-REPORT 写的 16.4 min，F3）；含启动/切换空档共 102.7 s。
- 单步周期区间实际为 **1,342,685（q2）– 2,098,926（q10）**，不是 C-REPORT 的 1,342,685–1,680,425（F2）。上界来自 5 步题 q9/q10（prompt 10 token），不是 q6。

## 2. 逐项证据

### C1 冻结 token 与步数 —— PASS

- 期望侧：从 `completion.json` 的 `records[].tokens` / `target_steps` 独立取值，Σ`target_steps` = 4+4+4+7+7+7+11+11+11+5+5+5 = **81**，与 `total_compared_steps` 相同。
- 实测侧：每份 run.log 用 `step=(\d+) token=(\d+)` 取序列；**12/12 与期望逐项相同**，步号 0..N-1 连续，长度 = `target_steps`。
- 抽样原文：
  - q0（A-q0）：`step=0 token=23 … step=3 token=4`（4 步）
  - q3（A-q3）：`67,73,58,30,68,8,4`（7 步）
  - q6：`67,69,84,97,90,56,71,51,82,8,4`（11 步；其前一行 `STUDENT_NATIVE_GPU status=0 count=11`）
  - q9：`92,16,15,8,4`（5 步）
- 反“回读期望”校验：`completion.json` 的 `input_contains_expected_tokens: false`；12 份 `native_nano.cu` 均注明 “Generated input-only native Nano ABI. No expected token array.”，二进制里没有期望 token 数组。

### C2 目标周期 —— PASS

- 12 份 run.log 各命中 **1 次** `PERF: instrs=(\d+), cycles=(\d+), IPC=([0-9.]+)`。
- 独立求和：**Σcycles = 132,644,823**（与声称值差 **0**），**Σinstrs = 13,302,241**；min 5,370,739（q2）/ max 18,484,680（q6）。
- IPC = instrs/cycles，四舍五入 1 位后全部为 0.100（q2 0.101），与 PERF 原文一致；该字段精度只有 1 位，信息量很低。
- run.log ↔ result.json：我核了 **全部 12 题**（不只 3 题）的 `cycles/instrs/ipc/tokens/steps/exit/timed_out`，全部相等。例：
  - q6：`PERF: instrs=1849833, cycles=18484680, IPC=0.100` = result.json `instrs 1849833 / cycles 18484680 / ipc 0.1`
  - q9：`1050872 / 10474240`；q11：`842200 / 8388052`；均与 result.json 相等
- 口径提醒：这是 **RTLSIM 目标周期**，与冻结 SimX 的 `execute.log` 不同（A 已验证 q0 6,689,926 vs SimX 6,688,203；instrs 相同）。C 没有把两者混为一谈。

### C3 日志与资产身份 —— PASS

- 12 份 run.log 全部存在、非空（8,502–18,483 B），每份含 1 条 PERF、N 条 `STUDENT_NATIVE_TOKEN`、2 条 `STUDENT_NATIVE_GPU`、1 条 `..._COMPLETE`。
- `meta.txt` 的 `bin_sha256`/`img_sha256` 与 `8-本轮实验/Nano冻结问题GPU目标-20261108/<NN>/{kernel-source-and-binary/native_nano,image/image.bin}` 的实际 sha256 **12/12 相同**；`img_sha256` 与 `completion.json` 的 `image_sha256` 也 **12/12 相同**（例：q0 `8f27d85e…8606c0`、q6 `94d74347…6d96`、q9 `6c51d668…f5f5`）。
- 边界：`completion.json` 只列 `image_sha256`，**没有** 12 个 `native_nano` 的冻结哈希；bin 身份只能靠 meta↔磁盘自洽 + 文件 mtime 停在 11-19（未被本轮改写），比 image 弱一档。
- 交付副本 = 运行现场：`C/runs/*` 与 `~/t8/out/*` 的 5 个文件 × 12 目录 = **60/60 字节相同**（meta/run.log/result/timings/ramulator.stats.log）。

### C4 hidden/logits 逐字节 —— PASS（比 C 的脚本覆盖更宽）

- 我独立实现等价比较（不跑 C 脚本）：12/12 题 `STUDENT_NATIVE_TOKEN` 行数 = 4,4,4,7,7,7,11,11,11,5,5,5，**逐行字符串相等**；无 CRLF。
- 每行结构：16 个 hidden + 256 个 logits，全部 4 位小写 hex；合计 **81 行 / 1,296 hidden / 20,736 logits**，恰好等于 `completion.json` 的 `hidden_bf16_values_compared: 1296` 与 `logit_bf16_values_compared: 20736`。
- 额外（C 的脚本没做）：`STUDENT_NATIVE_GPU`（2 行/题）与 `..._COMPLETE`（1 行/题）也与冻结日志**逐字节相同**（12/12）。
- 冻结侧身份：12 份 `gpu-console.log` 的 sha256 与 `completion.records[].gpu_log_sha256` **逐一相等**；mtime 为 **2026-11-19 14:20**，早于本轮，不可能是本轮产物。
- 结论：C 声称的“逐字节相同”**成立**；[compare-lines.txt](compare-lines.txt) 的 13 行输出与我的结果一致。

### C5 A 复用与 C 同 runner —— PASS

- sha256（9,235 B）：`A/run_question.py` = `C/run_question.py` = `~/t8/run_question.py` = `5fc759588eaa12c27032a852871ca3d43ee96d053cbb9462905be67029c69e0d`。
- A 的两次（q0 21:19:21–21:20:12、q3 21:20:12–21:21:27）与 C 的十次（21:22:52–21:37:12）窗口不重叠，满足 PLAN 的串行约束；`A-run.txt` 记 `q0 rc=0 / q3 rc=0`。
- 交付的 12 份 run 目录 60/60 文件与 `~/t8/out` 原件字节相同，说明交付的是现场原件而非重写件。

### C6 交付未被改 —— PASS

- 交付 `9-GPU复现/tools/pocl/etc/OpenCL/vendors/pocl.icd` = **`dcf1af2225ad0f796ac7d86aa60c4d8787f0d6e1965f3c09f0accb1b7f4300d9`**（116 B，mtime 2026-11-19 16:52:31），内容仍是陈旧的 `/mnt/c/Users/Camellia/…`。
- 但运行时用的不是它：`~/t7-q0/icd/pocl.icd` = `60bcb8cd8ad25ae72ed402d59b337d9f8fc73a89e3e0c14761bcd7b7e5aec02b`（114 B，mtime 2026-11-20 **17:47:36**，早于本轮 C 窗口），这是 T7 留下的本地 ICD。所以“交付未改”成立，但**不能**推出“运行加载的是交付 ICD”（A 的 N5 已指出无 loader trace）。
- `8-本轮实验/Nano冻结问题GPU目标-20261108`：168 个文件，最新 mtime **2026-11-19 15:03:00**，mtime ≥ 2026-11-20 00:00 的文件数 = **0**；目录 mtime 2026-11-19 14:19:59 → **本轮无写入**。
- 12 份 run.log 的 mtime 全是 21:37:39（复制落盘时刻），不能当运行时间；真实时间以 `meta.start_local/end_local` 和日志内嵌 chipStar 时间戳为准——我核对首末内嵌时间戳与 meta 窗口差 < 0.2 s，且跨度与 `wall_s` 一致。

### C7 表内路径可达 —— PASS

- 主表 12 条链接（`../A/runs/A-q0/run.log`、`../A/runs/A-q3/run.log`、`runs/C-q01…C-q11`）从 C/ 目录**逐条可解析**，目标文件存在且非空；抽查 q0、q3、q6、q9 四行亦通过。
- [C-REPORT.md](C-REPORT.md) 的 2 条 `C-TABLE.md` 链接可解析。
- 瑕疵：SHA 小节的“日志”列写 `A/runs/A-q0/run.log`（少了 `../`），从 C/ 不可解析（F6）；不点开主表只抄这段会拿到错路径。

## 3. 关于“周期随 prompt 变化能否解释”（C8 重点）

**能解释，且本轮内部就有干净对照**：

- 同设备代码、同 prompt 长度、不同输入数据：
  - q9 vs q10：`native_nano.cu` 仅差一个**未被使用**的宏 `COURSE_NANO_SEGMENT_USER_UTF8_SIZE`（21 vs 15），编译产物相同、prompt 长度同为 10、步数同为 5；cycles 却差 **20,388（0.195%）**（10,474,240 vs 10,494,628）。
  - q3 vs q4/q5：三份 `.cu` 完全相同（`dfd5529b…`），prompt 长度同为 7、步数同为 7；cycles 10,558,041 / 10,550,332 / 10,554,498，极差 **7,709（0.073%）**。
  - q0 vs q1：`.cu` 完全相同（`61f634c1…`），4 步、prompt 6；cycles 6,689,926 vs 6,678,083，差 **11,843（0.177%）**。
- 机制上可解释：设备代码里有数据相关的条件/分支（`rne_float` 的 `if(x<q)`/`if(r>0.5f)`、`clamp` 三目、`quantize` 的 `if(a>peak)`、`rne_div` 的条件增量，以及 embedding 按 token 取址的内存模式），SIMT 下不同数据会改变分歧/访存路径 → 周期小幅变化。
- 反向对照（C 证据之外、我未启动）：`~/t8/out/FINAL-spotcheck/q08` 于 21:46 由另一执行者用同一二进制/镜像复跑 q8，cycles **16,792,560 与 C-q08 逐位相同**、11 行 token 也与 C-q08 和冻结日志逐字节相同；该次 `cache_hit=true`（C 时是未命中）。这同时说明：同一 (binary,image) 周期可重复、**缓存状态不改变周期**。

因此：
1. C-REPORT“q3/q4 差异来自 prompt 不同”方向正确，但论证偏弱（把“attention 路径不同”当解释）；更强的是上面的同代码对照。
2. C-REPORT“命中与否不改变 token 与 cycles”在本轮内可证（q9/q10 同为命中仍差 20,388；外部 q8 复跑命中/未命中同周期），但原文引的是 T7 外部证据。
3. 真正的异常不是“周期随 prompt 变”，而是“**每步平均周期**”被 C-REPORT 写窄了：q9/q10 的 2.09M/步 是 5 步 + 10 token prompt 的必然结果（无 KV cache，每步重扫全序列），不是错误。

## 4. 瑕疵与影响

| 编号 | 级别 | 瑕疵 | 证据 | 影响 |
|---|---|---|---|---|
| **F1** | **中** | C-REPORT §4 称“6 题命中、6 题未命中”，实际 **7 命中 / 5 未命中**，且与 C-TABLE 自身 7 个“命中”矛盾 | 命中：q0、q1、q4、q5、q9、q10、q11；未命中：q2、q3、q6、q7、q8。`~/.cache/chipStar` 恰在 5 次未命中时刻新增 5 个条目（21:20:16 / 21:22:57 / 21:26:17 / 21:29:32 / 21:31:36） | 下游会误判缓存覆盖与“warm-up 差异”；数据本身不受影响 |
| **F2** | **中** | C-REPORT §2 “每步平均周期区间 1,342,685 – 1,680,425” 上界错 | q9 = 10,474,240/5 = **2,094,848**；q10 = **2,098,926**；均高于 1,680,425 | 5 步题的周期密度被低估约 25%，会误导 D 包的计时/优化判断 |
| F3 | 低 | “墙钟合计 约 16.4 min（12 题串行）” | 实为 968.277 s = **16.14 min**；且 12 次不连续（A 21:19–21:21，C 21:22:52–21:37:12） | 吞吐/预算引用偏 ~1.5% |
| F4 | 低 | C-TABLE 日期“21:22–21:37”未覆盖复用的 q0/q3 | A 的 q0 21:19:21、q3 21:20:12–21:21:27 | 时间线读者会以为 q0/q3 也在 21:22 之后 |
| F5 | 低 | 目录命名 `C-q6` 破坏两位编号约定（其余 `C-q01…C-q11`）；`C-batch.txt` 没有 06 行 | `compare-lines.py` 硬编码 `C-q6`；批跑脚本循环不含 06（q6 单独探针） | 机械遍历 `C/runs/C-q*` 会错位/漏题；只看批跑日志会以为只有 9 题 |
| F6 | 低 | SHA 小节日志列写 `A/runs/A-q0/run.log`（缺 `../`） | 从 C/ 解析为 `C/A/runs/…`，不存在；主表用的是 `../A/…` | 抄路径即失败 |
| F7 | 低 | “prompt 长度”列未注明来源 | 我核到它等于 `native_nano.cu` 的 `#define COURSE_NANO_PROMPT_TOKENS`（12/12 相符：6,6,4,7,7,7,11,10,9,10,10,7） | 不注源会被当成无据列 |
| F8 | 低 | “命中”易被读成“更快/没编译” | 命中日志仍有 `Loaded from cache, kernel compilation took` **2.59–3.59 s**；q4（命中）墙钟 76.719 s **大于** q3（未命中）75.070 s | 编译占墙钟 2.4–9.0%，主机吞吐在 127k–146k cycles/s 波动；命中既没省编译也没省周期，缓存列不能作性能论据 |
| F9 | 低 | 12/12 日志都有 `[VXDRV] Warning: CP has not retired a command in 10s … nothing is executing`，C 报告未登记 | 每份 1 处，之后均正常出 token；`VORTEX_CP_POLL_TIMEOUT_S=1800` | 易被误读为挂死；A 已登记为 N7，C 漏登 |
| F10 | 低 | result.json 的 `ttft_wall_s`/`token_wall_s` 是 4 KiB 管道缓冲伪影（同 A 的 N1） | 11 个 token 的时间戳全落在 0.067–0.150 s 窗口内、且贴着进程结束 | 不能当 TTFT/逐 token 延迟；C 报告未使用，但字段留在证据里 |
| F11 | 极低 | `compare-lines.py` 的 `hidden = sum(a.count(","))` 统计的是逗号数、且从未使用/打印；脚本还会重写 `lines-diff.json` | 源码第 22 行（死变量）、第 25 行（写文件）；复核者直接跑会改交付文件 mtime | 不影响结论；建议删掉死变量、加 `--check` 只读模式 |
| F12 | 极低 | C-REPORT §4 的“attention 路径不同”是机制猜测 | 真正的同代码对照见 §3（q9/q10 差 20,388） | 结论对、论据弱，容易被质疑 |
| F13 | 极低 | 12 份 run.log 的 mtime 统一为 21:37:39（复制时刻） | `stat` 全部相同 | 不能用 mtime 判断运行先后；需用 meta/内嵌时间戳 |

## 5. 仍未证明的部分

1. **周期级/RTL 等价**：只证了输出数值与冻结 SimX 一致；RTLSIM 与 RTL/VexRiscv 的逐周期等价仍需波形级对照（C-REPORT §5.1 已承认）。
2. **每题只跑一次**：本轮 12 题各一次；q0 有 T7 复跑（同周期），q8 有 21:46 的外部复跑（同周期），但后两者都不是 C 的证据，也不是我启动的。
3. **后端真身**：C 的 meta 只记路径与 `VORTEX_DRIVER=rtlsim`，没有 loader trace、没有库字节哈希；`libvortex-rtlsim.so`/`librtlsim.so` 是否真被装载只能推断（同 A 的 N5）。
4. **缓存键与命中语义**：只观察到“5 次未命中 ↔ 5 个新缓存文件”，没有验证 key 由什么决定；“命中仍编译 2.6–3.6 s”说明命中不等于零编译。
5. **“prompt 长度”列出处**：C 文档未给；我从 `.cu` 宏独立核到（F7），但 C 包自身没有这层证据。
6. **逐 token 计时**：不可得；`result.json` 的时间字段是伪影（F10），C-REPORT §5.2 的结论正确，但依据应来自源码的单次同步。
7. **exit=0 的含义**：只等于二进制退出码，运行器不校验 token/步数/PERF（A 的 N6）；本轮由我在外部校验，不能把 “exit=0” 当判据通过。
8. **期望 token 的语义正确性**：本轮只证“与 2026-11-19 冻结记录一致”，不证答案是模型应给出的正确答案；`extension_sqrt3` 等已知边界仍不覆盖。
9. **“未改动”是 mtime 口径**：保留 mtime 的内容改写无法排除（标准局限）。
10. **10 s CP 警告的根因**：未解释，只知随后自恢复；12/12 都有，不能排除对启动段计时的轻微影响。

## 6. 复现命令（只读）

下面脚本经 stdin 传入 Python、不落盘、不写任何文件，可直接复算 C1–C4 的核心数字：

```
wsl -d Ubuntu-24.04 -- bash -lc 'python3 - <<"PY"
import json,re
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
B=R+"/7-审计与验收/T8-20261120"; C=B+"/C"; D=R+"/8-本轮实验/Nano冻结问题双端验收-20261108"
comp=json.load(open(D+"/completion.json")); rec={int(r["index"]):r for r in comp["records"]}
def src(i):
    if i==0: return B+"/A/runs/A-q0"
    if i==3: return B+"/A/runs/A-q3"
    if i==6: return C+"/runs/C-q6"
    return C+"/runs/C-q%02d"%i
ts=tc=ti=0
for i in range(12):
    t=open(src(i)+"/run.log",encoding="utf-8",errors="replace").read()
    tok=[(int(a),int(b)) for a,b in re.findall(r"step=(\d+) token=(\d+)",t)]
    p=re.search(r"PERF: instrs=(\d+), cycles=(\d+), IPC=([0-9.]+)",t)
    assert [x[1] for x in tok]==rec[i]["tokens"] and len(tok)==rec[i]["target_steps"]
    run=[l.rstrip("\n") for l in t.splitlines() if l.startswith("STUDENT_NATIVE_TOKEN")]
    ref=[l.rstrip("\n") for l in open(D+"/%02d/gpu-console.log"%i,encoding="utf-8",errors="replace") if l.startswith("STUDENT_NATIVE_TOKEN")]
    assert len(run)==len(ref) and all(a==b for a,b in zip(run,ref))
    ts+=len(tok); ti+=int(p.group(1)); tc+=int(p.group(2))
    print("q%-2d steps=%2d cycles=%9d instrs=%8d"%(i,len(tok),int(p.group(2)),int(p.group(1))))
print("TOTAL steps=%d cycles=%d instrs=%d"%(ts,tc,ti))
PY'
```

关键一步的命令对照：

```
# C2 周期/指令（原文）
grep -oE 'PERF: instrs=[0-9]+, cycles=[0-9]+, IPC=[0-9.]+' 7-审计与验收/T8-20261120/{C,A}/runs/*/run.log | wc -l   # 12
# C3 资产
sha256sum 8-本轮实验/Nano冻结问题GPU目标-20261108/*/image/image.bin
# C5 runner
sha256sum 7-审计与验收/T8-20261120/{A,C}/run_question.py ~/t8/run_question.py
# C6 未改
sha256sum 9-GPU复现/tools/pocl/etc/OpenCL/vendors/pocl.icd   # dcf1af22…
find 8-本轮实验/Nano冻结问题GPU目标-20261108 -newermt '2026-11-20 00:00' | wc -l   # 0
```

## 7. 验收签署

- C1–C7：**PASS**；C8：完成，发现 2 处中等级别数字错误（F1/F2）与 11 处次要瑕疵。
- 结论：**ACCEPT_WITH_NOTES** —— 12 题证据可用于 D 包与总报告引用，但引用前必须：(a) 把缓存命中数改为 7/5，(b) 删除或改正每步周期区间，(c) 不要用“命中”当性能变量，也不要用 result.json 的时间字段做 TTFT。
