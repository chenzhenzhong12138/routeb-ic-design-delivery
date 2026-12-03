# S6-A · 测试报告（tester，独立复现）

| 项 | 值 |
|---|---|
| task_id | S6-A |
| 角色 | tester（全新实例，只起一次，禁 fork） |
| 被测冻结清单 | `7-审计与验收/T11-20261121/S6/A/candidate/manifest.json`（`frozen_at` 2026-11-23T19:43:00+08:00，`status=frozen`） |
| 我的构建根 | `D:\RouteB-work\T11-20261121-S6\t`（本次自建，从 `S4` 只读副本复制 chain/course/src/tools/preflight；**未**使用实现者的 a/b 根做复现） |
| 测试时间 | 2026-11-23T19:47–19:57（+08:00，WSL Ubuntu-24.04 / root） |
| 判据来源 | `profile.md` §3.3、§7.1 F1/F2、§7.2 E1–E5、§7.3 S4；任务书 §1/§2 |
| 最终判定 | **PASS**（functional PASS / engineering PASS / system PASS） |

一句话结论：我在自己新建的 `t` 根用与 `build-commands.md` 相同的命令重建了一次、实跑了一次，得到 **session 5,936,571 / instructions 3,623,303 / ibus 1,331,584 / dbus 874,466**、digest `1b815094…c868e7d8`、bios/init SHA 与 manifest **全同**；实现者 a/b 两次构建 + 4 次运行的四值与 digest 也与我的完全一致。**F2 的 (i)(ii)(iii) 三点全部成立 → F2 PASS**。

---

## 0. 判定总表

| 维度 | 条目 | 判定 | 关键证据 |
|---|---|---|---|
| functional | F1 | **PASS** | `test/evidence/t01-hash.log` §2/§3 |
| functional | F2 | **PASS**（(i)(ii)(iii) 全成立） | `test/evidence/t02-build.log`、`t03-run.log`、`t05-final.log` |
| functional | F3 | **NOT_APPLICABLE** | 理由见 §3.1 |
| functional | F4 | **NOT_APPLICABLE** | 理由见 §3.1 |
| engineering | E1 | **PASS**（边界见 §4.1） | `t04-engineering.log` §E1-a/E1-b、`t02-build.log` §5 |
| engineering | E2 | **PASS** | `t04-engineering.log` §E2 |
| engineering | E3 | **PASS** | `t04-engineering.log` §E3 |
| engineering | E4 | **PASS** | `t06-e4-protected.log` |
| engineering | E5 | **PASS**（历史时刻只能核记录，见 §4.5） | `t03-run.log` §0/§7、`runs.csv`、`t04` §E5 |
| engineering | E6 | **NOT_APPLICABLE** | 理由见 §4.6 |
| system | S1 / S2 / S3 | **NOT_APPLICABLE** | 理由见 §5.1 |
| system | S4（A 版） | **PASS** | `reproducibility.md` L52–56、`t05-final.log` §3/§3b |

---

## 1. 我自己的复现（决定性一步，全部经我手算）

### 1.1 第三次独立重建（t 根）

```
S4=/mnt/d/RouteB-work/T11-20261121-S4
T=/mnt/d/RouteB-work/T11-20261121-S6/t
DIRS="chain src tools preflight course"; for d in $DIRS; do cp -a "$S4/$d" "$T/"; done
mkdir -p "$T/out"
cd "$T" && python3 tools/s4a_build.py --root /mnt/d/RouteB-work/T11-20261121-S6/t --src 'src/V6_nano.c' --bid T0
```

- 复制来源 **S4**（只读），不是 a/b；`t` 建根前除我自己的 `scripts/` 外为空（`t02-build.log` §0）。
- `t/src/V6_nano.c` = `e5ddcad12a7e65d202f375c694b83855054cd16ccb98b6f296993780fbc91fbb`，`cmp` 与 `S4/src/V6_nano.c` 判定 **SAME**。
- 构建结果（`t02-build.log` §2）：

| 项 | 我的 t 根重建（T0） | manifest / 期望 | 同? |
|---|---|---|---|
| rom_bytes | 46,524 | 46,524 | ✅ |
| bios.bin sha256 | `56bf297210ab64a1ebdc3299d4661b089a44f29781bbdd1aef2999914f5ef2fd` | 同 | ✅ |
| sim_rom.init sha256 | `431eaf5ceeab3aa8822ee403760adf7fa5e2e1b1965255c4a689f4179f2cb983` | 同 | ✅ |
| build 退出码 | 0（15.6 s） | rc=0 | ✅ |

