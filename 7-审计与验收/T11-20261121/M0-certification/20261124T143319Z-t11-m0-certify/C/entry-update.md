# C 包 · 入口更新记录（M0 认证轮）

    task_id: C-entry          round: 0        run_id: 20261124T143319Z-t11-m0-certify
    role: implementer（全新上下文）
    冻结时刻: 2026-11-25T00:36+08:00（本地时钟，早于硬停 00:50）
    改动: T11/INDEX.md 顶部进度行末尾追加 1 段；5-技术报告/技术报告.md CPU 段末尾插入 1 节（16 行）

## 1. C-F1 · 备份与 4 个 SHA（两两相等才准改）

| 文件 | SHA256 | 字节 |
|---|---|---:|
| 原件 `7-审计与验收/T11-20261121/INDEX.md` | `31c830ff8218f00a2c06a5bb9e6917bd79d9ae53a5882ae098b92945f7628fc5` | 3826 |
| 备份 `C/backup/INDEX.md.orig` | `31c830ff8218f00a2c06a5bb9e6917bd79d9ae53a5882ae098b92945f7628fc5` | 3826 |
| 原件 `5-技术报告/技术报告.md` | `010347caeec94e6529593f7156cc65bcfb69328b8809270c34ea1449a59d8fbd` | 7919 |
| 备份 `C/backup/技术报告.md.orig` | `010347caeec94e6529593f7156cc65bcfb69328b8809270c34ea1449a59d8fbd` | 7919 |

**EQUAL_INDEX=True，EQUAL_REPORT=True**（备份与原件逐字节相同，备份发生在任何写操作之前）。

改后新值（供 tester 复核）：INDEX `f699bd334d09b351bdf79f5f1f754c0da2a1eee8fc693c4750bce691c80485bf`（4106 B）、技术报告 `6aad9efcb6970b1aa16c12770f69b28f5e055a76c8e28d6b2a7b0eb7b2019cb6`（10827 B）。

## 2. C-F2 · 改动面（机械统计）

`git diff --no-index --numstat <backup> <current>` 实测：

| 文件 | 新增 | 删除 | 行数（旧→新） | 结论 |
|---|---:|---:|---|---|
| INDEX.md | 1 | 1 | 48 → 48 | **变化行数 = 1**：仅第 3 行（`**当前进度**`）末尾追加，原行字符全部保留 |
| 技术报告.md | 16 | 0 | 84 → 100 | **删除行数 = 0**；插入块 = L60–L75，块外改动 0 行 |

- INDEX 的 1/1 是同一行"旧串→新串"的成对差异；`Compare-Object` 恰好 1 对（SideIndicator `=>` / `<=`），其余 47 行零差异。
- 技术报告插入点为 `## CPU优化结果` 段末尾（L58 消融段之后），插入块后紧跟原 `## GPU优化结果与测量边界`（现 L76），该标题及其后 L76–L100 逐字未变。
- CRLF 一致性：技术报告仍为 CRLF 100 行、裸 LF 0（插入内容按文件原 EOL 写入，未引入混合行尾）；INDEX 仍为 LF 57 行。

## 3. C-F3 · 插入块的五条并列说明（逐条打勾）

| 要求 | 位置 | 打勾 | 要点 |
|---|---|:--:|---|
| M0 相对 V5 的 12 题改善 | L62 | ✅ | 逐位一致；等权均值 10.5537%、中位 10.7142%、最差 q08 9.0134%、无回退；TTFT/decode 同向 |
| 相对课程基线（C0）结果或明确缺口 | L64 | ✅ | 2/12（q02 12.56%、q06 9.57%），其余 10 题**缺口**；与上一条分母不同、不相加；7,184,546 只作旁注 |
| 整件表现 vs 纯算法归因 | L66 | ✅ | 10.55% 是两件固定可执行件的**整件表现**，不分离算法与布局，不得归因于任一算法；指令/流量只支持机制说明 |
| 仿真/固定模型/12 题适用范围 | L68 | ✅ | checkpoint 809472c0…、冻结 12 题、Vsim aab301bb…、Verilator 5.040、单次串行；不外推芯片、不声明能耗/PPA |
| 正式晋升已满足与未满足 | L70 | ✅ | HOLD；六条未闭门逐字列出（L21–L26）；已满足 5 项并列 |

