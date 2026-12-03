# ANCHORS.md · 优化第二阶段锚点（人读）

> 机读身份权威是同目录的 `anchors.json`。本文件与它必须一致；不一致时以 `anchors.json` 为准，并回头改本文件。

两个锚点：**CPU = S17 R2**（12/12 题）、**GPU = S18 P2-B**（q02、q06）。原始记录全部在 `7-审计与验收/relay-runs/` 里（与 T11 并列），本文件只做索引与复算入口，不改写任何原证据文件。

## 0 基线口径（两套，分开读）

| 口径 | CPU | GPU | 用途 |
|---|---|---|---|
| 回顾既有收益 | R2 ← S14 冻结候选 r1（`candidate14`，12 题 base 臂） | P2-B ← S15 P2-A | 解释已冻结的数字，只改表述不改数 |
| 下一刀 | 对 **`s2r1`** 本身（保留开发版本，`.text` 33,584，`bios.bin` `1bd34bc5…`） | 对**本轮 `cand_q0{2,6}_s2r3`** 本身（各 158,224 B，`cb9493a9…` / `dbd7fb3a…`；直接父版 = 上轮 LM head 单次舍入候选） | 本阶段第一次改动的同条件对照 |

- 之后每一刀对**实际采用的直接父版**（任务书点名的版本）。
- 课程原版 C0 只用于历史对账，不作日常对照。
- 代表题按实际覆盖登记（GPU 现 q02/q06）；扩到 12 题只在结论需要或正式验收要求时安排。

## 1 CPU 锚：S17 R2

构建根 `D:\RouteB-work\T11-S17-CPU-20261130T172000Z`（交付树外）。

### 1.1 身份表

| 角色 | 路径 | 字节 | SHA256 |
|---|---|---:|---|
| 父版源码 | `7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/work/basis/src/candidate14/student_mini_native_nano.c` | 16,177 | `21697dbdba50cd0fcb0c69608d391c9d5c470b28c19a8aa0b7ca8f0ac54f9b65` |
| 候选源码 | `7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/work/patched/src/candidate14/student_mini_native_nano.c` | 17,071 | `112b1dff26c7906322726d1d14176beb660a90e4e2458088b23af77a6f7612df` |
| 候选源码副本 | `7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/work/verify/src/candidate14/student_mini_native_nano.c` | 17,071 | 与候选同 SHA |
| 补丁 | `7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/evidence/patch-draft.diff` | 2,181 | `5fd723fd1f26b4ea1024bc1a4a176f4d1b219f2d4271824bc86892ca02860a4a` |
| 父版产物（树外） | `D:\RouteB-work\T11-S17-CPU-20261130T172000Z\arms\base\bios.bin` | 47,028 | `fc684ab95a19bb6da880885e97be89217aed800d39639d2b559f8f35d14b4c5c` |
| 候选产物（树外） | `D:\RouteB-work\T11-S17-CPU-20261130T172000Z\arms\r2\bios.bin` | 47,060 | `d8663444b3dea9107ae85b9ccfca96daa142e6acb9b9cbe48ddc1fafcc519b79` |
| 等长对照（树外） | `D:\RouteB-work\T11-S17-CPU-20261130T172000Z\arms\padmimic\bios.bin` | 47,060 | `2678c8a75cb3df8b8031b91062f25a193f77f60fe2ffe16b9b64f2b8aff243e1` |

### 1.2 属性

| 项 | 值 |
|---|---|
| 构建命令 | `bash 7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/work/impl/build_arm17.sh r2 7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/work/patched/src/candidate14/student_mini_native_nano.c`（逐字脚本见 [CPU-R2.md](CPU-R2.md)） |
| 构建入口 | `7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/work/impl/build_arm17.sh` |
| 构建根 | `D:\RouteB-work\T11-S17-CPU-20261130T172000Z`（树外；树内只有源码、补丁与原始记录） |
| 复现入口（本轮新增） | 固定入口 `7-审计与验收/relay-runs/s2-entry/cpu_repro.py`（**不是 run 目录**）：`python3 -B <repo>/7-审计与验收/relay-runs/s2-entry/cpu_repro.py --q 02 --execute --task-dir <run>/tasks/<task> --out <新目录>`（默认 dry-run；`--prepare` 建镜像并生成逐题 `.init`，`--validate <目录>` 离线校验已有产物，`--bios/--bios-sha` 覆盖固件）。`--out` **必须是新目录**（已存在且非空即退出码 5、不写任何文件）；名额锁 `7-审计与验收/relay-runs/s2-entry/sim-slot.lock`（CPU 与 GPU 同一把）。清单 `<run>/tasks/<task>/repro/cpu-entry.json`。`--validate` 重算 digest + 校验 `run.json`（本轮修复）：自己重算 `console.norm` 的 SHA256 并与 `console.norm.digest`、`run.json.digest`、冻结期望三处比对；从 `console.raw` 复算 norm 再逐字节比对；`run.json` 须可解析、关键字段齐全且与日志一致；q02/q06 三处全值期望已登记（q06 digest `88953f84…`）；仍不启动、不取锁、不写目标目录 |
| 旧运行入口 | `python3 -B 7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/work/impl/run_cpu.py --out <目录>`（默认 dry-run，只跑 q02/q06；只读引用，不改动） |
| 输入 | 12 题 prompt 集（q00–q11）。每题 ROM 由构建根 `D:\RouteB-work\T11-S17-CPU-20261130T172000Z\pkg\tools\rom12.py` 从 `bios.bin` 与归档题面 `8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703/02/image-manifest.json`（q00–q11 各一份）生成 `.init`（含 CRC32 重算），不是直接拿 `bios.bin` 当 ROM。边界：该归档目录若被移动，先恢复路径再复现。 |
| 覆盖 | 12/12 题；36 腿（base / r2 / padmimic 各 1 次），Vsim，无插桩计数 |
| tester 判定 | PASS（functional 12/12、engineering E1 BLOCKED、system PASS）→ `7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/test/report-12.md` |

