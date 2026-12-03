# T8 · 任务包 A 独立验收（A-ACCEPTANCE）

- 日期：2026-11-20 21:24–21:36（+08:00）
- 角色：**独立验收员**（非实现者）
- 范围：任务包 A「把 T7 的一次性跑法变成可收题号/输出目录的可重复入口，先跑 q0、q3」
- 方法：**只读静态复算 + 桩程序行为测试**。本轮**未启动任何 native_nano / 仿真 / GPU 进程**；所有哈希、正则、时间戳均从磁盘原文重算；运行器行为用 `/bin/sh` 桩在 `/tmp` 下单独验证，未触及交付目录与 GPU
- 证据根：[7-审计与验收/T8-20261120/A](<7-审计与验收/T8-20261120/A>)
- 本轮唯一新建文件：本文件

## 结论：**ACCEPT_WITH_NOTES**

A 包声称的 5 条与检查项 A1–A8 **全部 PASS**：两题 `exit=0`，token/步数与冻结期望逐项相同（4 步 / 7 步），PERF 行与周期数可独立复算，交付文件未被改动，运行器与 C 包字节相同。**但我推翻/修正了 A 报告中两处表述**（timings.json 的时间语义、缓存命中的含义），并发现运行器在超时与硬杀路径上的实质缺陷；这些瑕疵**不影响这两次 q0/q3 运行的有效性**，但会误导 D 包的方法结论、并在 C 包遇到挂死时丢证据，因此不能给 ACCEPT。

| # | 检查项 | 判定 | 一句话依据 |
|---|---|---|---|
| A1 | 冻结期望（从 completion.json 取 0/3 与 run.log 逐项比） | **PASS** | run.log 原文 step/token 序列与 completion.json 逐项相同；hidden/logits 行还与冻结 SimX `gpu-console.log` **逐字节相同** |
| A2 | 资产身份（独立 sha256） | **PASS** | 00/03 的 bin、img 重算值与 meta、completion、evidence-sha256.json 四者一致 |
| A3 | 目标计数（PERF 正则、非 SimX 口径） | **PASS** | q0 `cycles=6689926`、q3 `cycles=10558041` 均从原文正则取得；与 SimX 6688203 / 10562333 均不同 |
| A4 | 缓存标记 | **PASS** | q0 有 `Loaded from cache`，q3 有 `building directly`（原文如此，无出入） |
| A5 | 环境一致性（对 T7 run-q0-v4.sh） | **PASS** | 全部 POCL_*/OCL_ICD_VENDORS/LD_LIBRARY_PATH/LLVM_PREFIX/VORTEX_DRIVER 逐项相同；仅少 `LD_DEBUG`/`LD_DEBUG_OUTPUT` |
| A6 | 交付未被改 | **PASS** | pocl.icd 仍 `dcf1af22…`，q0 native_nano 仍 `d1fa240e…`；四个交付根下 0 个文件在 11-20 之后被写 |
| A7 | 运行器质量（超时/退出码/原始日志/stderr） | **PASS（带缺陷）** | 退出码与 stderr 合规、run.log 是真原始字节流；但 timings 时间戳失真、超时无 SIGKILL 兜底 |
| A8 | 覆盖边界（只跑 00/03） | **PASS** | `~/t8/out` 只有 `A-q0`/`A-q3` 属 A；`C-*` 均 21:25 之后才出现 |

## 1. 声称逐条核对

| 声称 | 结果 | 关键证据 |
|---|---|---|
| 1. 入口收题号+输出目录；复用 T7 三件套；未改交付 | **成立** | `run_question.py --qidx/--out/--timeout`；meta 里 ocl_loader/llvm_prefix/clang 与 T7 逐字相同；交付根 mtime 全为 11-19 |
| 2. 两题 exit=0；q0=23,52,109,4（4 步）；q3=67,73,58,30,68,8,4（7 步）；两份都有 PERF | **成立** | 见 A1/A3 |
| 3. q0 cycles=6689926 与 T7 相同；q3=10558041 | **数字成立，出处表述有误** | T7 的 `result.json` **只有** `{run_id,exit,wall_ms,timed_out}`，**没有 cycles 字段**；6,689,926 出自 T7 的 `run.log` PERF 行（见 N3） |
| 4. q0 命中缓存、q3 未命中 | **标记成立，含义需修正** | q0 有 `Loaded from cache` 但同时 `clProgramBuild took 3.59067 seconds`；q3 冷编译 2.97127 s（见 N4） |
| 5. 运行器与 C 包同一份字节 | **成立** | 两处 sha256 均 `5fc75958…c69e0d`（9235 B） |

