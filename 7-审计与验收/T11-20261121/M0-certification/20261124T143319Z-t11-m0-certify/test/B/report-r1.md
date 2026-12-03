# B 包 r1 定向复核（只核三件，不重做验收；r0 PASS 仍有效）

被测：manifest round=1 / frozen_at=2026-11-25T00:19:32+08:00 / 51 条 / expanded_bytes=18,868,860。未跑 Vsim，未改包内文件。

## 1. 两个改动文件的实际 SHA vs 新 manifest 登记

| 文件 | 实测 SHA256 | 登记 | match | 字节(old→new) |
|---|---|---|---|---|
| `README.md` | `e2d795bd87b9599543c22a52cd6b5731a72eaebce496a2013d6d0742e6a62759` | 同 | ✅ | 8,396 → 8,978 |
| `env/requirements.md` | `aff11eec9ab152c9103d4742fd452d657f977e3699b529555981dcd2fa9ab03c` | 同 | ✅ | 2,856 → 3,516 |

## 2. 其余 49 条（我自己对照 r0 记录，不用它的 match 数）

- 旧 manifest 已被覆盖（B/ 下只有新 manifest 一份），故用三重一致：(a) 我 r0 00:14 已用旧 manifest 全量复算 51/51 badsha=0；(b) 49 条当前字节与 r0 的 FN_LIST 逐条相同，且新 manifest 的 bytes 也等于当前字节；(c) 49 条 mtime 全部 ≤00:06:26，早于新 manifest 00:19:32 与 r0 复算时刻。
- 结果：mismatch_49 = 0；新 manifest 51 条重算 missing 0 / badsha 0；磁盘 52 件 = 51 + manifest.json 自身（excluded_self）。

## 3. 两处表述

- README L34–L36 已改为「按需：riscv64-unknown-elf-gcc 13.2.0（只用其 riscv64-unknown-elf-nm 读 bios.elf 符号表）」，但接的是「仅当你要重生 q09 以外题目的 ROM 时需要；只跑包内 images/q09/ 的 q09 不需要它」。
- env L13/L16 同口径（「重生 q09 以外任何题目的 ROM 都需要」）。
- 仍不成立：README §3「第 2 步 · 从归档题面重生 q09 的 ROM」调用的 tools/rom12.py 无条件执行 riscv64-unknown-elf-nm -n -S --defined-only bin/<bid>/bios.elf（rom12.py L25–L33、L81），即重生 q09 自身也需要 nm；同一页第 34–35 行与第 54 行自相矛盾。无工具链的机器照 README 走，第 2 步硬失败。
- README §5 第 8 条已补 DEFAULT_ARCH 声明（8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703，只读、不在包内、可用 --arch 覆盖），env §3 的「README §5 第 8 条给出同一条声明」与事实一致 → 该项闭合。

## 4. 判定

files_sha_match=true / mismatch_49=0 / wording_ok=false。唯一未闭项（一句话可修）：把「重生 q09 以外题目的 ROM 才需要 nm」改为「重生任何题目的 ROM（含第 2 步的 q09）都需要 nm；不想装工具链就直接用包内 images/q09/sim_rom.init 作为 --rom」。
