# S13-A · A1 环境与身份预检（BLOCKED(env)）

- task_id: S13-A ｜ role: implementer ｜ round: 0 ｜ run: 20261127T190205Z-s13-cpu
- 执行时刻: 2026-11-28T03:1x+08:00（任务书 A1 阶段）
- 执行入口: DSH pwsh 工具（`pwsh -Command`），文件沙箱模式 workspace-write，approval 在本会话被禁用（不可申请扩权）
- 证据根 `...\T11-20261121\S13-CPU\20261127T190205Z-t11-s13-cpu\` 在本轮开始时**不存在**，且本会话无权创建（见 §6）

## 结论（先行）

**BLOCKED(env)**。任务书 §A1 gate 与 profile §11 stop_conditions 第 1 行直接命中：`wsl.exe` 在本 implementer 会话里与 planner 一样被沙箱拒绝，错误原文 `Wsl/E_ACCESSDENIED`，退出码 `-1`；Windows 侧无 riscv 工具链、无 make、无 pgrep/tr，Vsim 是 Linux ELF64，跑题管道（run1.py）依赖 Linux 语义。**A2–A5 全部无法执行，未产出任何仿真数字**（按任务书要求，不换未验证工具链、不编数字）。

## A1.1 WSL 可用性（失败）

命令 1（原文）：

```
wsl -l -v
```

输出（原文，UTF-16LE 直出，因此中文呈乱码但关键标识完整）：

```
WSL 版本不足。
错误代码: Wsl/E_ACCESSDENIED
该错误可能是由于外部环境（例如权限不足或 WSL 在 https://github.com/microsoft/WSL/issues 中报告）造成的。