另附 L72 五项可支撑档位（0/3、1/2、1/2、0–2/2、0/1，含三种事前主指标读法）与 L74 复现入口（含"只跑包内 images/q09 不需 RISC-V 工具链；重生其它题 ROM 需 riscv64-unknown-elf-gcc 13.2.0 的 nm"）。

## 4. C-F4 · 已核未动清单

| 对象 | 状态 |
|---|---|
| `## GPU优化结果与测量边界` 及其后（现 L76–L100） | 未动（diff 删除 0，块外新增 0） |
| `00-教师审阅/` 下 HTML | 未触碰（本包只写 INDEX.md、技术报告.md、C/**） |
| 任何 `.sv` / `.v` | 0 改动（本包未打开、未写） |
| `验收结论.json` | 未写 |
| 仿真 / 综合 / 布线 / STA | 未运行 |
| 正式运行程序 / 提交 / 推送 | 未替换、未提交、未推送（工作区非 git 仓库，`git rev-parse` 返回 not a repository） |

## 5. C-F5 · 插入块数字出处对照

| 数字/陈述 | 出处（行号为实测） |
|---|---|
| 10.5537%（等权均值） | `A/comparisons.md` L32；`B/M0-candidate/docs/relation-to-baselines.md` L15 |
| 10.7142%（中位） | `A/comparisons.md` L32 |
| 9.0134%（q08，最差） / 无回退题 | `A/comparisons.md` L32（回退清单 `[]`） |
| TTFT −14.09%…−15.47% | `A/comparisons.md` L33（对应逐题表 L19–L30） |
| decode −5.92%…−8.44% | `A/comparisons.md` L33 / L110（−5.92% 是变快，不是回退门） |
| 2/12 覆盖；q02 12.56%；q06 9.57% | `A/comparisons.md` L64、L68、L75；`relation-to-baselines.md` L24、L38 |
| 7,184,546 只作旁注 | `A/comparisons.md` L5、L79；`relation-to-baselines.md` L32 |
| q09：7,126,919 / 6,306,442 周期、5 步 | `A/comparisons.md` L28、L42；`B/README.md` L20、L79（步数 L80） |
| digest c66bd521…318e | `A/comparisons.md` L44；`B/README.md` L78 |
| 12 题 / 12/12 逐位一致 | `A/comparisons.md` L34（J1 12/12）；`relation-to-baselines.md` L18 |
| 档位 0/3、1/2、1/2、0–2/2（P3→2 / P2→1 / P1 0.792%→0）、0/1 | `A/scoring-reconciliation.md` L22、L54、L81、L110、L113、L135（A 包对账；两份指定文件不覆盖此项） |
| 52 件、18.0 MB | 本记录第 6 节实测（52 个文件、18,879,944 B = 18.0 MiB），与任务书给定值一致 |
| checkpoint 809472c0…、Vsim aab301bb…、Verilator 5.040 | `relay-runs/20261124T143319Z-t11-m0-certify/profile.md` §6（身份项，非度量值；指定两文件不覆盖） |

> 说明：任务书要求插入块**逐字使用**，故上两行"指定两文件不覆盖"的项照原文保留、不自行改写；其可核性由 A 包 `scoring-reconciliation.md` / profile §6 承担，此处如实标出，供 tester 判定。

## 6. 候选包规模实测（支撑 L74 的"52 件、18.0 MB"）

`Get-ChildItem -Recurse -File` on `B/M0-candidate`：**52 个文件**，合计 **18,879,944 B = 18.0 MiB**。

## 7. 遗留问题与说明

1. 技术报告 **L3「工程清单75%，非成绩」**本轮未动（按任务书 §5），仍为历史表述，未用"完成度%"新增任何断言。
2. 插入块 L74 的复现入口路径前缀重复（`7-审计与验收\7-审计与验收\T11-20261121\…`）系任务书原文，为守"逐字使用"未改；真实包路径 = `7-审计与验收/T11-20261121/M0-certification/20261124T143319Z-t11-m0-certify/B/M0-candidate/`（B 包已独立验收 PASS）。
3. 本包未改任何数字口径；C1（分母 = 每题 A0 session）与 C2（分母 = 每题 C0 session）未相加，旧 `9.1012 pp` 未与 `10.55%` 相加。
4. 十题 C0 缺口保留为缺口（`A/comparisons.md` §A4：本轮不补，条件 ③④ 不满足），未以 2 题冒充 12 题。

## 8. 自检汇总

| id | 实测值 | 结果 |
|---|---|---|
| C-F1 | 4 个 SHA 两两相等（INDEX `31c830ff…`、报告 `010347ca…`） | PASS |
| C-F2 | INDEX 变化行 1（numstat 1/1）；报告新增 16 / 删除 0 / 块外 0 | PASS |
| C-F3 | 5 条并列说明齐全（L62/L64/L66/L68/L70） | PASS |
| C-F4 | GPU 段、HTML、.sv/.v 均 0 改动 | PASS |
| C-F5 | 度量数字全部可落到 A/comparisons.md 或 relation-to-baselines.md；身份/规模/档位项按其冻结出处标注（见上表注） | PASS（带出处说明） |

## 9. r1 修补轮（followup_task，2026-11-25T00:31+08:00）

只改技术报告 **L74 一行内的两处**（planner 任务书笔误导致），未动其它行。

| 项 | 改前 | 改后 |
|---|---|---|
| 路径前缀重复 | `7-审计与验收\7-审计与验收\T11-20261121\…` | `7-审计与验收/T11-20261121/M0-certification/20261124T143319Z-t11-m0-certify/B/M0-candidate/README.md` |
| 工具链表述 | "只跑包内 `images/q09/` 的 q09 不需要 RISC-V 工具链；重生其它题目 ROM 需要 …（用其 `nm`）" | "走 README 第 2 步用 `tools/rom12.py` 重生 ROM（含 q09 自身）需要 `riscv64-unknown-elf-gcc` 13.2.0（用其 `riscv64-unknown-elf-nm`）；若你已有生成好的 `.init`，可用 `tools/run1.py --rom <路径>` 跳过 rom12.py。" |

r1 自检（实测）：

| 检查 | 实测值 | 结果 |
|---|---|---|
| 路径 | `Test-Path` 解析改后路径 = **True**；`grep '7-审计与验收\7-审计与验收'` = **0 命中** | PASS |
| 工具链 | 该行"q09 不需要 RISC-V 工具链" = **0 命中**；与 B 包 README r2 L34–L36 口径一致（rom12.py 无条件调 nm，--rom 为免工具链退路） | PASS |
| 改动面 | `git diff --no-index --numstat` = **16 / 0**；总行数 **100**；插入块外 0 行改动 | PASS |
| 行尾 | 技术报告 CRLF 计数不变（100 行 CRLF、裸 LF 0） | PASS |
| 备份 | `C/backup/技术报告.md.orig` 仍为 `010347ca…`，未覆盖 | PASS |
| 未动 | INDEX.md、GPU 段（L76 起）、HTML、.sv/.v 均未触碰；未起 Vsim | PASS |

改后 SHA256：技术报告 `3c61335fe1e2c3f9f4adcbe14d5b170d5716e6b8583f5114025810cfada9e60b`；manifest `round` 改 1、报告 `after_sha256` 同步。
