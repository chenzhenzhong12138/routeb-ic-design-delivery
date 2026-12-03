# S6-B · 实际执行的命令（一字不差，可复跑）

生成: 2026-11-23T20:24+08:00
WSL: Ubuntu-24.04 / root；work_root: /mnt/d/RouteB-work/T11-20261121-S6/b（= D:/RouteB-work/T11-20261121-S6/b）
说明：含中文绝对路径的命令行会被 wsl.exe 的 UTF-16 传参打散，所以全部落成 UTF-8 脚本后 bash <脚本> 执行（与 S6/A 同法）。
脚本本体留在 /mnt/d/RouteB-work/T11-20261121-S6/scripts/（交付树外）。

## 0. 环境探查

    wsl -d Ubuntu-24.04 -u root -- bash /mnt/d/RouteB-work/T11-20261121-S6/scripts/b0_probe.sh

## 1. 两次裸建（C0 = 父版、B0 = V6）

b1_build.sh（首次执行时 C0 建完就被宿主 120 s 超时切断，B0 用 b1_build2.sh 重建）：

    cd /mnt/d/RouteB-work/T11-20261121-S6/b
    python3 tools/s4a_build.py --root /mnt/d/RouteB-work/T11-20261121-S6/b --src 'src/combo_nano.c' --bid C0
    python3 tools/s4a_build.py --root /mnt/d/RouteB-work/T11-20261121-S6/b --src 'src/V6_nano.c'    --bid B0

符号表（每份构建一条命令，与 S6/A/build-commands.md 的 A4 同口径）：

    riscv64-unknown-elf-nm -n -S --defined-only build/<bid>/software/bios/bios.elf
      | awk（只留 type 为 t 或 T 的行，输出 name,0xADDR,0xSIZE）> sym/<bid>.csv

## 2. 填充构建（1 次，预算 3 次）

填充源在本包内生成（不是在 S4 原件上原地改）：src/combo_nano_pad_h92_t40.c，
在 mini_native_scalar_expert 左花括号后插 92 words nop、在最后一条语句 return 0; 之前插 40 words nop。

    cd /mnt/d/RouteB-work/T11-20261121-S6/b
    python3 tools/s4a_build.py --root /mnt/d/RouteB-work/T11-20261121-S6/b --src 'src/combo_nano_pad_h92_t40.c' --bid Cp
    riscv64-unknown-elf-nm -n -S --defined-only build/Cp/software/bios/bios.elf（同 §1 的 awk）> sym/Cp.csv

## 3. P1.4 的指令级核对（只读 objdump，不跑仿真）

    riscv64-unknown-elf-objdump -d --start-address=0x30d8 --stop-address=0x3160 build/Cp/software/bios/bios.elf   # prologue + nop 起点
    riscv64-unknown-elf-objdump -d --start-address=0x30d8 --stop-address=0x30f0 build/C0/software/bios/bios.elf   # 父版 expert 首条指令
    riscv64-unknown-elf-objdump -d --start-address=0x3420 --stop-address=0x3510 build/Cp/software/bios/bios.elf   # tail nop 段与 j 3344

## 4. 没有执行的（防误读）

- 0 次 Vsim：P1 判据不过 → §8-1 SC5，配对运行未启动；B2/B3（逐题 rom、6 次串行运行）一步未做，B/roms/ 目录不存在。
- 没有 synth / place / route / STA，没有改 .sv/.v，没有改 T，没有改 tools/*。
- 没有在交付树内构建：S6/B/ 下只有 CSV/MD/JSON + 三份 out/build_*.json 副本 + 填充源码副本 + 本说明。
