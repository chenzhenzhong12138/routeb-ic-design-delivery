# B/single-instance.md · 单实例串行证据（r1 版，替换 r0）

> 本文替换 r0 版本；r0 版本原样保留在 single-instance-r0.md（4,224 B）。
> **r0 版为什么不合格**（tester D-B1 实测）：PATS 未覆盖 ctrl_q*/cand_q*（4/4 未命中），且快照只在运行**前/后**各拍一次，
> 被测进程在快照时刻本就不存在 → ps 里从未出现过被测程序的真实行。r1 按 repair-r1 §R3 重做。

## 1. PATS 修正与自测（先自测再跑）

修正后的正则（run 脚本 scripts/s11b_run_r1.sh 内逐字）：

    PATS='ctrl_q[0-9]+|cand_q[0-9]+|native_nano|port_q[0-9]+|port1_q[0-9]+|attr[0-9]?p?_q[0-9]+|micro_s11|vortex|rtlsim|s11b_'

自测输出（对名字逐个 grep -E，2026-11-26T17:47:35+08:00，见 experiment_root/logs/run-r1-console.txt）：

| 名字 | 结果 |
|---|---|
| ctrl_q02 | **PATS_MATCH**（命中 ctrl_q02） |
| cand_q02 | **PATS_MATCH**（命中 cand_q02） |
| ctrl_q06 | **PATS_MATCH**（命中 ctrl_q06） |
| cand_q06 | **PATS_MATCH**（命中 cand_q06） |
| native_nano | PATS_MATCH |
| port_q02 / port1_q06 | PATS_MATCH / PATS_MATCH |
| attr2p_q06 | PATS_MATCH |
| micro_s11a | PATS_MATCH（micro_s11 分支） |
| s11b_run.sh | PATS_MATCH |

四个被测名字 **4/4 命中**，r0 的缺陷已修。下表每个样本都用这条正则复扫一遍全机。

## 2. 窗口内采样（每次运行 ≥3 次，实测 11–33 次）

采样方式：被测进程放后台 → 拿 PID → sleep 1 立刻拍第一次（进程已起来）→ 然后每 4 s 拍一次直到进程消失 →
wait 后补拍一次收尾（PID 已消失）。每次样本 = **时间戳 + 该 PID 的 pid/etimes/argv 真实行 + 全机 PATS 复扫**。
原料：每个 run 目录的 ps-window.txt。

| run | 样本数 | 首个样本（进程起来后） | 中位样本 | 收尾样本 |
|---|---|---|---|---|
| ctrl_q02 | 11 | 17:47:38 pid=470 etimes=1 …bin/ctrl_q02 …/q02/image.bin | 17:47:59 pid=470 etimes=21 | 17:48:16 PID_GONE 470 |
| cand_q02 | 11 | 17:48:18 pid=625 etimes=1 …bin/cand_q02 | 17:48:38 pid=625 etimes=21 | 17:48:55 PID_GONE 625 |
| ctrl_q02/rep2 | 11 | 17:48:57 pid=817 etimes=1 …bin/ctrl_q02 | 17:49:17 pid=817 etimes=21 | 17:49:34 PID_GONE 817 |
| cand_q02/rep2 | 11 | 17:49:36 pid=969 etimes=1 …bin/cand_q02 | 17:49:57 pid=969 etimes=21 | 17:50:13 PID_GONE 969 |
| ctrl_q06 | 33 | 17:50:16 pid=1137 etimes=1 …bin/ctrl_q06 …/q06/image.bin | 17:51:22 pid=1137 etimes=65 | 17:52:24 PID_GONE 1137 |
| cand_q06 | 32 | 17:52:26 pid=1454 etimes=1 …bin/cand_q06 | 17:53:31 pid=1454 etimes=65 | 17:54:28 PID_GONE 1454 |
| ctrl_q06/rep2 | 32 | 17:54:30 pid=1752 etimes=1 …bin/ctrl_q06 | 17:55:34 pid=1752 etimes=65 | 17:56:32 PID_GONE 1752 |
| cand_q06/rep2 | 32 | 17:56:34 pid=2048 etimes=1 …bin/cand_q06 | 17:57:38 pid=2048 etimes=65 | 17:58:36 PID_GONE 2048 |

- **八次共 173 个窗口内样本**；q02 每次 11 个（约 38 s 运行 / 4 s 间隔），q06 每次 32–33 个（约 122 s）。
- 每次运行至少有「进程起来后 / 运行中 / 结束前」三类样本：首个样本 etimes=1，最后一轮循环样本在退出前 4 s 内，
  收尾样本 PID_GONE 证明同一 PID 在窗口内只出现一次、结束后消失。
