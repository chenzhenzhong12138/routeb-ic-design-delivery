# B/E4-volume.md · 打包展开体积（E4）重新计量

## 1 命令（与 tester round 0 同一条工具与参数）

    cd <workroot> && python3 package_delivery.py --plan-output <plan 输出路径>

tester 原文（`test/s13c1/report.md` 第 36 行 / 第 150 行）：`python package_delivery.py --plan-output …`，
原始输出 `test/s13c1/evidence/package_delivery.txt`（`"bytes": 1862112235`）与 `evidence/package-plan.json`。
本轮**工具、参数、工作目录都不变**；唯一差别是 plan 输出路径写到 `<run>/tools/package-plan-r1.json`，
以免覆盖 tester 的 `evidence/package-plan.json`。stdout 原文：`B/package_delivery-r1.txt`。

## 2 结果

| 项 | 值（B） |
|---|---:|
| 旧值（round 0，tester 实测） | 1,862,112,235（= 1.734 GiB） |
| **新值（round 1，减量后）** | **1305197329** |
| 阈值（WORKFLOW §5 E4，1.2 GiB） | 1,288,490,188 |
| 新值 − 阈值 | **+16707141**（仍超限） |
| 本轮净增（新值 − 1,297,166,596） | **8030733** |
| files | 12182 |
| 工具内置门 expanded_limit | 3221225472（3 GiB，与 profile 的 1.2 GiB 不一致，见 tester P2 第 3 点） |

## 3 减量做了什么（只移动，不删除）

- `E` 自身：**564,888,117 B → 5,801,117 B**（`du -sb`；判据 <10 MB **达成**），文件数 876 → 228。该 5,801,117 B 是重写本文件与 manifest 之前的实测值，两者合计 <40 KB，量级不变。
- 移出目标：`D:/RouteB-work/T11-S13-CPU-20261128T0800Z/offloaded/`（按原相对路径存放）。
  逐条清单（路径 / SHA256 / 字节 / 新位置）：`candidate/moved-out.tsv`。
- 移出类别（全部是可重建支撑物，重跑一次即重新生成）：
  1. `pkg/` 下运行期副本：`Vsim`、`sim.v`、`modules/`、`images/`、`sim_mem*.init`、`sim_rom.init`、`sim_sram.init`、`sim_config.js`、`sim_header.h`、`sim_init.cpp`，以及一条误建的回声路径 `pkg/7-审计与验收/…`（内含 test/rerun 的副本）。
  2. `C/runs/**` 每次运行拷贝的 `Vsim`、`modules/`、`sim_mem*.init`、`sim_*.init`、`sim.v`、`console.raw`、`sim.vcd`，以及 `run1.py` 顺带复制的成员目录 `<run>/<BID>/bios.*`（`pkg/bin/<BID>` 的副本）。
  3. `D/probe/build/`（插桩构建树，含两份 88 MB 的 `libc.a`）与探针运行目录的同类副本、`D/probe/**/rom/`。
  4. `test/s13c1/rerun/` 下与 2 同类的大件。
- **保留（未移，全部证据）**：`console.log`、`run.json`、`console.norm.digest`、`console.norm*`、`pgrep_before/after.txt`、`vsim.pid`、
  `C/runs/*/rom/bind_*.json`、`C/runs/*/rom/*.init`、`per-question.csv`、`pkg/bin/{M0,CTRL,CAND,PROBE}/bios.*`、
  `src/**`、`candidate/**`、`A/**`、`B/**`、`D/*.log`、`D/*.csv`、`D/probe/student_mini_native_nano.probe.c`、tester 的 `report.md` 与 `evidence/**`。
- **未删除任何文件**（`moved-out.tsv` 逐条可回溯）；未动 `M0-candidate/**`、`S7-artifact12/**`、`test/` 判定文档、`C/per-question.csv`、候选源。

## 4 残余超限的归属（按 plan.md §6 C1 的订正口径重写，2026-11-28T09:25+08:00）

**订正说明（原文错在哪）**：本节初版写「新值仍超阈值 16707141 B。扣掉本轮净增后仍是 1297166596 B，即既有开放门约 16.7 MB」，把「减量后的合计超限」错记成「既有部分」。按 C1 口径的正确拆分如下（全部为同单位 B）：

| 项 | 值（B） |
|---|---:|
| 本轮开始前的树体积（起点，C1 冻结值） | 1297166596 |
| 既有超限 = 起点 − 阈值 | 8676408 |
| 阈值（WORKFLOW §5 E4，1.2 GiB，**不变**） | 1288490188 |
| 本次实测（S13-CPU-P2 收口后，package_delivery.py --plan-output，原始输出 B/r2/package_delivery-r2.txt 与 <run>/tools/package-plan-r2.json） | **1305833396** |
| 文件数 | 12367 |
| 本轮超限 = 本次实测 − 阈值 | 17343208 |
| **本轮保留证据净增 = 本轮超限 − 既有超限 = 本次实测 − 起点** | **8666800** |
| 其中：s13c1 的保留净增 | 8030733 |
| 其中：本包（s13c2）新增 | 636067 |
| 工具内置门 expanded_limit（**不作判据**，plan.md §6 C2b） | 3221225472 |

## 5 结论（E4）

- E4 判 **BLOCKED(pre-existing + 本轮保留)**：既有超限 8676408 B 由 S7–S12 的封存证据推过线，本候选不承担，且**不得删既有封存证据**（证据完整性优先）；本轮保留净增 8666800 B 中，本包只新增 636067 B，已压在最小可解释集。
- 阈值 1.2 GiB（1288490188 B）不变；package_delivery.py 的 3 GiB 内置门与 WORKFLOW 的 1.2 GiB 不一致，按 C2b 以 1.2 GiB 为验收依据、不改工具不改阈值，移交后续「交付体积治理」专项，不在本 run 内处理。
- 因此 E4 在本 run 内不可能判 PASS，且与测量结论无关（测量不受体积门影响）。

本包（s13c2）新增的只有测量产物，逐条 SHA 见 `candidate/evidence-sha.json`：

- C/abl/<arm>/q*/ 与 C/runs12/<member>/q*/ 的 console.log、run.json、console.norm.digest、pgrep_before/after.txt；C/abl/*/rom/bind_*.json、C/runs12/*/rom/bind_*.json；
- C/ablation.csv、C/ablation.md、C/per-question-12.csv、C/summary-12.md、B/bios-sha-r2.csv、B/r2/ 下的 make 日志与 Makefile 两份、src/arms/ 下的四个臂源与生成器、tools/run_s13.sh 副本、candidate/manifest-s13c2.json。
- 可重建支撑物（Vsim、images、构建树、sim_mem*.init、modules/）全部留在 D:/RouteB-work/T11-S13-CPU-20261128T0800Z/ablation/ 下，未进交付树。
