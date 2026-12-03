# B 包修复轮 r2（一句措辞，只改文档）

    round: 2    时间: 2026-11-25T00:25:24+08:00    未启 Vsim

## 为什么改

README §3 **第 2 步就是用 `tools/rom12.py` 重生 q09 自身 ROM**，而 `rom12.py` 第 26 行**无条件**调 `riscv64-unknown-elf-nm`。
r1 那句"仅当重生 q09 以外题目时需要"与同页第 2 步自相矛盾，照做会撞硬错误。

## 先核实参数（防呆）

- `tools/run1.py` **确实有** `--rom`：定义在**第 30 行**（`ap.add_argument('--rom', ...)`）。
- `tools/rom12.py` 第 26 行：`subprocess.run(['riscv64-unknown-elf-nm', '-n', '-S', '--defined-only', elf], ...)`，无条件执行。

## 改法

主线统一为**路线 A**：跑任何一步 rom12.py（含 q09 自身）都需要 nm。
同时把 `run1.py --rom`（第 30 行）作为**退路**写出，并明说"本包不预置任何 ROM，所以这条只是退路，不是默认路径"——不写不存在的参数。

| 文件 | 旧 SHA256 | 新 SHA256 |
|---|---|---|
| README.md | e2d795bd87b9599543c22a52cd6b5731a72eaebce496a2013d6d0742e6a62759 | ae696ad3b93e6f475bf1e3c94029aed5dc8e8040ae380e7e4ec6a5e3ba1fce87 |
| env/requirements.md | aff11eec9ab152c9103d4742fd452d657f977e3699b529555981dcd2fa9ab03c | df0f5088f634ecfccedc36902f050906f89a2357e4d29afff1d8ad4b0618122b |
| manifest.json | round=1 | round=2 / frozen_at=2026-11-25T00:25:24+08:00 |

## 改后原文（可直接 grep）

README：
> **按需**：riscv64-unknown-elf-gcc **13.2.0**（用其 `riscv64-unknown-elf-nm` 读 `bios.elf` 符号表定位 session 范围）——
> **跑任何一步 `tools/rom12.py` 都需要它，包括本页第 2 步重生 q09 自己的 ROM**（`tools/rom12.py` 第 26 行无条件调 nm）。

env L16：
> **按需（不是稳态必需）**：riscv64-unknown-elf-gcc **13.2.0** —— `tools/rom12.py` 无条件调 `riscv64-unknown-elf-nm` 读 `bios.elf` 符号表定位 session 范围（第 26 行）；**跑任何一步 rom12.py 都需要它，包括重生 q09 自身的 ROM**。

## 自检

| 检查 | 结果 |
|---|---|
| 其余 49 条 SHA 与 r1 manifest 逐条相同 | **mismatch = 0** |
| 只改 README / env / manifest（+ 本文件） | 是 |
| 未起 Vsim、未删文件、未提权 | 是 |
| 与 §3 第 2 步无矛盾 | 是（第 2 步明示需要 nm） |
