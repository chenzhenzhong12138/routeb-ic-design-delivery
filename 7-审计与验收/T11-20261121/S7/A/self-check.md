# S7-A · self-check（环境阻塞实录 + 已完成/未完成清单）

    status: **BLOCKED(env)**   as_of 2026-11-23T22:05+08:00
    一句话: 本会话被两条环境闸门同时挡住——①交付树外（D:/RouteB-work）与交付树内子进程的写操作都被拒，只有 DSH 写工具能落盘；②WSL 发行版无法启动（Wsl/E_ACCESSDENIED）。因此 A3–A5（裸建、符号/反汇编、逐题 ROM、q02 冒烟）**一次都没能做**，这不是构建失败，也不是身份失败。

## 1. 证据（命令 + 实际输出，均在本机复跑过）

### 1.1 构建根不可写

```powershell
New-Item -ItemType Directory -Force -Path 'D:\RouteB-work\T11-20261121-S7'
# → New-Item : 对路径"T11-20261121-S7"的访问被拒绝。
#   + CategoryInfo : PermissionDenied ... UnauthorizedAccessException
#   （D:\RouteB-work 本身存在且可读：T11-20261121-S2/S3/S4/S6 四个目录可列）
Set-Content -Path 'D:\RouteB-work\T11-20261121-S7\probe.txt' -Value 'ok'
# → 未能找到路径"…\T11-20261121-S7\probe.txt"的一部分（目录建不出来）
```

### 1.2 交付树内的子进程写也被拒（只有 DSH 写工具能落盘）

```powershell
New-Item -ItemType Directory -Force -Path '…\T11-20261121\S7\A\src'
# → New-Item : 对路径"src"的访问被拒绝。 (UnauthorizedAccessException)
python _identity_check.py     # 该脚本最后一步 os.makedirs(A/src/patches)
# → PermissionError: [WinError 5] 拒绝访问: '…\S7\A\src'
#   （同一脚本写 %TEMP% 全部成功；A/ 下的文件全部由 DSH write 工具写入）
```
可写区只有：交付树（DSH 写工具层）与 `%TEMP%\dsh-*`（子进程可写）。

### 1.3 WSL 不可用（编译器与仿真器都在里面）

```powershell
wsl.exe --version
# → WSL 版本: 3.0.5.0 / 内核 6.18.58.1-1 ...（静态子命令正常）
wsl.exe -l -v
# → 命令行参数无效。 Wsl/E_ACCESSDENIED
wsl.exe -d Ubuntu-24.04 -- echo hi
# → 命令行参数无效。 Wsl/E_ACCESSDENIED
Get-Service LxssManager,WslService
# → WslService Running
HKCU:\Software\Microsoft\Windows\CurrentVersion\Lxss
# → {6e071f83-…} Ubuntu-24.04  BasePath D:\WSL\Ubuntu（ext4.vhdx 33.8 GB，可读）
```
即：发行版已注册、服务在跑、vhdx 可读，但**受限令牌下启动发行版被 WSL 拒绝**（E_ACCESSDENIED），与 distro 是否存在无关。

### 1.4 Windows 侧没有替代工具链

```powershell
(Get-Command riscv64-unknown-elf-gcc).Source  # 空
(Get-Command make).Source                     # 空
(Get-Command patch).Source                    # 空
(Get-Command git).Source                      # D:\downlaod\Git\cmd\git.exe
(Get-Command python).Source                   # C:\Program Files\Python311\python.exe
```

### 1.5 归档 Vsim 是 Linux ELF，Windows 不能直接跑

```
D:/RouteB-work/T11-20261121-S4/preflight/Vsim 首 20 字节：
7f 45 4c 46 02 01 01 03 00 00 00 00 00 00 00 00 03 00 3e 00
→ ELF64 / OSABI=3(Linux) / e_machine=0x3e(x86-64)
```

⇒ 即使把 build_root 改到 `%TEMP%`（可写），仍缺 riscv 交叉编译器与可执行的 Vsim；**构建链与仿真链同时缺失**，
任何「换个路径再试一次」的绕法都不成立。按任务书 §A3「仍失败 → BLOCKED(env)」与 profile §9 S7-SC6 收口。

## 2. 已完成（本轮真实产出，可复核）

| 步骤 | 内容 | 状态 | 证据 |
|---|---|---|---|
| A1 | 三个源 SHA + Vsim SHA 逐字节核对 | **PASS** | identity.md §1、src/sha256.txt |
| A1 | 两条父链用 patch 语义从 combo 复现（Q0、A0 逐字节相同） | **PASS** | identity.md §2；规整 patch 在 src/patches/ |
| A2 | M0 = V5 + T10 两 hunk 构造 | **文本层 PASS** | merge.md §1、src/combined_nano.c |
| A2 | 双差判据（dM/dQ 反打回逐字节相同） | **PASS** | merge.md §2 |
| A3 | 四组裸建（C0/Q0/A0/M0） | **NOT_RUN** | 本文件 §1 |
| A4 | nm/objdump 取证、逐题 ROM 绑定 | **NOT_RUN** | 同上 |
| A5 | q02 冒烟 ×4、归一化、digest 比对 | **NOT_RUN** | 同上 |

## 3. 顺带记下的工具坑（对能跑 WSL 的会话有用）

