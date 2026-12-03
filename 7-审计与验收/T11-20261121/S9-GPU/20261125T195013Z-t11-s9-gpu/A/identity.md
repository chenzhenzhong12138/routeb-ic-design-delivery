# S9G-A · identity.md — 口径、边界、设备端三指标可得性

## 1 口径（本轮定义，先定义后取数）

- `TTFT = step_cycles[0]`（首 token 的设备端周期）
- `session = step_cycles[-1]`（会话末步累计周期）
- `decode = (session - TTFT) / (steps - 1)`（中段每步平均）
- 总周期/总指令：`PERF: instrs=N, cycles=M, IPC=x` 行的 `cycles` / `instrs` 原值，**无插桩**（构建命令未加任何 `-DSTUDENT_*` 探针宏，与 T10 同一条 CUCC 模板）。
- `dcyc_pct = (port_cycles - ctrl_cycles) / ctrl_cycles × 100`（负值 = 下降）
- `dins_pct = (port_instrs - ctrl_instrs) / ctrl_instrs × 100`（负值 = 下降）
- `host_seconds = /usr/bin/time -f %e` 的主机墙钟（单列，只用于成本记录，不参与任何比率）

## 2 本轮实测（两题、两侧，rc 全 0）

| 题 | 侧 | exit | steps | tokens | instrs | cycles | IPC | host_s |
|---|---|---|---|---|---|---|---|---|
| q02 | ctrl | 0 | 4 | 23,52,109,4 | 540,238 | 5,370,739 | 0.101 | 41.64 |
| q02 | port | 0 | 4 | 23,52,109,4 | 517,419 | 5,096,153 | 0.102 | 42.09 |
| q06 | ctrl | 0 | 11 | 67,69,84,97,90,56,71,51,82,8,4 | 1,849,833 | 18,484,680 | 0.100 | 133.22 |
| q06 | port | 0 | 11 | 67,69,84,97,90,56,71,51,82,8,4 | 1,778,038 | 17,630,449 | 0.101 | 130.38 |

| 题 | Δcycles | Δcycles% | Δinstrs | Δinstrs% | token 行逐位 | exit |
|---|---|---|---|---|---|---|
| q02 | −274,586 | −5.1126 % | −22,819 | −4.2239 % | 4/4 完全一致（含 16×bf16 hidden + 256×bf16 logits） | 0 = 0 |
| q06 | −854,231 | −4.6213 % | −71,795 | −3.8812 % | 11/11 完全一致（同上） | 0 = 0 |

两题 `STUDENT_NATIVE_GPU_COMPLETE` 均正常打印（q02 `count=4 p1=1 p2=3 p3=14`），无 `CHIP error`、无 `error:` 行。

## 3 设备端三指标（TTFT / decode / session）本轮**不可得**——如实记

S8 派生的四份 `.cu` 源码里只有 `STUDENT_NATIVE_GPU`、`STUDENT_NATIVE_TOKEN`（含 hidden/logits）、`STUDENT_NATIVE_GPU_COMPLETE`、`PERF:` 四类输出，**没有** `STUDENT_NATIVE_STEP_CYCLE` 这类逐步周期打印（源码里该宏出现 0 次）。
因此 `step_cycles` 为空，`TTFT / decode / session` 三项**在无插桩前提下无法从 run.log 取到**；`pairs.csv` 对应 6 列填 `NA`（不编造、不用总周期冒充分段周期）。
本轮任务书要求“无插桩设备端 cycles 与 instrs”，故**未**为凑分项去加探针宏或改命令；该缺口留给 planner 决定是否单开插桩包（B 包口径下才允许探针件）。
A-S1 因此在 A 包内**部分满足**（有总 cycles/instrs，无三指标），不是 PASS 主张。

## 4 口径与边界