## 2. A1–A8 细节

### A1 冻结期望 —— PASS
从 [completion.json](<8-本轮实验/Nano冻结问题双端验收-20261108/completion.json>) 独立取 `index=0` / `index=3`：
- idx 0：tokens `[23,52,109,4]`，target_steps `4`，image_sha256 `8f27d85e…8606c0`
- idx 3：tokens `[67,73,58,30,68,8,4]`，target_steps `7`，image_sha256 `4db43392…72dd78`

从两份 [A-q0/run.log](<7-审计与验收/T8-20261120/A/runs/A-q0/run.log>) / [A-q3/run.log](<7-审计与验收/T8-20261120/A/runs/A-q3/run.log>) **原文**用 `step=(\d+) token=(\d+)` 取出：
```
A-q0: (0,23) (1,52) (2,109) (3,4)               -> 与期望相同，步号连续，长度=4
A-q3: (0,67) (1,73) (2,58) (3,30) (4,68) (5,8) (6,4) -> 与期望相同，步号连续，长度=7
```
附加（超出要求、但更强的证据）：把 run.log 中 `STUDENT_NATIVE_TOKEN` 整行（16 个 hidden + 256 个 logits 的 bf16 十六进制）与冻结的 SimX 日志 `00/gpu-console.log`、`03/gpu-console.log` 比对，**4 行 / 7 行全部逐字节相同**；`STUDENT_NATIVE_GPU status=0 count=…` 与 `…_COMPLETE count=… p1/p2/p3` 也逐字相同。即 RTLSIM 的数值输出与冻结 SimX 记录位级一致，不止 token 相同。

### A2 资产身份 —— PASS
重算（`hashlib.sha256` 分块读）与三方比对：

| 文件 | 重算 sha256 | meta.txt | completion.json | evidence-sha256.json |
|---|---|---|---|---|
| `00/kernel-source-and-binary/native_nano` (141840 B) | `d1fa240e466d31f5475b086107d0ce9e96ee57582217a92075babeb962f4090b` | 一致 | — | 一致 |
| `00/image/image.bin` (1066432 B) | `8f27d85e2e1c9abd62415c42e7e65bdac3d34589de6c91a33a3e7240dd8606c0` | 一致 | 一致 | 一致 |
| `03/kernel-source-and-binary/native_nano` | `8cf2e77ea79b10df1629e18885e2a052441e5a16e84da0e605feddafa88714e1` | 一致 | — | 一致 |
| `03/image/image.bin` | `4db433925cc2ba45974dbe54b5332d55754b96b2740051b0e9b642685c72dd78` | 一致 | 一致 | 一致 |

另：交付的 `A/runs/**` 与 `~/t8/out/**` 十个文件**字节相同**（逐一 sha 比对），说明交付的是运行现场原件而非重写件；q0 的 `ramulator.stats.log` 与 T7 接受跑的对应文件**字节相同**（`eef606fc…88ad30`）。

### A3 目标计数 —— PASS
正则 `PERF: instrs=(\d+), cycles=(\d+), IPC=([0-9.]+)` 在原文中各命中 **1 次**：

| | 本轮 RTLSIM | 冻结 SimX（`execute.log`） | 差 |
|---|---|---|---|
| q0 instrs | 672329 | 672329 | 0（同 ISA 计数，符合预期） |
| q0 cycles | **6689926** | 6688203 | +1723（+0.026%） |
| q3 instrs | 1059540 | 1059540 | 0 |
| q3 cycles | **10558041** | 10562333 | −4292（−0.04%） |

