# B/gate.md · S12-GPU B 包门控（B-G1..B-G7）

> 数据窗口：r0 2026-11-27T17:10:21–17:21:12（B/runs/，8 腿）+ R1 修复轮 2026-11-27T17:35:59–17:46:51（B/runs-r1/，同 8 腿重跑）。
> 两次 8 腿的 cycles / instrs / tokenlines sha **逐位相同**（R-B3，见 B/raw/r1-check.json）。
> 性能对照**只用**锚点：q02 4,983,099 cyc / 507,538 instr / 4 步；q06 17,286,552 cyc / 1,747,803 instr / 11 步。
> 候选源码 = A 冻结件（未改一个字节）；控制源码 = S11 未改源码（copy -p，未编辑）。

## 0. 四臂实测（cycles 无插桩；两次重复）

| 题 | 臂 | rep1 | rep2 | 重复极差 | instrs | host_s（rep1/rep2，r0） | IPC |
|---|---|---|---|---|---|---|---|
| q02 | ctrl_s12_q02 | 4,983,099 | 4,983,099 | 0 | 507,538 | 37.90 / 37.54 | 0.102 |
| q02 | cand_s12_q02 | 4,920,062 | 4,920,062 | 0 | 501,125 | 37.09 / 37.30 | 0.102 |
| q06 | ctrl_s12_q06 | 17,286,552 | 17,286,552 | 0 | 1,747,803 | 124.87 / 126.24 | 0.101 |
| q06 | cand_s12_q06 | 16,692,853 | 16,692,853 | 0 | 1,687,652 | 119.18 / 119.81 | 0.101 |

Δtokens（r0 与 r1 各 8 次全部一致）：q02 `23|52|109|4`（4 步）；q06 `67|69|84|97|90|56|71|51|82|8|4`（11 步）。

## B-G1 控制臂等价 + 锚点

| 项 | q02 | q06 |
|---|---|---|
| token/hidden/logits/status 逐步 | 4 步全等 | 11 步全等 |
| tokenlines.txt sha256 | b506fb8bf7bc79c781eb4bccb4bc4691b6dcf2e585c1a7dbb4509a23dbaac56b | e9f4b10415585928cf1ebd8ce7f331edcdff1a4c6b0aa2e3199331ebd44f9055 |
| 与 S11 基线（runs-r1/cand_q0{2,6}/tokenlines.txt） | 逐字节相同 | 逐字节相同 |
| status 行 | STUDENT_NATIVE_GPU status=0 count=4 | STUDENT_NATIVE_GPU status=0 count=11 |
| cycles | 4,983,099（r0 两次、r1 两次） | 17,286,552（r0 两次、r1 两次） |
| 对锚点偏差 | 0.0000% | 0.0000% |
| 重建二进制 sha256 | 6ce0a79c12a7abaed7187a8f7d84b411446481fab2320a19e3958af3fccaf3e0 | 98645b03a63ff1ef719c0b5150de001e78177e825da3f74872f4367625b1aa47 |
| S11 冻结候选二进制 sha256 | 3d1cb2ea4afd1607c257403171782196d94bfd47b5d84bb75845e5b0a058b7cf | 33625e8c10d6fa8aac7f1049b82b8fbc4c8131c8b8832524bc95452668c101ee |

**结论：B-G1 成立**。行为逐位一致、cycles 与锚点 0 偏差；重建 SHA 与 S11 冻结件不同（与 S9/S11 已记录的先例一致：同源码同命令，二进制非逐字节可复现），编译命令逐字取 A manifest build_command，仅换源码名/输出名（B/build.csv 第 6 列原文）。

## B-G2 候选臂逐位

q02 4 步、q06 11 步的 token + final_hidden(16) + logits(256) + status 全部与 S11 冻结基线**逐字节相同**（tokenlines sha 同上表），且 ctrl 与 cand 的 tokenlines sha 也相同。r1 重跑的 8 腿再次逐位相同（R-B3）。**结论：B-G2 成立**（0 条不一致）。

## B-G3 Δcycles 与 2× 极差

