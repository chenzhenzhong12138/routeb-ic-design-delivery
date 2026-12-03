# S2-T-D · 三选一判定书（机械套用 plan §4）

    task_id: S2-T-D    round: 1    status: frozen    runtime: dsh / impl-d
    deliverable_root: 7-审计与验收/T11-20261121/S2/D
    rule_source: relay-runs/2026-11-21T161858Z-t11-s2/plan.md §4（预制规则，一字未改）
    输入（原样读取，未扩散扫描）：S2/A/pairs.csv、S2/A/controlled-method.md、S2/C/results.json、
      S2/B/pairs.csv、S2/B/algebra.md、S2/B/verdicts.md、S1/T-C/results.json

## 0. 判定（一句话）

**下一个杠杆 = L3（P3 权重驻留），端到端上限 ceiling = 5.1300 pp（敏感性 6.1663 pp）。**
**L1 由 G-L1 淘汰（pin_feasible=no）、L2 由 G-L2/SC2 淘汰（div_share=14.0461% < 20%）。**
**本 run 不产生收益**：三个 ceiling 都是「份额 × 可削减比例」的**上限**，不是已得收益；未改硬件、未写收据、未跑 build。

## 1. 三个 gate（plan §4.1，逐条代入）

| 杠杆 | gate | 判据式 | 代入（来源） | 结果 |
|---|---|---|---|---|
| L1 代码体积/取指 | G-L1 | r2_ibus ≥ 0.50 **且** pin_feasible == yes | r2 = **0.969287** ≥ 0.50 → 过（S2/C results.json#ibus.r2）；pin_feasible = **no** → 不过（#feasibility.pin_feasible；pin_knobs=no，-falign-functions=64 与 V0 逐位相同 = NOOP） | **FAIL → ELIMINATED** |
| L2 quantize 软浮点 | G-L2 | div_share ≥ 0.20 **且** bit_exact_div_free == yes | div_share = **0.140461 = 14.0461%** < 20% → 不过（#div.div_share，C 已判 SC2）；bit_exact_div_free = yes（#feasibility.bit_exact_div_free，仅 1 build / 1 用例的经验事实） | **FAIL → ELIMINATED** |
| L3 P3 权重驻留 | G-L3 | 17.10% × 30% ≥ 2 × precision_paired | 5.1300 ≥ 2 × 0.0066 = **0.0132**（余量 5.1168） | **PASS** |
| 全部 | G-M | ceiling_pp ≥ 2 × precision_paired | 13.3134 / 4.8108 / 5.1300 均 ≥ 0.0132 | 量级全过；L1/L2 已由各自 gate 淘汰，G-M 不改变结论 |

精度口径：**precision_paired = 0.0066 pp**（S2/A，k=5；CONTROL = L1_fallback，F2 = 2.1242 pp > 0.5）。
按 plan §10.3，下游一律用配对精度，不用 precision_unpaired = 1.0621 pp（后者只用于说明「绝对水位不可比」）。

## 2. 三个上限（自己代入，4 位小数，逐格带来源）

    L1: ceiling = slope_pp_per_mb × (ibus_V0 − ibus_min) / 1e6
              = 8.2506 × (2,556,800 − 943,168) / 1e6
              = 8.2506 × 1.613632 = 13.3134 pp
        share = 100 × (2,556,800 − 943,168) / 2,556,800 = 63.1114 %
        换算系数 = 8.2506 × 2.5568 / 100 = 0.210951（每 1% 的 ibus 可削减比例对应 pp；
        ceilings.csv 的 reducible_fraction 即此值，乘回 63.1114 × 0.210951 = 13.3134）
        source: S2/C/results.json#ibus.slope_pp_per_mb / ibus.ibus_v0 / ibus.ibus_min；S2/C/l1-l2-feasibility.md
        性质：跨 build 的落位/取指**方差上界**，不可兑现（G-L1 不通过）。S2/A 已证 ibus 相同时仍差 −1.73 pp
              （5 对配对差 −1.7295…−1.7361，中位 −1.7335），故斜率不能当收益率。

    L2: ceiling = 34.25 × div_share / 100 = 34.25 × 0.140461 = 4.8108 pp
        （quantize 份额 × 「全部 __divsf3 周期都消掉」的极端上界；不是预期值）
        source: S1/T-C/results.json#passB.blocks[quantize].share_pct = 34.25；S2/C/results.json#div.div_share = 0.140461
        性质：淘汰（SC2）；且 4.8108 < 5.1300，即使不淘汰也输。

    L3: ceiling = 17.10 × 0.30 = 5.1300 pp
        敏感性（教师实测 −36.06%）= 17.10 × 0.3606 = 6.1663 pp
        source: S1/T-C/results.json#passB.blocks[p3_expert1 = 7.36 + p3_expert2 = 9.74 = 17.10]；
                ROUTE §9 的 −30% 目标；−36.06% 为教师实测（敏感性单列，不参与选择）

    与 plan §12.3 预填对照：13.31 → 13.3134（+0.0034）；4.81 → 4.8108（+0.0008）；5.13 → 5.1300（0.0000）。
    三处差均 ≤0.01，全部由「预填只留两位」造成。

