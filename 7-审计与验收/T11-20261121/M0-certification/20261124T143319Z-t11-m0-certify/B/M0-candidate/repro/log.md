# q09 复现日志（从本包入口，全新目录）

    run_id: 20261124T143319Z-t11-m0-certify
    包根:   D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付\7-审计与验收\T11-20261121\M0-certification\20261124T143319Z-t11-m0-certify\B\M0-candidate
    运行目录: D:\RouteB-work\T11-M0-certification-20261124T143319Z-t11-m0-certify\repro\q09（建前不存在）
    执行者: impl-b-candidate（B 包独占 Vsim）

## 0. 结论

| 判据 | 期望 | A0 实测 | M0 实测 | 判定 |
|---|---|---|---|---|
| digest | c66bd521e1df022495e362c47531f645fef881abad5f54cf77b62705a014318e | c66bd521e1df022495e362c47531f645fef881abad5f54cf77b62705a014318e | c66bd521e1df022495e362c47531f645fef881abad5f54cf77b62705a014318e | **一致** |
| session cycles | A0 7,126,919 / M0 6,306,442 | 7126919 | 6306442 | **一致** |
| 步数 | 5 | 5 | 5 | 一致 |
| hidden / logits | 80 / 1,280 | 80 / 1280 | 80 / 1280 | 一致 |
| token | 92 16 15 8 4 | [92,16,15,8,4] | [92,16,15,8,4] | 一致 |
| status | 0 + STUDENT_NATIVE_CPU_COMPLETE | 0 / true | 0 / true | 一致 |

结论：**从包自身入口可独立复现 q09，A0 与 M0 两行全部逐位命中期望值**（未改算法、未重编译、未回退旧构建树）。

## 1. 时间线（UTC，本地 = UTC+8）

| 时刻 (UTC) | 事件 |
|---|---|
| 2026-11-24T15:59:03Z | 第一次尝试开始（错误：`--root .` 用相对路径）；A0 Vsim PID 24279 正常跑完 5 步，但 run1.py 在归一化子进程处取不到 `norm_console.py`，退出 1 |
| 2026-11-24T16:01:30Z | 正式尝试 A0 开始，PID 24377 |
| 2026-11-24T16:01:54Z | A0 结束（wall 21.7s），digest 命中 |
| 2026-11-24T16:01:54Z | M0 开始，PID 24400（严格串行，A0 已退出） |
| 2026-11-24T16:02:16Z | M0 结束（wall 20.7s），digest 命中 |
| 2026-11-24T16:02:16Z | `pgrep -x -c Vsim` = 0 |

第一次尝试的运行目录被**移动**（不是删除）到 `runs/attempt1-badroot/A0-q09`，原样保留可查。

## 2. 实际执行的命令（逐条，WSL bash，cwd = 包根）

```bash
PKG=/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/M0-certification/20261124T143319Z-t11-m0-certify/B/M0-candidate
RUN=/mnt/d/RouteB-work/T11-M0-certification-20261124T143319Z-t11-m0-certify/repro/q09
cd "$PKG"
python3 tools/rom12.py --root "$PKG" --bid A0 --questions 09 --out "$RUN/rom/A0"
python3 tools/rom12.py --root "$PKG" --bid M0 --questions 09 --out "$RUN/rom/M0"
python3 tools/run1.py --root "$PKG" --bid A0 --q 09 --out "$RUN/runs/A0/q09" --rom "$RUN/rom/A0/q09.init" --cap 180
python3 tools/run1.py --root "$PKG" --bid M0 --q 09 --out "$RUN/runs/M0/q09" --rom "$RUN/rom/M0/q09.init" --cap 180
```

## 3. 单实例证据（pgrep）

| 位置 | 值 | 文件 |
|---|---|---|
| 正式尝试之前 | 0 | `runs/A0/q09/pgrep_before.txt` |
| A0 之后 | 0 | `runs/A0/q09/pgrep_after.txt` |
| M0 之前 | 0（A0 已退出，脚本自检通过才启动） | `runs/M0/q09/pgrep_before.txt` |
| M0 之后 | 0 | `runs/M0/q09/pgrep_after.txt` |

PID 只记录自己启动的三个：24279（第一次尝试）、24377（A0）、24400（M0）。结束用 `os.killpg(os.getpgid(pid))`，
只作用于本次 `setsid` 起的进程组；**没有**任何 `pkill` / 全局清理。