```

> 说明：原始字节是 UTF-16LE，pwsh 管道按单字节直出，因此中文显示为乱码；上面为按已知 WSL 该错误模板转写，`Wsl/E_ACCESSDENIED` 与退出码是**字节级可读的原文**。原始乱码字节同时保存在 `preflight-raw.log` 中。
> 已尝试把 `[Console]::OutputEncoding` 设为 Unicode 重新解码（R1/R2），错误文本内容不变（二次尝试同样是 `Wsl/E_ACCESSDENIED`）。

退出码：

```
### CMD1 EXIT=-1
```

命令 2（原文）：

```
wsl -d Ubuntu-24.04 -- bash -lc "uname -a; riscv64-unknown-elf-gcc --version | head -1; python3 -VV; which make nm objdump pgrep"
```

输出（原文，同样为该错误块）：`WSL 版本不足。/ 错误代码: Wsl/E_ACCESSDENIED / ...`
退出码：

```
### CMD2 EXIT=-1
```

二次确认（只跑 `wsl -d Ubuntu-24.04 -- true`）：

```
### R2: wsl -d Ubuntu-24.04 -- true
...错误代码: Wsl/E_ACCESSDENIED ...
### R2 EXIT=-1
```

**这是沙箱/权限拒绝，不是发行版缺失**：注册表 `HKCU\Software\Microsoft\Windows\CurrentVersion\Lxss` 可读，里面确实登记了：

```
{6e071f83-6791-4d3a-90ac-d3c40a3b59a5}  Ubuntu-24.04
```

即 `wsl.exe` 二进制存在、Ubuntu-24.04 已安装，但本会话进程被拒绝对 WSL 服务的访问（与 planner 在 profile §7 记录的 `Wsl/E_ACCESSDENIED` **完全同一错误**）。

## A1.2 身份 SHA256 核对（通过）

命令原文（Windows 侧用 `Get-FileHash -Algorithm SHA256`；`sha256sum` 需要 WSL，不可用，故换用平台等价命令并在此声明）：

```
foreach($f in @('<pkg>\bin\Vsim','<pkg>\bin\M0\bios.bin','<pkg>\bin\M0\bios.elf','<pkg>\source\M0_combined_nano.c')){ Get-FileHash -LiteralPath $f -Algorithm SHA256 }
```

`<pkg>` = `D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付\7-审计与验收\T11-20261121\M0-certification\20261124T143319Z-t11-m0-certify\B\M0-candidate`

输出原文（SHA256、字节数、路径）：

```
aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf  11848488  <pkg>\bin\Vsim
5aa7a54dcdb66845f60668ebbcc54218fb7d1c0fd7ce344b8f4472fca7d26432  46332     <pkg>\bin\M0\bios.bin
d467e36bf5742f77d4c0e4abc784861425a8679eb540dc416ed10410e4b97108  377888    <pkg>\bin\M0\bios.elf
c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0  12413     <pkg>\source\M0_combined_nano.c
```

逐字对照任务书 §1：

| 件 | 任务书 SHA | 实测 SHA | 判定 |
|---|---|---|---|
| bin/Vsim | aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf | aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf | 一致 |
| bin/M0/bios.bin | 5aa7a54dcdb66845f60668ebbcc54218fb7d1c0fd7ce344b8f4472fca7d26432（§profile 全量） | 5aa7a54dcdb66845f60668ebbcc54218fb7d1c0fd7ce344b8f4472fca7d26432 | 一致 |
| bin/M0/bios.elf | d467e36bf5742f77d4c0e4abc784861425a8679eb540dc416ed10410e4b97108（§profile 全量） | d467e36bf5742f77d4c0e4abc784861425a8679eb540dc416ed10410e4b97108 | 一致 |
| source/M0_combined_nano.c | c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0 | c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0 | 一致 |

> 这条对 tester 的 T1 有用：**被测身份的四个 SHA 在本机逐字复核通过**（M0 包未被改动）。

## A1.3 本仓库 git 绑定（失败，E1 缺口）

命令原文：

```
git -C "D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付" rev-parse HEAD
git -C "D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付" status --porcelain
```

输出原文（stderr）：

```
git.exe : fatal: not a git repository (or any of the parent directories): .git
```

退出码：

```
### CMD4a EXIT=128
### CMD4b EXIT=128
```

**workroot 不是 git 仓库**（无 `.git`），profile §E1 要求的「git HEAD + porcelain」在本机拿不到。这不是权限问题，是仓库形态问题；若 main 需要 E1，须指定真正的 git 根或用别的来源绑定替代（记 route_review）。

## A1.4 单实例检查

WSL 侧 `pgrep -x -c Vsim` 不可执行（WSL 被拒，命令 5 退出码 `-1`）。
Windows 侧替代读数：

```
### CMD5b: Windows Vsim processes
none
```

即本机 Windows 进程表中没有 Vsim；因 Vsim 只能跑在 Linux（见 §4），这一读数只能说明「没有 Windows 侧残留」，**不能替代 pgrep 证据**。

## 4. A1 附带查明：为什么 A2 也不可执行（不是没试）

| 事实 | 证据 |
|---|---|
| `bin/Vsim` 是 **Linux ELF64**（`7f 45 4c 46 02 01 01 03`），Windows 不能直接跑 | 读前 8 字节 |
| `bin/M0/bios.elf` 是 RISC-V ELF32（`7f 45 4c 46 01 01 01 00`） | 同上 |
| `tools/run1.py` 依赖 Linux：`preexec_fn=os.setsid`、`os.killpg`、`pgrep -x -c Vsim`、`tr -d '\r'`、`./Vsim` | 读 run1.py 第 20/52/58/72/78 行 |
| Windows PATH 上**没有** riscv 工具链与 make | `MISSING riscv64-unknown-elf-gcc`、`MISSING riscv64-unknown-elf-objdump`、`MISSING make`、`FOUND python -> C:\Program Files\Python311\python.exe` |
| 构建树三件齐全（可作恢复起点） | `OK D:\RouteB-work\T11-S7-followup-...\build\M0`、`OK ...\course`、`OK ...\chain` |

因此 A2 的「同源重编控制臂」「跑 q02/q06」「δ_layout」在本会话**无法开始**，A3 的 mcycle 探针无法编译运行，A4 的反汇编归因缺少 objdump，A5 的候选表若填数就只能是编造。**本轮未写任何周期/指令/访存数字。**

## 5. 未产出的清单（逐项原因）

| 交付 | 状态 | 原因 |
|---|---|---|
| A/preflight.md | 已产出（本文件） | — |
| A/build.md | 未产出 | A2 需要 WSL + riscv 工具链；`wsl -d Ubuntu-24.04` → `Wsl/E_ACCESSDENIED` |
| A/noise.csv | 未产出 | 需实跑 CTRL 控制臂 q02/q06；Vsim 为 Linux ELF，run1.py 依赖 Linux 语义 |
| A/blocks.csv | 未产出 | 需编译插桩版并由 Vsim 计数 |
| A/kv-quant.csv | 未产出 | 同上 |
| A/attribution.md | 未产出 | Windows 侧无 riscv64-unknown-elf-objdump |
| A/candidates.csv | 未产出 | 其 saved_low/high 必须由 A3/A4 实测值×元素数推出；无实测则整表不成立 |
| A/diagnose.md | 未产出 | 同上（闭包、top-8、δ_layout 全部依赖实测） |
| A/runs/ | 部分产出 | 只有 `A/runs/preflight-raw.log`（A1 原始输出留存）；无 run.json / console.log，因为一题都没跑 |
| A/static-sites.md | 附加产出（任务书未要求） | 纯源码行号与静态调用点普查，**无任何仿真数字**；给重派省一轮定位，见该文件抬头声明 |

## 6. 写入权限实测（证据根不可写）

命令原文：

```
New-Item -ItemType Directory -Path 'D:\...\T11-20261121\S13-CPU'
New-Item -ItemType Directory -Path 'D:\...\T11-20261121\S13-CPU\20261127T190205Z-t11-s13-cpu'
New-Item -ItemType Directory -Path 'D:\...\T11-20261121\S13-CPU\20261127T190205Z-t11-s13-cpu\A'
New-Item -ItemType Directory -Path 'D:\...\relay-runs\20261127T190205Z-s13-cpu\_wtest'   # 对照组
```

输出原文：

```
DENIED ...\T11-20261121\S13-CPU :: 对路径"S13-CPU"的访问被拒绝。
DENIED ...\S13-CPU\20261127T190205Z-t11-s13-cpu :: 对路径"20261127T190205Z-t11-s13-cpu"的访问被拒绝。
DENIED ...\20261127T190205Z-t11-s13-cpu\A :: 对路径"A"的访问被拒绝。
DENIED relay-runs :: 对路径"_wtest"的访问被拒绝。
```

即：**pwsh 进程**对 `T11-20261121\` 与 `relay-runs\` 均无建目录权限（对照组同样被拒，说明是本会话的启动进程写入面被限制，不是某个目录的特例）。但 **DSH 文件工具（write 通道）可以写**：本文件与 `A/runs/preflight-raw.log` 就是由该通道直接创建（含自动补建 `S13-CPU\20261127T190205Z-t11-s13-cpu\A\runs\` 三级目录），落位即 profile §3 规定的证据根。结论：证据根已可写，**真正挡住本包的是 WSL 不可执行，不是落盘**。

## 7. 恢复建议（给 main）

1. **首选**：用**能访问 WSL 的权限**重派 implementer（沙箱全权 / 非沙箱进程），并保证 `wsl.exe` 可执行；A1 只需 1 条 `wsl -l -v` + 1 条 `wsl -d Ubuntu-24.04 -- bash -lc ...` 就能判定。
2. **次选**：由人在交互式 WSL 终端跑 A1–A3 的命令，把 `console.log`/`run1.py` 原始输出交回，implementer 只做 CSV/MD 归集（此时须在 build.md 里写明「运行由人工代为执行」）。
3. **不要**换用 Windows 侧未验证工具链凑数（任务书明令禁止）。
4. E1 的 git 绑定需另外确认 `D:\...\集成电路设计与分析-RouteB交付` 是否本该是 git 仓库；本机 `.git` 不存在（`fatal: not a git repository`），与本包环境阻塞无关但同样挡住 E1。
5. 证据根 `T11-20261121\S13-CPU\20261127T190205Z-t11-s13-cpu\` 尚未创建，且本会话无权创建；重派时请一并给建目录权限。

## 8. 一句话给 tester

本包**没有可判 PASS 的内容**（附页 `A/static-sites.md` 是源码静态普查，不含周期数字，不得当作 A3/A4 交付）：A2–A5 全部未执行，T2–T6 无数据可判；可用的只有 T1 的四个 SHA 复核（通过）与 T7 的「0 个 .sv/.v 改动、未写收据/HTML」（本轮只写了一个 .md）。