| 题 | Δcycles（最优 cand − 最优 ctrl） | Δ% | 该题两臂最大重复极差 | 2× 极差 | |Δ| > 2×? |
|---|---|---|---|---|---|
| q02 | −63,037 | −1.2650% | 0 | 0 | 成立 |
| q06 | −593,699 | −3.4345% | 0 | 0 | 成立 |

两题都下降。**结论：B-G3 成立**。

**必须披露**：本轮 8 次运行（r0）与重跑 8 次（r1）的 cycles **逐位可复现**（同臂重复完全相同，极差 0；跨轮也相同），因此 2× 判据退化为 |Δ|>0。这不是抽样不足，而是 rtlsim 的确定性结果；A 轮微内核里出现的极差来自计数探针（rdcycle 插桩）而非设备本身。重复证据在 B/runs/<arm>、B/runs/<arm>/rep2、B/runs-r1/<arm>、B/runs-r1/<arm>/rep2 各一份，B/raw/serial-timeline.txt 与 B/raw/serial-timeline-r1.txt 给起止时刻。
A 的 len=6 弱格（2,529 < 2×3,742）在整题口径下不再构成风险：整题 Δ 为 63,037 / 593,699 周期，远大于任何单臂离散。

## B-G4 受约束指标回退（含**实测** ramulator 流量）

| 指标 | q02 ctrl → cand | q06 ctrl → cand | 回退 >5%? |
|---|---|---|---|
| instrs | 507,538 → 501,125（−6,413，−1.264%） | 1,747,803 → 1,687,652（−60,151，−3.442%） | 否（下降） |
| host_seconds | 37.90/37.54 → 37.09/37.30 | 124.87/126.24 → 119.18/119.81 | 否（下降） |
| **读请求总量**（ramulator total_num_read_requests） | **13,640 → 13,420（−220，−1.6129%）** | **34,088 → 33,572（−516，−1.5137%）** | 否（下降） |
| **写请求总量**（total_num_write_requests） | **2,712 → 2,684（−28，−1.0324%）** | **5,288 → 5,320（+32，+0.6051%）** | 否（+0.61% ≤ 5%） |
| **other 请求**（total_num_other_requests） | 0 → 0 | 0 → 0 | 否 |
| **memory_system_cycles** | 4,986,796 → 4,923,742（−63,054，−1.2644%） | 17,290,240 → 16,696,524（−593,716，−3.4338%） | 否（下降） |

数据来源：本轮重跑的 8 腿，运行时在当前目录写出的 **真实 YAML 统计**（2,011–2,033 B/腿），逐腿原件与留档副本并存：
- 原件 `B/runs-r1/<arm>[/rep2]/ramulator.stats.log`；留档 `ramulator.stats.runtime.log`（cp -p）；`ramulator-grep.txt` 为空（run.log 本身不含该统计，统计只走文件）。
- 结构化表：**B/traffic.csv**（question,arm,rep,read_requests,write_requests,other_requests,memory_system_cycles,src_sha256）。
- 同臂两次重复的流量完全相同（确定性），故表中只给一组值；src_sha256 逐腿记录，可用于复核原件未被改写。

口径说明：
- 三项流量指标全部**实测**（不再是"未测"）。回退方向定义为「变大」，两题里唯一变大的是 q06 写请求 +32（+0.6051%），远低于 5% 门。
- q06 写请求 +32 的具体成因未查清（写行合并时序变化，量级 0.6%），但它是**测出来的真实值**，按门限判为可接受，不掩饰。
- memory_system_cycles 与整题 Δ 自洽：q02 −63,054 vs −63,037（差 17）、q06 −593,716 vs −593,699（差 17），说明整题收益确实来自访存侧负担的减少，而不是计数器口径差。
- **本轮未开 VORTEX_PROFILING**，环境变量与 r0 逐字相同（VORTEX_PROFILING=0）；统计由 ramulator 运行时写出，与 profiling 无关。

**结论：B-G4 成立**（三项约束指标实测全部 ≤5% 回退：instrs 降、hosttime 降、读降、写 +0.61%、other 不变）。

## B-G5 三指标 + 副作用表

