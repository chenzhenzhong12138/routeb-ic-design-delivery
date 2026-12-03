# A/probe/gate-decision.md · A4 门控裁决（机械比对，无自由裁量）

生成时间 2026-11-26T11:20:37+08:00。
分母口径：share_of_expert_pct 的分母 = 同一探针二进制的 expert 段外框（outer_row，与 S9 attr2 的 expert 段同一区间）；
share_of_session_pct 的分母 = 同一二进制整会话周期（PERF cycles）。S9 的 41.2%/47.6% 未用作任何分母。

## 逐门数值

| 门 | 判据 | q02 | q06 | 结论 |
|---|---|---|---|---|
| G1 | Σ(S1..S4)/expert 外框 >= 90% | 93.40% | 93.02% | 成立 |
| G2 | (S2+S4)/expert 外框 >= 25% | 21.11% | 20.89% | **不成立** |
| G3 | S3/expert 外框 <= 50% | 66.22% | 65.79% | **不成立** |
| G4 | 逐列独立、每列 k 顺序不变（源码结构 + B 逐位实测） | 结构成立 | 结构成立 | 结构侧成立；实测侧待 B1（B 未派） |
| G5 | 探针扰动 <= 1.0% | 4.70% | 4.34% | **不成立（SC3）** |

外框与覆盖率（同一二进制内自洽）：

| q | Σ4 | expert 外框 outer_row | 两次调用外框 outer_call | 未归因 outer_row−Σ4 | Σ4/outer_row | (S2+S3+S4)/outer_call |
|---|---:|---:|---:|---:|---:|---:|
| q02 | 2489584 | 2665581 | 2385580 | 175997 | 93.40% | 97.58% |
| q06 | 7490916 | 8053296 | 7153722 | 562380 | 93.02% | 97.58% |

> 口径说明：S1（外部投影/归一化/路由）在两次 expert 调用之外，Σ4 装不进 outer_call；
> 覆盖率 G1 只能以 outer_row 为分母（否则 Σ4/外框 > 100% 无意义）。outer_call 用来校验两次调用外框内部自洽（S2+S3+S4 占 97.6%）。

## 机械结论

**门控不成立（G2、G3、G5 不成立）→ 结论：停止线程化。** 依据 request A.4 与 plan §3：主要耗在取整/串行侧就不做线程化，本轮只跑 A 并收口。

## 热区（谁最贵）

| 子段 | q02 占 expert | q02 占 session | q06 占 expert | q06 占 session | q02 每 row | q02 每 call |
|---|---:|---:|---:|---:|---:|---:|
| S1 外部投影/归一化/路由 | 6.07% | 3.03% | 6.34% | 2.78% | 22766.0 | n/a（每 row 一次） |
| S2 gate/up 乘加 | 14.81% | 7.40% | 14.69% | 6.43% | 56285.8 | 28142.9 |
| S3 SiLU/重新量化 | 66.22% | 33.08% | 65.79% | 28.80% | 251798.8 | 125899.4 |
| S4 down 乘加与输出 | 6.30% | 3.15% | 6.20% | 2.71% | 23907.5 | 11953.8 |

（每 row / 每 call 取 q02 prefill 行；decode 与 q06 的对应值见 probe-breakdown.csv，两 phase 每-row 单价差 < 1%。）

### 取整/串行侧的具体函数（S3 内部；结构推断，非逐函数实测）

S3 每个 j 迭代固定调用：course_int32_scale_to_q5_11 两次（各含 1 次 gpu_round_even_u64）+ course_silu_q11（LUT 查表）+ course_q22_requantize_int8（含 1 次 gpu_round_even_u64）
→ 每 j 共 3 次 64 位舍入。q02 实测 S3 每 call ≈ 125899 cycles，除以 16 个 j ≈ 7869 cycles/j，再除以 3 次舍入 ≈ 2623 cycles/次。
这个量级只能是 RV32 上的软件 64 位除法（gpu_round_even_u64 里对 significand 的除法走 libgcc），不是 LUT 查表。
**不确定**：未做单函数级计数器拆分，以上是「源码结构 + S3 每 call 总周期」反推的估算，不是逐函数实测；要落地需再加一轮子计数器。

## SC3（探针扰动）单独说明

```
# probe_perturb = (probe_session - uninstrumented_session)/uninstrumented_session
# 无插桩参照 = port_q*（attr3 的直接父代码体，S9 二进制原样复制、本轮同环境重跑）

q02: probe(attr3)=5335625  uninstrumented(port)=5096153  delta=239472  perturb=4.699074%  SC3 触发(>1.0%)
    tokens probe=[23, 52, 109, 4]
    tokens uninstr=[23, 52, 109, 4] same=True
q06: probe(attr3)=18395821  uninstrumented(port)=17630449  delta=765372  perturb=4.341194%  SC3 触发(>1.0%)
    tokens probe=[67, 69, 84, 97, 90, 56, 71, 51, 82, 8, 4]
    tokens uninstr=[67, 69, 84, 97, 90, 56, 71, 51, 82, 8, 4] same=True
q02(参考,非 SC3 口径): probe vs port1_q*（本轮主指标件；代码体含 onecut 差异）=6.547437%
q06(参考,非 SC3 口径): probe vs port1_q*（本轮主指标件；代码体含 onecut 差异）=5.412457%
```

扰动 > 1.0%：探针件整会话周期不可用于收益判定（profile §10.3 亦如此规定）。所有 share 都是同一插桩二进制内部比例，只作定位；绝对周期含插桩成本。

## 探针开销披露（tester P7 / profile §9 变更 4）

attr3 的计时点逐处插入 csrr（t10_rdcycle），全部落在被测区间内部，因此各子段绝对周期都含插桩自身成本：

| 项 | q02 | q06 |
|---|---:|---:|
| rdcycle 读次数（每 row 106 次） | 7 rows → 742 次 | 21 rows → 2226 次 |
| 扰动（attr3 − port，PERF 整会话） | 239,472 cycles | 765,372 cycles |
| 折算单次 rdcycle ≈ | 323 cycles | 344 cycles |

分布（按插桩源码逐处计数）：每个 expert 调用内 51 次读（入口 1 + gate/up 每 j 3 次×16 + down 2），两次调用 102 次；row 级 4 次。
落在 S2 计时区间内的读 = 每 call 16 次 ≈ 5,168 cycles，占 S2 每 call 单价 28,143 的 ≈18%；
落在 S3 区间内的读同为每 call 16 次，占 S3 每 call 125,899 的 ≈4%；S1/S4 各 2~4 次、占比 <2%。

对结论的影响：
- 分母 outer_row 与分子各子段含同一批读，两侧部分抵消；扣除后 S2 单价下降 ≈18%、S3 ≈4%，
  S2+S4 占比只会更低（21.1% → 约 17~18%），S3 仍在 63~66% 量级。
- 让 G2 翻盘需 (S2+S4)/expert 从 21.113% 涨到 25%（+18.1% 相对）；让 G3 翻盘需 S3 从 66.218% 降到 50%（−16.2pp）。
  两者都远超上述读数偏差量级。
- 因此 G2/G3/G5 不成立的结论不变，门控结论「停止线程化」不变。
