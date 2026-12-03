# E/test/s13c1/report.md · 独立验收报告（task s13c1 · round 0）

- 被测 manifest：`E/candidate/manifest.json`，`frozen_at = 2026-11-28T00:24:55Z`
  - source `80542997…ad1d7a`（16,141 B）｜bios.elf `ebc7c05f…42a472`（382,784 B）｜bios.bin `c47a4cf5…d3352a0`（47,004 B）｜diff `01c87ae1…10f677`（91 行）
  - `frozen_evidence` 28 条，**我自己复算 28/28 全对**
- 上一轮差异：无。Round 0 首轮，本报告不与任何旧 PASS 合并。
- 结论：**status = FAIL**（T1 manifest 结构不合规 + E4 体积超阈值；E1 另记 BLOCKED 缺口）。候选的**数值与正确性结论**没有被推翻：F1/F3/F5/S1/S2/S3 全部由我复算通过。

---

## 1 结论摘要（三清单）

| 维度 | 结论 | 一句话 |
|---|---|---|
| functional | **PASS**（含 2 项按范围标注） | q02/q06 逐位一致、无 >5% 回退、4 个 hunk 的位一致论证我逐条复算成立；F2 记 BLOCKED(not_run)、F4 记 NOT_APPLICABLE |
| engineering | **FAIL** | E2/E3/E5/E6 通过，**E4 展开体积 1.734 GiB > 1.2 GiB 阈值**；E1 因 git 不可得记 BLOCKED |
| system | **PASS** | S1/S3/S4 齐全；S2 数值全部可复算且增益可区分，但 δ_layout=0 是退化值、ops 段归因说明有错（已登记） |

> 另有**流程项 T1（冻结清单合规）FAIL**：manifest 缺 `schema_version`、`workroot`、`candidate` 子对象，另 5 处类型偏差。按任务书，这一项必须由 implementer 补齐后整组复测，不得由我改写 manifest。

---

## 2 逐条判定（13 项，逐条给出，不抽样）

