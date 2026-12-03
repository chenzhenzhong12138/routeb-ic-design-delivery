# S2-T-C candidate notes（本包不出候选）

    round: 1   status: frozen   role: implementer(fresh)

## 改了什么

* 只在 work_root 的副本上改：build/P1、build/P2（quantize 内插 3 个互不相交探针 + n 分布计数器，P2 另加 Σn）、build/B2（同源重编）、build/B3（CFLAGS += -falign-functions=64）、build/D1（x[i]/s → x[i]*(1.0f/s)）。
* 交付树只新增 S2/C/**（results.json、3 份 md、ibus-points.csv、gates/、runs/、sha-before/after、candidate/）。未改 .sv/.v、未跑 synth/place/route/STA、未重建 Vsim、未写 验收结论.json、未更新 HTML、未删文件。

## 为什么

回答三个问题：quantize 单次 2 万级 cycles 由什么构成（Q1/Q2/Q3 + 闭合）、ibus 与 session 是否因果（26 点拟合）、两个候选能否交付（pin / bit-exact 判定）。

## 预期收益

**无。** 按任务书本包不产生收益、不出候选、不写收据，只给判决与上限素材：
* div_share = 14.0461% → SC2 淘汰 L2；bit_exact_div_free = yes 保留为事实。
* r² = 0.9693 → SC3 不淘汰 L1；但 pin_feasible = no（对齐旋钮 NOOP）。

## 已知风险

* unattributed 有两种读法：扣探针后 0.1191%（正解）与未扣的 0.5318%（>0.5%，仅对照）；results.json 同时给出 raw_gap_cycles/share。
* P1 与 P2 绝对 cycles 差约 2.4%（布局漂移）；所有比值只在 build 内引用。
* D1 的 -4.60pp 不能当收益：单 build，含布局漂移与 1 次倒数预算。
* 26 点里 S1 的 build 未随 console 提供 rom_bytes，故 session ~ ibus + rom_bytes 对照拟合退化，已标注第二变量不可识别。