三指标（session 必报）：
- **session**（无插桩设备周期）：q02 4,983,099 → 4,920,062（−1.2650%）；q06 17,286,552 → 16,692,853（−3.4345%）。
- **TTFT**：本输出无此字段（PERF 行只有 instrs / cycles / IPC）。复核命令：`grep -a "PERF:" B/runs/<arm>/run.log`。
- **decode（每步时延）**：本输出无此字段。复核命令同上；可用的替代量是逐步 token 与整题 cycles，逐步周期不可得（无逐步计时）。

副作用表：

| 项 | 值 | 依据 |
|---|---|---|
| Δarea | 0 | 无 RTL/.sv/.v 改动，无硬件配置改动（B/onecut-vs-s11.diff 只含 1 hunk / +7 −7，全在 mini_native_scalar_attention 的 .cu 内） |
| Δpower | 0 | 同上 |
| Δ时序（STA） | 0（未跑，也不需要跑） | 软件改动，硬件身份不变 |
| Δinstrs | q02 −6,413（−1.264%）；q06 −60,151（−3.442%） | B/three-metrics.csv |
| Δtraffic | 读 −220（q02）/ −516（q06）；写 −28 / **+32**；other 0/0；mem_cycles −63,054 / −593,716 | B/traffic.csv（真实 ramulator 统计） |

**结论：B-G5 成立**（TTFT/decode 按「缺字段 → 未测 + 复核命令」口径记录）。

## B-G6 局部 vs 整题：用实际调用次数解释倍数差

实际计数（A-G1 实测，本轮 8+8 次运行侧复核：步数与 token 数一致）：

| 题 | attention 调用数（=步数） | prefill 调用 | decode 调用 | decode 行数 | decode Σvisible |
|---|---|---|---|---|---|
| q02 | 4 | 1 | 3 | 3 | 18 |
| q06 | 11 | 1 | 10 | 10 | 165 |

逐 visible token 的实测节省（in-situ，整题无插桩 Δ ÷ Σvisible）：
- q02：63,037 ÷ 18 = **3,502.1 cyc/visible**
- q06：593,699 ÷ 165 = **3,598.2 cyc/visible**
两题独立测得的值相差 2.7%，说明「每 visible token 省 ≈3.5k 周期」是与题目无关的常量 —— 这正是 A 披露的探针段读数（≈3,600 cyc/行）。

与微内核的倍数差（A-G4：每调用中位 149,980 → 144,681，省 5,299 cyc = 3.533%/调用，len≈6 ⇒ ≈883 cyc/visible）：
- in-situ 3,502–3,598 cyc/visible ÷ 微内核 ≈883 cyc/visible ≈ **4.0×**；若按 A 的微内核边际读法 ≈400 cyc/行，则约 **8.8×**。
- 差额不是新机制，而是**计时框差异**：微内核把同一份 attention 输入背靠背连调，scores/ids 在栈上、iq/ik 常在 L1，筛选打分的读命中率高；整题里每步之间夹着 embedding/matmul/KV 写入，decode 的 ik 切片冷、且与其它访存交替，于是同样的 8×visible 次读付出更高代价。A 已显式披露过这个现象。
- 访存侧独立佐证（R1 新增）：q06 少读 516 请求 = 165 visible × 8 = 1,320 个 int8 被读走的部分行合并结果；q02 少读 220 = 18×8=144 个元素对应的行合并结果——量级与"每 visible 少读 8 元素"一致，且实际行数少于元素数（同 32B 行内合并）。
- 为什么两题整题降幅不同（1.265% vs 3.4345%）：Δ% = 3.5k × Σvisible ÷ 整题周期。q02 只有 3 个 decode 行、Σvisible=18（每行 5–7），q06 有 10 行、Σvisible=165（每行最多 32）。**微内核的「每调用 3.5%」不能直接乘到整题**：attention 全部打分在 q06 只占整题 4.82%（A-G2 实测 833,091 / 17,286,552），被删的那部分只占其中 71.8%（598,477 / 833,091）。

**结论：B-G6 成立**（每 visible token 的 in-situ 节省在两题上自洽，倍数差由 Σvisible 与整题周期、计时框缓存效应定量解释，并有访存实测佐证）。

## B-G7 档位结论