## 2 GPU 锚：S18 P2-B

### 2.1 身份表

| 角色 | 路径 | 字节 | SHA256 |
|---|---|---:|---|
| 父版源码 q02 | `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/parent/cand_q02_s12.cu` | 32,820 | `55576c843fc1651c3b6db776a3dc46fc57d5e1cce144c80348f24760d6e3bd89` |
| 父版源码 q06 | `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/parent/cand_q06_s12.cu` | 32,822 | `a15e89963141a2c3624b6ccd8cb3aeacab25c81be7cf569ef08e69cda812500e` |
| 候选源码 q02 | `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/cand/cand_q02_s12.cu` | 33,096 | `5108a38d2a2af36f3022db1cd1c6ce37db117a0c481f4b62516df3ca0ccd12e6` |
| 候选源码 q06 | `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/cand/cand_q06_s12.cu` | 33,098 | `c9bcd03f784ea039f1cbf72faddc4aef8e7f7b2df74745afcd36dad92589cf6e` |
| 父版二进制 q02 | `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/bin/p2a_q02` | 154,128 | `538b7516c239fa6bae139ad5182020a2c46868169ed037382cccdfe79b98bd75` |
| 父版二进制 q06 | `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/bin/p2a_q06` | 154,128 | `fa2b232cad6b2e2ea8a72b305f46a685824a85ada6b8dd144f40d53fc8892c2f` |
| 候选二进制 q02 | `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/bin/cand_q02` | 154,128 | `8f564aa15a5c046d47378661188e3ffdaf746eb10d5fb2715640915a0df8c430` |
| 候选二进制 q06 | `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/bin/cand_q06` | 154,128 | `b99bb1a0bf94cfe5378e8eade5159bfa34f7475b73d93f847525cec6a7075a2a` |
| 父版 fatbin q02 | `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/blob/parent_q02.bin` | 124,476 | `162e2cbfba66ec08178a628be0eecf29c38ad013b069a27797adb14f46b19b22` |
| 父版 fatbin q06 | `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/blob/parent_q06.bin` | 124,476 | `e45aec2a678f6bc36b3949bd1217407b4708b91ae9b238b23489a049ecf1a6f6` |
| 候选 fatbin q02 | `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/blob/cand_q02_fix.bin` | 124,200 | `2f98d7a55bd8aaa923fbb77d014edc84e6808c0d1416fea5354c338277cb87ef` |
| 候选 fatbin q06 | `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/blob/cand_q06_fix.bin` | 124,200 | `47e8f732618053fede114da7243c4d99879d4f9454baae46d293bcbb10c7f8fc` |
| 冻结清单 | `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/candidate/manifest.json` | 3,285 | `ec77f9d027c2ae63d660bc05102c1423c2495902bb49154cb7b9983ca437efec` |

### 2.2 属性

