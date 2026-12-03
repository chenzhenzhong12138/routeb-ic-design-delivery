用 relay 执行：

目标：完成 T11-S1（测量阶段），产出三个可用于 S2 决策的数：
1) σ_layout —— 语义等价、仅代码落位不同时端到端周期的散布
2) 73.55% 残差的分块占比
3) 父版 12 题逐题计数（用于解 PARENT-CHAIN 的 G4/G8）

工作区：当前目录（D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付）

先读（planner）：
- WORKFLOW.md
- 7-审计与验收/T11-20261121/ROUTE.md
- 7-审计与验收/T11-20261121/EVIDENCE.md（特别是 §3 残差表、§7 未验证前提）
- 7-审计与验收/T11-20261121/PLAN.md
- 7-审计与验收/T11-20261121/S0/S0-REPORT.md
- 7-审计与验收/T11-20261121/S0/PARENT-CHAIN.md

允许改动：
- 新增 7-审计与验收/T11-20261121/S1/ 下的一切
- 为测量插入 cycle 计数时，只能改副本；不得覆盖任何已封存的交付源码

不允许：
- 改 .sv/.v；synth/place/route/STA
- 重跑或重封存任何已有证据；写"验收结论.json"；更新 HTML
- 批量删除（只允许移动；删除仅限 __pycache__）
- 同一时刻并行两个 Vsim 或 native_nano

验收标准：
- 任务A：核实 operator_cycles 的产生方式（是否嵌套重复计数），结论落文件；结论为"需重算"则本 run 停止
- 任务B：10 个语义等价变体，每个 token/hidden/logits 与 V0 逐位一致（否则该变体作废）；给出 σ 数值与判定（<0.5pp / 0.5–2pp / >2pp）
- 任务C：分段之和与 session 之差 ≤2%；给出最大的单块及其单次成本
- 任务D：父版 12 题逐题 token/三指标/计数器齐全，只采集不下结论
- 交付 S1/S1-REPORT.md（一页）与 S1/S1-HANDOFF.md（三段：已确认 / 给 S2 的输入 / 仍未解）

budget：0.5 天；planner 15 min、implementer 45 min、tester 45 min；修复最多 3 轮；每角色 ≤30 次工具调用

stop_conditions：
- 任务A 结论为"需重算" → 立即停止
- σ_layout > 2pp → 停止后续优化，列受影响的历史结论
- 预算耗尽 → 停在阶段边界，写 handoff

rubric_refs：
- optimization.nano_gain（当前 1/2，4.6% 落在 2–10% 档）
- understanding.bottleneck（5 分）
- understanding.experiment（5 分）