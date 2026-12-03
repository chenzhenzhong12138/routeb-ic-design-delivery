# B/single-instance.md · 串行单实例与 PATS 覆盖

## 1. 互斥锁

- 锁文件：`D:\RouteB-work\T11-S12-GPU-20261127T075018Z-t11-s12-gpu-attention\gpu.lock`（与 A 轮同一把锁，跨包串行）
- 取锁原文（logs/b/gpu-lock.txt）：`LOCK_ACQUIRED 2026-11-27T17:10:21+08:00 pid=511`
- 全部 8 次运行在**同一把 flock 内**顺序执行：s12b_run.sh 先 `exec 9>gpu.lock; flock -w 300 9`，之后才逐臂启动，结束时才释放。

## 2. 串行时间线（launch.txt 原文，B/raw/serial-timeline.txt 同步留档）

| 臂 | start | end | rc |
|---|---|---|---|
| ctrl_q02 | 17:10:22 | 17:11:00 | 0 |
| cand_q02 | 17:11:01 | 17:11:38 | 0 |
| ctrl_q02/rep2 | 17:11:39 | 17:12:17 | 0 |
| cand_q02/rep2 | 17:12:18 | 17:12:56 | 0 |
| ctrl_q06 | 17:12:57 | 17:15:02 | 0 |
| cand_q06 | 17:15:03 | 17:17:03 | 0 |
| ctrl_q06/rep2 | 17:17:03 | 17:19:10 | 0 |
| cand_q06/rep2 | 17:19:11 | 17:21:11 | 0 |

相邻两臂的 end 与下一臂 start 首尾相接（间隔 ≤1 s），无重叠区间 ⇒ 任何时刻最多一个仿真实例。全局快照 B/ps-snapshots.txt 的 `B-GLOBAL-before-all`(17:10:21) 与 `B-GLOBAL-after-all`(17:21:12) 也只命中本轮脚本自身。

## 3. PATS 覆盖

运行脚本里的 PATS（B/scripts/s12b_run.sh）：

    rtlsim|vortex|native_nano|Vsim|port1_q[0-9]|cucc|micro_s12|probe_s12|cand_q[0-9]|cand_s12|ctrl_q[0-9]|ctrl_s12|s12a_|s12b_

逐项对应本轮实际程序名：

| PATS 片段 | 命中对象 |
|---|---|
| `ctrl_s12` | ctrl_s12_q02 / ctrl_s12_q06（本轮控制臂运行件） |
| `cand_s12` | cand_s12_q02 / cand_s12_q06（本轮候选臂运行件） |
| `cand_q[0-9]` | 同上的旧名形式（cand_q02_s12 等） |
| `s12b_` | s12b_all.sh / s12b_build.sh / s12b_run.sh / s12b_identity.sh / s12b_postrun.sh / s12b_timeline.sh / s12b_version.sh |
| `rtlsim|vortex|native_nano|Vsim|cucc` | 设备侧库与工具链（S11 PATS 漏掉 ctrl_q/cand_q 的坑已修） |

首尾采样落在每臂 `launch.txt`（`=== ps-before:<arm> ===` / `=== ps-after:<arm> ===`），全局快照落在 `ps-snapshots.txt`；两处合计 20 次采样，命中集只有本轮脚本与设备进程，未见任何旧名字程序。

## 4. E7：运行窗口内实际加载的设备库

四次首条设备运行（每臂第一次）在 etimes=1 时抓 /proc/<pid>/maps，8 次运行全部 `MAPS_HIT`（含两次重复）：

    ctrl_q02  17:10:23 pid=533   ... /9-GPU复现/rtlsim-optimization/librtlsim.so
    cand_q02  17:11:02 pid=621   ... 同上
    ctrl_q06  17:12:58 pid=902   ... 同上
    cand_q06  17:15:04 pid=985   ... 同上

原件：B/runs/<arm>/maps-window.txt（含 /proc/<pid>/cmdline、ps 行、librtlsim/libvortex-rtlsim/ramulator/pocl/libCHIP/libOpenCL 的映射段）。

## 5. R1 修复轮重跑（B/runs-r1/，2026-11-27T17:35:59–17:46:51）

同一把锁、同一 PATS、同一环境；仅输出根改为 `runs-r1/`，且对运行时写出的 ramulator.stats.log 改为只读（R-B1）。

| 臂 | start | end | stats 字节 | rc |
|---|---|---|---|---|
| ctrl_q02 | 17:36:00 | 17:36:37 | 2,011 | 0 |
| cand_q02 | 17:36:39 | 17:37:17 | 2,016 | 0 |
| ctrl_q02/rep2 | 17:37:18 | 17:37:55 | 2,011 | 0 |
| cand_q02/rep2 | 17:37:57 | 17:38:33 | 2,016 | 0 |
| ctrl_q06 | 17:38:34 | 17:40:36 | 2,033 | 0 |
| cand_q06 | 17:40:38 | 17:42:38 | 2,030 | 0 |
| ctrl_q06/rep2 | 17:42:39 | 17:44:52 | 2,033 | 0 |
| cand_q06/rep2 | 17:44:53 | 17:46:50 | 2,030 | 0 |

- 取锁原文：`LOCK_ACQUIRED 2026-11-27T17:35:59+08:00 pid=319`（logs/b/gpu-lock-r1.txt）。
- 相邻臂 end/start 首尾相接（≤2 s 间隔），无重叠；全局快照 `ps-snapshots-r1.txt` 的 before(17:35:59)/after(17:46:51) 只命中本轮脚本。
- 8 腿 /proc maps 全部 `MAPS_HIT`（B/runs-r1/*/maps-window.txt）；每腿 ramulator.stats.log 为运行时原件（2,011–2,033 B，非占位符），`ramulator-stats-missing.txt` 0 条。
- r0 的 B/runs/ 未被触碰：mtime 仍为 17:10–17:11（B/raw/serial-timeline-r1.txt 末尾）。

## 6. 体积

B/ 证据合计 77 个文件、330,585 字节（0.32 MiB），见 B/raw/serial-timeline.txt 末尾与 B/sha-manifest.json，远低于 E4 的 200 MiB 上限。
