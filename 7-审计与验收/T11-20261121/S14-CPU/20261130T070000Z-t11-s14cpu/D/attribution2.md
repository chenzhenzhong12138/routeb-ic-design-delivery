# D/attribution2.md · S14-CPU c1（round 1 修订：探针 v3）

> 修订于 2026-11-30 round1。修订原因（tester S2/S3 判 FAIL 的两条）：v2 报告里 seg95/seg96 是减法余额却被当成量测段、CSV 混入了一行不存在的 seg=99、
> 「两题 ≤2%」与「残差 0」两处口径错误、S3 副作用表整节缺失。**本文件所有数字都来自 PROBE3 的 console.log，PARENT 未重跑。**

> 原始读数：C/probe/PROBE3/q{02,06}/（v3）；C/probe/PARENT/q{02,06}/（round0，未重跑）；逐段数值：C/coverage.csv（含 derived 列）。

## 0 三条口径

**(a) session = mini_native_generate 全函数周期，不是整个 BIOS 会话。** session.c 第 67–69 行包住的就是 generate。
PROBE3 的 session − GENSPAN = 487,349 / 519,217（q02/q06），等于末尾打印（475,561 / 507,823）加同一行收尾 printf 与两次 mcycle 读的**同一个 11,394**——两题一字不差，是固定代码，不是启动开销。
⇒ 任务书 §2 步骤 4.3 的前提不成立：本工程不存在 session − generate span 这一项。

**(b) 每步 elapsed 的采样点在 step_done()，早于该步任何打印。** session.c 第 26–31 行赋值 t->step[step]；它由父版源第 314 行 backend->step_complete 调用，
位置在 result->tokens[...] 之后、if(best==4) break 之前；而 STUDENT_NATIVE_TOKEN 的 printf 在 generate 返回之后（第 77–85 行）。⇒ 打印不进任何一步的 elapsed。
但 elapsed 是累计量，所以第 k 步的 elapsed 含第 0..k−1 步的一切开销：旧探针把 printf 放在步循环末尾，其 ttft 不受影响，decode 与 session 被抬高。

**(c) 量测 / 余额必须分开写。** 本报告的「量测」= 探针用两次 mcycle 显式括起来的段（含 94 序言与 97 冲洗）；「derived」= 由 STEPSUM/GENSPAN 相减得到的 95/96，
以及 session−GENSPAN−冲洗 的 derived_tail。**derived 一律不计入覆盖率分子**，只在表里单列。

## 1 全额分账（量测 vs 余额，两题分列）

| 题 | session | ① 量测段合计 | 覆盖率 | ② derived_step(95) | ③ derived_frame(96) | ④ derived_tail | 闭合 |
|---|---:|---:|---:|---:|---:|---:|---:|
| q02 | 3198133 | 3144464 | **98.322%** | 41510 (1.298%) | 765 (0.024%) | 11394 (0.356%) | 3198133 |
| q06 | 8661482 | 8527621 | **98.455%** | 120456 (1.391%) | 2011 (0.023%) | 11394 (0.132%) | 8661482 |

**量测覆盖度：q02 98.322%、q06 98.455%**（分子=①，分母=session）。两题都过 98%，但**不是 100%**，也没有「残差 0」这回事：
- ②③ 是**减法余额**（pr_c[95]=pr_step_sum−叶子合计、pr_c[96]=frame−pr_step_sum），dump 里带 derived=1；它们的作用是保证代数和闭合，不是覆盖率证据。
- ④ derived_tail = session − GENSPAN − 冲洗 = 11,394（两题相同），内容是冲洗后那一行 SEG slot=97 的 printf 与两次 mcycle 读。**不进段表，也不是段。**
- ② 剩下的 1.298% / 1.391% 是**仍未逐项插桩的步内胶水**：行循环里的 token 取值与指针设置、score/index 的两个 clamp、p1/p2_calls 自增、cell 间的边界快照本身。要再拆需要再加槽位重编重跑。
- **round0 的口径错误（已改）**：v2 的 seg95 是 58,289 / 170,546，占 1.920% / **2.039%**——q06 当年就 **>2%**，原报告却写「两题都满足 ≤2%」，是错的。v3 把三块胶水改成真量测后，seg95 降到 1.298% / 1.391%。

### 1.1 v3 新增的真量测槽（round0 塞在 seg95 里的三块）

