# build-r1.md · Round 1（CAND=H2 单独，PAD=H2 版）

> 全部在 WSL Ubuntu-24.04 内执行；构建树 `W/c2/build/M0`（与 Round 0 同一棵，只换了 `course/software/student_mini_native_nano.c`）。
> 工具链同 Round 0：`riscv64-unknown-elf-gcc 13.2.0`，内核 6.18.58.1-microsoft-standard-WSL2，Ubuntu 24.04.5 LTS。
> Vsim `aab301bb…f224cf`（11,848,488 B）。

## 1 源生成（可复算）

```bash
# CAND：父版源只改第 90 行
python3 $C/scripts/mk_h2.py "<S13>/src/candidate/student_mini_native_nano.c" $C/src/h2.c
# PAD：父版源 + 永不被执行的 NOP 填充（N 调到 .text 与 CAND 差 <=16 B）
python3 $C/scripts/mk_pad2.py 3 "<S13>/src/candidate/student_mini_native_nano.c" $C/src/pad2_N3.c
```

脚本原文：`src/pad_r1/mk_pad2.py`（CAND 的 `mk_h2.py` 与 `W/c2/scripts/mk_h2.py` 同一份）。

## 2 构建命令（逐字，四臂同入口）

```bash
C=/mnt/d/RouteB-work/T11-S14-CPU-20261130T070000Z/c2
ROOT=$C/build/M0
cd "$ROOT/software/bios"
export COURSE_ROOT="$ROOT/course"
cp -f <该臂源> "$ROOT/course/software/student_mini_native_nano.c"
[ -f student_mini_native_nano.o ] && mv -f student_mini_native_nano.o "$C/keep/nano-<ARM>.o"   # 只移动，不删
make
cp -f bios.elf bios.bin "$C/arms/<ARM>/"
```

脚本：`W/c2/scripts/build_arm.sh`（与 Round 0 同一份，未改）；本轮 ARM 标签用 `r1_CAND` / `r1_PAD`，避免覆盖 Round 0 的 `arms/{CAND,PAD,ABL}`。

## 3 二进制身份

| 臂 | 源 sha256 | bios.elf sha256 | elf B | bios.bin sha256 | bin B | .text | .rodata |
|---|---|---|---:|---|---:|---:|---:|
| PARENT（不重编） | `8054299774…ad1d7a` | `ebc7c05fd8…442a472` | 382,784 | `c47a4cf5d3…f3352a0` | 47,004 | 33,448 | 13,024 |
| CAND（H2） | `21697dbdba…c54f9b65` | `65bed3ed8c…109b0632` | 382,952 | `fc684ab95a…d14b4c5c` | 47,028 | **33,472** | 13,024 |
| PAD | `a572e39d49…31a3eb5` | `0c8bd6932f…68192b6` | 382,960 | `0f4c6a981d…40798b8` | 47,036 | **33,476** | 13,028 |

**配平**：`|PAD.text − CAND.text| = |33,476 − 33,472| = 4 B`（≤16 B 达成）。PAD 只用 N=3 个 NOP（一次成型，未再调），
相对 PARENT 仅 +28 B，远小于 Round 0 的 +212 B。PAD 的 `pad_flag` 是 `volatile` 全局、初值 0，块内只有 NOP，运行期恒不进入。

## 4 ROM 绑定（`tools/rom12.py`，逐题核 `init_sha256`）

| 臂 | 题 | prompt_tokens | rom_bytes | crc32 | init_sha256 |
|---|---|---:|---:|---|---|
| CAND | q02 | 4 | 47,028 | 43da98ed | `8b66f56c…3447075` |
| CAND | q06 | 11 | 47,028 | 16f76ff5 | `7560a561…87ba2a365` |
| PAD | q02 | 4 | 47,036 | 17766b60 | `87ff473c…6e4f11` |
| PAD | q06 | 11 | 47,036 | 523013fa | `e4d22068…9f6b0bb` |

`rom_bytes` 与该臂 `bios.bin` 字节数一一相等。`rom/*.init`（约 103 KB/个）按纪律留在 `W/c2`，E 内只放 `bind_*.json`。

## 5 运行命令（逐字）

```bash
python3 $PKG/tools/run1.py --root $PKG --bid <r1_CAND|r1_PAD> --q <02|06> \
        --out $C/runs/<ARM>/q<Q> --rom $C/runs/<ARM>/rom/q<Q>.init --cap 180
```

脚本 `W/c2/scripts/r1_runs.sh`，日志 `W/c2/logs/r1_runs.log`。PARENT 未重跑，直接引用 Round 0 读数（同树同入口，见 `B14/build.md`）。
每次运行前后 `pgrep -x -c Vsim` 均记 0（`C14/runs/<ARM>/q<Q>/pgrep_before.txt` / `pgrep_after.txt`，日志另有 PREPGREP/POSTPGREP 行）。