| 项 | 值 |
|---|---|
| 构建命令 | cucc 单行（逐字见 `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/build/notes.md`），按题生成源码，q02/q06 各一件；日志 `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/build3/build-cand_q02_fix.log`、`7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/build3/build-cand_q06_fix.log` |
| 工具链 | cucc `f88916ae993a6b34261f84e27f0ad2242b902031e84c4d4ae9f91c1324784542`（`/home/czz/t11s9gpu-20261125T195013Z/tools/chipstar/bin/cucc`，本轮已复算） |
| 复现入口（本轮新增） | 固定入口 `7-审计与验收/relay-runs/s2-entry/gpu_repro.sh`：`bash <repo>/7-审计与验收/relay-runs/s2-entry/gpu_repro.sh q02` 干跑（打印 cwd + 16 项 env + 实际生效的 bin/image 路径与 SHA）；真跑加 `--execute --task-dir <run>/tasks/<task> --out <新目录>`；`--validate <目录>` 离线校验、`--manifest` 只写清单；`--bin/--bin-sha`、`--image/--image-sha` 覆盖输入。`--out` 必须新目录，锁 `7-审计与验收/relay-runs/s2-entry/sim-slot.lock`（与 CPU 同一把）。清单 `<run>/tasks/<task>/repro/gpu-entry.json` |
| 旧运行入口 | `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/bin/cand_q02` + `/home/czz/t10/img/q02/image.bin`；完整命令、cwd 与 env 见 `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/runs/p2b-03/q02/candidate/rep1/launch.json` |
| 输入镜像 | q02 `916941cb2e26280e30be46a82e9769bdd68fa7a44d641171ee16af2da3b34fda`；q06 `94d7434739bf16bc8c4e488804e5a92cc6a90a1bbf3dfcb2f57e79c2a7976d96`（`/home/czz/t10/img/q02/image.bin`、`/home/czz/t10/img/q06/image.bin`，本轮已复算） |
| 覆盖 | 2/12（q02、q06）；8 腿（父版 4 腿引用 + 候选 4 腿新测）；无插桩设备 session 计数；TTFT / decode 未测 |
| tester 判定 | PASS（E1 BLOCKED；机制归因封顶为「端点差 + 内部一致性」）→ `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/test/report.md` |

## 3 原始腿索引

路径前缀 `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/runs/`。**正向证据只用下面 1–8**；9–12 是 v2 负结果，不得出现在正向证据或增益表述里。

| # | 题 | 臂 | 路径 | 用途 |
|---|---|---|---|---|
| 1 | q02 | candidate | `p2b-03/q02/candidate/rep1/` | 正向：4,861,261 周期 / 494,872 指令 |
| 2 | q02 | candidate | `p2b-03/q02/candidate/rep2/` | 正向：与 rep1 逐位相同 |
| 3 | q06 | candidate | `p2b-03/q06/candidate/rep1/` | 正向：16,066,412 周期 / 1,620,013 指令 |
| 4 | q06 | candidate | `p2b-03/q06/candidate/rep2/` | 正向：与 rep1 逐位相同 |
| 5 | q02 | parent | `p2b-02b/q02/parent/rep1/` | 旧父版对照：4,868,825 周期 / 495,570 指令 |
| 6 | q02 | parent | `p2b-02b/q02/parent/rep2/` | 旧父版对照：与 rep1 相同 |
| 7 | q06 | parent | `p2b-02b/q06/parent/rep1/` | 旧父版对照：16,130,726 周期 / 1,626,744 指令 |
| 8 | q06 | parent | `p2b-02b/q06/parent/rep2/` | 旧父版对照：与 rep1 相同 |
| 9 | q02 | candidate_v2 | `p2b-08/q02/candidate_v2/rep1/` | 负结果：4,895,067（比 v1 慢 33,806） |
| 10 | q02 | candidate_v2 | `p2b-08/q02/candidate_v2/rep2/` | 负结果 |
| 11 | q06 | candidate_v2 | `p2b-08/q06/candidate_v2/rep1/` | 负结果：比 v1 慢 38,566 |
| 12 | q06 | candidate_v2 | `p2b-08/q06/candidate_v2/rep2/` | 负结果 |

配套表与清单：

- 正向 4 腿表：`7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/table.md`、`7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/table.csv`
- v2 负结果表与清单（只作负结果）：`7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/table-v2.md`、`7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/table-v2.csv`、`7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/candidate-v2/manifest.json`
- CPU 原始表：`7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/evidence/runs-s17-13/per-question.csv`（36 腿）；单腿样例 `7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/evidence/runs-s17-13/q02/r2/run.json`（`cycles=2,571,599, instructions=1,494,394`）

本轮（run `20261202T062738Z-s2-r2-cpu`）新增 CPU 8 腿，只作**追加索引**，不替代、不改写上面任何旧记录。路径前缀 `7-审计与验收/relay-runs/20261202T062738Z-s2-r2-cpu/tasks/s2r2-cpu/test/runs/<arm>-<q>-rep<n>/`（`arm` ∈ {`cand`（= `s2r1`）, `pad`（= `s2r1-padmimic`）}）：

| 题 | 臂 | 重复 | 周期 / 指令 |
|---|---|---|---|
| q02 | `s2r1` | rep1、rep2 | 2,436,032 / 1,436,009 |
| q02 | `s2r1-padmimic` | rep1、rep2 | 2,575,133 / 1,494,394 |
| q06 | `s2r1` | rep1、rep2 | 7,243,518 / 4,248,895 |
| q06 | `s2r1-padmimic` | rep1、rep2 | 7,658,468 / 4,424,070 |