## 4. 实际读取的每个路径（B-F1 无静默回退）

包内（全部在 `B/M0-candidate/` 下）：

| 路径 | 用途 |
|---|---|
| bin/A0/bios.bin、bin/A0/bios.elf | ROM 生成左件（A0） |
| bin/M0/bios.bin、bin/M0/bios.elf | ROM 生成左件（M0） |
| bin/Vsim、bin/modules/*.so | 运行时复制进运行目录 |
| bin/sim.v、bin/sim_config.js、bin/sim_header.h、bin/sim_init.cpp | 运行期配置，原样复制 |
| bin/sim_mem*.init、bin/sim_rom.init、bin/sim_sram.init | 运行期种子 |
| images/q09/sim_mem*.init | 覆盖为 q09 的内存映像（sim_mem_2.init 逐题不同） |
| tools/rom12.py、tools/run1.py、tools/norm_console.py | 入口脚本 |

包外（只有两处，均已声明）：

| 路径 | 用途 | 是否数据源 |
|---|---|---|
| `8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703/09/image-manifest.json` | 读 q09 的 prompt_tokens（10） | 是，题面数据源，README §5 / env §3 已声明；rom12.py 的 DEFAULT_ARCH，可 `--arch` 覆盖 |
| `D:\RouteB-work\T11-M0-certification-20261124T143319Z-t11-m0-certify\repro\q09\` | 本次运行的输出目录 | 本轮运行目录 |

**没有读取** `D:\RouteB-work\T11-S7-*` 下任何文件；脚本里也不存在指向 `T11-S7_*` / `T11-S7-*` 的路径。

## 5. 产物 SHA（运行目录内，可复核）

| 文件 | SHA256 |
|---|---|
| runs/A0/q09/console.norm.digest | bef46fea74b989b57d020ff54dff8773cdfd24fea30eeedf713c2f5acb4e1210 |
| runs/M0/q09/console.norm.digest | bef46fea74b989b57d020ff54dff8773cdfd24fea30eeedf713c2f5acb4e1210 |
| runs/A0/q09/run.json | 714793bf3f9388487303459a6e9f1f6d91eeddfee010af540f9acfe4d8dc8320 |
| runs/M0/q09/run.json | b6672dd2d113a66ffa076162e15f51f126e52f56b226da826407cf9006989910 |
| rom/A0/q09.init | 3b7c3f863fc5d88e7930199715b93bcedb897613f4c69c907b6ac4cf3892215f |
| rom/M0/q09.init | 002ade0ca023f590a5e5b563b577d5737234c85300d3f9414759e44c17326750 |

两个 digest 文件内容相同（都是 c66bd521…318e），所以 SHA 相同；ROM 的 `init_sha256` 与包内
`results/bind12.csv` 的 q09 两行**逐位相同**（A0 `3b7c3f86…2215f` / M0 `002ade0c…26750`）。

## 6. 运行中发现的包级问题与处置（只改路径，未改算法）

| 现象 | 原因 | 处置 |
|---|---|---|
| 第一次尝试 run1.py 退出 1（`console.norm.digest` 不存在） | `--root` 传相对路径 `.`，脚本以 `<root>/tools/norm_console.py` 调子进程、而 cwd 在运行目录 | **不改脚本逻辑**；README 与本文明确"`--root` 必须绝对路径"，第二次尝试用绝对路径后全流程通过 |
| 旧 `run1.py` 的 `PF` 指向 `<root>/preflight` | 旧构建树布局 | 改为 `--preflight`，默认 `<root>/bin`；并跳过 `bin/` 下的成员 bios 目录 |
| 旧 `rom12.py` 从 `<root>/build/<bid>/software/bios/` 取 bios | 旧构建树布局 | 改为默认 `<root>/bin/<bid>`，可 `--bios-dir` 覆盖 |
| 旧 `rom12.py` 把 bind 写回 `<root>/out/` | 会污染已冻结的包 | 改写到 `--out` 指定的目录内 |

三处都是**路径参数化**；扫描/改 imm/CRC/自校验/归一化/计时等算法逻辑逐行未动（改动清单见
`../candidate/notes.md`，即 tasks/B-candidate/candidate/notes.md）。
