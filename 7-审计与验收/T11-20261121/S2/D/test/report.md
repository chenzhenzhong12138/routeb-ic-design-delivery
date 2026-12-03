# S2-T-D · test/report.md（tester-d，round 1，独立验收）

    task_id: S2-T-D    round: 1    role: tester（全新实例，禁 fork，只起一次）
    manifest: S2/D/candidate/manifest.json（frozen_at 2026-11-22T03:58:25+08:00，task_id S2-T-D，round 1）
    判定对象: S2/D/{decision.md, ceilings.csv, candidate/manifest.json}
    边界: 只读 + 只写 S2/D/test/**；未跑 build、未改任何 S2 产物、未改判据/阈值/选择规则
    本轮与上一轮: 无上一轮（本 task 首测；D 为 round 1，无"重测继承"问题）
    判据条数说明: 任务书 §2 列 11 条（F1-F8、E1、S1、S2）；指令里说的"13 条"与任务书不符，
                 以任务书 11 条为准逐条判定，另加 §1 的 A1-A3 三项自算。

## 0. 一句话结论

三行 ceiling 全部由我自算复现（差 <= 1e-4，远小于 0.01）；gate 判定、选择四步、四句话、UB 口径、
L1 reducible_fraction 语义、"未改动上游" 全部成立 → **VERDICT: PASS**。
登记 2 条不影响判定的文字缺口（R1/R2），供 S2-REPORT 采纳。

## 1. 必须自算（A1-A3，命令与输出见 evidence/A1-A3-recompute.txt）

| # | 我的算式 | 我的值 | D 的值 | 差 | 判 |
|---|---|---|---|---|---|
| A1 | 8.2506 x (2,556,800 − 943,168)/1e6 = 8.2506 x 1.613632 | 13.313432 -> 13.3134 | 13.3134 | 0.00003 | 一致 |
| A2 | 34.25 x 0.140461（= 34.25 x 14.0461/100） | 4.810789 -> 4.8108 | 4.8108 | 0.00001 | 一致 |
| A3 | 17.10 x 0.30 ；敏感性 17.10 x 0.3606 | 5.1300 / 6.16626 -> 5.1300 / 6.1663 | 5.1300 / 6.1663 | 0.00000 / 0.00004 | 一致 |
| 附 | share = 100 x 1,613,632/2,556,800 | 63.1114 | 63.1114 | 0.0000 | 一致 |

入参回源：V0 ibus=2556800（S2/A/pairs.csv V0 行）、slope=8.2506 与 ibus_min=943168（S2/C/results.json#ibus）、
quantize 份额 34.25（S1/T-C/results.json#passB.blocks[quantize].share_pct）、div_share=0.140461（S2/C#div）、
p3 7.36+9.74=17.10（S1/T-C#passB.blocks）。**结论列未抄 D，全部自算后比对。**

## 2. 逐条判据（id|判定|实测）

| id | 判定 | 实测 |
|---|---|---|
| F1 | PASS | 自算 13.3134 / 4.8108 / 5.1300 与三行完全一致，最大差 0.00003（<=0.01）；另 ceilings.csv 三行 share x reducible = 13.313413 / 4.810789 / 5.130000，与 ceiling_pp 差 <= 0.000013（4 位舍入） |
| F2 | PASS | G-L1：r2=0.969287>=0.50 过、pin_feasible=no 不过 -> 淘汰（D 的判据式两子项都写对，未把"过"写成"不过"）；G-L2：14.0461%<20% -> 淘汰；G-L3：5.1300 >= 2x0.0066=0.0132（余量 5.1168）-> 过；G-M 三行 >=0.0132 |
| F3 | PASS | §3 四步齐：①淘汰（L1/L2，带 gate 号）②幸存者取 max（唯一 L3）③并列规则显式"不触发"+ 稳健性 0.3192<=0.5 ④NONE 不成立；结论 L3 与 gate 表一致（详见 evidence/gate-selection.txt） |
| F4 | PASS | 四句齐：① L1 不可兑现（13.3134 跨 build 方差上界 + S2/A ibus 钉死后仍 −1.73pp）② L2 4.8108<5.1300 且 SC2（14.0461%<20%）③ 5.827=1.3035+4.5235、UB 4.5309 ④ 边界：无收益/未改硬件/未写收据/上限非已得 |
| F5 | PASS | 4.5309 出现 3 次（decision §0/§4③、manifest.ub_arith_pp）；4.5308 在 decision §4③ 明注"三位截断"+ manifest.ub_note + notes §5.3 各 1 次；"4.524266 + 0.0066 = 4.530866 -> 4.5309" 自算成立（decision 与 manifest 两处都有；原文摘录见 evidence/ub-and-f6-quotes.txt） |
| F6 | PASS | "4.5235" 在 D 包内 3 次（decision §4③ x2、notes §5.4 x1），每次均称"代码改写（贡献）"并带约 0.4700 取指；"算术贡献"全文仅 1 次，且是"S1 的「算术贡献 = 0.000%」不成立"这一必需的重写句；无"算术贡献=4.5235"字样 |
| F7 | PASS | 8 列 x 3 行（表头 8 列，三行列数 [8,8,8]）；share x reducible = ceiling 程序可核（偏差 <= 0.000013）；L1 语义：decision §2 写"换算系数 8.2506x2.5568/100=0.210951 … ceilings.csv 的 reducible_fraction 即此值"+"方差上界、不可兑现"，notes §3 写"不是「可交付比例」… 真实可交付比例是 0（pin_feasible=no）"→ 两义齐全（CSV 自身缺脚注，登记 R1） |
| F8 | PASS | 7 个输入自算 sha256 与 manifest.inputs_readonly 逐位一致（pairs.csv 4640e63a…、controlled-method c953a79f…、C/results 5c6a5b4a…、B/pairs 6a1abb45…、B/algebra 43c3d1de…、B/verdicts 231ffb6d…、T-C/results 883f2c5e…），7/7 OK |
| E1 | PASS | S2 全树 1,330,683 B = 1.2690 MiB <= 20 MiB；S2/work/ 不存在；frozen_at 之后 S2 内被改动的文件只有 D/candidate/manifest.json（manifest 自身，在 S2/D 内）→ 只新增 S2/D/**，A/B/C 零改动 |
| S1 | PASS | "为什么不是另外两个"各一句 + 各带数值：L1 → pin_feasible=no / 13.3134 方差上界 / −1.73pp；L2 → 14.0461%<20% 且 4.8108<5.1300（两个数）；L3 选取理由 = 唯一幸存 + 5.1300 |
| S2 | PASS | 三个候选各给端到端上限且代入数字：13.3134（8.2506x1.613632）、4.8108（34.25x14.0461%）、5.1300（17.10x30%，敏感性 6.1663）；决策书 §2 与 ceilings.csv 双处一致 |

## 3. F7 专查：L1 reducible_fraction 的语义（planner 点名的软点）

- 事实链：L1 的"可削减比例"若按字面理解应为 (V0−min)/V0 = 63.11%，但 D 把 63.11% 放 share_pct，
  把 0.210951 放 reducible_fraction，使 "share x reducible = ceiling" 与 L2/L3 的写法对齐。
  0.210951 = 8.2506 x 2.5568 / 100（我自算 0.21095134），量纲是 "pp / 1% ibus"，是**斜率换算系数**。
- 真实可交付比例：pin_feasible=no（pin_knobs=no，-falign 与 V0 逐位相同 = NOOP），故为 **0**。
- 两义落点：decision.md §2（"换算系数…ceilings.csv 的 reducible_fraction 即此值"+"不可兑现"）；
  candidate/notes.md §3（"不是「可交付比例」，而是斜率换算系数…真实可交付比例是 0"）。
- 我的判定：**语义已写明，PASS**；但 ceilings.csv 的表头/脚注**本身**未带该注（plan §20 的原话是"在表头或脚注写清"），
  单看 CSV 的读者仍可能把 0.210951 读成"可削减 21%"。→ 登记 R1（建议性，不构成 FAIL：CSV 该行已写"不可兑现"，
  且 decision/notes 两处冻结文件已写明语义，manifest sha 可证）。

## 4. 登记项（不影响判定）

- R1（F7，建议）：给 ceilings.csv 加一行脚注，或把列名改为 reducible_fraction_or_slope_coef，写明 L1 行该列 = 斜率换算系数、真实可交付 0。
- R2（F4/F7 交叉引用，建议）：notes §3 说"这一点写在 decision.md §4①"，但 §4① 的原话是"方差上界、不是收益"，
  未出现"可交付比例 0"；建议 §4① 直接补"真实可交付比例 = 0"一句，使引用自洽。

## 5. 自检回答

- 「这条 PASS 是我算出来的，还是他告诉我的？」→ A1-A3、share、三行乘积、7 个 sha、S2 体积、gate 两个子项，全部自算；
  4.5235/4.5309/UB 这类"已封存的上游数"我按 B/plan 回源核对，不自称重算。
- 「这一轮测的 manifest 和上一轮是同一个吗？」→ 本 task 首测（round 1），无上一轮；manifest 3 个交付件 sha 与实测一致。
- 未发现需要 FAIL 的项（阈值、规则、上游 SHA、体积、语义均对），也无需要 BLOCKED 的外部缺失（8 个输入全部可读、7 个上游 sha 吻合）。

## 6. 证据清单

- test/evidence/A1-A3-recompute.txt —— 三项自算的算式、命令（node -e）与输出、与 D 的差
- test/evidence/hashes-and-size.txt —— 7 个输入 sha + 3 个交付件 sha、S2 全树体积、work/ 不存在、frozen 后改动面
- test/evidence/ceilings-structure.txt —— CSV 8x3 解析、三行乘积、L1 行原文、语义落点
- test/evidence/gate-selection.txt —— 三个 gate 逐子项代入、选择四步逐步核对
- test/evidence/ub-and-f6-quotes.txt —— 4.5309/4.5308/4.5235/「算术贡献」在 decision、manifest、notes 中的原文与出现次数

VERDICT: PASS