| # | 判据 id | 阈值 | 我的实测 | 判定 | 证据路径 |
|---|---|---|---|---|---|
| T1 | 冻结清单合规（WORKFLOW `6） | 字段齐全且类型相符 | 缺 `schema_version`、`workroot`、`candidate` 子对象；`source_sha256` 应为 {path:sha} 实为 string；`image_sha256`/`binary_sha256` 应为 string 实为 object；`no_running_processes` 应为 true 实为 object；`tokens` 应为数组实为 object | **FAIL(manifest)** | E/candidate/manifest.json；逐字段见 evidence/sha-check.md |
| T2 | F1 逐位一致 | 完全相同 | 7 次运行（M0/CTRL/CAND × q02/q06 + CAND-rerun）+ PROBE q02b/q02c：digest、tokens、n_hidden、n_logits、complete、status 全部与封存锚点逐字相同（q02 324c7cb8…f7b0 4/64/1024；q06 88953f84…28c0 11/176/2816） | **PASS** | evidence/runjson-dump.json、C/runs/*/run.json |
| T3 | F3 回退保护 | ≤ 父版×1.05 | 两题三项全部下降，最坏一项仍为 −11.75%：q02 session 3,260,783→2,689,727（限 3,423,822）、TTFT 1,485,680→1,311,054（限 1,559,964）、decode 591,624.3333→459,481.3333（限 621,205.55）；q06 session 11,951,180→7,984,561（限 12,548,739）、TTFT 3,654,347→3,096,707（限 3,837,064.35）、decode 829,660.3→488,762.5（限 871,143.315） | **PASS** | 同上 + evidence/perquestion-recalc.md |
| T3b | q06 ops2 +20,757 定性 | 说清真回退还是口径迁移 | **不是口径迁移**。固件 op_cycles 只包 mini_native_scalar_attention（prefill→ops1，decode→ops2）与 mini_native_scalar_expert（ops3）；M2 改的 router 调用点在 mini_native_generate 内、三个回调之外，ops 里根本没有 router 段。三条 op 段同源同数据却全动（q02 −2,356/+529/−24,824；q06 −9,656/+20,757/−74,924）⇒ 是执行上下文/落位敏感的二阶噪声，**不能记作 M2 的收益或回退** | **结论：非迁移、非候选回退、归因不确定** | evidence/ops-mapping.md、D/probe/build/M0/course/integration/litex/native_nano_bios/student_mini_native_session.c |
| T4 | F5 位一致论证 | 4 个 hunk 各有证明，M1 的"峰值不变⇒scale 不变⇒旧 int8 逐元素相同"必查 | M1/M2/M3/M4 四条**我独立复核全部成立**（推导见 `5） | **PASS** | src/candidate/candidate.diff、src/ctrl/…c、D/probe/build/M0/course/software/include/student_mini_native_nano.h |
| T5 | S2 复算与来源绑定 | 66 行可复算；source_path 指向本次产物；三份二进制 SHA 与 pkg 一致；题集合计=逐题求和 | CSV 66/66 值相同、0 处不符；66/66 source_path 存在且指向 C/runs/<臂>/runs/<臂>/qXX/run.json（非封存路径）；三份 bios.bin（M0 5aa7a54d、CTRL 5aa7a54d、CAND c47a4cf5）与 pkg/bin/* 实算一致；合计 Δsession 4,537,675 = 571,056+3,966,619 | **PASS**（伴随缺陷 P4） | evidence/perquestion-recalc.md、evidence/sha-check.md |
| T6 | E2 硬件身份与范围 | 0 个 .sv/.v；只在白名单；diff 只在 .c | 全树 2,121 个 .sv/.v，LastWriteTimeUtc > 2026-11-27 的 **0 个**（最大 mtime 2026-11-24）；M0-certification 79 文件 / S7-artifact12 394 文件 > cut 的均 0；candidate.diff 只涉及 1 个 .c；touched_files 4 条全在 profile `5 白名单 | **PASS** | evidence/scope-scan.md |
| T7 | E6 单实例 + 复现性 | pgrep 前后为 0；新目录复跑逐项相同 | 7 处已有运行的 pgrep_before.txt/pgrep_after.txt 全为 0；我在 E/test/s13c1/rerun/ 用冻结协议复跑 CAND q02：digest/ttft/decode/session/instructions/ibus/dbus/ops/complete_line **12 项逐项相同**，跑前跑后 pgrep -x -c Vsim = 0 | **PASS** | evidence/rerun-compare.md、test/s13c1/rerun/runs/CAND/q02/run.json |
| T8a | E3 audit 返回码 | 与基线一致 | python audit_delivery.py → **exit 0**，status SELECTED_SEALED_EVIDENCE_PASS_WITH_OPEN_GATES，formal_promotion HOLD，open_gates 非空（与 INDEX L57 描述一致）；本轮未改动任何交付件，故与"返回码不变"口径一致 | **PASS** | evidence/audit_delivery.txt |
| T8b | E4 打包展开体积 | ≤1.2 GiB | python package_delivery.py --plan-output … → exit 0，files=12822、bytes=1,862,112,235（=**1.734 GiB**），工具内置 expanded_limit=3,221,225,472（3 GiB）、status PLAN_READY | **FAIL** | evidence/package_delivery.txt、evidence/package-plan.json |
| T9 | E5 未写收据/未更新 HTML/INDEX | 0 | 21 个 HTML/HTM 中 > cut 的 **0** 个；8 个 验收结论.json 全在 8-本轮实验/ 且 mtime 均 2026-11-19；T11/INDEX.md mtime 2026-11-27T18:56:35Z（未动） | **PASS** | evidence/scope-scan.md |
| T10 | E1 来源绑定 | 四项齐全 | Vsim SHA aab301bb…24cf（自算）、工具链 riscv64-unknown-elf-gcc 13.2.0、源 SHA 80542997…（自算）三项可得；**git HEAD/porcelain 不可得**（workroot 非 git 仓库，fatal: not a git repository，exit 128） | **BLOCKED**（缺口，非 PASS） | A/identity.md、A/env.log |
| T11 | S1/S3/S4 | 三项齐全 / 副作用表 / 20 分钟可复述 | S1：TTFT（步 0 elapsed，cycles）、decode（相邻步差算术平均，cycles/token，全精度）、session（cpu.cycles）齐全，原始路径 C/runs/*/run.json；S3：instructions/ibus/dbus 差值 + 硬件身份未变 + 面积·时序·功耗·能耗标「未测」；S4：C/summary.md 一页结论 + 边界，配合本报告与 evidence 索引可走通 | **PASS** | C/summary.md `4、evidence/* |
| T12a | F2 冻结 12 题 | 12/12 | 本包只跑 q02/q06 | **BLOCKED(not_run)**，不得判 PASS | profile.md `8.1 F2 |
| T12b | F4 算子 1000 条 | 1000/1000 | 仅认证层 | **NOT_APPLICABLE** | profile.md `8.1 F4 |

---

## 3 我自己复算的差值表（与实现者报的数并列）

全部为**原始值与同单位差值**，不换算百分比（5% 只作护栏判据）。我的数 = C/summary.md `1 的数，**逐项相同，0 处不同**。

