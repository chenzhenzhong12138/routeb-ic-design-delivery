# B/single-instance.md · 单实例串行证据

## 1. 判据与做法

同一时刻只允许一个 `native_nano` / `Vsim`。本轮 8 次运行在**同一把文件锁**内串行执行，每次运行**前后各拍一次**
`ps -eo pid,etimes,args`（带 `date -Is` 时间戳），首尾相接；证据落 `B/ps-snapshots.txt`（8,567 B，18 段快照）。

## 2. 锁

| 项 | 值 |
|---|---|
| 锁文件 | `/mnt/d/RouteB-work/T11-S11-GPU-20261126T082107Z-t11-s11-gpu-rne/gpu.lock`（`exec 9>` + `flock -w 60`） |
| 获取记录 | `experiment_root/logs/b-lock.txt`：`LOCK_ACQUIRED 2026-11-26T17:20:06+08:00 pid=406` |
| 失败行为 | 拿不到锁即 `LOCK_BUSY` 并 `exit 9`（不并发、不排队重试） |
| 说明 | 未复用 S9 工作根里的 `gpu.lock`（S9 只读），锁放在本轮 experiment_root，避免写只读目录 |

## 3. 程序名覆盖（PATS）与如实偏差

```
PATS='rtlsim|vortex|native_nano|s11b_|port1_q[0-9]|port_q[0-9]|attr[0-9]|micro_s11a'
```

覆盖了任务书要求的 `native_nano`、`s11b_*`、`port1_q*`、`port_q*`、`attr*`，另外加了 `rtlsim|vortex|micro_s11a`（A 包与历史同类）。

**偏差（必须写明，不含糊）**：本轮二进制名是 `ctrl_q02` / `cand_q02` / `ctrl_q06` / `cand_q06`，
它们**不被**上述任何一个分支命中（`port1_q[0-9]` 需要字面 `port1_q`）。因此：

- `ps` 快照**抓不到本轮被测进程本身**（快照本来就只在运行前/后拍，运行窗口内才存在），
- 快照里 54 条非 NONE 行**全部是本轮运行器自身**：`bash …/scripts/s11b_run.sh`（由 `s11b_` 命中），
  `pid/etimes` 从 0 递增到 641，与 8 次运行的全程一致；
- 快照里 `native_nano` / `rtlsim` / `vortex` / `port*_q*` / `attr*` 的实例数 = **0**。

结论：**「没有第二个仿真实例」这一点成立**（18 段快照 0 命中）；但「PATS 逐字覆盖本轮被测程序名」**不成立**，
故不能声称正则覆盖完整。下一包若沿用，应把 PATS 改为 `ctrl_q|cand_q|s11b_|native_nano|port1_q`。

## 4. 串行性的定量旁证（不依赖 PATS）

| 项 | 值 |
|---|---|
| 首个运行开始 | `2026-11-26T17:20:07+08:00`（ctrl_q02 `launch.txt`） |
| 末个运行结束 | `2026-11-26T17:30:53+08:00`（cand_q06/rep2 `launch.txt`） |
| 墙钟窗口 | **646 s** |
| 8 次宿主墙钟之和 | 36.74+38.05+36.15+37.17+120.99+121.10+126.38+121.88 = **638.46 s** |
| 差值 | **7.54 s**（含脚本开销/落盘），**< 一次最短运行（36.15 s）的 1/4** |

若存在任何两名实例并发，8 次墙钟之和必然显著大于（或墙钟显著小于）上述窗口；实测两者相差 1.2%，
说明这 8 次运行是**首尾相接地排队跑完的**，没有重叠。

## 5. 时间线（`B/ps-snapshots.txt` 逐段；每段含 `before`/`after` 两次采样）

| 段 | 标签 | 时间 | 快照命中 |
|---|---|---|---|
| 1 | GLOBAL-before-all | 17:20:06 | 仅运行器自身 |
| 2–3 | before/after ctrl_q02 | 17:20:07 → 17:20:44 | 仅运行器自身 |
| 4–5 | before/after cand_q02 | 17:20:45 → 17:21:23 | 仅运行器自身 |
| 6–7 | before/after ctrl_q02/rep2 | 17:21:24 → 17:22:01 | 仅运行器自身 |
| 8–9 | before/after cand_q02/rep2 | 17:22:01 → 17:22:39 | 仅运行器自身 |
| 10–11 | before/after ctrl_q06 | 17:22:39 → 17:24:41 | 仅运行器自身 |
| 12–13 | before/after cand_q06 | 17:24:41 → 17:26:43 | 仅运行器自身 |
| 14–15 | before/after ctrl_q06/rep2 | 17:26:44 → 17:28:50 | 仅运行器自身 |
| 16–17 | before/after cand_q06/rep2 | 17:28:51 → 17:30:53 | 仅运行器自身 |
| 18 | GLOBAL-after-all | 17:30:54 | 仅运行器自身 |

相邻段严格首尾相接（`after:k` 与 `before:k+1` 时间差 0–1 s）。每个运行目录的 `launch.txt` 里也各自带
`ps-before:<tag>` / `ps-after:<tag>` 两段同样的采样，可就地复核而不必依赖本文件。

## 6. 运行顺序（同题相邻，减少漂移）

`ctrl_q02 → cand_q02 → ctrl_q02/rep2 → cand_q02/rep2 → ctrl_q06 → cand_q06 → ctrl_q06/rep2 → cand_q06/rep2`

同题控制/候选**相邻成对**，第 1 轮与第 2 轮同构，便于报告配对 Δ 与重复极差（均为 0，见 `B/gate.md` §3）。
