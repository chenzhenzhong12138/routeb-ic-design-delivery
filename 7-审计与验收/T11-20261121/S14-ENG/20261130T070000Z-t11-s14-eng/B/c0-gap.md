# B/c0-gap.md · 课程基线 C0 缺 10 题：能不能补

## 1 C0 是什么（来源：`M0-certification/20261124T143319Z-t11-m0-certify/A/comparisons.md` §C2）

| 项 | 值 |
|---|---|
| 成员 | C0 = `combo_nano.c`，源 SHA `b3ccf5cb4f48245a32cb0a37995ad2cfce868f5c0408cb9c0fc2764f6658225b` |
| 固件 | `bios.bin` 45,996 B，SHA `026855f44d763dc68b8db1af2666a915f9da50cdc6d4427844bad39a1909f248`（`bios.elf` 376,212 B 同目录） |
| 形态 | **bare**（无本轮优化；与 M0 同硬件身份、同 ROM 入口） |
| 口径 | `R(q) = 100 × [S(C0,q) − S(M0,q)] / S(C0,q)`，分母是**该题自己的** C0 session |
| 已有记录 | q02 = 3,729,137；q06 = 13,215,771（来源 `S7-followup/B/bare.csv`，SHA `27f04997…`） |
| 覆盖率 | **2/12** |

## 2 缺的 10 题

`q00, q01, q03, q04, q05, q07, q08, q09, q10, q11`
（12 题为 q00–q11；已有 q02、q06。`comparisons.md` §C2 表内 10 行标「缺口」，逐行可核。）

## 3 补齐需要什么（逐项实核在位情况）

| 需要 | 在位？ | 实测证据 |
|---|---|---|
| C0 固件 `bios.bin`（026855f4…f248，45,996 B） | **在**，树内 **3 份** | Round 1 实核：全树取 14 个 45,996 B 的 `bios.bin` 候选逐个算 SHA，**恰有 3 个**等于 `026855f44d763dc68b8db1af2666a915f9da50cdc6d4427844bad39a1909f248`：① `7-审计与验收/T11-20261121/M0-certification/20261124T143319Z-t11-m0-certify/B/M0-candidate/bin/C0/bios.bin`；② `8-本轮实验/nano-fixedrom-final-stride_rne15-1794285560216420872/soc/software/bios/bios.bin`；③ `8-本轮实验/nano-fixedrom-frozen-combo-8-1794287094120246911/soc/software/bios/bios.bin`（Round 0 漏记的第 3 份）。其余 11 个 45,996 B 的 `bios.bin` 字节数相同但 SHA 不同，**不是 C0 固件** |
| C0 的 `bios.elf`（`rom12.py` 要用 `nm` 定位 `student_mini_native_session`） | **在**，376,212 B，与 bin 同目录 | `plan.json` 文件清单（同名同字节） |
| 逐题 ROM 生成器 | **在** | `S13-CPU/20261128T0800Z-t11-s13c1/pkg/tools/rom12.py`（实核 `os.path.isfile`=True）。**注意**：目录名 `tools` 在 `package_delivery.py` 的 `EXCLUDED` 里，所以它**不计入交付包体积**，但磁盘在位 |
| 逐题题面（prompt_tokens 真源） | **在** | `8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703/`：74 文件 / 367,854 B，含 `00/…`–`11/…` 每题目录，每题目录内有 `image-manifest.json`。`rom12.py` 的 `n_tokens()` 读的正是 `<arch>/<q>/image-manifest.json`（源 72–76 行），**不需要** `QQ/` 那个只作常量未使用的路径 |
| 运行器 `run1.py` | **在** | 同 `pkg/tools/run1.py`（6,558 B） |
| 仿真器 `Vsim`（`aab301bb…f224cf`，11,848,488 B） | **在**，树内 20 份 | `plan.json`；SHA 唯一性见 `S0/SOURCE-BINDING.json` §cpu.identity.simulator |
| 12 题 digest 锚点 | **在** | `relay-runs/20261127T235600Z-s13-cpu-r2/tools/run_s13.sh`（profile §7 已核） |

