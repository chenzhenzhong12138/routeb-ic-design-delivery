# build.md · C14 四臂构建（s14c2）

> 全部在 WSL Ubuntu-24.04 内执行；构建树 `W/c2/build/M0`（由 `W/c1/build/M0` 复制并换根一次）。
> 父版**不重编**：PARENT 直接复制 S13 冻结二进制。四臂同源同构建树，只有 `course/software/student_mini_native_nano.c` 不同。

## 1 宿主与工具链（实跑原文）

```
riscv64-unknown-elf-gcc (13.2.0-11ubuntu1+12) 13.2.0
Copyright (C) 2023 Free Software Foundation, Inc.
内核 6.18.58.1-microsoft-standard-WSL2
Ubuntu 24.04.5 LTS
```

Vsim：`aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf`（11,848,488 B，WSL ELF64）

## 2 构建命令（逐字）

```bash
# 换根（c1 → c2，只改一行）：W/c2/build/M0/software/bios/variables.mak 的 BUILDINC_DIRECTORY
C=/mnt/d/RouteB-work/T11-S14-CPU-20261130T070000Z/c2
ROOT=$C/build/M0
cd "$ROOT/software/bios"
export COURSE_ROOT="$ROOT/course"
cp -f <该臂源> "$ROOT/course/software/student_mini_native_nano.c"
[ -f student_mini_native_nano.o ] && mv -f student_mini_native_nano.o "$C/keep/nano-<ARM>.o"   # 不删除，只移动
make                      # 入口：software/bios/Makefile（未改）
cp -f bios.elf bios.bin "$C/arms/<ARM>/"
```

脚本原文：`B14/build_arm.sh.txt`（与 `W/c2/scripts/build_arm.sh` 同一份）；PAD 的源生成器：`src/pad/genpad.py`。

## 3 各臂来源

| 臂 | 源 | 源 sha256 | 说明 |
|---|---|---|---|
| PARENT | S13 冻结 `bios.elf`/`bios.bin` | 父版源 `8054299774836b01e247a03e80a81ce82c21436d35414147cfc6890444ad1d7a` | **复制，不重编** |
| CAND | `src/candidate14/student_mini_native_nano.c` | `8efdc9cc102a649f0a804f359ded410dd9205015515b39acb9e0ec81b1d66e56` | H1 + H2（2 个 hunk，见 `candidate.diff`，45 行） |
| ABL | `src/abl_h1/student_mini_native_nano.c` | `d34768704c33ecc1bdb3830b38c42fdfdc55ba4ea87df035735ae5a72202f5f6` | 只含 H1（1 个 hunk，`abl.diff` 35 行） |
| PAD | `src/pad/student_mini_native_nano.pad.c` | `65b82a6008d3d748dcc30b3192b73311c4e5893d1dc9e7d865e0d7a4995e83bb` | 父版源 + 永不执行的 `pad_never`（`genpad.py` 生成） |

## 4 二进制身份与段大小（`riscv64-unknown-elf-size -A` / `sha256sum`）

见 `B14/bios-sha.csv`。摘要：

| 臂 | bios.elf sha256 | elf B | bios.bin sha256 | bin B | .text | .rodata |
|---|---|---|---:|---|---:|---:|---:|
| PARENT | `ebc7c05f…42a472` | 382,784 | `c47a4cf5…f3352a0` | 47,004 | 33,448 | 13,024 |
| CAND | `251796f9…cb6306b` | 383,628 | `9029403a…fef0102` | 47,220 | **33,660** | 13,028 |
| ABL | `94ef7b92…c585937a` | 383,484 | `75367858…b238b18` | 47,196 | 33,636 | 13,028 |
| PAD | `e0adddb5…1d25ad0` | 384,028 | `e3f596b9…185451c` | 47,220 | **33,660** | 13,028 |

**配平结果**：PAD `.text` 33,660 B = CAND `.text` 33,660 B，差 **0 B（0.00 %）**，一次成型（`pad_never` 的 N=64 未再调）。
PARENT 的二进制 sha256 与 profile §4 逐字相同 ⇒ 父版未被重编。

## 5 ROM 绑定（`tools/rom12.py` 重生，逐题核 `init_sha256`）

| 臂 | 题 | prompt_tokens | rom_bytes | crc32 | init_sha256 |
|---|---|---:|---:|---|---|
| PARENT | q02 | 4 | 47,004 | 2974def7 | `c3792b08…4b837c5` |
| PARENT | q06 | 11 | 47,004 | a797ea03 | `a459a0a6…bfb148e2` |
| CAND | q02 | 4 | 47,220 | 1baa5e69 | `03b48e55…8a8f1e81` |
| CAND | q06 | 11 | 47,220 | 40590a2a | `2f15f078…7f05e3fd` |
| ABL | q02 | 4 | 47,196 | 82dd7564 | `193febc8…ceaa894c` |
| ABL | q06 | 11 | 47,196 | b8c673f2 | `4d49a061…a4424d2b` |
| PAD | q02 | 4 | 47,220 | 3b808b67 | `eaf67bf5…a7a84915` |
| PAD | q06 | 11 | 47,220 | 6073df24 | `8507faa8…bfbdfc38` |

ROM 的 `rom_bytes` 与该臂 `bios.bin` 字节数一一相等；`rom/*.init`（约 103 KB/个）按 profile 纪律**留在 W**，E 内只放 `bind_*.json`。

## 6 运行命令（逐字）

```bash
python3 $PKG/tools/run1.py --root $PKG --bid <ARM> --q <02|06> \
        --out $C/runs/<ARM>/q<Q> --rom $C/runs/<ARM>/rom/q<Q>.init --cap 180
```

运行脚本：`W/c2/scripts/run_all.sh`（PARENT/CAND）、`run_rest.sh`、`run_rest2.sh`（PAD/ABL/重跑），日志在 `W/c2/logs/`。
每次运行前后 `pgrep -x -c Vsim` 均记 0（原始记录随各 `q..` 目录存 `pgrep_before.txt`/`pgrep_after.txt`，运行日志另有 PREPGREP/POSTPGREP 行）。

## 7 构建树现状（给续跑的人）

`W/c2/build/M0/course/software/student_mini_native_nano.c` 目前是**PAD 源**（最后一次构建的是 PAD 臂）。
续跑若只跑仿真不必重编；若要重编任何一臂，按 §2 的命令先 `cp -f` 对应源、`mv` 掉旧 `.o` 再 `make`。
