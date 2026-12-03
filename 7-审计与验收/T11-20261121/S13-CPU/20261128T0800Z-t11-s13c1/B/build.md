# B/build.md · 构建记录（S13-CPU-P1 / s13c1）

构建工作区（**非证据**）：`D:/RouteB-work/T11-S13-CPU-20261128T0800Z`
原件 `D:/RouteB-work/T11-S7-followup-20261124T071008Z-t11-s7-followup/build/M0` **只读**，未在原地构建。

## 1 复制范围

- 用 `robocopy /E /MT:16` 整树复制 `build/M0` → 新根 `build/M0`，276 MB（含 `course/` 128 KB、`software/` 276 MB、`make.log`、`rom/`）。
- 复制后校验：`build/M0/software/bios/Makefile` 存在（robocopy 返回码 1 = 有文件被复制，<8 即成功）。

## 2 换根

| 项 | 内容 |
|---|---|
| 唯一被改的构建入口 | `software/include/generated/variables.mak` 的 `BUILDINC_DIRECTORY` 行 |
| 改前 | `BUILDINC_DIRECTORY=/mnt/d/RouteB-work/T11-S7-followup-20261124T071008Z-t11-s7-followup/build/M0/software/include` |
| 改后 | `BUILDINC_DIRECTORY=/mnt/d/RouteB-work/T11-S13-CPU-20261128T0800Z/build/M0/software/include` |
| 判据 | 新 `variables.mak` 内旧根命中数 = **0** ✔ |
| 工具链安装路径 | 未改（`CPU_DIRECTORY`/`SOC_DIRECTORY`/`*_DIRECTORY` 全部指向 `/usr/local/lib/python3.12/dist-packages/...`） |

### 2.1 全树旧根命中清单（列出即合法；39 → 37 条，见 `B/oldroot-hits.txt`）

首轮命中 39 条，全部是**构建产物与依赖记录**，不是源码：

- `make.log`（历史构建日志，资料性）
- `software/bios/bios.elf`（旧链接产物，之后被重链覆盖）
- `software/bios/*.o`（19 个历史对象文件，含旧树绝对路径的调试信息）
- `software/bios/*.d`（19 个依赖文件，记录旧树绝对源路径）
- `software/include/generated/variables.mak`（已在 §2 换根）

换根 + 重编 `student_mini_native_nano.o` 之后剩 37 条（`bios.elf` 与 `student_mini_native_nano.{o,d}` 已换成新根）。全清单见 `B/oldroot-hits.txt`。

**重要发现（写入记录，供复现者避免踩坑）**：`software/bios/*.d` 里记的是**旧树绝对源路径**，所以

1. `make` 单独跑只会重跑 `memusage` 目标，不会重编任何对象（`make#0` 日志只有 5 行）；
2. `touch` 新树里的源文件也不会触发重编；
3. 要让某个对象按**新树**的源重编，必须移走它的 `.o`（`mv`，不是删除），并且 `make` 要带 `COURSE_ROOT=<新根>/build/M0/course`（Makefile 的 `VPATH`/`-I$(COURSE_ROOT)/software/include` 依赖它；不设时没有隐式规则，make 会报 `No rule to make target`）。

## 3 三条臂的构建命令（一字不差）

```
# CTRL（未改动的 M0 源，来自 S1 的树）
cd /mnt/d/RouteB-work/T11-S13-CPU-20261128T0800Z/build/M0/software/bios
export COURSE_ROOT=/mnt/d/RouteB-work/T11-S13-CPU-20261128T0800Z/build/M0/course
mv student_mini_native_nano.o /tmp/nano.o.bak   # 只为强制该对象按新树源重编
make

# CAND（候选源，同一树、同一入口）
cp -f <E>/src/candidate/student_mini_native_nano.c <新根>/build/M0/course/software/student_mini_native_nano.c
cd <新根>/build/M0/software/bios && export COURSE_ROOT=<新根>/build/M0/course
mv student_mini_native_nano.o /tmp/nano-ctrl.o
make
```

未跑 `make clean`：其余 19 个对象全部复用，只重编 1 个对象 + 重链 + objcopy + crcfbigen + memusage（日志见 `B/make-ctrl.log`、`B/make-cand.log`）。

## 4 产物 SHA（见 `B/bios-sha.csv`）

| 成员 | bios.elf sha256 | bytes | bios.bin sha256 | bytes | 源 sha256 |
|---|---|---:|---|---:|---|
| M0（封存） | `d467e36bf5742f77d4c0e4abc784861425a8679eb540dc416ed10410e4b97108` | 377,888 | `5aa7a54dcdb66845f60668ebbcc54218fb7d1c0fd7ce344b8f4472fca7d26432` | 46,332 | `c20ddd35…84c0` |
| CTRL | `f070ef4b9336eba9f8554bf43fcfed213902f868a34abea5f1c7ed5a1833e941` | 378,228 | `5aa7a54dcdb66845f60668ebbcc54218fb7d1c0fd7ce344b8f4472fca7d26432` | 46,332 | `c20ddd35…84c0` |
| CAND | `ebc7c05fd86595e70ccfe4ce1a8335ee5999294606df3695a00c29165442a472` | 382,784 | `c47a4cf5d36f5c1f17d4ea4f0718f7d5ff390ec572d93ec14b9c430dfd3352a0` | 47,004 | `80542997…d7a` |

- CTRL 的 `bios.elf` 与封存值不同（路径字符串进 .elf），**`bios.bin` 与封存值逐字节相同**——所以 CTRL 臂在仿真里执行的 ROM 与 M0 完全一致，这正是 δ_layout = 0 的直接原因（见 `C/summary.md` §3）。
- 警告原文：`ld: warning: bios.elf has a LOAD segment with RWX permissions`（重链时出现，与封存构建同类，不影响行为）。