- 我的构建日志 `make.log` 词边界扫描 `\b(synth|place|route|sta|openroad)\b` = **0 命中**（`t05-final.log` §2；非词边界 grep 唯一命中是 `memusage` 里的 “usa…”，与我无关）。

### 1.2 我用自己产物实跑一次

```
D=$T/testrun; rm -rf $D; mkdir -p $D; cp -r $T/preflight/. $D/; cp $T/build/T0/sim_rom.init $D/sim_rom.init
cd $D && ./Vsim < /dev/null > console.log 2>&1 &   # 出现 STUDENT_NATIVE_CPU_COMPLETE 立即 kill
tr -d '\r' < console.log | python3 -c "...norm_console.norm..." > console.norm
```

- 跑前 `pgrep -x Vsim | wc -l` = **0**，跑后 = **0**（`t03-run.log` §0/§7），wall_ms 17,609（与实现者 16.7–17.7 s 同量级）。
- 我的 console 原始行（`t03-run.log` §3）：

```
STUDENT_NATIVE_CPU status=0 count=5 cycles=0:5936571 instructions=0:3623303 ibus_bytes=0:1331584 dbus_bytes=0:874466 dma_bytes=0:0
STUDENT_NATIVE_CPU_COMPLETE count=5 p1=1 p2=4 p3=26
```

### 1.3 四值 + digest 三方对照（我方 / manifest / 实现者 CSV）

| 项 | 我的 t 根实跑 | manifest.verdict | 实现者 runs.csv（a-r1/r2/r3/b-r1 全同） | 同? |
|---|---|---|---|---|
| session | 5,936,571 | 5,936,571 | 5,936,571 | ✅ |
| instructions | 3,623,303 | 3,623,303 | 3,623,303 | ✅ |
| ibus_bytes | 1,331,584 | 1,331,584 | 1,331,584 | ✅ |
| dbus_bytes | 874,466 | 874,466 | 874,466 | ✅ |
| dma_bytes | 0 | —（runs.csv 记 0） | 0 | ✅ |
| console.norm digest | `1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8` | 同 | 同 | ✅ |
| count/p1/p2/p3 | 5 / 1 / 4 / 26 | 同（F1 判据） | 同 | ✅ |

- 我的 `console.norm` 与实现者 4 份 `console.norm` 做 `cmp`：**4/4 IDENTICAL**（`t05-final.log` §4）。这是 byte 级比对，不是「看起来一致」。

---

## 2. functional 逐条

### 2.1 F1 — PASS

判据：4 份 `console.norm` 的 sha256 == `1b815094…c868e7d8`，且每份 `console.log` 含 `STUDENT_NATIVE_CPU_COMPLETE count=5 p1=1 p2=4 p3=26`。

我自己算的（`t01-hash.log` §2）：

```
1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8  runs/a-r1/console.norm
1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8  runs/a-r2/console.norm
1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8  runs/a-r3/console.norm
1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8  runs/b-r1/console.norm
```

- 三方一致：我的实算 = 各目录 `console.norm.digest` 内容 = `runs.csv` digest 列 = `manifest.verdict.digest` = `manifest.frozen_evidence` 的 4 条。
- 我从 `console.log` **重抽**（不是复制 CSV）：4/4 份 `CPU status=0` 行与 `CPU_COMPLETE` 行数值逐格等于 `runs.csv`（`t01-hash.log` §3，每份 `STUDENT_NATIVE_CPU ` 计数 = 1，无重复/无第二状态行）。
- 4 份 `console.log` 的 sha256 互不相同（`4bdd0c52… / e1a6fa94… / 5e1d5d41… / 311db853…`），归一化后相同 → 说明归一化只抹掉与本判定无关的差异，不是把日志抹成常量。

### 2.2 F2 — PASS（三件同时成立）

- **(i) 实现者 a/b 四值全同**：`runs.csv` 的 a-r1/a-r2/a-r3/b-r1 四行 session/instructions/ibus/dbus/digest/count/p1/p2/p3 完全相同，且我已按 §2.1 从 console.log 重抽验证，不是只信 CSV。
- **(ii) 两个 build 的产物 SHA 相同**：我直接重算 `a/build/B0a` 与 `b/build/B0b` 的 `bios.bin` 与 `sim_rom.init`（`t05-final.log` §1）：四份全为 `56bf2972…ef2fd` / `431eaf5c…b983`，rom_bytes 均 46,524。两根本身 `diff -rq` 五个目录 **无输出**（`t01-hash.log` §5），`ls -ld` 显示是普通目录（非符号链接）；两构建产物 mtime 不同（19:37:28.24 vs 19:37:55.78）、inode 不同 → 是两次真构建，不是复制（`t06-e4-protected.log`）。
- **(iii) 我自己在 t 根重建 + 实跑，四值也相同**：见 §1.1–§1.3，四值、digest、bios/init SHA 与 manifest **全同**。