### q02（4 步，token 23,52,109,4）

| 指标 | 封存 M0 | CTRL | CAND | 我的 Δ = M0−CAND | 实现者报的 Δ | 一致 |
|---|---:|---:|---:|---:|---:|---|
| session_cycles | 3,260,783 | 3,260,783 | 2,689,727 | 571,056 | 571,056 | 是 |
| ttft_cycles | 1,485,680 | 1,485,680 | 1,311,054 | 174,626 | 174,626 | 是 |
| decode_cycles_per_token | 591,624.3333333334 | 591,624.3333333334 | 459,481.3333333333 | 132,143.00000000006 | 132,143.0000 | 是（精度不同，值同） |
| instructions | 1,747,453 | 1,747,453 | 1,544,881 | 202,572 | 202,572 | 是 |
| ibus_bytes | 1,214,336 | 1,214,336 | 748,608 | 465,728 | 465,728 | 是 |
| dbus_bytes | 457,124 | 457,124 | 419,796 | 37,328 | 37,328 | 是 |
| ops1/ops2/ops3 | 81,289 / 87,644 / 520,358 | 同 | 78,933 / 87,115 / 495,534 | 2,356 / 529 / 24,824 | 同 | 是 |

### q06（11 步，token 67,69,84,97,90,56,71,51,82,8,4）

