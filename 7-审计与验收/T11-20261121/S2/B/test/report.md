# S2-T-B · round 2 · 独立验收报告（tester）

    被测：7-审计与验收/T11-20261121/S2/B/candidate/manifest.json
    manifest: round=2  status=frozen  frozen_at=2026-11-22T03:26:34.414964+08:00
    判据：run/profile.md §6、run/plan.md §4.3/§13.2/§15/§16、tasks/S2-T-B/test.md
    边界：未跑 Vsim、未重编；只读输入路径；只写 S2/B/test/；nm 由 tester 自写 ELF32 .symtab 解析（PATH 无 riscv 工具链）

## 0 本轮测的是哪个 manifest、与上一轮的差异

- 本轮 = round 2（frozen_at 03:26:34，T=46,252，8 个新 build：G1–G3 + W1R/W2R + W1K/W2K/W3K），manifest 明写 `supersedes: round 1`。
- 上一轮 = round 1（`_r1_hotregion/candidate/manifest.json`，frozen_at 02:52:11，T=46,140，5 个 build，自报 pin_common-v1=fail、quantize 位移 −112/−136 B）。两份 manifest 的 `source_sha256` 全不相同，确认是重新冻结，不是原样重交。
- **由 FAIL 转 PASS 的项：F6（钉布局）** —— r1 的 quantize 0x2ed8/0x2eb0 位移已消失，本轮 5/5 对 quantize 均为 0x2f98。我用自解析符号表独立复核通过（§2 A7）。
- 其余项不继承上一轮，全部按本轮产物重算。

## 1 逐条判定

