# 外部依赖（不随包提供）

本包只带**结果二进制**与**入口脚本**；下面这些环境必须由复现者自己准备。缺任一项，20 分钟路径就走不通。

## 1. 运行期必需

| 依赖 | 版本 / 身份 | 为什么需要 | 准备方式 |
|---|---|---|---|
| WSL2 + Ubuntu-24.04 | 内核任意，发行版 Ubuntu 24.04 LTS | 包内 `bin/Vsim` 是 Linux x86-64 ELF；Windows 原生不能直接跑 | `wsl --install -d Ubuntu-24.04`；确认 `wsl -e uname -a` 可用 |
| python3 | ≥ 3.10（仅标准库：argparse/hashlib/zlib/subprocess/re） | 跑 `tools/*.py` | Ubuntu 自带；用 `python3 -V` 记录实际版本 |
| procps（`pgrep`） | 任意（Ubuntu 自带） | `run1.py` 的 Vsim 单实例自检 | `sudo apt install procps` |
| 归档 Vsim | SHA256 `aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf`，11,848,488 B，8 个 `modules/*.so` | 唯一仿真器；**已随包提供**，不需要另找 | 包内 `bin/Vsim`；用 `sha256sum` 核对 |
| riscv64-unknown-elf-gcc（**按需**） | 13.2.0，只用 `riscv64-unknown-elf-nm` | **跑任何一步 `tools/rom12.py`（含重生 q09 自身 ROM）时**读 `bios.elf` 定位 session 范围（rom12.py 第 26 行无条件调 nm） | 官方 xPack 13.2.0 或 `apt install gcc-riscv64-unknown-elf`（版本自行核对） |
| 磁盘 | 运行目录每题约 14 MB（含 Vsim 与内存映像的副本） | 运行目录自带一份仿真器 | 任意本地盘；**不要放在网络盘** |

**按需（不是稳态必需）**：riscv64-unknown-elf-gcc **13.2.0** —— `tools/rom12.py` 无条件调 `riscv64-unknown-elf-nm` 读 `bios.elf` 符号表定位 session 范围（第 26 行）；**跑任何一步 rom12.py 都需要它，包括重生 q09 自身的 ROM**。
若已有别处生成好的 `<题号>.init`，可用 `tools/run1.py` 的 `--rom <路径>`（该参数定义在第 30 行）跳过 rom12.py；本包不预置 ROM。
Verilator、LiteX、pip 包：稳态复现一个都不用。

## 2. 仅"重新构建 bios"时必需（不随包、本包不复现）

| 依赖 | 版本 / 身份 | 说明 |
|---|---|---|
| `riscv64-unknown-elf-gcc` | 13.2.0 | 生成 `bios.bin/bios.elf`；本包只复制既有产物，不重编译 |
| LiteX（python 包） | 归档环境 `/usr/local/lib/python3.12/dist-packages/litex` | `build4.py` 通过 `variables.mak` 引用；不随包 |
| 完整源树 | `chain/`（bios 骨架）、`course/`（课程工程）、`src/pristine_operator.c`、`tools/{s3_one.py,gen_init.py}` | `build4.py` 的输入，**本包不含**；缺则脚本以明确信息退出 |
| 题面基线 image | 归档 `8-本轮实验/nano-fixedrom-baseline-1794284177187099883/image` | 必须用 `--image` 显式传入，脚本不再内置默认值（避免静默回退旧构建树） |

## 3. 数据源（唯一允许的硬编码路径）

12 题 prompt_tokens 的真源是归档题面：

`D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付\8-本轮实验\CPU-Nano固定ROM-组合冻结12题-1794286018612642703\<qq>\image-manifest.json`

`rom12.py` 把它作为模块级常量 `DEFAULT_ARCH`（可用 `--arch` 覆盖），这是本包**唯一**的硬编码绝对路径。
理由：这 12 题的题面本身是数据源，不随包分发（约 10 MB 级、且属归档证据，重分发会破坏证据唯一性）。
README §5 第 8 条给出同一条声明，两侧口径一致：只读、不在包内、可用 `--arch` 覆盖、没有它无法重生其它题目的 ROM。

## 4. 版本的记录方式

复现者应在自己的日志里记录：`uname -a`、`python3 -V`、`sha256sum bin/Vsim`。
本包的 q09 复现记录在 `repro/log.md`，含 PID、`pgrep` 前后计数与起止时间。