| 题 | S11 累计（此前） | 本轮新增 | 乘性累计 |
|---|---|---|---|
| q02 | −2.2184% | −1.2650% | **−3.4553%**（1 − 0.977816×0.987350） |
| q06 | −1.9505% | −3.4345% | **−5.3181%**（1 − 0.980495×0.965655） |

两题都更快且逐位一致，GPU 侧累计被推高；但按 profile 要求**不承诺跨档** —— 档位判定留给认证层，本轮只交可复核 Δcycles 与逐位等价。
**结论：B-G7 成立**（档位口径明确、与 S11 累计并列、未承诺跨档）。

## R1 修复轮（2026-11-27T17:36–17:47）

| 项 | 处理 | 证据 |
|---|---|---|
| R-B1 脚本只读不覆盖 | 新增 `B/scripts/s12b_run_r1.sh`：不再 `> ramulator.stats.log`，改为 cp -p 留档 `ramulator.stats.runtime.log`，grep 落 `ramulator-grep.txt`，真缺失才写 `ramulator-stats-missing.txt`（本轮 0 条） | B/runs-r1/*/（3 个文件并存） |
| R-B2 重跑 8 腿 | 新目录 `B/runs-r1/`，不重编，二进制 sha 与 B/build.csv 相同（逐腿 launch.txt 记录），镜像 sha 复核一致 | B/raw/serial-timeline-r1.txt |
| R-B3 确定性 | 8 腿 cycles / instrs / tokenlines sha 与 r0 **逐位相同**（all_identical=True） | B/raw/r1-check.json |
| R-B4 真实流量 | 解析 2,011–2,033 B 真实 YAML → `B/traffic.csv`（8 行，含 src_sha256）；本段与 B-G5 副作用表已改为实测值；B/three-metrics.csv 增列 read/write/other/mem_cycles | B/traffic.csv、B/three-metrics.csv |
| R-B5 重冻结 | manifest round=1，frozen_at 用真实时刻；gate_numbers 仅 B-G4 更新（新增实测值与回退率），B-G1/2/3/5/6/7 数值不变；source/binary/image sha 与 build_command 不变；sha-manifest 重算 | tasks/S12G-B/candidate/manifest.json、B/sha-manifest.json |
| R-B6 两处文字 | 函数名笔误已改为 **mini_native_scalar_attention**（B-G5 行；全文不再出现错误拼写）；three-metrics.csv 的 tokens 分隔符改为 `\|`（数值不动） | 本文件与 B/three-metrics.csv |

**r0 未被触碰**：B/runs/ 全部文件的 mtime 仍为 17:10–17:11（r1 起点 17:35:59），见 B/raw/serial-timeline-r1.txt 末尾。

## 披露（不影响判据，但必须写清）

1. **r0 的 ramulator 统计被脚本截断（已修）**：r0 的 `s12b_run.sh` 用 `grep -ai ramulator run.log > ramulator.stats.log` 把运行时写出的真实统计文件**重定向截断**成 0 字节，再被占位符覆盖成 101 B。r0 的 B-G4 因此误记为"流量未测"，归因（"未开 VORTEX_PROFILING"）也是错的。R1 已修脚本并重跑 8 腿取得真实统计（本文件 B-G4 段）。r0 的 B/runs/ 一个字节未改，只作为历史留档。
2. **构建脚本一处 shell 笔误**（r0）：s12b_build.sh 第 34 行 `echo "CANDCOPY_Q$q_RC=$?"` 被解析为 `$q_RC`，在 `set -u` 下中断，导致 q06 候选副本未在脚本内完成；已 `cp -p` 补齐并在首次使用前核对 sha=024ba3f7…。每臂 launch.txt 都记录了实际 bin_sha256。
3. **identity 采样两次**（r0）：第一次（17:10:21）在候选副本补齐前，12 件里 cand_s12_q06 记 MISSING；补齐后于 17:24 重采，12 件齐全。
4. **cycles 零极差**：见 B-G3 披露（跨 r0/r1 两轮 16 次运行全同）。
5. **本轮未跑 synth/place/route/STA**，未改 .sv/.v，未开 VORTEX_PROFILING，未重跑或重封存 S9/S10/S11 任何目录。