| 槽 | 名字 | q02 cycles | q06 cycles | 说明 |
|---:|---|---:|---:|---|
| 16 | cache_peak_scan | 10664 | 31979 | 父版 256 行：每步扫全量 cache 求 kvnp |
| 17 | index_cache_peak_scan | 4927 | 14684 | 父版 257 行：扫 index_cache 求 ikvnp |
| 18 | value_bf16_convert | 894 | 2704 | 父版 286 行：value[j]=bf(attended[row][j]) |
| 19 | final_hidden_write | 2184 | 6006 | 父版 304 行：final_hidden 写出 |

四槽合计 18,669 / 55,373 周期（0.584% / 0.639%）。

## 2 探针扰动实测（PARENT 未重跑，引用 round0 读数）

| 项 | q02 | q06 | 出处 |
|---|---:|---:|---|
| PARENT session（round0，S13 冻结二进制） | 2,689,727 | 7,984,561 | C/probe/PARENT/*/run.json |
| PROBE3 session | 3198133 | 8661482 | C/probe/PROBE3/*/run.json |
| 总差 | +508406 (+18.90%) | +676921 (+8.48%) | 相减 |
| 其中：末尾打印（SEG slot=97，console.log 原文） | 475561 | 507823 | dump 的 SEG slot=97 derived=0 行 |
| 其中：内联计时 + 落位 | 32845 | 169098 | 总差 − 打印 |

打印成本 9908 / 10580 周期/行（48 行）。内联 mcycle 读与落位效应**不可分离**，本包不给「探针常数」。

## 3 逐段分解表（v3，按周期降序，含 derived 标注；完整表见 C/coverage.csv）

### 3.1 q02（session 3198133）

| seg | 名字 | cycles | 调用 | cycles/次 | 占 session | 类型 |
|---:|---|---:|---:|---:|---:|---|
| 98 | slot98 | 2610285 | 1 | 2610285.0 | 81.619% | measured |
| 12 | expert2x | 518642 | 14 | 37045.9 | 16.217% | measured |
| 41 | matmul_loop:LM_HEAD | 484526 | 4 | 121131.5 | 15.150% | measured |
| 97 | probe_flush | 475561 | 1 | 475561.0 | 14.870% | measured |
| 11 | attention | 190664 | 4 | 47666.0 | 5.962% | measured |
| 8 | quantize_actq | 104686 | 7 | 14955.1 | 3.273% | measured |
| 4 | quantize_router_act | 104266 | 7 | 14895.1 | 3.260% | measured |
| 10 | rope | 101854 | 14 | 7275.3 | 3.185% | measured |
| 13 | logits_write_argmax | 100467 | 4 | 25116.8 | 3.141% | measured |
| 94 | generate_prologue | 100128 | 1 | 100128.0 | 3.131% | measured |
| 2 | quantize_queries | 76926 | 4 | 19231.5 | 2.405% | measured |
| 81 | quantize_in_matmul:LM_HEAD | 59590 | 4 | 14897.5 | 1.863% | measured |
| 15 | residual_expert | 59003 | 7 | 8429.0 | 1.845% | measured |
| 91 | quantize_in_matmul:ATTN_OUT | 55357 | 7 | 7908.1 | 1.731% | measured |
| 3 | quantize_indexqueries | 51834 | 4 | 12958.5 | 1.621% | measured |
| 78 | norm:moe:out | 46182 | 7 | 6597.4 | 1.444% | measured |
| 75 | norm:attn:out | 45592 | 7 | 6513.1 | 1.426% | measured |
| 0 | quantize_ckv_full | 43485 | 1 | 43485.0 | 1.360% | measured |
| 95 | residual_derived_step | 41510 | 1 | 41510.0 | 1.298% | derived |
| 51 | matmul_loop:ATTN_OUT | 41297 | 7 | 5899.6 | 1.291% | measured |
| 9 | embed | 33638 | 7 | 4805.4 | 1.052% | measured |
| 74 | norm:attn:newton | 32648 | 7 | 4664.0 | 1.021% | measured |
| 77 | norm:moe:newton | 32635 | 7 | 4662.1 | 1.020% | measured |
| 6 | quantize_ckv_incr | 30353 | 3 | 10117.7 | 0.949% | measured |
| 1 | quantize_indexkv_full | 28890 | 1 | 28890.0 | 0.903% | measured |
| 72 | norm:final:out | 28511 | 4 | 7127.8 | 0.891% | measured |
| 28 | matmul_q:CKV | 27887 | 7 | 3983.9 | 0.872% | measured |
| 73 | norm:attn:sumseed | 27303 | 7 | 3900.4 | 0.854% | measured |
| 27 | matmul_q:INDEX_Q | 26880 | 7 | 3840.0 | 0.840% | measured |
| 30 | matmul_q:INDEX_K | 26662 | 7 | 3808.9 | 0.834% | measured |
| 25 | matmul_q:Q_NOPE | 26614 | 7 | 3802.0 | 0.832% | measured |
| 76 | norm:moe:sumseed | 26581 | 7 | 3797.3 | 0.831% | measured |
| 14 | residual_attn_out | 25608 | 7 | 3658.3 | 0.801% | measured |
| 7 | quantize_indexkv_incr | 20799 | 3 | 6933.0 | 0.650% | measured |
| 71 | norm:final:newton | 18686 | 4 | 4671.5 | 0.584% | measured |
| 70 | norm:final:sumseed | 16313 | 4 | 4078.2 | 0.510% | measured |
| 26 | matmul_q:Q_PE | 13871 | 7 | 1981.6 | 0.434% | measured |
| 29 | matmul_q:KPE | 13518 | 7 | 1931.1 | 0.423% | measured |
| 16 | cache_peak_scan | 10664 | 4 | 2666.0 | 0.333% | measured |
| 32 | matmul_q:ROUTER | 8338 | 7 | 1191.1 | 0.261% | measured |
| 17 | index_cache_peak_scan | 4927 | 4 | 1231.8 | 0.154% | measured |
| 19 | final_hidden_write | 2184 | 4 | 546.0 | 0.068% | measured |
| 18 | value_bf16_convert | 894 | 7 | 127.7 | 0.028% | measured |
| 96 | residual_derived_frame | 765 | 1 | 765.0 | 0.024% | derived |