结论：两题周期数都与 SimX **不同**，不是 SimX 口径的重放；同时指令数完全相同，说明跑的是同一份 GPU 程序、只是时序模型不同。q0 另与 T7 `run.log` 的 `cycles=6689926` 逐位相同，且归一化（去 TID/时间戳/地址/耗时）后 **A-q0 的 run.log 与 T7 接受跑 run.log 差异 0 行**。

### A4 缓存标记 —— PASS（附修正）
- q0 原文：`clProgramBuild took 3.59067 seconds` → `Loaded from cache, kernel compilation took 3.5947 seconds`
- q3 原文：`No rtdevlib imports, building directly` → `Kernel compilation took 2.97127 seconds`

`~/.cache/chipStar` 现有 4 个条目（17:56:43、21:20:16、21:22:57、21:26:17）。q0 的 21:19:21–21:20:12 窗口内**没有新增缓存条目**（17:56:43 那条是 T7 时代留下的），21:20:16 那条对应 q3 自己在 21:20:16.24 编译结束——所以「q0 命中、q3 未命中」在缓存层是**真的**。但 q0 在「命中」下仍花了 3.59 s（比 q3 的冷编译 2.97 s 还长），**不能**把「命中」读成「没编译/更快」（见 N4）。

### A5 环境一致性 —— PASS（差异已列全）
把 `run_question.py` 里实际注入的 env 与 [T7 的 run-q0-v4.sh](<7-审计与验收/T7-20261120/env/run-q0-v4.sh>) 的 15 个 export 逐项展开比对：

| 变量 | A | T7 v4 | 判定 |
|---|---|---|---|
| LD_LIBRARY_PATH | 与 T7 **接受跑 meta.txt 完全相同**（8 段，含 rtlsim-optimization、chipstar/lib、pocl/lib、vortex-build/sw/runtime、llvm-vortex/lib） | 同 | 相同 |
| OCL_ICD_VENDORS | `/home/czz/t7-q0/icd` | 同 | 相同 |
| LLVM_PREFIX | `/home/czz/t7-q0/shim/llvm`（覆盖了 POCL 字典里的旧值） | 同 | 相同 |
| PATH | shim/bin 前置 + 继承环境 | 同 | 等效 |
| POCL_IGNORE_CL_STD / POCL_VORTEX_XLEN / POCL_PATH_LLVM_SPIRV / POCL_VORTEX_BINTOOL / POCL_VORTEX_CFLAGS / POCL_VORTEX_LDFLAGS | — | — | **逐一字符串相同** |
| VORTEX_DRIVER / VORTEX_PROFILING / VORTEX_CP_POLL_TIMEOUT_S | rtlsim / 0 / 1800 | rtlsim / 0 / 1800 | 相同 |
| **LD_DEBUG** | **未设** | `libs` | **差异 1** |
| **LD_DEBUG_OUTPUT** | **未设** | `$OUT/lddebug` | **差异 2** |
| 超时预算 | 1800 s（进程内 watchdog） | 5400 s（外部 `timeout --kill-after=60`） | **差异 3（未触发，不影响本次）** |

判断：差异 1/2 只影响装载器追踪、不影响设备侧周期；但代价是 **T8 没有 loader trace**，无法自证装载的确实是 `libvortex-rtlsim.so`（见「未证明」）。差异 3 不改变任何一次的数据，只是鲁棒性差异。

### A6 交付未被改 —— PASS
- `9-GPU复现/tools/pocl/etc/OpenCL/vendors/pocl.icd` = `dcf1af2225ad0f796ac7d86aa60c4d8787f0d6e1965f3c09f0accb1b7f4300d9`，内容仍指向陈旧的 `/mnt/c/Users/Camellia/…`（T6 `P0-env.txt`、T7 `status.json`/`ACCEPTANCE.md` 记录的同一值）→ **未动**
- q0 native_nano = `d1fa240e…f4090b` → **未动**
- 更宽的抽样：`Nano冻结问题GPU目标-20261108`(168 文件)、`tools/pocl`(22)、`rtlsim-optimization`(167)、`Nano冻结问题双端验收-20261108`(208)，**mtime ≥ 2026-11-20 00:00 的文件数 = 0**（全部停在 11-19）
- 本轮用的是 `~/t7-q0/icd/pocl.icd`（114 B，指向交付 libpocl），而非交付里那条陈旧路径；这是 T7 的做法，不是 A 的改动

