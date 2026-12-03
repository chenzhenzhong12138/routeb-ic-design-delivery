# S8-B · 课程口径对账（contract-check.md）

    task_id: S8-B   role: implementer   round: 0   run: 20261125T114711Z-t11-s8
    唯一依据: 7-审计与验收/老师网页合同快照/rubric.json（214 行, mtime 2026-11-19 14:10:29）原文 + 同目录已有文件清单。
    引文一律带行号；行号按该文件 1-based 实际行计。不做推理延伸：原文没写的，本文件写「合同未表述」。

## 0. 快照范围与「已有确认记录」的实际状态

- 目录内 8 个文件：rubric.json、spec.json、source.json、numeric-path-contract.json、python_runtime.json、litex_runtime.json、gpu_compiler_runtime_catalog.json、vortex_verilator_archive.json（本包只读列目录，未逐个展开）。
- **没有单独的「教师确认 / 主指标确认」记录文件**。因此下文凡涉及「课程是否确认」，只能按 rubric.json 原文判断，不能按某个确认件判断。
- 全文出现的分数权重、门槛、聚合方式，都出自 rubric.json；本包不另立第二来源。

## 1. 主指标（P1 / P2 / P3）有没有被课程确认？

**待确认。**

- 合同只要求「优化前确定主指标：P1 首 token、P2 每 token 解码、P3 完整会话」，并紧接着要求「所有三个指标仍需报告」（rubric.json:166，路径 optimization → items[nano_gain] → evidence）。
- rubric.json 全文**没有**任何字段指定三者中哪一个算主指标；nanogain 的分档（2%/10%）对三个指标都适用（同上 166 行）。
- 因此「课程认可某一主指标」这件事在合同里**没有依据**，只能记「待确认」，缺的是：课程/教师对 P1 或 P2 或 P3 的书面确认。
- 项目内部的 primary_metric=ttft 记录在 8-本轮实验/nano-fixedrom-baseline-…/status.json，同文件自己写明「new experiments only, not retrospective registration of historical runs」——那是实验台账自注册，不是课程确认，不能当合同依据。

## 2. 三条口径对 CPU 选型意味着什么（逐条引原文）

**(a) 六个 baseline 等权平均**
原文（rubric.json:63，correctness → items[cases] → evidence）：
> 「每类先按冻结 case×seed 通过率计算，再对六个 baseline 等权平均。缺项按失败，不准增加简单题稀释失败。」

直接含义（只按原文直述）：正确性按**六个 baseline 等权**合并，缺项等于失败，不允许用简单题稀释。对 CPU 选型：候选件（Q0/M0/V5 中的任何一件）不是计分主体，六基线等权是分母；任一类缺件按失败计。本包不评价任何候选在该口径下的得分。

**(b) 逐 case/seed 按冻结权重取几何平均**
原文（rubric.json:192，rules[3]）：
> 「相同输入、seed、工作量、时钟及模型；逐 case/seed 比值按冻结权重取几何平均。」

直接含义：收益的合并方式是**比值的几何平均**，且前提是同输入/同 seed/同工作量/同时钟/同模型。对 CPU 选型：本项目 profile §5 的「6 题等权算术平均 + 中位数 + 最差题」**不是**合同的聚合方式；本包对账出的 2.2717%（S8-A）与任何几何平均值都不能互相替代，也不能写成课程收益。

**(c) 受约束指标回退 >5% 不能有效晋升**
原文（rubric.json:195，rules[6]）：
> 「其他冻结性能用例或受约束指标回退超过 5%，不能有效晋升。」

直接含义：只要**其他冻结用例或受约束指标**回退超过 5%，晋升无效。对 CPU 选型：主指标有收益也不够，回退门必须同时成立；这条与 profile §6 的 D3（任一受约束指标回退 ≤5%）同义，两处引用的是同一把 5% 尺子。

（补充口径，不带结论：晋升档位原文见 rubric.json:152「缺失/无效 0；完整正确但收益不足的 HOLD 1；通过全部门槛且直接父链有效的 PROMOTE 2」，即「收益不足」的 HOLD 与「全门通过」的 PROMOTE 是两个档；profile §2 已把当前状态记作 1/2 HOLD，本包不改动。）

## 3. 课程对基线身份的表述（3d45d0a4 = 课程参考包派生 baseline）

**合同未表述，属项目内部口径。**

- rubric.json 全文只有两处以 baseline 为词：rubric.json:63（「六个 baseline 等权平均」）与 rubric.json:196（「错误候选不能替换正确 baseline；诚实保留失败不会抹去 baseline 已得分」）。两处都**没有**给出任何 SHA、也没有「课程参考包派生」的表述。
- 「student-mini-v1 参考包 → baseline 3d45d0a4…」这条派生关系只出现在项目内部文件：7-审计与验收/T11-20261121/S0/PARENT-CHAIN.md §0 链条总览与 §5 复核命令。
- 因此若报告要写「相对课程基线」，必须先说明该 baseline 是**项目内部认定的课程参考包派生件**，不能写成课程合同指定的基线。

## 4. 与 Nano 正确性有关的合同原文（只作边界，不作判据）

- rubric.json:69（correctness → items[nano] → evidence）：「冻结模型的 token 一致性与开放表达的质量分别检查。」——即 token 逐位一致与回答质量是两件事，12/12 逐位一致不能替代开放表达质量。
- rubric.json:198（rules[9]）：「真实性争议交教师人工复核，网页不自动判学术不端或整门课程零分。」——真实性类结论不由本包出。

## 5. 三态汇总

| 问题 | 结论 | 依据 |
|---|---|---|
| 主指标 P1/P2/P3 是否被课程确认 | **待确认**（缺：确认记录） | rubric.json:166 只要求「优化前确定」，未指定哪一个 |
| 三指标是否必须全报 | **是**（合同明文） | rubric.json:166「所有三个指标仍需报告」 |
| 收益聚合口径 | **几何平均**（合同明文），与本项目算术平均不同 | rubric.json:192（rules[3]） |
| 5% 回退门 | **合同明文，与 profile D3 同义** | rubric.json:195（rules[6]） |
| 六 baseline 等权 | **合同明文**（正确性计分口径） | rubric.json:63（cases.evidence） |
| 3d45d0a4 是否为课程指定基线 | **合同未表述，属项目内部口径** | rubric.json 无 SHA 字段；出处 S0/PARENT-CHAIN.md §0 |

## 6. 边界

- 本文件只做「合同原文 ↔ 项目现状」的对读，不评档、不换算分数、不判断任何候选是否晋升。
- 未使用 rubric.json 以外的任何口径来源；未读老师 session 记录；未改 rubric 或任何合同文件。
