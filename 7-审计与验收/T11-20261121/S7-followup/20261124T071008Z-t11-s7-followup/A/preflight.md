# A/preflight.md · S7F-A 执行环境预检（逐条命令原文 + 输出原文 + 退出码 + 结论）

    时间：2026-11-24T15:23–15:26 +08:00
    宿主：Windows + WSL2（Ubuntu-24.04，root）
    结论：env_preflight = OK

## 显式回答：Wsl/E_ACCESSDENIED 本轮是否复现：**否**（未复现）

上一轮 S7 的闸 3 是 `wsl.exe` 返回 `Wsl/E_ACCESSDENIED`。本轮在同一宿主、同一会话策略下直接调用 `wsl.exe -l -v`
与 `wsl.exe -d Ubuntu-24.04 -u root -- bash -lc ...`，两条都返回 `rc=0` 并给出真实输出（见下），没有出现 E_ACCESSDENIED。
本会话文件策略为 danger-full-access、审批关闭，全程未做任何权限升级动作。

## 1. 新构建根可写（不存在则自建）

命令原文（PowerShell）：

    $WR='D:\RouteB-work\T11-S7-followup-20261124T071008Z-t11-s7-followup'
    if (Test-Path $WR) { 'EXISTS' } else { New-Item -ItemType Directory $WR -Force; Set-Content "$WR\probe.txt" 'ok'; Get-Content "$WR\probe.txt" }

输出原文：

    ok
    CREATED

退出码：0。结论：构建根本轮**由本包新建**（此前不存在），可写，满足「全新目录」要求；未清空复用任何目录。

## 2. WSL 可启动

命令原文：

    wsl.exe -l -v
    echo "rc=$LASTEXITCODE"

输出原文（wsl.exe 的 `-l -v` 走 UTF-16LE，PowerShell 直读会在字符间看到 NUL；逐行还原后是）：

    NAME            STATE           VERSION
    * Ubuntu-24.04  Running         2
    rc=0

退出码：0。结论：WSL 可启动，默认发行版 Ubuntu-24.04、版本 2。

## 3. 交叉编译器与工具

命令原文：

    wsl.exe -d Ubuntu-24.04 -u root -- bash -lc "riscv64-unknown-elf-gcc --version | head -1; riscv64-unknown-elf-nm --version | head -1; riscv64-unknown-elf-objdump --version | head -1; python3 -V; nproc; df -h /mnt/d | tail -1"
    echo "rc=$LASTEXITCODE"

输出原文：

    riscv64-unknown-elf-gcc (13.2.0-11ubuntu1+12) 13.2.0
    GNU nm (2.42-1ubuntu1+6) 2.42
    GNU objdump (2.42-1ubuntu1+6) 2.42
    Python 3.12.3
    10
    D:\             552G  373G  179G  68% /mnt/d
    rc=0

退出码：0。结论：riscv64-unknown-elf-gcc 13.2.0 可调用（与 profile 第 10 节登记一致），nm/objdump 2.42、python3 3.12.3、nproc=10、D: 余量 179 GB（≥5 GB）。

## 4. 归档 Vsim 身份核对

命令原文：

    (Get-FileHash 'D:\RouteB-work\T11-20261121-S4\preflight\Vsim' -Algorithm SHA256).Hash
    (Get-Item 'D:\RouteB-work\T11-20261121-S4\preflight\Vsim').Length

输出原文：

    AAB301BB8BAA56545942C0E9188D1D26712FAE494FBE7C81055D3FAE39F224CF
    11848488

结论：SHA-256 = `aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf`、11,848,488 B，
与 profile 第 3 节登记值逐字符相等。Vsim 只作只读拷贝源，未重建、未替换（未在 WSL 内用 verilator 重建）。

## 5. 必要输入存在性

- 四份源 SHA 见 `A/identity.md`：C0/Q0/A0/M0 四个源与 profile 第 3 节逐字节相等。
- 课程镜像 `8-本轮实验/nano-fixedrom-baseline-1794284177187099883/image`：build4.py 的 IMG 常量已断言存在。
- 12 题 prompt_tokens 真源：**实际位置是每题目录各一份** `CPU-Nano固定ROM-组合冻结12题-.../00..11/image-manifest.json`
  （任务书写的 `/QQ/image-manifest.json` 不存在；profile 第 1 节写的 00..11 才对）。rom12.py 按逐题 manifest 读取，未硬编码。
- 只读拷贝源 `D:/RouteB-work/T11-20261121-S4` 的 chain/ course/ src/ tools/ images/ preflight/ 全部存在并已整份复制到新根（原处零写入）。