### A7 运行器质量 —— PASS（带缺陷，详见 N1/N2）
- **原始字节流**：`run.log` 以 `wb` 写入；`"".join(line+"\n" for timings)` 与 run.log **字节相等**（q0 8502 B / q3 12809 B），两题都无 U+FFFD（未被解码污染）。
- **stderr 未丢**：`stderr=STDOUT`；run.log 里保留着 clang 写到 stderr 的 `warning: overriding the module target triple…` / `1 warning generated.`，是 stderr 确实被收进来的直接证据。
- **退出码传播**（桩实测）：桩 `exit 7` → 运行器 rc=7，result.json `exit:7, timed_out:false`，仍写出 run.log/timings/result。
- **超时**（桩实测）：桩 `sleep 5`、`--timeout 1` → rc=**124**，result.json `exit:-15, timed_out:true`，run.log 保留了被杀前那一行。
- **硬杀**（桩实测）：桩 `trap '' TERM`、`--timeout 1` → **运行器不返回**，需外部 `timeout 9` 才结束；结束时目录里只有 meta.txt 与 **0 字节 run.log**，**没有 result.json / timings.json**。原因：watchdog 只发 SIGTERM，无 SIGKILL 兜底；`p.stdout.read(4096)` 又使最后 ≤4 KiB 未落盘（N2）。
- **报告未提及**：两份日志都有 `[VXDRV] Warning: CP has not retired a command in 10s.`（含 `The ring was accepted but nothing is executing`），随后自行恢复并跑完（N7）。

### A8 覆盖边界 —— PASS
`~/t8/out`：`A-q0`(目录 mtime 21:20:12)、`A-q3`(21:21:27) 属 A；`C-q6`(21:25:03)、`C-q01`/`C-q02`/`C-q04`/`C-q05`(21:26+) 属 C 包，C-q6 的最早痕迹（21:22:57 的 chipStar 缓存条目）**也在 A 结束（21:21:27）之后**。`~/t8/logs` 只有 `A-q0.launch`/`A-q3.launch`/`A-run.txt`/`A-boot.log`(0 B)，无其他 A-* 题号。`A-run.txt`（42 B，与 `~/t8/logs/A-run.txt` 字节相同）内容：
```
q0 rc=0
q3 rc=0
2026-11-20T21:21:27+08:00
```

## 3. 我复算出的 SHA / 数字

| 对象 | 复算值 |
|---|---|
| `A/run_question.py` = `~/t8/run_question.py` | `5fc759588eaa12c27032a852871ca3d43ee96d053cbb9462905be67029c69e0d`（9235 B） |
| `A/run-A.sh` = `~/t8/run-A.sh` | `d70352cf6efe48e9e2ddb4bd4596e53c7d96cced670211a7ee7765ee96fb40f6` |
| `A/A-run.txt` = `~/t8/logs/A-run.txt` | `7da65597cd54879d794b4a14ef617e86db9b0352e2d8a054a5f4f8aab8923c84` |
| A-q0 run.log / timings.json / result.json / meta.txt / ramulator | `4f505ab9…3566fa` / `c8046d0f…bc2e37` / `57b6e158…cfccb9` / `e2116d59…11961` / `eef606fc…88ad30` |
| A-q3 run.log / timings.json / result.json / meta.txt / ramulator | `52cc93f5…1123b2` / `a779150c…37e838` / `e0446c5f…192f83` / `ff083a26…3ee3bd` / `58f8f68b…a99c3` |
| q0 / q3 指令数 | 672329 / 1059540 |
| q0 / q3 周期数 | 6689926 / 10558041（IPC 均 0.100） |
| q0 / q3 墙钟 | 51.006 s / 75.070 s（T7 q0 为 51.512 s） |
| SimX 对照 | q0 6688203、q3 10562333 |
| q0 的 `memory_system_cycles`（ramulator） | 6693617（> PERF cycles，量级自洽） |
| 交付 libpocl | `c9cbeaf7c92ab72757315d94d70f3217fc471439ff856e3b664167c6eea59814` |