| id | 判定 | 实测 / 证据（自算，不采信自报） |
|---|---|---|
| **F3** | **PASS** | verdicts.md §1 三条结论均为「仍成立」，各带逐上下文 Δ、m、spread、σ_th，并写「为什么不是另外两个」（各带数值）。自算 m = 1.733457 / 2.793301 / 4.523487，与自报 1.7335/2.7933/4.5235 一致。全文无「大致一致/方向一致」。（spread 的 1 ulp 差见 D1） |
| **F5** | **PASS** | algebra.md §1：`UB_arith_pp = 4.5242 + 0.0066 = 4.5308`（4 位小数、一个数）；**无条件**（H1 写成「实测 5/5、144/144，无条件成立，H1 不再是条件」，UB 未挂任何条件，plan §15.3-4 的「删 H1 条件」已执行）；4 条假设 H1–H4 + 1 条反证条件（任一上下文 \|Δ−median\|>1.0 pp → UB 失效改报区间），实测最大偏差 0.0009 未触发。 |
| **F6** | **PASS**（附 3 处登记错误 D3/D4/D8） | 自解析 symtab：5/5 对 bios.bin 均 = **46,252 B**；排除集恰为 **{rne_div, rne15}** ⊆ 允许集；公共符号 287 个（唯名）中 **284 个真实符号地址全等、0 处不等**；仅 3 个 RISC-V 汇编映射符号（`$x<arch>`/`$d`/`$x`）的地址集合不同，差异点正是 rne15 边界与函数内字面池位置（D8）；quantize 0x2f98/0x2f98、matmul 0x381c/0x381c、norm 0x3998|0x3938、rope 0x3af8|0x3a98 **逐个相等**。D3：报告写「公共符号 144」，我任何口径（唯名 287、真实 284、GLOBAL 156、FUNC 135）都复现不出 144，但等号成立。D4：报告把 rne15 地址写成 0x2e84（=裸建地址），冻结件里实为 **0x2f24**（0x2e84+160 填充）；rne_div 确为 0x2e84。 |
| **F7** | **PASS** | gates/*/digest.txt 8/8 == `1b815094…c868e7d8`（64 hex）；每个 console.norm 恰 1 行 `STUDENT_NATIVE_CPU_COMPLETE count=5 p1=1 p2=4 p3=26`，TOKEN 0..4 共 5 行；evidence/gates.txt。 |
| **F8** | **FAIL** | 后半段成立：残余 65 条 ≈0.002 pp ≤ σ_th 0.0066；Δinstr 可加性逐位吻合（−122,015 + (−105,732) = **−227,747**，3 个 combo 上下文全等于该值）。**前半段不成立**：「r1 vs r2 的 0.57–0.95 pp」建立在「r1 把 160 B（40 nop）放在 rne15 体内 × 566 次 = 22,640 条」之上，而 r1 冻结件里 rne15 体内只有 **48 B = 12 nop**（notes 表 + manifest delta_bytes 72=24+48），12×566 = **6,792 条**，与指令账 ΔdInstr = **−6,772**（r1 −98,960 vs r2 −105,732）吻合到 20 条；40×566=22,640 与账差 **15,868 条**。按 6,792 条折算只有 0.09–0.18 pp，不是 0.57–0.95 pp。证据 evidence/r1-vs-r2-offset.txt。 |
| **F9** | **PASS** | algebra.md §4：median Δ_gain(combo)=4.5235 ≥ 1.0 → 明写「**S1 的「算术贡献 = 0.000%」不成立，4.486+1.341 的分解必须整体重写**为「布局/尺寸 + 算术 ≤ UB」」；manifest.algebra.rewrite_trigger 同文。 |
| **E1** | **PASS** | 13 条受保护路径 sha-before == sha-after == 现值（0 漂移，evidence/sha-protected.txt）；全树 2102 个 .sv/.v 的 mtime 最大值 2026-11-19T10:05Z（早于本轮）；8 份 run 日志无 synth/place/route/openroad/yosys（小写 "STA" 命中全部来自 "status"，已逐条排除）。 |
| **E2** | **PASS** | S2/ 冻结时 210 files / 1,104,919 B = **1.054 MiB ≤ 20 MiB**；无 `S2/work/`；manifest 两栏 excl_test=total=290,862 B、69 files，与我实测 B 目录（写 test/ 之前）69 files/290,862 B 完全一致，S2_total_bytes=1,104,919 亦一致。 |
| **E3** | **PASS** | 8-本轮实验（7185 files）与 student-mini-v1-cpu-gpu（4123 files）在 2026-11-22T00:00+08 之后被修改的文件数 = **0**；21 个 .html mtime 最大值 2026-11-19T18:33Z；抽 6 条（4 个 8-本轮实验 .c + 2 个 .sv）SHA 前后一致；既有 9 个 验收结论.json 全在 8-本轮实验/9-GPU复现，无新增。 |
| **E4** | **PASS** | runs/*/pgrep.txt 8/8 = `PRE 0 / POST 0`；manifest.runs.pgrep_pre/post=0；串行 8 个 build 的 wall_seconds 22/20/20/22/21/20/21/21。 |
| **E5** | **PASS** | WORKFLOW.md + relay/**（7 个文件）SHA 前后与现值一致；仓库无 .git，故以 SHA+mtime 替代 `git status`（见 D6）。 |
| **E6** | **PASS** | manifest.round=2 == dispatch.round=2。 |
| **S1** | **PASS**（附注 D5） | 三份文档都有代入算式（verdicts §1 逐对减法、algebra §1 逐上下文 =pp(control)−pp(unit)、family.csv μ/sd）+ 判定句。无「约等于」类结论措辞；仅 verdicts:105 与 algebra:34 出现「≈0.002 pp」的取指残余量级标注，属数值近似，不是判定句。 |
| **S2** | **FAIL** | 全包**无一处** declare「对内 Δibus −56,960 B ≈ 0.47 pp 的取指分量混在 4.5235 里」：verdicts.md / algebra.md / candidate/notes.md 全文检索 `ibus`、`取指`、`56,960` **零命中**（manifest 只有 ibus_bytes 数据字段）；algebra §1/§5 与 manifest.algebra 把 4.5235 直接称「**算术**」。按 test.md X2 判 S2 FAIL（措辞级）。应改称「**代码改写贡献（少执行指令 + 少取指字节）**」。另一半「r1 被 r2 取代」✓ 已如实写（verdicts §3）。 |
| **S3** | **PASS** | manifest.does_not_claim[0]「本包不产生收益、不出候选、不写收据」；algebra §4「UB 是上界，不是已得收益」；verdicts 无收益承诺。 |

## 2 自算 A1–A7（结论列不抄）

命令：`node` 内直接读 pairs.csv，按 `pp(x)=100*(x−7,184,546)/7,184,546` 由 **session_cycles 原值**重算（不使用 pp_vs_V0 / pp_delta_in_pair 列）；符号表用 `node evidence/tools/elf_syms.js <bios.elf>`。原始输出：evidence/recompute-A1-A7.txt、evidence/nm-common-symbols.txt、evidence/rom-bytes.txt。

| # | 自算结果 | 报告值 | 对表 |
|---|---|---|---|
| A1 | stride Δ=[1.729490,1.733457,1.734501,1.736171,1.731689] → **m=1.733457, spread=0.006681**；rne15 Δ=[2.792675,2.793927] → **m=2.793301, spread=0.001253**；combo Δ=[4.522582,4.524266,4.523487] → **m=4.523487, spread=0.001684**；σ_th=max(spread,0.0066)=0.0067/0.0066/0.0066 | m 1.7335/2.7933/4.5235；spread 0.0066/0.0012/0.0016 | m ✓；spread 差 1 ulp（D1） |
| A2 | 1.7335+2.7933 = **4.5268**；combo m 4.5235；差 **0.0033 ≤ σ_th 0.0066** | 同 | ✓ |
| A3 | −122,015 + (−105,732) = **−227,747** = combo 三个上下文实测（−227747/−227747/−227747） | 同 | ✓ 逐位 |
| A4 | 5.827 − 4.5235 = **1.3035**；UB = max Δ(combo) 4.524266 + 0.0066 = **4.530866**；1.3035+4.5308 = 5.8343 ≥ 5.827；max\|Δ−median\|=0.0009 | 4.5308 | 差 1e-4（D2） |
| A5 | 样本 sd(n=3)：base **0.4799**、cand **0.4800**，差 0.0001；总体 sd 0.3918/0.3919；若把 A 的 5 个上下文混入 base（n=8）则 0.8655（与 cand 差 0.3855）——三种口径 H_dist 都成立 | 0.4799/0.4800 | ✓ |
| A6 | 对内 Δibus：stride 5/5 = **0 B**；rne15/combo 5/5 = **−56,960 B** → ×8.2506 pp/MB(1e6) = **−0.4700 pp** | ≈0.47 pp | ✓（1e6 口径与 S2/C ibus-fit.md:44 一致） |
| A7 | 5/5 对：唯名公共符号 287，**真实符号 284/284 全等**（GLOBAL 156 亦全等）；3 个映射符号（$x/$d）地址随填充移动（D8）；quantize 0x2f98、matmul 0x381c、norm 0x3998(G1)/0x3938(G2)、rope 0x3af8(G1,G2)/0x3a98(G3) 逐个相等 | 144/144 | 等号 ✓；计数不复现（D3） |

## 3 X1–X3

| # | expected | got | 判定 |
|---|---|---|---|
| **X1** | sd_base/sd_cand 用**样本 sd（n=3）**；核明用的哪一个，并说明是否影响 H_dist | 用的是**样本 sd**：G1–G3 的 0.4799、W1K/W2K/W3K 的 0.4800（分母 n−1=2；总体 sd 为 0.3918/0.3919）。换成总体 sd 差仍 0.0001；把 A 的 5 个上下文混入 base（n=8）得 0.8655，与 cand 差 **0.3855 < 0.5**。**三种口径 H_dist 都成立**，结论不因分母选择而变 | **PASS** |
| **X2** | 对内 Δibus ≠ 0（−56,960 B）时，报告若把 4.52 pp 全称作「算术」→ S2 FAIL（措辞级），并写清应改称「代码改写贡献」 | Δibus 实测 **−56,960 B = −0.4700 pp**（含在 4.5235 里，占 10.4%）；报告与 manifest **通篇称「算术」**，且 `ibus/取指/56,960` 三词在 verdicts.md、algebra.md、notes.md 中**零命中**——即 planner 在 plan §16 才发现的分量，B 包自己从未 declare。conclusion 应改为「**代码改写贡献 = 少执行指令（−227,747 条）+ 少取指字节（−56,960 B，≈0.47 pp）**」 | **FAIL → S2 FAIL** |
| **X3** | 跳变（rne15 Δ 从 −1.31 到 −2.79）**恰好**由「填充位置从 rne15 体内（≈566 次）改到 attention 首行（5 次/token）」解释，且方向（变体多跑 → Δ 被低估）与量级（0.57–0.95 pp ≈ 22,640 nop）自洽 | 方向 ✓、566 次 ✓（被指令账反证支持）；**nop 数与量级 ✗**：r1 在 rne15 体内放的是 **48 B = 12 nop**（r1 notes 表「rne15 体内 48」；r1 manifest delta_bytes rne15=72=24+48），不是 160 B/40 nop（160 B 是本轮 attention 的填充量，也是 r1 代数方程里**要求而未达成**的 p1）。12×566 = 6,792 条，与 ΔdInstr = r1(−98,960) − r2(−105,732) = **−6,772** 吻合（我的逐项估算 7,688−980 = 6,708，差 64）；若真是 22,640 条，账上应差 **15,868 条**，实测没有。折算 **0.09 pp(1 CPI) / 0.17 pp(CPI 1.85) / 0.21 pp(CPI 2.2)**，而 0.57–0.95 pp 需要 1.8–3.0 cycle/nop × 22,640，量级被高估 **3.3 倍**。跳变总额 1.4844 pp 中填充最多 ~0.18 pp，**其余 ~1.31 pp 只能归给 quantize 位移（−112/−136 B）的布局项**——也就是 r1 自己声明「无法由 spread 捕获、未定量」的那一项，而不是填充。 | **FAIL（并入 F8）** |

## 4 登记项（不改判定，但必须留痕）

- **D1（1 ulp 双重舍入）**：报告的 spread 0.0066/0.0012/0.0016 是用 **4 位小数舍入后的 pp 列**相减得来；按 session_cycles 全精度应为 **0.006681/0.001253/0.001684（4dp: 0.0067/0.0013/0.0017）**。后果：stride 的 σ_th 精确值应是 **0.0067** 而非 0.0066（rne15/combo 因 spread<0.0066 仍取 0.0066）。不影响三选一（\|m\|/σ_th 仍 ≥258 倍），也不影响 UB。
- **D2（UB 的 1e-4）**：4.5308 = 4.5242(舍入值)+0.0066；全精度 4.524266+0.0066 = **4.530866 → 4.5309**。属同一条舍入链，不影响「UB ≥ 已得」的方向（1.3035+4.5308 = 5.8343 ≥ 5.827）。
- **D3（144 不可复现）**：自解析符号表得唯名公共符号 287（真实符号 284、GLOBAL 156、FUNC 135），全部真实符号 0 处不等；报告的「144」不能由任何明显过滤复现（r1 也报 144，疑为固定筛选脚本的历史口径）。等号本身成立。
- **D8（映射符号未申报）**：每个 pair 有 3 个 RISC-V 汇编映射符号（`$x<arch>`、`$d`、`$x`）的地址多重集不同（例：G1 `$d` 0x340c/0x3860 vs W1R 0x2dc4/0x3864；`$x<arch>` 在 0x2e84 vs 0x2f24）。它们是 rne15 边界与函数内字面池的自动产物，不是可寻址函数；但 plan §13.2「取交集逐符号地址相等」的字面读法会命中它们，排除集只写了 {rne_div, rne15}，未把这些映射符号登记进排除集。建议下轮在 manifest 的 excluded 里注明「+ 3 个映射符号」。
- **D4（rne15 地址错）**：报告两处表把 rne15 写成 0x2e84（裸建地址），冻结件实为 **0x2f24**；rne_div 确为 0x2e84。两符号都被排除在等号检验之外，不影响 pin 结论。
- **D5（「≈」）**：verdicts:105 / algebra:34 的「≈0.002 pp」是残余执行偏移的量级标注，不是判定措辞；S1 仍判 PASS。
- **D6（git 缺位）**：仓库无 .git，E5 用 SHA+mtime 替代 `git status --porcelain`，覆盖 WORKFLOW.md 与 relay/** 共 7 个文件。
- **D7（体积口径）**：manifest 的 69 files/290,862 B 是冻结时（无 test/）的数；本轮我写入 test/ 后 B 目录为 75 files/298,719 B，两者不矛盾。

## 5 结论

- functional：F3 PASS、F5 PASS、F6 PASS、F7 PASS、**F8 FAIL**、F9 PASS
- engineering：E1–E6 全 PASS
- system：S1 PASS、**S2 FAIL**、S3 PASS

FAIL 只涉及两处：**F8（r1→r2 执行偏移账把 r1 的 48 B/12 nop 写成 160 B/40 nop，量级高估 3.3 倍，进而把主要由 quantize 位移造成的 1.48 pp 跳变错记成填充）**、**S2（未 declare 4.5235 里含 −56,960 B ≈ 0.47 pp 的取指分量，应改称「代码改写贡献」）**。两条都不动 r2 的三条结论与 UB 数值本身（m / spread / σ_th / 可加性 / Δinstr 可加性 / pin 全对），属「数字对、解释与措辞错」。

round-2 VERDICT: FAIL (F8, S2) —— 已由 round 3 的文档修正关闭，见下节。

---

## r3 复核（round 3 · 同一 tester-b；详见 test/report-r3.md）

- **F8 PASS**：verdicts §3 改为实测账（48 B / 12 nop、12×566 = 6,792 条、ΔdInstr −6,772、0.09–0.21 pp、对 1.4844 pp 贡献 ≤0.18 pp，主因 r1 的 quantize 位移 −112 / −136 B）；22,640 / 0.57 / 0.95 已零命中（仅 changelog 的旧→新对照表保留）。
- **S2 PASS**：新增 §0.1、algebra §1/§4/§5、UB 标签、notes 一节：Δibus −56,960 B × 8.2506 = −0.4700 pp（10.4%），其余 4.0535 pp 来自少执行 227,747 条；4.5235 统一称「代码改写贡献」，无「算术贡献 = 4.5235」。
- **D3/D4/D8 PASS（附 D9）**：287 / 284 口径写明、rne15 改 0x2f24、3 个映射符号入排除集并给理由；但「144 = type{T,t}」复算得 136，归因仍不可回溯（不影响 284/284）。
- **数值未动 PASS**：pairs.csv mtime 03:24:57+08（早于 r2 冻结）、sha 6a1abb45…；重算 m 1.7335 / 2.7933 / 4.5235、UB 4.5309（= 4.524266 + 0.0066）、1.3035 全同；manifest 测量字段 diff = 0；4 位小数集合「移除 = none」；13 条受保护路径 drift = 0。
- 残留：D9（144 归因）、D10（4.5235 提及处 6/18 带 0.4700 注明）、D11（changelog 校对残句、notes 标题仍写 round 2）、D12（禁用词只在旧→新对照表）。

round-3 VERDICT: PASS
