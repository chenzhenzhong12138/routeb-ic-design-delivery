# B/build-probe.md · 探针 v2 构建记录

## 1 工作区（**非证据**，全部留在 W，不进交付树）

| 项 | 路径 |
|---|---|
| W | `D:/RouteB-work/T11-S14-CPU-20261130T070000Z` |
| 构建树 | `W/c1/build/M0`（`robocopy /E /MT:16` 自 `D:/RouteB-work/T11-S13-CPU-20261128T0800Z/build/M0` 整树复制，rc=1 即成功） |
| 运行包 | `W/c1/pkg`（S13 交付树 `pkg` 的 `bin/{CAND},tools/` + `offloaded/pkg/{bin,images}` 复制；**复制不移动**） |
| 运行输出 | `W/c1/runs/{PARENT,PROBE2}`、`W/c1/runs/*/runs/*/q0{2,6}`（含 `console.raw`、`sim.v`、`Vsim`、`sim_mem*.init` 等重资产） |

## 2 换根（唯一被改的构建入口）

`W/c1/build/M0/software/include/generated/variables.mak` 的 `BUILDINC_DIRECTORY` 行：

- 改前：`/mnt/d/RouteB-work/T11-S13-CPU-20261128T0800Z/build/M0/software/include`
- 改后：`/mnt/d/RouteB-work/T11-S14-CPU-20261130T070000Z/c1/build/M0/software/include`
- 判据：该文件内旧根命中数 = **0**

## 3 编译命令（逐字，WSL Ubuntu-24.04）

```
cd /mnt/d/RouteB-work/T11-S14-CPU-20261130T070000Z/c1/build/M0/software/bios
export COURSE_ROOT=/mnt/d/RouteB-work/T11-S14-CPU-20261130T070000Z/c1/build/M0/course
mv student_mini_native_nano.o /mnt/d/RouteB-work/T11-S14-CPU-20261130T070000Z/c1/keep/nano.parent.o   # 只为强制该对象重编
make
```

未跑 `make clean`（其余 19 个对象复用）。`make` 返回码 **0**，尾部 `memusage` 原文：

```
ROM usage: 47.52KiB 	(37.12%)
RAM usage: 2.70KiB 	(33.69%)
```

工具链：`riscv64-unknown-elf-gcc (13.2.0-11ubuntu1+12) 13.2.0`。

## 4 产物与体积对比

| 成员 | bios.elf bytes | bios.bin bytes | `.text` bytes（`riscv64-unknown-elf-size`） |
|---|---:|---:|---:|
| PARENT（S13 冻结二进制） | 382,784 | 47,004 | 46,604 |
| PROBE2（本次探针） | 391,428 | 48,796 | 48,388 |

探针把 `.text` 增大了 **1,784 B**（+3.8%），`bios.bin` 增大 1,792 B。

## 5 与父版源的差异

`E/src/probe/probe.diff`：**只有** `pr_*` 计时语句、`#include <stdio.h>` 与末尾一次性打印；
`bf/rounded/clamp/rne_float/rne_div/rne15/quantize` 的算术体、`matmul`/`matmul_q` 的累加与 `rounded` 调用、
`norm` 的 `sum/16.0f+1e-6`、牛顿式 `0.5f*(root+target/root)`、权重表、`rope`、`attention`、`expert`、`generate`
的全部数值语句逐字未改。逐点说明见 `D/notes.md`。

## 6 单实例记录

每次 Vsim 运行前后 `pgrep -x -c Vsim` 均写入运行目录 `pgrep_before.txt`/`pgrep_after.txt`，
取值全部为 **0**（见 `C/probe/*/*/pgrep_*.txt`）。本包独占本时段仿真名额，未与其它包并发。