## 4. 瑕疵与影响

| 编号 | 严重度 | 瑕疵 | 证据 | 影响 |
|---|---|---|---|---|
| **N1** | **中** | `timings.json` 的 `t` **不是到达时刻**：`p.stdout.read(4096)` 在管道上阻塞到满 4 KiB 或 EOF，所有行被攒到进程尾才打时间戳 | q0 的 42 行中 38 行挤在 `50.8931–50.8932`（跨度 0.1 ms），q3 的 48 行中 44 行挤在 `74.8944–74.8945`，只有末尾 4 行（最后一个 token、GPU_COMPLETE、Uninit、PERF）到 `50.9694`/`75.0291`；而首行自带 chipStar 时间戳 `1795180761.27`、末行 `1795180812.02`，真实跨度 50.7 s。桩实验（t=0/1.5/2.5 s 各打一行）被记成 `t=3.033,3.033,3.033` | **A-REPORT §4 的观测不成立**（「timings 显示所有 token 同时在退出瞬间到达」是采集伪影）。结论「拿不到 TTFT」本身仍成立，但依据应是 `native_nano.cu:611`（一次 `cudaDeviceSynchronize`）+`:619-625`（同步后才逐条 printf）。**D 包不得使用 timings.json 的 t 值** |
| **N2** | **中** | 超时只有 SIGTERM、无 SIGKILL；被硬杀时丢尾部日志且不写 result/timings | 桩 `trap '' TERM` + `--timeout 1` → 运行器永久阻塞，外部 kill 后 `run.log` 0 B、无 `result.json` | 真实挂死时（若驱动 `VORTEX_CP_POLL_TIMEOUT_S=1800` 也不返回）会卡住整条串行链，且**恰好在这种情况下没有任何结论文件**。本次两跑未触发 |
| **N3** | 低 | 声称 3 的出处写错：T7 `result.json` 无 `cycles` 字段 | [T7 的 result.json](<7-审计与验收/T7-20261120/runs/q0-20261120T1802/result.json>) 仅 `{"run_id","exit","wall_ms","timed_out"}` | 数字对（应与 T7 `run.log` 比），但表述会让下一个复核者找不到出处 |
| **N4** | 低 | 「q0 命中缓存」易被读成「没有编译」 | q0 `clProgramBuild took 3.59067 s`，比 q3 冷编译 `2.97127 s` 还长；T7 接受跑日志归一化后与 A-q0 **完全一致** | 缓存标记只能说明 chipStar 模块缓存层命中；**不能**作为耗时/性能论据。该现象是 T7 继承来的，不是 A 引入 |
| **N5** | 低 | 无 `LD_DEBUG`，meta 只记路径不记库哈希 | 见 A5；`meta.txt` 无 `libpocl/libCHIP/libvortex-rtlsim` 的 sha256 | 后端「真身」在 T8 证据内只能**推断**（VORTEX_DRIVER、LD_LIBRARY_PATH、与 T7 逐位相同的周期数、逐字节相同的 ramulator 统计），不能**自证** |
| **N6** | 低 | 运行器 `return 0` 只等于「二进制退出 0」，不校验 token/步数/PERF | 桩实验：帧内 token 与 PERF 都正常才 rc=0；代码里 `return 0 if rc==0` | 「exit=0」不等于「判据通过」，下游（C 的 batch 只记 rc）必须自己比对 result.json；建议把 `tokens==expected and perf and steps==expected_steps` 纳入退出码 |
| **N7** | 低 | 两份日志都有 `[VXDRV] Warning: CP has not retired a command in 10s … nothing is executing`，A 报告未提 | run.log 各 1 处，之后均正常出 token | 每次都白等 10 s；若被误读为挂死会误判。建议在报告中登记为已知启动噪声 |
| **N8** | 极低 | `POCL` 字典里的 `LLVM_PREFIX`（指向 tools/llvm-vortex）随后被 `env["LLVM_PREFIX"]=SHIM` 覆盖 | 源码；实际 meta 为 shim 路径 | 死条目，若日后删掉覆盖行会静默换编译器 |