→ 「第三次独立重建」确实重现。**未触发 LOTTERY / S6-SC1**。

### 2.3 F3 / F4 — NOT_APPLICABLE

见 §3.1。

---

## 3. 结构性核对（任务书 §2.3）

| 项 | 实测 | 证据 |
|---|---|---|
| a/b 五目录独立复制 | `diff -rq` chain/course/src/tools/preflight **全部无输出** | `t01-hash.log` §5 |
| a/b 非符号链接、不共享 | `ls -ld` 均为 `drwxrwxrwx` 普通目录 | `t01-hash.log` §5 |
| 两次构建时间戳不同 | `builds.csv` 19:37:28 / 19:37:55；产物 mtime 与 inode 亦不同 | `builds.csv` L2–L3、`t06-e4-protected.log` |
| `symbols-v6.csv` | 表头 `name,addr_hex,size_hex`，**135 数据行**，格式异常 0；抽查 jsmn_parse(0x12c+0x4c4)/getc(0x5518+0x7c)/sdram_get_supported_memory(0x80b8+0xc)，全符号 end 最大 0x80c4=32,964 ≤ 46,524 | `t01-hash.log` §4、`t04-engineering.log` |
| manifest.frozen_evidence 完整性 | 13/13 条目自行重算 SHA **全部 OK**，0 不一致 | `t04-engineering.log` 末段 |
| `self-check.md` / `reproducibility.md` 声明 vs 实测 | 声明与我的实测一致（体积、禁用产物、mtime、进程、四值）；唯一数值差：self-check 写「140 KiB / 21 文件」，我实测 S6/A 侧 23 文件（不含 test/）——差的是此后新增的 `candidate/` 两个文件，**不影响任何判据**，故不改判 | `t04` §E3 |

### 3.1 F3 / F4 判 NOT_APPLICABLE 的理由（必须写清）

- **F3** 判的是 B 的「配对后 Δ（双尺）」，需要 (a) 父版补 528 B 到 T=46,524 的等大配对构建、(b) 配对后父子各跑、(c) Δ 与 Δ_adjusted 两组数。**A 包只做 V6 单会话裸建（一条 build、四次运行）**，没有父版、没有等大填充、没有配对，因此 F3 的输入在 A 包中不存在；A 的 §3.1 只要求写「判据边界」。→ NOT_APPLICABLE（不是 PASS，不是 FAIL）。
- **F4** 判的是「12 题逐题回退 ≤+5%」，需要 12 个题各自的父子 session。A 是**单会话**（q0 口径），无 12 题逐题表，`runs.csv` 只有 4 次同题运行。→ NOT_APPLICABLE。

---

## 4. engineering 逐条

### 4.1 E1 — PASS（并如实标边界）

- 全树 `*.sv` 1,199 个、`*.v` 903 个（与 `self-check.md` 的 1199/903 一致）；`find -newermt '2026-11-23 19:25:00'` 对 `.sv/.v` **0 命中**；最新 mtime 的 5 个 `.sv` 都是 2026-11-19 17:36（远早于本会话）。→ 本会话窗口内没有任何 `.sv/.v` 被写。
- 抽样 3 个 `.v` 的 SHA 与 `self-check.md` 给的三个逐个相同：`dbc2ff3a…52e9`、`88eaee9f…dfeb`、`2172abc4…b8a7`。
- 禁用词词边界扫描：我自己的构建日志 **0 命中**；S6/A 内 2 处命中都出现在「本包**没有执行**任何 synth/place/route/STA」这类**否定句**里（`build-commands.md` L65、`reproducibility.md` L67），不构成执行证据。
- **边界（必须写明）**：本机无 git 仓库，我只能证明「本会话窗口（19:25 起）内未写、抽 3 个 `.v` 与 self-check 记录一致」，**不能**与历史基线逐字节比对整棵树。

### 4.2 E2 — PASS

