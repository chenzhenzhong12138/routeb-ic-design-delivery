# A/identity.md · S14-CPU c1（计时修复）身份与工具链

> 生成时间 2026-11-30T15:2x+08:00。本文件只记录**只读引用与复跑读数**，不冻结任何候选、不声明收益。

## 1 父版身份（只读引用，未改写、未重编）

| 项 | sha256 | bytes | 来源 |
|---|---|---:|---|
| 父版源 `student_mini_native_nano.c` | `8054299774836b01e247a03e80a81ce82c21436d35414147cfc6890444ad1d7a` | 16,141 | `S13-CPU/20261128T0800Z-t11-s13c1/src/candidate/` |
| 父版 `bios.elf` | `ebc7c05fd86595e70ccfe4ce1a8335ee5999294606df3695a00c29165442a472` | 382,784 | `S13-CPU/.../pkg/bin/CAND/` |
| 父版 `bios.bin` | `c47a4cf5d36f5c1f17d4ea4f0718f7d5ff390ec572d93ec14b9c430dfd3352a0` | 47,004 | 同上 |
| 探针 v2 源 `student_mini_native_nano.probe2.c` | 见 `B/bios-sha.csv` | 21,397 | 本包 `E/src/probe/` |

三件 SHA 与 profile §4/§8.4 逐字一致。

## 2 仿真器与运行包

| 项 | 值 |
|---|---|
| `Vsim` sha256 | `aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf`（11,848,488 B） |
| 来源 | `D:/RouteB-work/T11-S13-CPU-20261128T0800Z/offloaded/pkg/bin/`（**只读复制**到 W，未移动原件） |
| 运行器 `run_s13.sh` sha256 | `9ca134e2d9d9e979759f7a3c4740c511f63ef4401ee8ae9026ca3c22e36cc43d`（7,533 B，内容未改） |
| `run1.py`/`rom12.py`/`norm_console.py` | 取自 S13 `pkg/tools/`，未改 |
| 单实例 | 每个成员每题运行前后 `pgrep -x -c Vsim` 记录在 `C/probe/<成员>/<题>/pgrep_{before,after}.txt`，全部为 0 |
| 单次 CAP | 180 s；实测墙钟 q02 约 15 s、q06 约 35 s |

## 3 复跑读数（**新数据，非封存证据**）

| 成员 | 题 | digest | session cycles | TTFT | decode |
|---|---|---|---:|---:|---:|
| PARENT | q02 | `324c7cb8…9f7b0` | 2,689,727 | 1,311,054 | 459481.3333333333 |
| PARENT | q06 | `88953f84…9428c0` | 7,984,561 | 3,096,707 | 488762.5 |
| PROBE2 | q02 | `324c7cb8…9f7b0` | 3,036,238 | 1,306,389 | 441775.6666666667 |
| PROBE2 | q06 | `88953f84…9428c0` | 8,362,675 | 3,139,747 | 478975.4 |

PARENT 的 session/TTFT/decode/insn/ibus/dbus 与 profile §8.4 逐项相同 ⇒ 容器、ROM、Vsim 身份可信，可以拿本轮读数做归因。

## 4 环境

见 `A/env.log`（`riscv64-unknown-elf-gcc --version`、`uname -a`、`pgrep -x -c Vsim` 原文）。

- E1 的 git 绑定本包仍**不可得**（workroot 不是 git 仓库），按 profile §8.2 记缺口，不在本包判定。