| 指标 | 封存 M0 | CTRL | CAND | 我的 Δ = M0−CAND | 实现者报的 Δ | 一致 |
|---|---:|---:|---:|---:|---:|---|
| session_cycles | 11,951,180 | 11,951,180 | 7,984,561 | 3,966,619 | 3,966,619 | 是 |
| ttft_cycles | 3,654,347 | 3,654,347 | 3,096,707 | 557,640 | 557,640 | 是 |
| decode_cycles_per_token | 829,660.3 | 829,660.3 | 488,762.5 | 340,897.80000000005 | 340,897.8 | 是（精度不同，值同） |
| instructions | 6,238,699 | 6,238,699 | 4,570,138 | 1,668,561 | 1,668,561 | 是 |
| ibus_bytes | 5,025,568 | 5,025,568 | 2,294,080 | 2,731,488 | 2,731,488 | 是 |
| dbus_bytes | 1,539,824 | 1,539,824 | 1,237,600 | 302,224 | 302,224 | 是 |
| ops1/ops2/ops3 | 274,597 / 477,591 / 1,555,164 | 同 | 264,941 / 498,348 / 1,480,240 | 9,656 / **−20,757** / 74,924 | 同（`5 机制说明错，见 P3） | 数值是 |

### 对照噪声与可区分性

- δ_layout（封存 M0 − CTRL）= **0**（两题、全部指标）。**成因已查实**：pkg/bin/CTRL/bios.bin 与封存 M0 **逐字节相同**（都是 5aa7a54d…26432），CTRL 执行的就是 M0 的指令流 → 该值**结构性地**为 0，不是"重编无噪声"的证明，也**不能**当代码落位噪声的地板（C/summary.md `2.1 已自认此边界）。
- 可区分性：|Δ| 远大于本 run 唯一的噪声参考值（S2 记录的 8 个等价变体端到端极差 5.7484 pp）：q02 session Δ 占父版 17.51%、q06 33.19%，均 > 5.7484 pp。故"可区分"结论我认可；但 profile `4 判据②的"10×|δ_layout|"因 δ_layout=0 而**失去鉴别力**，等价于恒真，不应作为唯一依据。
- 受控 vs 交付：本轮全部是**受控测量**（同一构建树、同一 ROM 生成器、串行、单实例），没有交付侧测量；交付侧实测未测，如实标注。

---

## 4 复现性（我自己跑的一次）

见 evidence/rerun-compare.md。要点：

- 协议：manifest run_command + B/build.md，包根用**绝对路径**（…/pkg），输出目录 E/test/s13c1/rerun/（新建，未覆盖任何已有目录）。
- 结果：digest 324c7cb8…f7b0、ttft 1,311,054、decode 459,481.3333333333、session 2,689,727、instructions 1,544,881、ibus 748,608、dbus 419,796、ops 78,933/87,115/495,534 —— 与 C/runs/CAND **逐项相同**；跑前跑后 pgrep -x -c Vsim = 0；复跑用的 bios.bin SHA = c47a4cf5…（= manifest），ROM init_sha256 = c3792b08…（= manifest）。
- 第一次尝试失败并已保留：我把包根传成相对路径，run1.py 第 79 行按相对路径找 norm_console.py 失败 → 第 81 行读不到 digest 抛异常，脚本非零退出。失效在**我的调用写法**，与候选无关；该目录已 mv 成 rerun.attempt1-partial（未删除）。

---

## 5 F5 逐 hunk 复核（我自己从源推的，不引用实现者结论）

### M1 · KV/index 增量量化 —— 成立

- 扁平化合法：header 第 33 行 float cache[32][12], index_cache[32][8] 是连续 float 数组，&cache[0][0] 配 length*12 合法（index_cache 配 length*8 同理）。
- 旧行确不再被写：ctrl 第 227/228 行只写 cache[start+row]，第 229 行 rope 只改该行 +8..+11，第 230 行只写 index_cache[start+row]；start = length_prev，故 [0,start) 行在本 step 内不被触碰。
- 峰值单调不减：第 0 步 start==0 全量扫描 → kv_peak = 全量峰值；之后每步只在**新增行**上取峰，取到更大值才更新 → 任何时刻 kv_peak 都等于"当前 length 内的全量峰值"。
- 分支：峰值变了 → 走 quantize(&cache[0][0], length*12, …)（与父版同式同序，逐位等价）；峰值没变 → 只算新增行，表达式 rne_float(cf[i]/kv_s) + 同样的 clamp 与父版 quantize 第 38/39 行**逐字相同**，且 s 不变 ⇒ 旧行 int8 逐元素不变。
- 复位：if(start==0) 清零 kv_peak/kv_s/ikv_s/kv_done，覆盖同进程多次生成。
- 峰值变量存的是**原始峰值**（kvnp>kv_peak 比较原始值），不是 clamp 后的 scale —— 这点很关键，若存 scale 会在 clamp 饱和时永久丢掉"还能变大"的信息。
- 边界（不影响本判据，但必须写明）：若同一进程内 m->weight/scale 被替换，start==0 会重跑全量，故仅依赖"每进程一题 + 模型不可变"，与当前固件一致。

### M2 · 复用 router 的量化输入 —— 成立

- 同一输入同一 n：父版第 249 行 matmul(m,MINI_ROUTER,normalized[row],16,…) 内部就是 quantize(x, in=16, a)；第 251 行 quantize(normalized[row],16,activation) 是同一指针同一 n。
- 乘序等价：matmul 算 float s = quantize(x,in,a)*m->scale[id]；matmul_q 算 float s = as*m->scale[id]，as 就是那次 quantize 的返回值 → 同一次二进制乘法、同一顺序、同一 acc 累加顺序（k=0..in-1）与同一 rounded((float)acc*s)。逐位等价。
- 别名安全：父版 matmul 的 int8 缓冲是它自己的局部 a[16]，不会污染调用方的 activation；新写法把 activation 先填好再传 matmul_q，调用点参数一致。

### M3 · 去掉 logits 的第二次 bf16 —— 成立

- rounded(x) = bf(course_bf16_rne_bits(x))，bf 用 (uint32_t)x<<16 构造 float ⇒ 返回值**低 16 位必为 0**，即 bf16 可表示。logits[j] 只由 matmul 第 82 行 rounded(...) 写出，故已可取。
- 对已可表示的尾数做一次 RNE 恒等：标准实现 u += 0x7FFF + ((u>>16)&1)，输入低 16 位为 0 时低半字最多加到 0x8000，不产生向高半字的进位 ⇒ 结果就是原高 16 位。取 ub>>16 等价。
- 类型一致：result->logits[12][256] 元素是 uint16_t（header 第 42 行），course_bf16_rne_bits 返回 uint16_t → 赋值不截断。
- NaN/Inf/次正规：logits 的来源是 (float)acc*s，acc 是 int32（|·|≤2^31）、s = 量化 scale × m->scale[id]（均在 [2^-16, 2^16]），乘积上限约 2^63 远小于 3.4e38，**不可能溢出成 Inf，也不可能产生 NaN**；输入为 ±0 或次正规时，因低 16 位已为 0，RNE 仍是恒等。故不存在"二次取整不再恒等"的路径。
- argmax 比较对象未变：分母仍是 logits[j]（float），不是取出的 uint16_t。

### M4 · norm 权重常量表 —— 成立（有适用边界）

- 三个具名 id 覆盖全部调用点：ctrl 里 norm( 只被调用三次——第 225 行 MINI_ATTN_NORM(=3)、第 248 行 MINI_MOE_NORM(=4)、第 257 行 MINI_FINAL_NORM(=2)；header 第 8 行枚举顺序确认 2/3/4 就是这三个。表槽 id==2→0, 3→1, 4→2 全部命中；其它 id（本工程不存在）走父版原式兜底且不写表、不越界（slot>=0 才访问 tbl[slot]，数组长度 3）。
- 逐位相同：父版每次重算 (float)m->weight[id][j]*m->scale[id]，候选首次算完复用；同一对操作数、同一顺序、无 fast-math/无 FP 收缩（源文件第 3 行注释 + Makefile -ffp-contract=off -fno-fast-math），二进制乘法结果与"何时算"无关 ⇒ 逐位相同。
- 边界：表是函数内 static，键只有 id，**不含模型指针**。当前固件每进程一题、模型在 student_mini_native_session() 内只加载一次且不再变，故安全；若将来同进程切换模型（不同 weight/scale）而 id 不变，会读到陈旧值。这条必须写进候选的适用范围。

---

## 6 问题清单（每条按 profile `11 给路由）

