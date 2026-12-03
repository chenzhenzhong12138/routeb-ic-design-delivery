# test/A · A-scoring 独立复核（round 0）

    task_id: A-scoring   round: 0   tester: tester-a-scoring（全新上下文）
    manifest: tasks/A-scoring/candidate/manifest.json  frozen_at=2026-11-24T23:24:58+08:00
    复核对象 SHA（我未重算，仅按 manifest 认定其为被复核版本）
    只读，未跑 Vsim、未重建、未重跑 12 题、未改 A/**。

## 1. 结论：**FAIL**

算术与身份核得住（T1/T2 全对），但 **T3 存在事实错误**（open_gates 实际 6 条，A 写 7 条），
且 **T4 有一处语义冲突**（operator_gain 同时写 band=0/3 与 status=本轮未审）。
本判定**不涉及档位高低**，也不涉及是否应正式晋升。

## 2. T1 · C1（12 题）独立重算 — **PASS**

我自己从 `S7-artifact12\A\runs\{A0,M0}\<q>\run.json` 读 `cpu.cycles` 重算 `r(q)=100×(S_A0−S_M0)/S_A0`，
**每题分母 = 该题自己的 A0 session**（12 个互不相同，与冻结分母表逐值一致），未出现共用分母，`X0=7,184,546` 未出现在任何分母位置。

| q | S(A0) | S(M0) | 我算的 r% | A 报的 r% | 差(pp) |
|---|---:|---:|---:|---:|---:|
| q00 | 4,549,606 | 4,019,696 | 11.6474 | 11.65 | −0.0026 |
| q01 | 4,539,069 | 4,012,519 | 11.6004 | 11.60 | +0.0004 |
| q02 | 3,667,981 | 3,260,783 | 11.1014 | 11.10 | +0.0014 |
| q03 | 7,331,556 | 6,577,412 | 10.2863 | 10.29 | −0.0037 |
| q04 | 7,330,218 | 6,573,226 | 10.3270 | 10.33 | −0.0030 |
| q05 | 7,331,046 | 6,575,065 | 10.3120 | 10.31 | +0.0020 |
| q06 | 13,142,249 | 11,951,180 | 9.0629 | 9.06 | +0.0029 |
| q07 | 12,538,926 | 11,406,346 | 9.0325 | 9.03 | +0.0025 |
| q08 | 11,945,185 | 10,868,518 | 9.0134 | 9.01 | +0.0034 |
| q09 | 7,126,919 | 6,306,442 | 11.5124 | 11.51 | +0.0024 |
| q10 | 7,117,768 | 6,299,830 | 11.4915 | 11.49 | +0.0015 |
| q11 | 5,735,256 | 5,089,604 | 11.2576 | 11.26 | −0.0024 |

- 我的聚合：**mean 10.5537 / median 10.7142 / min 9.0134（q08）/ regressions []** —— 与 A 报的四个值**逐位相同**。
- 12 行最大偏差 0.0037 pp，全部是"保留两位小数"的舍入残差，无抄录错误。
- A 的"抽查 3 题"（q00/q06/q09）我完全复现（11.6474 / 9.0629 / 11.5124），且三题 digest 与 `freeze-12q.md §5` 一致。
- 全 12 题 `A0.digest == M0.digest`，支持"逐位一致"；但这只支撑 token 一致性，不支撑回答合理性（见 §6）。
- 原始表：`test/A/evidence/t1-recalc.csv`。

## 3. T2 · 身份 6 项 SHA 现场重算 — **PASS**

| # | 件 | 我算的 SHA256 | 字节 | A 报 | match |
|---:|---|---|---:|---|---|
| 1 | M0 源码 `combined_nano.c` | `c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0` | 12,413 | `c20ddd35…84c0` | **是** |
| 2 | M0 bios | `5aa7a54dcdb66845f60668ebbcc54218fb7d1c0fd7ce344b8f4472fca7d26432` | 46,332 | `5aa7a54d…6432` | **是** |
| 3 | Vsim | `aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf` | 11,848,488 | `aab301bb…24cf` | **是** |
| 4 | checkpoint `ptq.npz` | `809472c0b65cab930dbf05254f23bf6dd4a13f3b6b6ee76f08e4c086a9446b74` | 15,483 | `809472c0…6b74` | **是** |
| 5 | 24 份逐题 ROM | 24/24 与 `A/bind12.csv`（`fc147ea3…`）的 `init_sha256` 相等；bad=0、missing=0 | 各 ~103 KB | 同上 | **是** |
| 6 | 12 题 digest | 12/12 与 `freeze-12q.md §5` 逐位相同（q00 `b32cfaa8…` … q11 `c6bc4e13…`） | — | 12/12 | **是** |

- 路径核实：源码在 `D:\RouteB-work\T11-S7-followup-…\src\combined_nano.c`（A 的 §1 第 1 行只写"能，需在 B 包定位"，未给实测值——我现场定位并算出，与冻结值一致，故不构成 T2 缺陷）。
- checkpoint 路径由 `S0/SOURCE-BINDING.json` L152/L154 给出（`student-mini-v1-cpu-gpu/sources/build/student-mini/native-nano/876398ea…/ptq.npz`），在位且 SHA/字节数都对。
- 旁证（不在 6 项内，供对账）：A0 `V5_nano.c`=`1f8ade4e…3512`(11,721 B)、C0 `combo_nano.c`=`b3ccf5cb…8225b`(11,195 B)、A0 bios `125210f5…177b`(46,132 B)、C0 bios `026855f4…f248`(45,996 B) 全部与 A 所报一致。
- 原始表：`test/A/evidence/t2-sha.txt`。

## 4. T3 · open_gates 到底 6 条还是 7 条 — **FAIL（事实错误：实际 6 条）**

**依据文件与行**：`7-审计与验收/T11-20261121/S0/audit-after.json`（SHA `a502c0ac…7b52`，`checked_at 2026-11-21T07:20:32Z`）

- **L20**：`"open_gates": [` … **L26** `]` —— 数组里**只列 6 条**，逐条为：
  1. L21 `原物理来源仍18项未匹配，新硬件单独验收`
  2. L22 `映射后整机等价、布局布线及提取后时序未闭环`
  3. L23 `功耗与能耗证据未完成`
  4. L24 `GPU Nano优化前后交互性能对照未完成`
  5. L25 `最终ZIP/CRC与完整干净环境复现未完成`
  6. L26 `正式优化晋升仍HOLD`
- **L7/L8**：`formal_promotion = HOLD`、`physical_signoff = false`；**L10**：`gpu_baseline_1000_sealed = true`。
- `S0/PARENT-CHAIN.md`：**L96** 写 `audit_delivery.py.open_gates（6 项）`；**L101** 写"这 6 项在 `audit_delivery.py` 的 `open_gates` 里逐条列明"。→ profile 冻结的"6 条"与原始产物一致。

**A 的错在哪**：`audit_delivery.py` **L19** 是条件分支 `if not gpu['full_board']:open_gates.append('完整1000条候选板尚未独立封存')`，**L20** 无条件追加 6 条。
A 抄的是"L19 分支为真"时的**最坏字面量集合（7 条）**，而 S0 实际封存的产物是"L19 分支未触发"的输出（6 条）。
多出的第 1 条 `完整1000条候选板尚未独立封存` 还与同文件 L10 `gpu_baseline_1000_sealed=true` **直接矛盾**——即 A 把一条已被推翻的门当成了当前未闭门。
A 自称"第 1 条由 `gpu['full_board']` 为假触发"（`evidence-binding.md` §4 说明段），但在原始产物里该条件当时为真，属**未核实的推断**。

**判定**：实际 6 条 → A 的"7 条"是事实错误 → **T3 FAIL**（不涉及它是否应 HOLD，HOLD 本身各方一致）。

## 5. T4 · 档位/状态自洽 + 条款逐字 — **不自洽（FAIL 级缺陷 1 处 + 1 处区间越界）**

条款逐字核对（拿 A 的 `clause_verbatim` 到 `7-审计与验收/老师网页合同快照/rubric.json` 做**子串**匹配，不近似）：
**5/5 全部命中原文**，`points` 3/2/2/2/1 **全部正确**。

| item | points | band | status | band_condition 非空 | 自洽判定 |
|---|---:|---|---|---|---|
| operator_gain | 3 ✓ | `0/3` | `本轮未审` | 非空（写"无条件"） | **冲突**：一边说没审，一边给出确定的 0/3 并标注"无条件"；且 `scoring-reconciliation.md` L30 直接断言"本项 0 分"。模板 §3 明令"不把本轮未审写成 0 分" |
| promotion | 2 ✓ | `1/2` | `已有证据` | 非空 | 自洽（但与 T3 的"7 条"绑定，见 §4） |
| attribution | 2 ✓ | `1/2` | `已有证据` | 非空 | 自洽 |
| nano_gain | 2 ✓ | `1–2/2` | `条件成立后可申报` | 非空 | **区间越界**：自身 `band_condition` 与 `scoring-reconciliation.md` L109/L113 都承认"旧预登记 P1(0.792%) → 0/2"，却把区间写成 `1–2/2`，漏掉了自己列出的 0 端 |
| side_effects | 1 ✓ | `0/1` | `条件成立后可申报` | 非空 | 自洽 |

- `nano_gain` 的"三种读法"**是保留的**：CSV 的 `band_condition` 与 `scoring-reconciliation.md` L104–L109 的 3×2 表把 P1/P2/P3 × (A0/C0) 全部列出，旧 P1=0.792% 也单列，**没有只挑最高那行**（它给的 P3=2/2 只是三读法之一并标了"待教师确认"）。这一项**不算缺陷**。
- 结论：`self_consistent = false`，缺陷 2 处（1 处模板硬禁，1 处区间与自身条件不符）。

## 6. T5 · 措辞越界 — **0 处越界断言（1 处继承自 T4-1 的"0 分"断言）**

扫描范围：`A/00-inputs.md`、`A/score-evidence.csv`、`A/scoring-reconciliation.md`、`A/comparisons.md`、`A/evidence-binding.md`、`tasks/A-scoring/candidate/notes.md`。

| 检查项 | 结果 |
|---|---|
| 旧 `9.1012 pp` 与本轮 `10.55%` 相加 | **0 处**。5 次出现全部是"不得相加"（reconciliation L152、comparisons L6/L49、evidence-binding L38、notes L16） |
| 把 `7,184,546` 当所有题分母 | **0 处**。4 次出现全部是"只作旁注 p(q)/不得当分母"（comparisons L5/L79、evidence-binding L39、notes L16） |
| 把 q06 `−5.92%` 读成贴近回退门 | **0 处**。3 次出现全部写"是**变快** 5.92%，不是贴近 5% 回退门，不据此加测"（comparisons L110、reconciliation L123、notes L16） |
| "12 题输出一致 = 开放回答满分" | **0 处**。comparisons L108 写的是 `≠`；evidence-binding L64 把"回答合理性"列为未审 |
| "硬件未改 = 功耗为零" | **0 处**。reconciliation L146 明写"不得写 `Δpower=0` 或'功耗不变'"；side_effects 行写"未测 ≠ 0" |
| "全项目通过"/"完成度"/猜总分 | **0 处**。reconciliation L5/L152、notes L17 均写"不给总分/不含总分"；未见任何"全项目通过" |
| 把正式晋升写成已完成 | **0 处**。全部写成 `HOLD` 或"不构成正式晋升" |
| **把未知项写成 0** | **1 处**：`scoring-reconciliation.md` L30"本项 0 分且无可用来源"（对应 operator_gain，status 自称本轮未审）——与 T4-1 同一根因 |

原始 grep：`test/A/evidence/t5-grep.txt`。

## 7. 边界声明

- 本报告只判 T1–T5：算术、身份、分母、口径自洽、措辞越界。**不判档位高低**（档位是教师口径），**不判是否正式晋升**。
- 全程未运行 Vsim、未重建、未重跑 12 题、未写 `A/**`、未删文件、未改旧证据/旧 profile/评分标准、未提交推送、未申请权限。
- 只写 `test/A/**`。
