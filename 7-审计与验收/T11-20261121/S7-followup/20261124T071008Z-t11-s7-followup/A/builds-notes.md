# A/builds-notes.md · A/metrics 字段口径说明（r1 补记，不改任何数值）

## init_sha256 指的是哪一份 sim_rom.init

`A/builds.csv` 里的 `init_sha256` 是**构建默认产出的** `build/<bid>/sim_rom.init`，也就是该次构建当时就生成的那一份
（由 `tools/gen_init.py` 从 `bios.bin` 直接展开，prompt_tokens 还是默认的 9）。它证明的是「这个构建的 ROM 展开稳定」，
**不是**某一道题的运行用 ROM。

**逐题 ROM 的 SHA 不在 builds.csv 里**，在 `A/bind.csv`：列 `init_sha256` / `crc32` / `imm_offsets` / `rom_bytes` 逐题一行，
由 `tools/rom12.py` 落盘即自校验（回读后重扫 imm、重算 CRC32）。

两处都已被 tester 复算一致（r0 report A-F3 的 8/8 字段相等、A-F4 的 8/8 CRC 与 imm 命中）。

## 为什么不改名、不重算

- 保留 `init_sha256` 这个字段名，是为了与 S4 的 `builds.csv` 口径对齐（同一列在同一位置表示同一件事），
  避免下游脚本按旧列名读取时错位。
- 也为了避免「为了改名而重算哈希」——那会把已冻结、已被 tester 逐条复算过的 54 条 frozen_evidence 打破，
  属于本轮（只允许文档与账务变动）不授权的动作。

## 读表时请这样用

| 想知道 | 看哪 |
|---|---|
| 这个构建的 ROM 展开是否稳定 | `builds.csv` 的 `init_sha256` |
| 这道题实际烧进 Vsim 的 ROM 是什么 | `bind.csv` 的 `init_sha256` / `crc32` |
| ROM 与归档是否逐字节相同 | `bind.csv` 的 `arch_equal` |
| 构建时清掉了哪些 .o/.d | `od-removed.csv` |