## 5. 我认为 A 包仍未证明的部分

1. **后端真身**：没有 loader trace、没有库字节哈希；`libvortex-rtlsim.so`/`librtlsim.so` 是否真被装载，只能由最终验收员现场 `LD_DEBUG=libs` 或 `ldd` 抽查（T7 有那份 trace，T8 没有）。
2. **计时边界**：TTFT / 逐 token 间隔在本轮产物里**不可得**（N1），A 只证明了「整段墙钟」；「一次 kernel launch」是源码结论，不是实测。
3. **确定性样本量**：q0 有 T7 的逐位相同做对照，q3 只有单次运行，没有重复跑或第二后端对照来支撑「确定性可重复」。
4. **超时/中断路径**：只在桩上验证过，未在真实 native_nano 上演练；真实挂死时的行为（是否留下可判读的证据）仍未知。
5. **串行互斥**：运行器无锁、无 pid 记录；「A 与 C 不重叠」目前只由目录 mtime 间接说明（A 21:21:27 结束、C 21:25 起），没有机制性保证。
6. **12 题中的另外 10 题**：不属于 A 的范围，A 未证明其可跑。

## 6. 复现命令（只读，可直接重跑）

```bash
# 1) 冻结期望
python3 - <<'PY'
import json
c=json.load(open("/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/Nano冻结问题双端验收-20261108/completion.json"))
for i in (0,3):
    r=[x for x in c["records"] if x["index"]==i][0]
    print(i, r["tokens"], r["target_steps"], r["image_sha256"])
PY

# 2) 资产与交付哈希
sha256sum "…/00/kernel-source-and-binary/native_nano" "…/00/image/image.bin" \
          "…/03/kernel-source-and-binary/native_nano" "…/03/image/image.bin" \
          "…/9-GPU复现/tools/pocl/etc/OpenCL/vendors/pocl.icd"

# 3) PERF / token / 缓存标记（原文正则）
grep -oE 'PERF: instrs=[0-9]+, cycles=[0-9]+, IPC=[0-9.]+' A/runs/A-q0/run.log A/runs/A-q3/run.log
grep -oE 'step=[0-9]+ token=[0-9]+' A/runs/A-q0/run.log A/runs/A-q3/run.log
grep -c 'Loaded from cache' A/runs/A-q0/run.log; grep -c 'building directly' A/runs/A-q3/run.log

# 4) run.log 与 timings.json 是否对得上
python3 -c 'import json,sys;d=sys.argv[1];t=json.load(open(d+"/timings.json"));\
print("".join(x["line"]+"\n" for x in t).encode()==open(d+"/run.log","rb").read())' A/runs/A-q0

# 5) 与 T7 接受跑对比（归一化后应 0 行差异）
sed -E 's/\[TID [0-9]+\] \[[0-9.]+\]/[TS]/; s/0x[0-9a-f]{8,}/0xADDR/g; s/took [0-9.]+ seconds/took X seconds/' \
  T7-20261120/runs/q0-20261120T1802/run.log > /tmp/t7.norm
sed -E 's/\[TID [0-9]+\] \[[0-9.]+\]/[TS]/; s/0x[0-9a-f]{8,}/0xADDR/g; s/took [0-9.]+ seconds/took X seconds/' \
  A/runs/A-q0/run.log > /tmp/a.norm
diff /tmp/t7.norm /tmp/a.norm | wc -l   # 0
```

## 7. 验收签署

- A1–A8：PASS（A7 带缺陷，N1/N2 需在 C/D 轮修正或显式规避）
- 结论：**ACCEPT_WITH_NOTES** —— 两次 q0/q3 运行可用于后续 C/D 轮引用；但 (a) `timings.json` 不得用于任何计时结论，(b) 超时路径缺 SIGKILL 兜底、硬杀即无结论文件，(c) 缓存命中不等于零编译，(d) 后端装载证据仅来自 T7，需最终验收员现场抽查。