## 3. 选择（plan §4.4，按序执行）

1. **淘汰非 pass**：L1（G-L1，pin_feasible = no）、L2（G-L2/SC2，div_share = 14.0461% < 20%）。剩 L3。
2. **幸存者取 ceiling 最大**：只有 L3，ceiling = 5.1300 pp。
3. **并列规则（前两名差 ≤0.5 pp → L3 > L1 > L2）**：**不触发**（仅 1 名幸存）。
   稳健性附注：即使 L2 不被淘汰，|5.1300 − 4.8108| = **0.3192 pp ≤ 0.5** → 并列规则仍取 L3。
   即「L3 胜出」不依赖 SC2 的解释，只依赖两个 ceiling 的大小；唯一依赖门槛解释的是「L1 要不要保留」，
   而 L1 的 13.3134 本身就是不可兑现的上界。
4. **NONE 条件**：不成立（有幸存者），不写 NONE。

## 4. 必须写清的四句话

**① 为什么不是 L1（G-L1）。** r2 = 0.969287 只说明 ibus 与 session 在**跨 build 上相关**，不说明 ibus 是可施加的导数；
而 pin_feasible = **no**：对齐旋钮 -falign-functions=64 与 V0 逐位相同（NOOP）、链接脚本/段序未测、
源码级 padding 只能钉住「等大 + 符号地址」的**配对**，钉不住**水位**（S2/A 五个上下文 pp 跨 2.1242 pp 即反证）。
于是上限 13.3134 pp 是**跨 build 的落位/取指方差上界，不是收益**：S2/A 把 ibus 钉死后仍差 −1.73 pp
（少执行 122,015 条指令），证明 8.2506 pp/MB 不能当「降 ibus 的收益率」用。把落位当杠杆 = 把测量方差当收益
（σ_core = 5.7484 pp 已封存）。

**② 为什么不是 L2（G-L2 / SC2）。** div_share = **14.0461% < 20%**，按预注册的 SC2 直接淘汰；
即便不淘汰，ceiling = **4.8108 pp < 5.1300 pp** 也输给 L3。bit_exact_div_free = yes 只是 1 个 build / 1 个用例的经验事实，
不得升格为「除法可无损消除」；且 C 的探针开销扣减（D6）是**判决相关项**，引用时必须带这条限定。

**③ 历史必须重写。** S1 的「算术贡献 = 0.000%」**不成立**。正确账：
5.827 = 1.3035（布局/尺寸） + 4.5235（代码改写，含 ≈0.4700 取指）。
其中 4.5235 = 少执行 227,747 条指令（约 4.0535 pp，3 个上下文恒等）+ 对内 Δibus −56,960 B × 8.2506 pp/MB ≈ 0.4700 pp，
故其名称是「**代码改写贡献**」，不是「纯算术」；UB_arith_pp = **4.5309**（= 4.524266 + 0.0066，**上限，不是已得**）。
注：S2/B/algebra.md 印的是 4.5308（三位截断），plan §19 收口给出精确值 4.5309；本判定书按 §19 用 4.5309。

**④ 本 run 的边界。** 未产生任何收益、未改硬件、未写收据；L3 的 5.1300 pp 是**预期上限**（敏感性 6.1663 pp），
能否兑现由 S3 决定。三个 ceiling 一律是「上限」，任何场合不得写成「已得」；L1 的 13.3134 pp 尤其不得说成可实现。

## 5. S3 的输入（三条，直接可用）

1. **杠杆**：L3（P3 权重驻留）——份额 17.10%（p3_expert1 7.36% + p3_expert2 9.74%），目标 −30%，敏感性口径 −36.06%。
2. **测量方法**：S2/A 的 pair-equal-size-v3 **等大对**（rom_bytes 相等 + 符号地址相等 + bit-exact）+ 
   **配对精度 0.0066 pp**；任何 S3 收益须 ≥ 2 × 0.0066 = **0.0132 pp** 才算测得出来。
   绝对水位不可比（F2 = 2.1242 pp > 0.5），**只许配对比较**，不许多 build 前后对比。
3. **上限**：ceiling = **5.1300 pp**（敏感性 6.1663 pp）。S3 报告必须写「已得 / 上限」两栏，且不得跨 build 拼接。

## 6. 本判定书没做的事（边界清单）

- 未新增任何测量、未跑 build、未重算任何已有结论（只做代入 + 查表）。
- 未改动 S2/A、S2/C、S2/B、S1/T-C 的任何文件（只读；sha 见 candidate/manifest.json）。
- 未改 gate 阈值（0.5 pp / 0.20 / 0.50）、未改选择规则、未新增候选、未使用任何进度百分比指标。
- 未写 验收结论.json、未更新任何 HTML 成果页、未删除任何文件。
