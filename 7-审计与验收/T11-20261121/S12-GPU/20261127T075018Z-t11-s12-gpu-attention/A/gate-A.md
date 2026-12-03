# A/gate-A.md · gate_numbers（**本包不自判 PASS**，数值供唯一 tester 机械复核）

| id | 判据 | 本包实测数值 / 证据位置 |
|---|---|---|
| A-G1 | 每步表齐全、prefill/decode 分列、不得用输出 token 数代替处理行数 | 见 `A/locate.md`：q02 4 步、q06 11 步，每行含 step/prefill/rows/length/visible/count；prefill 行（q02 1 行 Σrows=4；q06 1 行 Σrows=11）与 decode 行（q02 3 行 Σrows=3；q06 10 行 Σrows=10）分列；计数由设备侧累加，非 token 数 |
| A-G2 | decode 路径确实执行筛选打分；该段占 q06 整题无插桩周期 ≥1% | 计数探针：score_calls 逐条等于同一步 Σvisible（q02 10/5/6/7；q06 66/12…21）；段周期 decode 合计 598,477 = 整题 17,286,552 的 **3.46%**（全部 attention 打分 833,091 = 4.82%）；反汇编旁证 `A/disasm-decode.md` |
| A-G3 | 等价四条逐条有证据，含 -2 不可达可达域论证 | `A/equivalence.md` ①排序/截断/平分逐字（diff 中为上下文行）②ids[t]=t 无条件保留 ③scores 唯一读者是 prefill 排序 ④iqs,iks∈[2^-16,2^16]⇒clamp 积∈[2^-16,2^16] 有限正数 ⇒ 严格不等号检查恒过；前置三条 -1 两臂实测同码 |
| A-G4 | 两臂输出+返回码 0 不一致；每调用中位下降 ≥1% 且 > 2× 重复极差（**聚合读法**，见 r1 披露块） | `mismatches=0`；13 个实测 decode 长度的每调用中位数：**149,980 → 144,681，降 5,299 cyc = 3.533%**，> 2×（16 长度最大单臂极差 2,008）= **4,016** ⇒ **成立**；逐长度矩阵为披露项，**len=6 为已知弱格**（2,529 < 3,742，带入 B 淘汰条件）；边界 len=1/2 只作等价覆盖 |
| A-G5 | 唯一源码差异 ≤ 一处函数内改动，不涉其他调用点/宏；扰动/波动/计时框说明齐全 | `A/onecut.diff` 24 行=1 hunk、+7/−7，全部在 `mini_native_scalar_attention` 内；两文件仍只差 3 行宏；扰动 `A/micro/perturb.txt`、波动 `A/micro/stats.csv`、计时框同文件第 1–3 条 |
| A-G6 | S11 四件+镜像+RTLSIM(窗口内 maps) 绑齐；E6b 成立 | `A/identity.md` §1–§3（maps 在运行窗口内、S11 四件与冻结值逐条一致）；E6b：`A/scripts/**`（8 个脚本原件）+ ps/maps 原始输出 + `A/sha-manifest.json` 全在 evidence_root 且列进 frozen_evidence |

## 边界声明

- 本轮**未跑整题 q02/q06 的收益判定**，只在 A.2 用探针各跑一次做定位（探针周期不得用于收益）；候选两件只编译。
- 未改 .sv/.v、未跑 synth/place/route/STA、未动 S9/S10/S11 任何只读文件、未写收据/未改成果页/未删文件。
- 唯一新增目录：experiment_root 与 evidence_root；删只允许 __pycache__，本轮**没有删除任何文件**。

## r1 重冻结披露（2026-11-27T16:55+08:00，只动证据与清单，未重编/未重跑设备）

1. **A-G4 口径**（planner 裁决）：门的统计量按 profile 冻结字面取**聚合**——每调用周期中位数的中位，orig 149,980 → cand 144,681，
   降 5,299 cyc = 3.533% > 2×（16 长度最大单臂极差 2,008）= 4,016。逐长度矩阵降为披露项，**len=6 记已知弱格**（2,529 < 3,742），
   带入 B：q02 整题若过不了 B-G3 的 2× 极差即淘汰候选。**阈值未放宽，两个数（≥1%、2× 单臂极差）都不动。**
2. **明细来源**：A/micro/runs.csv 由 A/micro/run.log 重建（160/160 逐格相等）；冻结前残留旧表已移动到
   A/micro/superseded/runs-prefreeze.csv（未删除）。旧表 160 格 cycles 与 run.log 全不相同（orig 臂打分循环被常量折叠的指纹），
   **不得作为 A-G4 明细**，本包任何结论都不再引用它。
3. **残差披露**：decode 三段和 2,737,575 vs Σcyc_total 2,761,858，差 24,283 cyc（0.88%），见 A/locate.md §3 末；不改变任何占比结论。
4. **时间戳**：manifest frozen_at 改为本次实际重冻结时刻（r0 声明的 16:40 晚于实际写盘 16:32:28）。
