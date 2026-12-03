# A/identity.md · 三件套身份实测

## 实测命令（WSL bash；RUN = /mnt/d/RouteB-work/T11-S7-artifact12-20261124T095634Z-t11-s7-artifact12）

    sha256sum RUN/preflight/Vsim
    sha256sum RUN/build/A0/software/bios/bios.bin ; stat -c %s RUN/build/A0/software/bios/bios.bin
    sha256sum RUN/build/M0/software/bios/bios.bin ; stat -c %s RUN/build/M0/software/bios/bios.bin
    sha256sum RUN/build/<bid>/rom/<q>.init        # 每次运行前逐题核

## 实测值 vs profile §3 冻结值

| 件 | 实测 SHA256 | 字节 | 冻结值 | 结论 |
|---|---|---:|---|---|
| preflight/Vsim | aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf | 11848488 | aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf | MATCH |
| build/A0/software/bios/bios.bin | 125210f59af14f930acec3062b48bfde68f949963d0f8c5d964564ef5cab177b | 46132 | 125210f59af14f930acec3062b48bfde68f949963d0f8c5d964564ef5cab177b（46,132 B） | MATCH |
| build/M0/software/bios/bios.bin | 5aa7a54dcdb66845f60668ebbcc54218fb7d1c0fd7ce344b8f4472fca7d26432 | 46332 | 5aa7a54dcdb66845f60668ebbcc54218fb7d1c0fd7ce344b8f4472fca7d26432（46,332 B） | MATCH |

- 24 个逐题 ROM 的 SHA256 全部落在 A/bind12.csv；每次运行的 sim_rom.init 实测 SHA 与对应行一致（见 A/valid.csv 的 rom_ok 列）。
- bios.elf 一并复制：rom12.py 用 riscv64-unknown-elf-nm 定位 student_mini_native_session 符号范围，两成员 session_addr=10024、size=1448 相同。
- ROM 物理上限 131,072 B：A0 46,132 / M0 46,332，均在内。
- 结论：三件套全部 MATCH，无 BLOCKED(identity)。