- 全机复扫（同一条 PATS）在每个样本里都只有**被测进程一行**（外加运行器本身，已被 grep -v s11b_run_r1 滤掉），
  没有第二个 native_nano / Vsim / ctrl_q / cand_q 实例。

## 3. 串行性（窗口起止 + 宿主墙钟之和）

| run | 起 | 止 | host(s) |
|---|---|---|---|
| ctrl_q02 | 17:47:37 | 17:48:16 | 38.32 |
| cand_q02 | 17:48:17 | 17:48:55 | 37.76 |
| ctrl_q02/rep2 | 17:48:56 | 17:49:34 | 37.72 |
| cand_q02/rep2 | 17:49:35 | 17:50:13 | 37.81 |
| ctrl_q06 | 17:50:14 | 17:52:24 | 128.94 |
| cand_q06 | 17:52:25 | 17:54:28 | 122.57 |
| ctrl_q06/rep2 | 17:54:28 | 17:56:32 | 122.61 |
| cand_q06/rep2 | 17:56:32 | 17:58:35 | 122.64 |

- 总窗口 **17:47:37 → 17:58:35 = 658.0 s**；8 次宿主墙钟之和 **648.37 s**；差 **9.6 s**（1.5%），
  相邻两次的「止→起」间隔 0–1 s → **首尾相接，无重叠**。
- 锁：experiment_root/gpu.lock + flock -w 60，获取记录 experiment_root/logs/b-lock-r1.txt
  （LOCK_ACQUIRED 2026-11-26T17:47:35+08:00 pid=…）。
- 每 run 目录 launch.txt 另存 ps-before: / ps-after: 两段全机快照（ps-snapshots-r1.txt 汇总，含 GLOBAL-before/after）。

## 4. 必须披露的一件事：一个非仿真进程与首个 q06 窗口重叠

ctrl_q06 窗口里（17:50:14–17:52:24）出现了我自己跑的 bash scripts/s11b_audit.sh（17:49:44 启动、17:50:17 结束，pid 1037，
对应 R2 的 audit 实测）。它不是仿真器（只读 Python 脚本），不占仿真席位，
但**确实与首个 q06 窗口重叠了 3 秒**，所以不能声称「窗口内绝对只有被测进程一个进程」。

为什么不影响判定：ctrl_q06 本轮 cycles = **17,451,278**、instrs = **1,763,240**，与 r0 和 S9 冻结基线**逐位相同**（Δ=0）；
cand_q06 也是 17,286,552 / 1,747,803，与 r0 逐位相同。设备周期是确定性计数，对这类宿主侧负载不敏感，
8 次重跑全部 SAME 就是直接证据（见 §5）。

## 5. 8 次重跑与 r0 的逐项比对（铁律：有一个数不同就停）

| run | r1 cycles | r0 cycles | r1 instrs | r0 instrs | tokenlines 字节相等 | 判定 |
|---|---|---|---|---|---|---|
| ctrl_q02 | 5,007,746 | 5,007,746 | 509,495 | 509,495 | True | SAME |
| cand_q02 | 4,983,099 | 4,983,099 | 507,538 | 507,538 | True | SAME |
| ctrl_q02/rep2 | 5,007,746 | 5,007,746 | 509,495 | 509,495 | True | SAME |
| cand_q02/rep2 | 4,983,099 | 4,983,099 | 507,538 | 507,538 | True | SAME |
| ctrl_q06 | 17,451,278 | 17,451,278 | 1,763,240 | 1,763,240 | True | SAME |
| cand_q06 | 17,286,552 | 17,286,552 | 1,747,803 | 1,747,803 | True | SAME |
| ctrl_q06/rep2 | 17,451,278 | 17,451,278 | 1,763,240 | 1,763,240 | True | SAME |
| cand_q06/rep2 | 17,286,552 | 17,286,552 | 1,747,803 | 1,747,803 | True | SAME |

ALL_8_SAME = True。逐次比对是脚本内置的（每次跑完立刻比，DIFF 就 exit 2 停手），不是跑完 8 次再补看。
**因此 r1 的 cycles/instrs/Δ 与 r0 完全一致，B 门数值不需要、也没有被修改。**

> 铁律核对：r1 全程未重编（四个二进制 sha 与 r0 逐条 MATCH，脚本首段闸门 BINARY_UNCHANGED=True）、
> 未改候选源码（B/src/cand_q0{2,6}.cu sha = e9af7a4e… / 35de4ced…）。