1. 本文件里的设备端周期**只在本轮同题 ctrl vs port 之间可比**，不与 CPU 侧 2.2717 % 相加、互换或折算。
2. 不写 PASS/FAIL、不定档、不主张晋升；收益判定属 tester 与后续认证层。
3. rtlsim 是周期级功能模型，`cycles` 是模型计数值，不是门级/网表时序数；不据此推断频率、面积、功耗。
4. 硬件副作用：本轮只换 `.cu` 与路径，**Δarea = Δpower = Δ时序 = 0**（软件改动，硬件身份不变）。
5. 主机耗时两侧差 < 3 %（q02 41.64 vs 42.09；q06 133.22 vs 130.38），属噪声，不作性能结论。
6. 镜像固定（q02 `916941cb…4fda`、q06 `94d74347…6d96`，各 1,066,432 B），两题两侧同镜像。

## 5 三指标口径（A 包移交 B）

### 5.1 「无插桩件没有逐步周期」的原文证据

在实验根 `gpu/` 下对四份 `.cu` 与四份 `run.log` 逐个计数：

```
$ cd /mnt/d/RouteB-work/T11-S9-GPU-20261125T195013Z-t11-s9-gpu/gpu
$ for n in ctrl_q02 port_q02 ctrl_q06 port_q06; do
>   echo "$n cu_stepcycle=$(grep -c STUDENT_NATIVE_STEP_CYCLE src/$n.cu) log_stepcycle=$(grep -c STUDENT_NATIVE_STEP_CYCLE runs/$n/run.log) log_section=$(grep -c STUDENT_NATIVE_SECTION runs/$n/run.log)";
> done
ctrl_q02 cu_stepcycle=0 log_stepcycle=0 log_section=0
port_q02 cu_stepcycle=0 log_stepcycle=0 log_section=0
ctrl_q06 cu_stepcycle=0 log_stepcycle=0 log_section=0
port_q06 cu_stepcycle=0 log_stepcycle=0 log_section=0
```

对照（同一批日志里确实存在的标记，排除"日志被截断"这一解释）：

```
ctrl_q02 gpu=1 token=4  complete=1
port_q02 gpu=1 token=4  complete=1
ctrl_q06 gpu=1 token=11 complete=1
port_q06 gpu=1 token=11 complete=1
（gpu 列 = ^STUDENT_NATIVE_GPU status= 行数；token 列 = ^STUDENT_NATIVE_TOKEN 行数；complete 列 = STUDENT_NATIVE_GPU_COMPLETE 行数）
```

结论：8/8 计数为 0，**不是采集丢步，而是源码里没有逐步周期探针**。所以 `TTFT=step_cycles[0]`、`decode=(session−TTFT)/(steps−1)`、`session=step_cycles[-1]` 在本包上都无输入可算。

### 5.2 A 包交付什么、B 包接什么

- **A 包（本包，无插桩）交付**：整会话设备端 `cycles`、`instructions`（`PERF:` 行原值）+ 同题 ctrl/port 差值（`A/pairs.csv`、本文件 §2）：`Δcycles −5.1126 % / −4.6213 %`，`Δinstrs −4.2239 % / −3.8812 %`。
- **`TTFT / decode / session` 移交 B 包探针件**（依据 `profile.md §9 变更 3`）：T10 的 `attr_00.cu` 已证可按步打印 `STUDENT_NATIVE_STEP_CYCLE`、按段打印 `STUDENT_NATIVE_SECTION`；B 包用探针件覆盖父版（port）与候选（port1）两件，探针件与无插桩件的 token 行须另行逐位比对。
- 若 B 仍给不出，S1 记「未满足」，由 planner 在 `user-summary.md` 如实写；**不许在无插桩件上伪造逐 step 数据**。

### 5.3 对 `pairs.csv` 的处理

`A/pairs.csv` 的 `ctrl_ttft / port_ttft / ctrl_decode / port_decode / ctrl_session / port_session` 六列**保持 `NA` 不动**——这是诚实值，不是缺漏；本轮没有填估计值，也没有重跑仿真去凑数。
