# T11 · S1 交接（三段）

> 只写三种东西：**已确认**（可当硬事实引用）、**给 S2 的输入**（可直接拿去做决策）、**仍未解**（诚实缺口）。每条带证据路径。

## 已确认

1. `operator_cycles` 口径正确：`残差 = session − Σop` 是代数恒等（Σop 为互不相交区间之并，无嵌套重复计数），`EVIDENCE.md §3` 残差表可直接引用。证据：`S1/T-A/COUNTER-AUDIT.md`、`S1/T-A/counter-sites.csv`。
2. 代码落位是量级 5.7% 的自由变量：`σ_core = 5.7484 pp`（`n_layout = 8`，ROM 两两不同，全部 bit-exact），`R_pp = 16.8941`。证据：`S1/T-B/results.csv`、`S1/T-B/noise-floor.md`。
3. 落位效应的机制是"同一指令流、不同取指失效模式"：17 个 build 的 `instructions` 恒为 3,987,658，`ibus_bytes` 从 2,556,800 降到 943,168，session 跨 6.17M–7.38M。证据：`S1/T-B/results.csv` 的 instructions / ibus / session 三列。
4. 编译器会吃掉"落位类改动"：17 个 build 里 7 个是 NOOP（`sim_rom_init` 与 V0 逐字节相同）。**任何"等价只改 X"的实验，X 的落地必须用产物级 SHA 证明。** 证据：`S1/T-B/noise-floor.md` 事故记录段。
5. 残差账单可闭合到 session：`closure_before = 0.998379` / `closure_after = 0.997395`，`unattributed = 10,543`（0.1621%），`PROBE_OVERLAP = 0`，插桩版 digest 仍 `1b815094…`（token / hidden / logits 与 V0 逐位一致）。证据：`S1/T-C/results.json`、`S1/T-C/disjointness.md`。
6. 最大单块是 `quantize`：2,228,145 cycles / 34.25% / 142 次 / 15,691.2 cycles 每次，为 P3 份额（17.6%）的 1.95 倍。证据：`S1/T-C/decomposition.md`。
7. 父版 12 题台账**已采集**，并经实现者自检（公式复算 12/12、封存变体 4/4、`console_sha256` 12/12 逐字节相符、TOKEN / OPERATOR / logical counters 三方一致 12/12）与主控对 `parent-12.csv` 的逐行复核；**未过独立 tester**，故其「已确认」级别低于 T-A / T-B / T-C，引用时须标注这一点。证据：`S1/T-D/parent-12.csv`、`S1/T-D/COLLECT.md`、`S1/T-D/derive-metrics.md`。

## 给 S2 的输入

1. **第一决策点（必须先答）**：`σ_core = 5.7484 pp > 2.0 pp`，落位噪声带比 ROUTE 设想的 P3 −30%（端到端 −10.67%）更宽。因此 **P3 −30% 的收益仍落在噪声带内**，任何单次前后对比都无法把它与落位漂移分开。S2 是否继续打 P3、是否改打 `quantize`（34.25%），是第一决策点；而且无论打哪个，都要先回答"怎么把落位固定住"（同一 ROM 上只改算术 / 同题配对 + 多布局重复）。
2. `quantize` 是比 P3 更大的单点：2,228,145 cycles / 34.25% / 142 次 / 15,691.2 每次。若 S2 改打它，可动面积是 P3 的 1.95 倍；但它是短函数 + 软浮点路径，收益机制与 P3 的 weight-stationary 不同，要单独设计。
3. P3 的实测份额（插桩版口径，可直接换算）：`p3_expert1` 478,990 / 7.36% / 10 次 / 47,899.0；`p3_expert2` 633,874 / 9.74% / 13 次 / 48,759.5；两者合计 17.10%，与 ROUTE 的"P3 17.6%"同量级。
4. 12 题台账可用于 G4 / G8 的**同题配对**比较（同题、前后两版各一次），不可跨题比较、不可对 12 题取平均；判读阈值要留 0.29% 的数据相关控制流底噪。证据：`S1/T-D/parent-12.csv`。
5. 三指标口径已复算通过：`per_token_decode = mean(decode_intervals)`，12/12 题 + 4/4 封存变体，误差 0.000000；S2 / S4 直接沿用该公式，不必再反解。证据：`S1/T-D/derive-metrics.md`。

## 仍未解

1. `σ` 只测到"落位"这一维。编译器版本（5.040 vs 5.020）、库版本、`-O` 子选项等维度**未测**；`σ_core = 5.7484 pp` 不能外推到这些维度。
2. `quantize` 每次 15,691.2 cycles 的构成未拆：软浮点除法 `__divsf3` 占多少、循环开销占多少，尚无分块数据。若 S2 要打它，第一步是把它内部再拆一次（同一套 `mcycle` 探针、单趟 passB 即可）。
3. `passA` 未达标：closure 0.940764 / 0.937262（<0.98）、`S_instr` +7.28%（>0.05），已降级为对照。因此 `matmul` 的 9 个调用点**没有合格的分块数据**，其绝对量仍是空白；`S1/T-C/callsites.md` 只有点位清单，没有可用周期数。
4. 12 题台账是**采集**，不是配对回归：G4（单题回退 ≤5%）需要"同题、父版 vs 候选"两次运行配对，本次只有父版一侧；G8 的父版计数已补，但两版未在同一运行条件下并置，**G4 仍未闭合**。
5. `σ_trim5 = 1.6768 pp` 与 `σ_core = 5.7484 pp` 相差 3.43 倍，说明散布由上尾少数布局主导；"哪些布局特征造成上尾"未定位 —— 目前只知 `instructions` 恒定、`ibus_bytes` 显著变化，二者与 session 的逐变体配对关系尚未做成因分析。