**结论：资料齐、工具齐、题面齐、锚点齐。缺的只有两样——一次独占的 Vsim 名额，和 10–20 min 墙钟。**

## 4 判定

> **可补（不是"不可补"）。不需要用户提供任何新资料。**

判据：`comparisons.md` §A4 条件①（C0 bios 在位且 SHA 对）本轮**实核满足**；
条件②（ROM 可重生并自校验）**工具与题面都在位，可执行**，但本轮**未执行**（本包禁跑 Vsim，且 ROM 生成要在 WSL 里对着 C0 elf 跑 `nm`），
故只能写"具备条件"，不能写"已验证"。

## 5 执行前置条件（执行包照抄）

1. **仿真名额**：全工作区同一时刻只允许一个 `Vsim`；当前被 `s14c1` 占用。执行包必须在 `s14c1` 释放后由 planner 派名额。
2. **固件同源核**：先 `sha256` 核 `bios.bin` = `026855f4…f248`，再 `riscv64-unknown-elf-nm` 核 `bios.elf` 的 `student_mini_native_session` 符号唯一（`rom12.py` 第 82–83 行有 `assert len(ses)==1`，会自己拦）。
3. **ROM 生成**：`rom12.py --root <W> --bid C0 --questions 00,01,03,04,05,07,08,09,10,11 --arch "8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703" --out <W>/rom`，逐题核 `selfcheck_imm`、`selfcheck_crc` 为真；`arch_equal` 允许 false（`comparisons.md` 条件②明文）。
4. **串行跑**：每次前后 `pgrep -x -c Vsim` 必须为 0 并留原始记录；单题 >180 s 未出 `STUDENT_NATIVE_CPU_COMPLETE` 即 kill 自己记录的进程组并记 timeout。
5. **逐题落盘**：`run.json`、`console.log`、`digest`（须等于 12 题锚点该题值）、`rom_sha256`、`pgrep_before/after.txt`。失败记 `voided`，最多重试 1 次。
6. **产物位置**：`E_eng/C/c0-runs/`（只放小件；`Vsim`/`images`/`sim_mem*.init` 留 `D:/RouteB-work/T11-S14-ENG-20261130T070000Z/c0/`），遵循 profile §6「重资产不进交付树」。

## 6 墙钟估计（外推，标注为推算）

- 实测锚点：S13 父版 q02 14.7 s（4 步）、q06 34.9 s（11 步）→ 约 3 s/步 + 2.5 s 固定开销。
- C0 是 bare，比父版慢约 9–12%（`comparisons.md` §C2 的 R(q) 量级）→ 单题约 16–39 s。
- 12 题父版约 5 min（profile §7）→ 10 题约 **4–6 min** 纯运行。
- 加 WSL 启动、bios 复制、10 次 ROM 生成与自校验：**合计 10–15 min**（与 `comparisons.md` §A4 条件③「setup + 10 次运行 ≤15 min」同量级）。
- **推算，非实测**：本包未跑任何一次 Vsim。

## 7 风险

| 风险 | 处置 |
|---|---|
| 名额冲突（`s14c1` 正在跑） | 不排队、不抢；等 planner 派名额 |
| C0 的 elf 与 bin 不同源（有人换过） | `rom12.py` 的 `assert` 会拦；拦下即停，记 BLOCKED(env)，不许换固件 |
| 某题 digest ≠ 锚点 | 该题 `voided`，最多重试 1 次；仍失败即停，写缺口，**不许改口径、不许拿 2 题冒充 12 题** |
| 体积 | 新增证据预计 <2 MB（10 题 × `run.json`+`console.log`+`bind_*.json`），远小于 `e4-options.md` 预留的 172 MB 余量 |