逐腿摘要 `7-审计与验收/relay-runs/20261202T062738Z-s2-r2-cpu/tasks/s2r2-cpu/test/evidence/legs.jsonl`；判定 `7-审计与验收/relay-runs/20261202T062738Z-s2-r2-cpu/tasks/s2r2-cpu/test/report.md`（PASS，覆盖 2/12；`Δ_total` / `B_cyc` / `net` 见其 §2）。

本 run（`20261202T155607Z-s2-r3-gpu`）新增 GPU 6 腿（父版锚腿 q02/q06 各 1 + 候选 q02/q06 各 2），只作**追加索引**，判定 `tasks/s2r3-gpu/test/report.md`（PASS，覆盖 2/12）。本轮候选 `cand_q02_s2r3` = `cb9493a9…`、`cand_q06_s2r3` = `dbd7fb3a…`（各 158,224 B；源码 `40b422a2…` / `b1fb5c7f…`；`frozen_at` 2026-12-02T16:30:00Z）；直接父版 = `cand_q02_s2r1` `375220b1…` / `cand_q06_s2r1` `11571f76…`（各 154,128 B）。

| 题 | 臂 | 重复 | 周期 / 指令 |
|---|---|---|---|
| q02 | `cand_q02_s2r3` | rep1、rep2 | 4,773,077 / 485,120 |
| q02 | `cand_q02_s2r1`（本轮锚腿） | 1 | 4,777,982 / 485,648 |
| q06 | `cand_q06_s2r3` | rep1、rep2 | 15,823,119 / 1,593,195 |
| q06 | `cand_q06_s2r1`（本轮锚腿） | 1 | 15,837,705 / 1,594,647 |

路径 `7-审计与验收/relay-runs/20261202T155607Z-s2-r3-gpu/tasks/s2r3-gpu/test/runs/{q02/rep1,q02/rep2,q06/rep1,q06/rep2,parent-q02,parent-q06}/`，每腿 `launch.json` 带 `slot`；两题 tokenlines 与冻结锚点逐字节相同（q02 `b506fb8b…`、q06 `e9f4b104…`）。

## 4 复算方法（可直接照抄）

在仓库根 `D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付` 执行。

```powershell
# 1) 树外 CPU 产物：SHA + 字节
Get-FileHash -Algorithm SHA256 -LiteralPath 'D:\RouteB-work\T11-S17-CPU-20261130T172000Z\arms\r2\bios.bin'
(Get-Item -LiteralPath 'D:\RouteB-work\T11-S17-CPU-20261130T172000Z\arms\r2\bios.bin').Length
# 2) 树内文件（以 GPU 候选源码为例）
Get-FileHash -Algorithm SHA256 -LiteralPath '7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/cand/cand_q02_s12.cu'
```

```bash
# 3) WSL 侧：产物与镜像
sha256sum /mnt/d/RouteB-work/T11-S17-CPU-20261130T172000Z/arms/r2/bios.bin /home/czz/t10/img/q02/image.bin
# 4) 12 题按 arm 求和（应得 base 58911088 / r2 58600401 / padmimic 58933047）
awk -F, 'NR>1{s[$3]+=$4} END{for(a in s) printf "%s %d\n", a, s[a]}' \
  '7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/evidence/runs-s17-13/per-question.csv'
# 5) GPU 原始周期（q02 候选应得 4861261）
grep -o '"cycles": *[0-9]*' '7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/runs/p2b-03/q02/candidate/rep1/result.json'
```

## 5 已知偏差与更正

1. **GPU 父版腿路径**：父版 4 条腿实际在 `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/runs/p2b-02b/q02/parent/rep1`（q06 同理）；`7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/candidate/manifest.json` 的 `simulation.parent_legs` 写成 `p2b-02` 是**错的**，以 `p2b-02b` 为准（只改文档，不改原 manifest）。
2. **v2 只作负结果**：v2（N1+N3+N4，124,288 B）相对 v1 慢 33,806 / 38,566 周期，已拒；只在 §3 第 9–12 条与 `candidate-v2/manifest.json` 出现，不进正向证据。
3. **过期静态文档**：`7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/static/equivalence.md`、`7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/static/disasm-notes.md`、`7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/build/notes.md` 里部分文字描述的是被取代的 124,064 B 版；当前身份以 `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/candidate/manifest.json`（124,200 B）为准。
4. **CPU 产物在树外**：`bios.bin` 与 `bios.elf` 在 `D:\RouteB-work\T11-S17-CPU-20261130T172000Z\arms\` 下，交付树内只有源码、补丁与原始记录；按 §1.2 的构建命令可重建。

一句话：**不改写任何原证据文件**，更正只写在本文档与 `anchors.json` 里。
