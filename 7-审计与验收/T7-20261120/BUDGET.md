# 本轮超时预算登记（T7 · q0 RTLSIM baseline 单条）

> 本文件在启动前写定，启动后不再修改；若实际用到预算，按本节阈值判停。

| 项 | 值 |
|---|---|
| 轮次 | T7-20261120 · 任务 2（实跑与验收） |
| 运行对象 | native_nano + image.bin（q0 baseline 单条） |
| 后端 | VORTEX_DRIVER=rtlsim |
| 外层超时 | **5400 s（90 min）**，`timeout --signal=TERM --kill-after=60` |
| 登记时间 | 2026-11-20 17:49 (+08:00)，启动前 |
| 计划输出目录 | WSL `~/t7-q0/out/q0-20261120T1749` |
| 检查点 | 启动后每 2–5 min 看一次 `run.log` 行数与 CPU 占用；日志无增长且进程 CPU≈0 视为挂起，提前判停 |
| 判停方式 | 到 5400 s 由 timeout 发 TERM，60 s 后 KILL；`rc=124` 记为 timed_out |
| 历史参照 | SimX 同二进制 12 题 765.7 s（≈64 s/题）；RTLSIM 无先例，故取 90 min 上限而非常规 2700 s |
| 提前终止条件 | 日志出现不可恢复错误（缺库、设备初始化失败、SIGSEGV）且无后续输出 |

## 成功判据（冻结，运行前写定）

1. 进程 `exit=0`；
2. 日志中 token 序列恰为 `23,52,109,4`；
3. 日志含真实 RTLSIM 目标计数（`PERF: instrs=..., cycles=...`，且非 SimX 口径）。

三条同时成立记 PASS；任一不成立记 FAILED，并记录停在库加载/设备初始化/执行/回读哪一阶段。
