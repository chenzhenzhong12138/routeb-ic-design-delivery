# S8-A tester 环境与副作用核查（evidence/environment-checks.md）

复核时刻：2026-11-25T20:10–20:35+08:00（WSL/文件时间以 +08 表示）。全部命令为只读或统计，未启动任何仿真。

## 1. 单实例（E4）

| 项 | 值 | 来源 |
|---|---|---|
| 新跑 4 题 pgrep_before / after | 0 / 0（四题各一次） | runs/Q0-q*/pgrep_before.txt、pgrep_after.txt、run.json |
| 新跑 PID | 26756(q00)、26782(q03)、26810(q08)、26836(q09) | run.json / vsim.pid |
| 时间线 | 20:03:11–20:03:29、20:03:30–20:03:56、20:03:58–20:04:37、20:04:39–20:05:01 | A/runlog.csv 实测与 console.log mtime 一致 |
| 区间是否重叠 | 否（相邻间隔 1 s） | 同上 |
| 复核时 `wsl pgrep -x -c Vsim` | 0 | 本次实测 |
| 复用记录 | 全部 2026-11-24，早于本轮开工 2026-11-25T19:55 | 文件 mtime |

注：pgrep 只能证明取样时刻的进程数为 0；无法从日志证明运行期间绝对无并发，但四段区间互不重叠且 PID 不同，与串行一致。

## 2. 硬件零改动（E2）

命令（PowerShell，三个根）：`Get-ChildItem -Recurse -File -Include *.sv,*.v | Where LastWriteTime -gt 2026-11-25T00:00`

结果：student-mini-v1-cpu-gpu、7-审计与验收/T11-20261121、build_root 三处 **均为 0 条**。

sim.v 三处 SHA 全同：

| 位置 | SHA256 |
|---|---|
| 新 build_root/preflight/sim.v | b3681c8512b3c9d1c1703d50c1bce40fae7e076a5e4d714b5a7d1790ba290d14 |
| 旧 workroot runs/Q0-q02/sim.v | 同上 |
| S7-artifact12 workroot/preflight/sim.v | 同上 |

## 3. 未污染交付文档（E5）

| 项 | 值 |
|---|---|
| 仓库根 验收结论.json | 不存在 |
| 7-审计与验收/T11-20261121/INDEX.md | mtime 2026-11-24T16:24:55Z（= 11-25 00:24 +08，早于本轮） |
| 5-技术报告/（含 技术报告.md） | mtime 2026-11-24T16:29:42Z，本轮无写入 |
| 根目录 HTML（工程生产流程全景图.html、成果汇报与考核对照.html） | mtime 2026-11-19，本轮无写入 |

## 4. 证据落位（E6）

S8/20261125T114711Z-t11-s8/ 下：A/ 11 个文件全部为 .md/.csv/.json（无二进制）；test/S8-A/ 为本报告与 evidence/；二进制（Vsim/rom/sim_mem*.init/VCD）全部在 build_root。

旧目录写入检查（各 reuse 运行目录内 mtime 晚于 2026-11-25T19:55 的文件）：Q0-q02、M0-q02、B/Q0-q06-bare、B/M0-q06-bare、S7-followup A/runs/Q0-q02、A/runs/M0-q02、S7-artifact12 A/runs/M0/q00 —— **均为 0 个**。

## 5. 记号

- 时间：Windows 文件时间按 +08 显示；ISO（Z）值为 UTC，换算 +8 h 后与 runlog 一致。
- 无任何仿真、编译、synth/place/route/STA 由 tester 触发。