1. 本机 git 默认 `core.autocrlf=true`：`git apply` 稳定写出 CRLF，导致「内容逐行相同、字节不同」的假失败。首轮 Q0/A0 复现即因此判 false（11,887 B 的正确内容被写成 12,141 B）。加 `-c core.autocrlf=false -c core.eol=lf` 后两条都逐字节相同。WSL 内 `patch(1)` 不受影响。
2. 中文路径经 pwsh `-Command` 传参会被按 GBK 复编码（无 BOM 的 .ps1 同样），路径会变成乱码 → `Get-FileHash` 报「文件名、目录名或卷标语法不正确」。用 Python（UTF-8）或带 BOM 的 .ps1 可避免。
3. `git diff --no-index` 的头部会带上 `a/<路径>`，做「反打回」判据前必须把头部改写成 `a/nano.c`，否则 `-p1` 落错文件。

## 4. 解封需要什么（给 planner 的两条路）

1. **换执行环境**：把本包派到「能写 D:\RouteB-work\T11-20261121-S7 且能启动 WSL Ubuntu-24.04」的会话（或把 build_root 指向会话可写目录 + 会话为完全权限）。A/build-commands.md 已把 A3–A5 的命令写成可逐条照抄的形式，解封后剩余工作量约 15–20 分钟。
2. **改口径**：若不允许换环境，A 包无法产出四组裸建与冒烟，B 包（依赖 A 的符号表）同样无法开工——此时应按 profile §9 收口为 BLOCKED(env)，不要用 S4/T10 的旧数字顶替（违反 profile §3.4 与 §5-5）。

## 5. 未触碰的既有证据

S4/T10/S6 的既有产物本轮**只读引用**（SHA 对照），未重跑、未重封存；8-本轮实验 未扫描、未写入；未改 .sv/.v；未跑 synth/place/route/STA；未在交付树内落任何构建产物。

---

## 6. r1 解封闸（2026-11-23 22:26，**审批被拒 → 未执行**）

planner 在 dispatch.json round=1 里给了 `sandbox_permissions: danger-full-access` 的一次性授权，本轮据此带
`sandbox_permissions="danger-full-access"` + 授权原文 justification 发起进场闸（check_1 建 build_root 并写 _probe.txt、check_2 WSL 取 gcc 版本）。
**运行时直接拒绝了升级**，命令一个字都没执行。原样输出：

@@FS@@
Error: code run failed (exception): ToolCallError: the user rejected escalating this command to "danger-full-access";
it stays denied, so stop and explain instead of working around it
    at bindingFailure (file:///C:/Users/czz/AppData/Local/Programs/DeepSeek%20Harness/resources/app.asar/dsh/node_modules/@deepseek-ai/dsh-ptc-runtime-node/lib/process.js:1074:22)
    at Object.value [.pwsh] (process.js:1102:12)
    ...
File sandbox: workspace-write; enforcement: partial.
@@FS@@

判定：`approval_unavailable`（不是 A3–A5 的实现失败，也不是 WSL 的 E_ACCESSDENIED —— 闸门根本没跑到）。
按 implement-r1.md §1「两条任一失败 → 立即停」与 dispatch.json `on_return.approval_unavailable`（不得重试、不得新建 agent、不得换路径、不得装 Windows 版工具链、不得用 S4/T10 旧数字顶替）：
**本轮在此收口，未做任何一次构建、任何一次运行、任何一次写 build_root。**

- 重试次数：0（拒绝后未再发起第二次升级，也未换 build_root / 换工具链）
- 写白名单使用情况：只用了 `S7/A/**`（本文件 §6/§7 与 manifest 的补写）；`D:\RouteB-work\T11-20261121-S7` **未被创建**
- 结论：A3/A4/A5 仍然全部 NOT_RUN；A1/A2 的结论未被改动（本轮只重读了 `src/combined_nano.c` 的 SHA = `c20ddd35…284c0`，与 r0 一致）

**解封的唯一途径**：会话层把本 runtime（impl-a）的执行权限切到完全权限（danger-full-access）后重新派 r1'，
或由 main 在其自身权限下执行 `A/build-commands.md` 的 A3–A5。缺权限时任何「换路径/换工具链」的绕法都会破坏「同一工具链 + 同一归档 Vsim」的可比性，不得采用。

## 7. 受保护文件 SHA（本轮零写入的机械证据，2026-11-23 22:26 只读计算）

| 文件 | SHA-256 |
|---|---|
| `7-审计与验收/T11-20261121/S4/A/pin/bare.csv` | `945fcf717cd19fa3dd94160b8fa8b2ed161fcce5cf146b45e3ac831267f13528` |
| `7-审计与验收/T11-20261121/S4/C/per-question.csv` | `8bec4aaae53b7cc21975d0f9a827992c29f020c54d27c6d64e8dc97fb307e7cf` |
| `7-审计与验收/T11-20261121/S6/S6-HANDOFF.md` | `08c23c9bd7557708e5975e6ea013b7dd348c3d89e0147cb8e31bf4a148a92473` |
| `7-审计与验收/T10-20261121/FINAL-TABLE.md` | `6e9e748cf16fff493eeb95b10b7227f97feb1327d614b7b86d0f651776453e86` |
| `7-审计与验收/T11-20261121/S4/A/pin/build-deliverable.md` | `1853df60db2b739c7ea692a149e01945d5856088088898dd1c60cfa46efc6200` |
| （对照）`S7/A/src/combined_nano.c` | `c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0` |

本轮未启动任何 Vsim（`pgrep -x -c Vsim` 无从谈起，因运行目录根本没建），未触碰 .sv/.v，未跑 synth/place/route/STA，未删任何文件。