### 3.2 q06（session 8661482）

| seg | 名字 | cycles | 调用 | cycles/次 | 占 session | 类型 |
|---:|---|---:|---:|---:|---:|---|
| 98 | slot98 | 8040005 | 1 | 8040005.0 | 92.825% | measured |
| 12 | expert2x | 1550250 | 42 | 36910.7 | 17.898% | measured |
| 41 | matmul_loop:LM_HEAD | 1321298 | 11 | 120118.0 | 15.255% | measured |
| 11 | attention | 907185 | 11 | 82471.4 | 10.474% | measured |
| 97 | probe_flush | 507823 | 1 | 507823.0 | 5.863% | measured |
| 10 | rope | 324846 | 42 | 7734.4 | 3.750% | measured |
| 8 | quantize_actq | 313380 | 21 | 14922.9 | 3.618% | measured |
| 4 | quantize_router_act | 312931 | 21 | 14901.5 | 3.613% | measured |
| 13 | logits_write_argmax | 276306 | 11 | 25118.7 | 3.190% | measured |
| 2 | quantize_queries | 230708 | 11 | 20973.5 | 2.664% | measured |
| 1 | quantize_indexkv_full | 178919 | 2 | 89459.5 | 2.066% | measured |
| 15 | residual_expert | 175317 | 21 | 8348.4 | 2.024% | measured |
| 91 | quantize_in_matmul:ATTN_OUT | 165242 | 21 | 7868.7 | 1.908% | measured |
| 81 | quantize_in_matmul:LM_HEAD | 163952 | 11 | 14904.7 | 1.893% | measured |
| 3 | quantize_indexqueries | 154482 | 11 | 14043.8 | 1.784% | measured |
| 78 | norm:moe:out | 131452 | 21 | 6259.6 | 1.518% | measured |
| 75 | norm:attn:out | 129865 | 21 | 6184.0 | 1.499% | measured |
| 51 | matmul_loop:ATTN_OUT | 123436 | 21 | 5877.9 | 1.425% | measured |
| 95 | residual_derived_step | 120456 | 1 | 120456.0 | 1.391% | derived |
| 0 | quantize_ckv_full | 116918 | 1 | 116918.0 | 1.350% | measured |
| 94 | generate_prologue | 100249 | 1 | 100249.0 | 1.157% | measured |
| 9 | embed | 99658 | 21 | 4745.6 | 1.151% | measured |
| 6 | quantize_ckv_incr | 99250 | 10 | 9925.0 | 1.146% | measured |
| 74 | norm:attn:newton | 98257 | 21 | 4678.9 | 1.134% | measured |
| 77 | norm:moe:newton | 97637 | 21 | 4649.4 | 1.127% | measured |
| 28 | matmul_q:CKV | 83464 | 21 | 3974.5 | 0.964% | measured |
| 73 | norm:attn:sumseed | 80930 | 21 | 3853.8 | 0.934% | measured |
| 76 | norm:moe:sumseed | 79756 | 21 | 3797.9 | 0.921% | measured |
| 27 | matmul_q:INDEX_Q | 79669 | 21 | 3793.8 | 0.920% | measured |
| 25 | matmul_q:Q_NOPE | 79577 | 21 | 3789.4 | 0.919% | measured |
| 30 | matmul_q:INDEX_K | 78973 | 21 | 3760.6 | 0.912% | measured |
| 14 | residual_attn_out | 75885 | 21 | 3613.6 | 0.876% | measured |
| 72 | norm:final:out | 70017 | 11 | 6365.2 | 0.808% | measured |
| 7 | quantize_indexkv_incr | 61362 | 9 | 6818.0 | 0.708% | measured |
| 71 | norm:final:newton | 51556 | 11 | 4686.9 | 0.595% | measured |
| 70 | norm:final:sumseed | 44915 | 11 | 4083.2 | 0.519% | measured |
| 26 | matmul_q:Q_PE | 41358 | 21 | 1969.4 | 0.477% | measured |
| 29 | matmul_q:KPE | 40579 | 21 | 1932.3 | 0.468% | measured |
| 16 | cache_peak_scan | 31979 | 11 | 2907.2 | 0.369% | measured |
| 32 | matmul_q:ROUTER | 24846 | 21 | 1183.1 | 0.287% | measured |
| 17 | index_cache_peak_scan | 14684 | 11 | 1334.9 | 0.170% | measured |
| 19 | final_hidden_write | 6006 | 11 | 546.0 | 0.069% | measured |
| 18 | value_bf16_convert | 2704 | 21 | 128.8 | 0.031% | measured |
| 96 | residual_derived_frame | 2011 | 1 | 2011.0 | 0.023% | derived |