| 编号 | 问题 | 差多少 / 证据 | 按 `11 的路由 |
|---|---|---|---|
| **P1** | **T1 manifest 结构不合规**：缺 schema_version、workroot、candidate 子对象；5 处类型偏差（source_sha256 / image_sha256 / binary_sha256 / no_running_processes / tokens）；notes_path 写成 workroot 相对路径而非 run 相对 candidate/notes.md | 纯结构，**数值全对**（source/bios/diff/frozen_evidence 28 条 SHA 我自己算过，全部一致） | 属**修复轮**（同一 implementer 重新冻结）→ 我整组复测。不是退出条件：`11 的退出条件（digest 不符 / 回退>5% / 不可区分）一条都没触发 |
| **P2** | **E4 展开体积超阈值**：1,862,112,235 B = 1.734 GiB > 1.2 GiB（1,288,490,188 B） | 超 573,622,047 B（约 0.534 GiB）。同时工具内置门是 3 GiB（expanded_limit=3,221,225,472）且输出 PLAN_READY → **profile 阈值与工具内置门不一致** | 不是候选缺陷，也不该由我改阈值（TESTER-CARD `四）。按 `11 应**回 planner 裁决**：改阈值须写 profile 变更；或收窄打包清单把复本/探针构建树排除。本轮新增证据确实抬高了体积（E 下 7 个 run 目录各含 11.8 MB 的 Vsim 与 2.75 MB 镜像复本、D/probe/build/M0 含多份 libc.a） |
| **P3** | **C/summary.md `5 的 ops2 机制说明是错的**：把 +20,757 说成 "M2 让 router 从 matmul 段搬到另一段" 的口径迁移。固件里 ops 段只包 attention(prefill/decode) 与 expert，router 不在任何 op 段内 | 数值不变；只是归因措辞 | 叙述订正（同一 implementer 顺手改），复测时数值不受影响。但**若把这条迁移当收益或当回退登记，会污染 attribution 项** |
| **P4** | B/bios-sha.csv 只有 CAND 一行，缺 M0/CTRL 两行（任务书要求"三份"） | 我已从 B/build.md `4 + pkg/bin/* 自算核对三份 elf/bin：M0 d467e36b/5aa7a54d、CTRL f070ef4b/5aa7a54d、CAND ebc7c05f/c47a4cf5，**无任何数值矛盾** | 补两行即可（不改数值），随 P1 一起重新冻结 |
| **P5** | δ_layout = 0 是退化值（CTRL 的 bios.bin 与 M0 逐字节相同），不能当噪声地板；而 ops 三段出现 2–5% 的漂移，说明存在落位/上下文敏感度 | 见 `3 与 evidence/ops-mapping.md | 需要更窄的配对对照（同长度填充变体）才能给出真实噪声带。**不影响本轮"可区分"结论**（Δ 远大于 5.7484 pp 外部噪声参考），但 profile `4 判据②应补注 |
| **P6** | **E1 git 绑定不可得** | fatal: not a git repository，exit 128 | 记 BLOCKED 缺口：需 provider 给仓库绑定，或由 planner 明确"以 SHA 锚点替代 git"并写进 profile。**不得以替代值充数** |
| **P7** | F2 冻结 12 题未跑 | 0/12（本包只 q02/q06） | BLOCKED(not_run)，扩样包再测 |

---

## 7 证据索引

| 路径 | 是什么 |
|---|---|
| evidence/sha-check.md | 我自己算的 11 项 SHA 与 manifest/profile/封存值逐项比对（含 frozen_evidence 28 条） |
| evidence/perquestion-recalc.md | 66 行 CSV 的逐行复算、source_path 存在性、题集合计 |
| evidence/runjson-dump.json | 11 个 run.json 的原样 dump（M0/CTRL/CAND × q02/q06 + CAND-rerun + PROBE q02b/q02c） |
| evidence/rerun-compare.md | 我复跑 CAND q02 的逐项对比 + 逐字命令 + pgrep + attempt1 说明 |
| evidence/ops-mapping.md | ops1/2/3 的真实计数口径（固件源）与 T3 第二问结论 |
| evidence/scope-scan.md | .sv/.v、HTML、验收结论.json、INDEX、两个只读树的 mtime/清单扫描 |
| evidence/audit_delivery.txt | python audit_delivery.py 原始输出（exit 0） |
| evidence/package_delivery.txt | python package_delivery.py --plan-output … 原始输出（bytes=1,862,112,235） |
| evidence/package-plan.json | 同一命令的 plan 文件 |
| rerun/ | 我这次的原始运行目录（run.json / console.log / pgrep_* / ROM / bios 副本） |
| rerun.attempt1-partial/ | 第一次用相对包根失败的残留（已 mv 保留，未删除） |

---

## 8 自检

- 我这条 PASS 是我算出来的还是别人告诉我的？→ digest/tokens、SHA、66 行 CSV、5% 护栏、题集合计、rerun **全部自己算或自己跑**；只有 F5 的论证是静态推理，推导过程写在 `5，可被人逐行核。
- 我这一轮测的 manifest 与上一轮是同一个吗？→ Round 0 首轮，无上一轮；本报告绑定的就是 frozen_at 2026-11-28T00:24:55Z 那一份，SHA 我复算过。