- `8-本轮实验/**`、`S1..S4/**` 用 `find -newermt 19:25` 扫描：**0 命中**（零写入）。
- 抽 5 个既有证据文件 SHA + mtime（`t04-engineering.log` §E2）：S4/B/candidate/manifest.json `8867cd4b…`(11-22 22:42)、S4/A/pin/bare.csv `945fcf71…`(11-22 20:14)、S4-REPORT.md `fab5b23e…`(11-23 17:37)、S3-REPORT.md `9339a617…`(11-22 19:19)、S2-REPORT.md `fb921832…`(11-22 04:03)，全部早于本会话。
- S6 树内 `验收结论.json` 0 个、`*.html` 0 个；交付树顶层 html 窗口内未变。

### 4.3 E3 — PASS

- S6 全树 `du -sb` = **138,392 B ≈ 135 KiB**，上限 20 MiB（20,971,520 B）。
- 两栏：**不含 test/** 104,577 B / 23 文件；**含 test/** 138,453 B / 30 文件。
- 禁止产物 `*.o / *.elf / *.vcd / Vsim / sim_rom.init / sim_mem*.init / *.bin`：`find` **0 命中**（构建全在 `D:\RouteB-work…` 外）。

### 4.4 E4 — PASS

`WORKFLOW.md`(11-21 20:20)、`relay/TESTER-CARD.md`/`MAIN-CARD.md`/`IMPLEMENTER-CARD.md`(11-21 16:22)、`AGENTS.md`(11-21 16:18)、`student-mini-v1-cpu-gpu/sources/**` 抽样 3 个（11-19）——**mtime 全部早于窗口**，且 `find -newermt` 对其零命中；SHA 已留档（`t06-e4-protected.log`）：WORKFLOW.md `070a8b9e…2a17`、TESTER-CARD `6c82c417…92c0` 等。

### 4.5 E5 — PASS

- `runs.csv` 每次前/后 `pgrep_before/pgrep_after` 全为 **0/0**（4 行），且我已重抽 console 验证 4 次运行都是 `status=0 count=5` 的完整单次运行。
- 我自己这一轮：跑前 `Vsim=0 / native_nano=0`、跑后 `Vsim=0 / native_nano=0`；收尾再查仍 0/0（`t03`、`t04`、`t06` 三处）。
- 全程未观测到 `pgrep -x -c Vsim > 1` → 未触发 `E5_VIOLATION`。
- **边界**：实现者过去那 4 个时刻的 pgrep 我无法回溯复测，只能核对其记录 + 用我的运行前后 0/0 与「当前 0」佐证；这一点如实登记，不当作我实测过。

### 4.6 E6 — NOT_APPLICABLE

E6 判的是「B 调 T 次数 ≤3 / 填充落点尝试 ≤3 且不改变 T」。A 包**不调 T、不做填充**（T=46,524 是 B 的预登记值，A 只是它的来源），没有可计数的调整动作。→ NOT_APPLICABLE。

---

## 5. system 逐条

### 5.1 S1 / S2 / S3 — NOT_APPLICABLE

- **S1**（10 pp 来自代码形状还是算术）是 B 的归因结论，需要父子配对 Δinstr/Δibus/Δop3；A 无配对 → 无判据输入。
- **S2**（三指标 session/TTFT/per_token_decode 同时报告）要求「每题每成员」三列，A 只有单会话 1 题 1 成员、且 `runs.csv` 只记 session 类计数（无 TTFT/per_token_decode 列，`wall_ms` 不是 per_token_decode）→ A 不具备 S2 的表体。
- **S3**（两个口径的数并列 + 差值归因 + 方法不确定度 ≥0.58 pp）同样以 B 的配对为前提；A 明确不产出受控口径。
→ 三条均 NOT_APPLICABLE（不是 PASS、不是 FAIL）。

### 5.2 S4（A 版）— PASS

判据：`reproducibility.md` 必须含判据边界原句（STABLE 不排除布局抽签、不得写成收益），且全文不得把 −17.37% 当已复现收益。

- L52–L56「## 6. 判据边界」逐字给出：`STABLE 只排除了构建/运行不可复现，不排除布局抽签；V6 是不是收益要等 B 的等大配对。严禁写成「V6 的 −17.37% 是稳定收益」。`，并补一句「本判定不构成任何收益声明：STABLE ≠ 收益稳定」。
- 全 S6 树搜索 `17.37`：仅 `reproducibility.md:54` 一处，且处在**禁令引文**中；无任何把 −17.37% 写成已复现收益的表述。
- 搜索「收益」：命中 3 行全部是「STABLE ≠ 收益稳定 / 要等 B」的否定式（`reproducibility.md` L54/L56、`candidate/notes.md` L21）。
- §5 与 S4-B0 对照的四值我独立重算过（§1.3），确实相同，因此 `STABLE_BUT_S4_MISMATCH` 未触发，报告写法与此一致。

---

## 6. 观察与偏差（不影响判定，但必须记录）

1. `builds.csv` L5 自述：首次两轮构建 rc=1（根内缺 `out/`），补建后整套重跑。我的 t 根同样遇到该脚本对 `out/` 的依赖（我先 `mkdir -p $T/out` 才跑），**复现了该构建脚本的这一行为**，属工具特性，不是候选缺陷。
2. `a/tools` 与 `t/tools` 的 `diff -rq` 为 DIFFERENT：因为实现者把运行包装脚本 `s6_run_one.sh` 放进了 `a/tools`（`build-commands.md` L40 已声明）。构建用的 `s4a_build.py / gen_init.py / s3_one.py / norm_console.py` 与 S4 原件同源；我的 t 根用 S4 原件 tools，未借用实现者的运行脚本。
3. `self-check.md` 的「140 KiB / 21 文件」与当前 23 文件（不含 test/）有差，原因是其后新增 `candidate/` 两文件；体积仍远低于 20 MiB。
4. 我的第一次 `t03` 因 `pgrep -x -c Vsim || echo 0` 会输出两行 `0` 而误判「已有 Vsim」直接退出（rc=9，未起任何仿真）；改为 `pgrep -x Vsim | wc -l` 后重跑成功。该失败日志 `t03-run.log` 已被成功日志覆盖，经过记于此，**未影响**任何判据。

---

## 7. 我读了什么 / 没读什么

- 读了：本任务书、`relay/TESTER-CARD.md`、`profile.md` §3/§7、`S6/A/` 全部候选产物与原始输出、`S4` 的 `tools/s4a_build.py` 与 `test-s4a2/run_one.sh`（作为构建/运行方法的模板）。
- **没有读** `tasks/S6-A/implement.md`（遵守 must_not）；没有读 S1..S4 的 test/report 正文（只对 `S4/B/candidate/manifest.json` 等做 SHA 抽样）。
- **没有改**候选任何文件、没改阈值、没重写实现者的 `runs.csv`/`*.md`；写入仅限 `S6/A/test/**` 与 `D:\RouteB-work\T11-20261121-S6\t/**`。
- 未跑 synth/place/route/STA，未重建 Vsim，未改 `.sv/.v`，全程单实例。

## 8. 证据清单（相对 `S6/A/test/`）

| 文件 | 是什么 |
|---|---|
| `evidence/t01-hash.log` | 源码/console/digest 三方 SHA 自算、console.log 重抽、a/b 根独立性 `diff -rq`、symbols 统计 |
| `evidence/t02-build.log` | 我 t 根的建根 + 独立重建全过程、rom_bytes/bios/init SHA、make 日志尾、词边界扫描 |
| `evidence/t03-run.log` | 我用自己产物的实跑：pgrep 0/0、wall_ms、CPU 行、digest、产物 SHA |
| `evidence/t03-console.log` / `t03-console.norm` / `t03-console.norm.digest` | 我自己跑出的原始 console、归一化结果与其 digest |
| `evidence/t04-engineering.log` | E1–E3/E5 扫描、frozen_evidence 13/13 重算、symbols 抽样、S4 判据边界、runs.csv 原样 |
| `evidence/t05-final.log` | a/b/t 三处产物 SHA、make.log 词边界、17.37 全文扫描、「收益」措辞、与 4 份 console.norm 的 `cmp` |
| `evidence/t06-e4-protected.log` | E4 受保护路径 SHA+mtime+窗口内写入扫描、三构建 mtime/inode、t 根台账、收尾进程 |

---

**VERDICT: PASS**

```
{ "schema_version": 1, "role": "tester", "task_id": "S6-A", "batch_id": null, "round": 0,
  "status": "PASS", "runtime": "dsh", "runtime_id": null, "dimension": "integrated",
  "dimensions": { "functional": "PASS", "engineering": "PASS", "system": "PASS" },
  "artifact_paths": ["A/test/report.md", "A/test/evidence"],
  "next_dispatch_path": "2026-11-23T111836Z-t11-s6/dispatch.json", "problem": null,
  "usage": { "tool_calls": 28, "elapsed_seconds": 630 } }
```