## 4 S13 那 1,207,316 周期（q02）

旧探针 session 3,612,369，其打印段合计 2,405,053，差 1,207,316。拆两块：

| 项 | 周期 | 占比 | 性质 | 依据 |
|---|---:|---|---|---|
| ① 旧探针每步 printf | ≈922,642 | 76.4% | 实测差值（旧 session 3,612,369 − PARENT 2,689,727） | 旧探针每步都打印，且从不进任何 pr_c 槽 |
| ② 旧探针从未插桩的代码 | **≈284,674** | 23.6% | **余额推算**（= 1,207,316 − 922,642），不是实测 | — |

交叉印证：v3 实测打印 9908 周期/行（q02，48 行）。922,642 ÷ 9908 = **93.1 行**；旧探针每步只打 pr_n≠0 的槽，q02 共 4 步 → 每步约 28 行，与 v3 一次打印 42 个槽同量级 ⇒ ① 的量级站得住。
② 与 v3 实测的同类 ② 同量级（v3 的 derived_step+derived_frame+序言之外…）；它只能当**余额推算**读，不能当量测。

## 5 牛顿迭代直方图

| 题 | k=3 | k=4 | k=5 | k=6 | 调用数 | 平均 k | 最大 k |
|---|---:|---:|---:|---:|---:|---:|---:|
| q02 | 1 | 9 | 7 | 1 | 18 | 4.44 | 6 |
| q06 | 1 | 32 | 18 | 2 | 53 | 4.40 | 6 |

两题合计 71 次 norm 调用，没有一次超过 6 步；父版固定跑满 12 步 ⇒ 至少一半迭代冗余。

## 6 norm vs lm_head 可删工作表（v3 实测）

静态指令数命令：riscv64-unknown-elf-nm -S --defined-only pkg/bin/PARENT/bios.elf（matmul 已内联进 generate；norm 是独立符号 0x3358）；
riscv64-unknown-elf-objdump -d --no-show-raw-insn pkg/bin/PARENT/bios.elf。

