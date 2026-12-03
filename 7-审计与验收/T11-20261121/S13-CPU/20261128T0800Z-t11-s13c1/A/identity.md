# A/identity.md · 身份与来源

本文件是 workroot 的**身份凭证**，四项 SHA 与工具链版本原文全部来自本次实测（原始输出 `A/env.log`）。

| 项 | sha256 | 字节 | 来源 |
|---|---|---:|---|
| 仿真器 `bin/Vsim` | `aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf` | 11848488 | `M0-certification/.../B/M0-candidate/bin/Vsim`（只读引用，未改） |
| 父版 `bin/M0/bios.elf` | `d467e36bf5742f77d4c0e4abc784861425a8679eb540dc416ed10410e4b97108` | 377888 | 同上 `bin/M0/`（封存，未重跑/未重封存） |
| 父版 `bin/M0/bios.bin` | `5aa7a54dcdb66845f60668ebbcc54218fb7d1c0fd7ce344b8f4472fca7d26432` | 46332 | 同上 |
| 父版源 `student_mini_native_nano.c` | `c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0` | 12413 | `build/M0/course/software/` 与 `M0-candidate/source/M0_combined_nano.c` **逐字节相同**（cmp IDENTICAL） |

- 工具链：`riscv64-unknown-elf-gcc (13.2.0-11ubuntu1+12) 13.2.0`（`A/env.log` §gcc 原文）
- 内核/宿主：`Linux LAPTOP-HE7N8DN4 6.18.58.1-microsoft-standard-WSL2 #1 SMP PREEMPT_DYNAMIC Tue Oct 27 00:24:11 UTC 2026 x86_64 x86_64 x86_64 GNU/Linux`
- 单实例：`pgrep -x -c Vsim` = `0`（构建前；每次运行前后另有 `pgrep_before.txt`/`pgrep_after.txt`）
- **git 绑定不可得**：workroot 不是 git 仓库 → `fatal: not a git repository (or any parent up to mount point /mnt)`（E1 记缺口，不以替代值充数）

## 本轮新增（不覆盖任何封存件）

| 成员 | bios.elf | bios.bin | 源 |
|---|---|---|---|
| CTRL | `f070ef4b…3e941`（378,228 B） | `5aa7a54d…26432`（46,332 B，与封存逐字节相同） | `c20ddd35…84c0`（未改） |
| CAND | `ebc7c05f…42a472`（382,784 B） | `c47a4cf5…d3352a0`（47,004 B） | `80542997…ad1d7a` |
