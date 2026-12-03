# A/preflight.md · 步骤 1 预检与新树（命令原文 + 输出原文 + 结论）

时刻：2026-11-24T18:18 ~ 18:20 +08:00（预算 10 min，实际约 2 min）。

文中 RES_DIR / RUN_DIR / OLD_ROOT 依次是：

    RES_DIR  = D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付-审计与验收\T11-20261121\S7-artifact1261124T095634Z-t11-s7-artifact12
    RUN_DIR  = D:\RouteB-work\T11-S7-artifact12-20261124T095634Z-t11-s7-artifact12
    OLD_ROOT = D:\RouteB-work\T11-S7-followup-20261124T071008Z-t11-s7-followup

## 1.1 两个新目录必须全新（G1 / SC1）

命令（powershell）：

    Test-Path -LiteralPath RES_DIR
    Test-Path -LiteralPath RUN_DIR

输出原文：

    RES_EXISTS=False
    RUN_EXISTS=False

结论：两者开工前均不存在 -> 通过 G1，未触发 SC1；未删除、未复用任何既有目录。

## 1.2 建最小树（只复制必要件，不复制旧中间件）

命令（powershell，逐条）：

    New-Item -ItemType Directory -Force -Path RES_DIR\A\candidate , RES_DIR\Auns
    New-Item -ItemType Directory -Force -Path RUN_DIRuild\A0om , RUN_DIRuild\M0om ,
        RUN_DIRuild\A0\softwareios , RUN_DIRuild\M0\softwareios , RUN_DIR\images , RUN_DIR	ools , RUN_DIR\out
    Copy-Item OLD_ROOTuild\A0\softwareiosios.elf  -> RUN_DIRuild\A0\softwareiosios.elf
    Copy-Item OLD_ROOTuild\A0\softwareiosios.bin  -> RUN_DIRuild\A0\softwareiosios.bin
    Copy-Item OLD_ROOTuild\M0\softwareiosios.elf  -> RUN_DIRuild\M0\softwareiosios.elf
    Copy-Item OLD_ROOTuild\M0\softwareiosios.bin  -> RUN_DIRuild\M0\softwareiosios.bin
    Copy-Item OLD_ROOT\preflight -Recurse               -> RUN_DIR\preflight
    Copy-Item OLD_ROOT\images\qNN -Recurse  (N=00..11)   -> RUN_DIR\images\qNN
    Copy-Item OLD_ROOT	ools\{rom12.py,run1.py,norm_console.py} -> RUN_DIR	ools  （三个脚本）

（原命令用 Copy-Item -LiteralPath ... -Destination ...，此处只把同样的路径写扁，未改任何参数。）

输出原文（计数）：

    preflight_items=20   # Vsim + sim.v/sim_config.js/sim_header.h/sim_init.cpp + 6 个 .init + modules/ 8 个 .so
    images_files=84      # 12 题 x 7 个 .init

未复制：旧 build 下的 .o/.d/.map/Makefile 中间件、旧 runs/、旧 B/ chain/ tc/ course/ out/ src/ 一律不进新根。
新根 build/A0、build/M0 只有 software/bios/{bios.elf,bios.bin} 与随后生成的 rom/。

## 1.3 三件套身份（详见 A/identity.md）

命令：

    Get-FileHash -LiteralPath RUN_DIR\preflight\Vsim -Algorithm SHA256
    Get-FileHash -LiteralPath RUN_DIRuild\A0\softwareiosios.bin -Algorithm SHA256
    Get-FileHash -LiteralPath RUN_DIRuild\M0\softwareiosios.bin -Algorithm SHA256

输出原文：

    Vsim   aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf
    A0bin  125210f59af14f930acec3062b48bfde68f949963d0f8c5d964564ef5cab177b size=46132
    M0bin  5aa7a54dcdb66845f60668ebbcc54218fb7d1c0fd7ce344b8f4472fca7d26432 size=46332

结论：三项与 profile §3 逐字符一致 -> 通过，无 BLOCKED(identity)。

## 1.4 环境与单实例前提

命令 / 输出原文：

    (Get-Process -Name Vsim | Measure-Object).Count   -> 0
    wsl.exe -d Ubuntu-24.04 -- echo ok                -> ok

结论：开工时本机无残留 Vsim；WSL Ubuntu-24.04 可用；全程不重新编译（只用既有 riscv64-unknown-elf-nm 读符号定位）。

## 1.5 步骤 2 逐题 ROM 生成（12 题 x 2 成员 = 24 份）

命令（WSL bash，根 RUN_DIR）：

    python3 tools/rom12.py --root RUN_DIR --bid A0 --questions 00,01,02,03,04,05,06,07,08,09,10,11 --out RUN_DIR/build/A0/rom
    python3 tools/rom12.py --root RUN_DIR --bid M0 --questions 00,01,02,03,04,05,06,07,08,09,10,11 --out RUN_DIR/build/M0/rom

逐行实测结果落 A/bind12.csv（24 行）。摘要：

| 成员 | rom_bytes | imm_hits | selfcheck_imm | selfcheck_crc | arch_equal |
|---|---:|---:|---|---|---|
| A0（12 题） | 46132 | 2 | true 全 12 | true 全 12 | false 全 12 |
| M0（12 题） | 46332 | 2 | true 全 12 | true 全 12 | false 全 12 |

- prompt_tokens 全部来自归档 8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703/<NN>/image-manifest.json，未硬编码。
  实测：q00=6 q01=6 q02=4 q03=7 q04=7 q05=7 q06=11 q07=10 q08=9 q09=10 q10=10 q11=7，与 profile §5 逐题一致。
- imm 命中位置：两成员均为 off=[10672,10740]，rd 恰为 {a1,a2}，base_imm=9，session_addr=10024，session_size=1448。
- arch_equal=false 全 24 行：归档 images/qNN/sim_rom.init 是 C0（combo_nano.c）口径的 ROM，与 A0/M0 源码不同；
  profile §5 已说明“同一套冻结题面、不同可执行件”，故 false 属正常，未改归档、未改判据。
- 自校验：selfcheck_imm / selfcheck_crc 24/24 为 true，无 BLOCKED(rom)。

## 1.6 步骤 3 复用审计（q02/q06 四行）

见 A/reuse-audit.csv：四行都打开了原始 run.json + console.norm，逐项核 digest / ROM init SHA / Vsim SHA，
三项全部与冻结口径一致，reuse_ok 全为 true；session/ttft/decode 直接取自原始 run.json（非报告百分比）。
bios 身份用“ROM 逐字节一致”反推（ROM 相对 bios.bin 只改 2 处 imm 与尾 4B CRC），并另在 identity.md 记本轮 bios.bin 实测 SHA。

## 1.7 结论

预检全部通过：目录全新、树最小、三件套 MATCH、24 份 ROM 自校验全绿、4 行复用有原始证据支撑。
未触发 SC1 / SC2 / SC3 / SC6。