| 项 | norm 的牛顿迭代 | lm_head 的 256 列循环 |
|---|---|---|
| 实测周期（总计 / 每次） | q02 83969 / 18 次 = 4665；q06 247450 / 53 次 = 4669（占 2.63% / 2.86%） | q02 484526（列循环）+ 59590（内部 quantize）= 544116，占 17.01%；q06 1321298 + 163952 = 1485250，占 17.15% |
| 可删操作（父版行号） | 第 90 行 for(j=0;j<12;++j) root=0.5f*(root+target/root)；不动点后仍跑满 | 第 302 行调 matmul；70–83 行列循环里每列 16 次 MAC 走同一段滚动循环，每次迭代 5 条簿记（73–79 行） |
| 可删单位数 | 每次 12−k 次迭代；平均 k=4.44/4.40 ⇒ 平均省 7.6，最坏省 6 | 每列 15×5=75 条动态指令；每 call 256×75=19,200；q06 11 call=211,200（占 PROBE3 q06 总指令 4736180 的 4.5%） |
| 静态指令数 | 牛顿循环未展开：回边 bnez s0,3414（0x3438），循环体 0x3414–0x3438 共 10 条，li s0,12（0x3410）；每迭代 3 次软浮点调用；整函数 116 条 | 列循环体 0x4778–0x47c8 共 21 条；内层 MAC 循环体 0x4788–0x47a8 共 9 条（5 簿记 + 4 有效）；每列动态 4+15×9+7=146 条；展开后 16×4+7=71 条 ⇒ −75 条（−51%%） |
| 估计可省（**推算**） | q02 52869（1.65%）；q06 156796（1.81%）。算法：牛顿段实测 ×(12−平均 k)/12 | 每列 75 条：按实测 822.73 周期/指令上限 → 61704 周期/列，q06 ≈ 678749（7.8%）；按 ALU 1.5 保守 → q06 ≈ 316800（3.7%） |
| 位一致 | nr==root 按位成立 ⇒ 下一步在同一对操作数上算同一表达式，逐位相同 ⇒ 不动点吸收；NaN 时为假，不跳出 | 展开只折叠寻址常量，acc 左结合顺序保持；int32 不溢出（16×127×127=258,064） |
| 风险 | 1 函数 2 处、静态 +~2 条；但 final/attn/moe 三个调用点同向受影响 | matmul 同时服务 ATTN_OUT(16 列) 与 LM_HEAD，两处都内联在 generate；.text +~500 B，落位敏感度高于 norm，δ_PAD 未测 |

## 7 结论（只给数字与判断）

- **绝对可删周期：lm_head 胜**，3.7%–7.8% of q06 session（推算），是 norm（1.81%）的 2–4 倍。
- **单位改动的可删周期：norm 胜**（≈0.91%/行 vs lm_head ≈0.39%/行）。
- **位一致确定度**：norm 是纯数学的不动点吸收；lm_head 依赖整数顺序不变，也可证但更易破。
- **落位风险**：norm 只动一个 464 B 的函数；lm_head 动 generate 里两段内联热循环，且 δ_PAD 地板本包未测 ⇒ lm_head 收益有多少会被落位吃掉，**本包无法判定**。

## 8 S3 副作用表（round0 缺失，本节补齐）

**本包没有候选**（不冻结 manifest）。下表是**探针二进制**相对父版二进制的副作用，不是候选收益；候选的 S3 属 c2。

| 项 | q02 | q06 | 来源 |
|---|---:|---:|---|
| 硬件身份 | 未变：0 个 .sv/.v/.cu 改动，未跑 synth/place/route/STA，同一 Vsim（sha aab301bb…f224cf） | 同左 | profile §6 |
| instructions（PARENT → PROBE3） | 1544881 → 1707936（Δ +163055） | 4570138 → 4736180（Δ +166042） | 两臂 run.json |
| ibus_bytes | 748,608 → 974112（Δ +225504） | 2,294,080 → 2697504（Δ +403424） | 两臂 run.json |
| dbus_bytes | 419,796 → 527770（Δ +107974） | 1,237,600 → 1389351（Δ +151751） | 两臂 run.json |
| dma_bytes | 0 → 0 | 0 → 0 | run.json |
| 面积 | **未测** | **未测** | 不跑 PPA |
| 时序/STA | **未测** | **未测** | 不跑 STA |
| 功耗 | **未测** | **未测** | 无功耗测量手段，不写 0 |
| 能耗 | **未测** | **未测** | 同上，不写 0 |
| 取指/数据访存增量解释 | .text 46,604 B → 48,700 B（+2,096 B）；ibus +225,504 / dbus +107,974 来自这段插桩代码与 pr_c/pr_n 各 100 个 uint32 + 13 槽直方图（合计 852 B）的读写 | 同左（q06 .text 同、ibus +403,424 更大是因为迭代次数多） | B/build-probe.md |


## 9 未做到 / 不可判定

- 量测覆盖度 **98.322% / 98.455%**，不是 100%；差在 derived_step（1.298% / 1.391%）+ derived_frame + derived_tail。
- 探针内联开销与落位效应不可分离（§2），本包不给「探针常数」。
- δ_PAD 噪声地板、12 题扩样、候选 vs 父版：属 c2/tester。
- 本包周期数是 PROBE3 二进制下的，不得当作候选预期收益。
- 面积/时序/功耗/能耗：**全部未测**。
