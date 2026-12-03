# S1-T-A · 测试报告（tester）

    task_id:      S1-T-A
    role:         tester（全新上下文，未 fork、未委派）
    round:        0
    被测 manifest: 7-审计与验收/T11-20261121/S1/T-A/candidate/manifest.json
                  frozen_at 2026-11-21T16:33:56+08:00，candidate_kind=static-audit，diff_lines=0
    被测产物:     S1/T-A/COUNTER-AUDIT.md（24,204 B，SHA e4b761a5…568fd0）
                  S1/T-A/counter-sites.csv（1,722 B，SHA d9df719b…f337e04）
                  S1/T-A/candidate/notes.md（2,916 B，SHA 81231126…2eb73a）
    判定依据:     S1/_relay/profile.md §6 acceptance（F1–F7 / E1–E6 / S1–S5）
                  + 任务书 S1-T-A/implement.md §6 完成判据（T-A 专项）
    证据:         test/evidence/verify-01-integrity.txt、test/evidence/verify-02-counts-and-sites.txt
    复测说明:     本轮为第 0 轮（首测），无上一轮可比；下文所有 SHA / 行号 / 算术均由 tester 自行计算，
                  未采信实现者的任何自报数字。

> 口径声明：F/E/S 是**整个 S1 run**的清单，T-A 是**链首静态审计任务**（不构建、不仿真、不产出变体）。
> 因此凡要求"变体 / console / 插桩 / 12 题 / σ / 三指标"的条目，T-A 在本任务边界内**结构上不可能**产出，
> 判 NOT_APPLICABLE 并写明由哪个后续任务承担 —— 这不是放水，而是把判据放回它的产出者身上。
> 凡 T-A 声称做过的事（零写入、未跑 Vsim、末行、CSV、四问、复算），一律**实机核验，不抽样**。

---

## 1 functional（F1–F7）

| id | 判据 | 实测 | 判定 |
|---|---|---|---|
| F1 | 每个噪声底变体与 V0 的 console 逐位一致 | T-A 不产出任何变体（manifest.candidate_kind=static-audit，touched_files=[]，无 console 产出）；全仓 mtime>16:20 的非 T-A 文件中无任何 console/变体产物 | NOT_APPLICABLE（产出者 = T-B） |
| F2 | V0（未改源码同链重建）与封存 baseline console 逐位一致 | T-A 未构建、未运行（Vsim/native_nano 进程数 = 0；无 .o/.elf/.bin/.init 新增）；仅静态比对封存件，我复核 baseline 的 candidate-bios 源 SHA = ba182e22… 与参考源相同（evidence 01-C） | NOT_APPLICABLE（产出者 = T-B） |
| F3 | σ 只用 bit_exact=true 的变体 | T-A 无变体、无 σ | NOT_APPLICABLE（产出者 = T-B） |
| F4 | sum(blocks)/session_instr ≥ 0.98 且 ≤ 1.00 | T-A 无分块插桩 | NOT_APPLICABLE（产出者 = T-C） |
| F5 | 插桩后仍逐位一致 | T-A 无插桩 build | NOT_APPLICABLE（产出者 = T-C） |
| F6 | 父版 12 题 token 序列与冻结记录一致 | T-A 未跑 12 题；仅核对四变体 status.json.runs[0].tokens 均 = [92,16,15,8,4]（evidence 02-G），不构成 F6 | NOT_APPLICABLE（产出者 = T-D） |
| F7 | 三指标换算公式可复现封存值（≤0.005 cycles） | T-A 不计算 TTFT/decode，只复算 Σop 与残差；**T-A 实际做的那部分复算我逐位重算通过**：4 变体 Σop = 1,900,570 / 1,876,638 / 1,588,624 / 1,516,785，残差 = 5,283,976 / 5,130,484 / 5,510,496 / 5,249,164，零误差（evidence 02-H） | NOT_APPLICABLE（三指标由 T-B/T-D 承担）；其自身算术复算 = PASS |

## 2 engineering（E1–E6）

| id | 判据 | 实测 | 判定 |
|---|---|---|---|
| E1 | 每变体 diff 逐 hunk 归类 W1–W4，0 未归类 | T-A 无 diff：touched_files=[]、diff_lines=0，且三个输入源 SHA 与 manifest 相同、mtime 均停在 2026-11-19（evidence 01-B） | NOT_APPLICABLE（无变体；零改动本身已由 E3 覆盖） |
| E2 | 每变体 record build 命令 + 五个 SHA，无空列 | T-A 为静态审计，build_command / image_sha256 / binary_sha256 显式 null 并给出 null_reason；manifest 自带 3 个 source_sha256，我逐个复算 3/3 相同（evidence 01-B） | NOT_APPLICABLE（无构建产物），null 理由成立 |
| E3 | 未写 验收结论.json、未更新 HTML、未在 8-本轮实验/ 与 sources/ 产生 diff | 实测三项全 0：S1 下 验收结论.json 计数 0；7-审计与验收 下 mtime>2026-11-21 的 html/htm = 0；sources/** 三源 SHA 与 manifest 全等、mtime 2026-11-19；8-本轮实验/** 无任何 mtime>16:20 的文件（evidence 01-B/01-D/01-E） | **PASS** |
| E4 | 任一时刻 Vsim 实例 ≤ 1（锁检查记录） | 实测 Get-Process Vsim,native_nano = 0 个进程；S1/work 目录不存在，无运行痕迹；manifest.no_running_processes=true **属实** | **PASS**（0 违规） |
| E5 | 目标文件归一化指令多重集合与 V0 相等 | T-A 无目标文件、无编译 | NOT_APPLICABLE（产出者 = T-B） |
| E6 | bios.bin ≤ 131,072 B | T-A 未生成 bios.bin（全仓无新增 .bin） | NOT_APPLICABLE（产出者 = T-B） |

## 3 system（S1–S5）

| id | 判据 | 实测 | 判定 |
|---|---|---|---|
| S1 | σ_rel / σ_pp + 三档判定 + n_eff | T-A 无变体、无 σ | NOT_APPLICABLE（产出者 = T-B） |
| S2 | 最大残差块 4 项（cycles / 占 session % / 单次成本 / 调用次数） | T-A 只判"残差表能否引用"，不做分块；但它指出 residual 内权重最大项是 9 处 matmul（含 LM_HEAD 16→256），我核实 matmul 调用点确为 9 处：171,172,174,175,176,178,190,193,202（evidence 02-F） | NOT_APPLICABLE（产出者 = T-C）；其定性指认经我核实成立 |
| S3 | S1/S1-HANDOFF.md 三段 | 该文件属 run 收尾（planner），T-A 边界外；且 SC1 未触发（末行非"需重算"），无需提前写 | NOT_APPLICABLE（产出者 = planner 收尾） |
| S4 | 三指标同时出现在 S1 报告 | S1 报告尚未产出（T-B/C/D 未派） | NOT_APPLICABLE（产出者 = planner 收尾） |
| S5 | 无"完成度 %" | grep 完成度 在 S1/T-A/ 全树命中 **0**；被测 md 全文亦无 | **PASS** |

---

## 4 任务书 §6 完成判据（T-A 专项，逐条实测）

| # | 判据 | 实测 | 判定 |
|---|---|---|---|
| T1 | 末行逐字命中三选一 | 文件 24,204 B，无 BOM，以 LF 结尾；末行 "CONCLUSION: 口径正确，EVIDENCE §3 残差表可直接引用"，长度 37，**逐字节等于选项 1**；非"部分成立"，故无需 AFFECTED_ROWS / FIX_FORMULA（evidence 02-A） | **PASS** |
| T2 | counter-sites.csv 表头逐字一致 | 表头 "site_id,file,line,symbol,macro,depth_in_scope,nested_parent,counts_printf,notes" **逐字节相等**（evidence 02-C） | **PASS** |
| T3 | CSV 行数 ≥ 2 | 数据行 **7** 行，每行字段数 9（无逗号错列）（evidence 02-C） | **PASS** |
| T4 | 每个 file:line 真实存在且内容对得上 | 我打开 student_mini_native_session.c（89 行）逐行核对 7/7：:35 begin=counter(0)、:37 op_cycles[prefill?0:1]+=…、:41 begin=counter(0)、:43 op_cycles[2]+=…、:67 timer.start=counter(0)、:69 cycles=counter(0)-timer.start、:30 t->step[step]=counter(0)-t->start。symbol/macro 归属亦正确（evidence 02-D） | **PASS** |
| T5 | 计数点无遗漏（tester 追加自查） | grep 'counter(0)' 全文件 **7 处 = 30,35,37,41,43,67,69**，与 CSV 的 7 个 site **同集合**，既无漏行也无虚构行（evidence 02-E） | **PASS** |
| T6 | 四问各有 file:line 支撑 | Q1：session.c:86/:25/:26/:37/:43 + §1.3 CSR 0xB00/0xB80；Q2：完整调用图逐行标注 nano.c:169–210；Q3：session.c:35/37/42 + nano.c:72–117/119–144；Q4：session.c:86、assemble_…py:70–72/77–79、4 变体 status.json。四问皆有实指，全部可落到源行（其中一处枚举不全见 §5.3 D1） | **PASS** |
| T7 | §5 四行逐行判定、无"待定" | baseline / stride / rne15 / stride+rne15 四行均对 算子 cycles 与 残差 两列给出 可用，无"待定/待核"；算式我逐行重算，零误差（evidence 02-H） | **PASS** |
| T8 | 无"可能/大概/约等于"作结论性表述 | 全文 可能=0、大概=0、约等于=0；另有 4 处 推断 均显式标注（L21、L240、L289），符合"描述性推测须标注"（evidence 02-B） | **PASS** |
| T9 | **未跑 Vsim / 未编译 RISC-V** | 三路独立取证：① Get-Process Vsim,native_nano = **0**；② 全仓递归 mtime>2026-11-21T16:20 的文件**仅 4 个 .md**（WORKFLOW.md 与 3 张 relay 角色卡，均在 T-A 冻结前由 planner/main 写入），**无任何 .o/.elf/.bin/.init/.vcd 等构建或仿真产物**；③ S1/work 不存在。manifest.no_running_processes=true 经我独立复核**属实**（evidence 01-D） | **PASS** |
| T10 | **未改 sources/** 与 8-本轮实验/** | SHA 全量（非抽验）比对：manifest 列出的 3 个源 SHA 与我实算的 3 个**全等**，且三者 mtime 均为 2026-11-19（早于本 run 冻结 2026-11-21T16:33:56），故本 run 对只读树零写入；8-本轮实验/ 下无任何 mtime>16:20 的文件（evidence 01-B/01-D） | **PASS** |
| T11 | 未写 验收结论.json、未更新 HTML | S1 下 验收结论.json = **0**；7-审计与验收 下 mtime>2026-11-21 的 html/htm = **0**；T-A 树仅 4 个文件（2 md + csv + manifest/notes），无 HTML（evidence 01-E） | **PASS** |
| T12 | 结论"可用"是否有被我证伪的可能 | 我独立复核 §5 恒等三前提，全部成立（见 §5.1） | **PASS** |

---

## 5 tester 独立核实：实现者的关键表述是否与源码相符

### 5.1 特别核实「Σop 互不相交、每行只写唯一一个累加器」——**成立**

不采信其表述，我自己逐行读 student_mini_native_nano.c（214 行）与 student_mini_native_session.c（89 行）：

| 主张 | 我的独立判据 | 结论 |
|---|---|---|
| 每行只写唯一一个累加器 | session.c:37 仅写 op_cycles[prefill?0:1]，是**单个下标表达式**，三元运算一次只选一个单元；session.c:43 仅写 op_cycles[2]。全文件 op_cycles 命中 4 处（26 声明 / 37 写 / 43 写 / 86 读），**无第 5 处**（evidence 02-F） | 成立 |
| op1/op2 不会同时记账 | nano.c:185 attention(user,step==0,rows,…) 是唯一调用点，prefill 实参 = step==0；step 在同一次调用内恒定，故一次只命中一个累加器 | 成立 |
| 两区间几何不相交 | attention 唯一调用点 nano.c:185（步级，每 step 一次）；expert_fn 唯一调用点 nano.c:196（行级，每 row 两次，:196 的 || 短路串两次调用）。两者在**同一循环体内前后相继**，且 mini_native_scalar_attention（:72–117）不调用 expert、mini_native_scalar_expert（:119–144）不调用 attention —— 我通读两函数体确认无相互调用、无对 timings 的访问 | 成立 |
| 三区间都在 session 单跨度内 | session.c:67 起、:69 止，中间唯一实参是 nano.c:146 的 mini_native_generate，其函数体包含全部 nano.c:185/:196 调用 | 成立 |
| 同源时钟 | 三处均为 counter(0) → mcycleh(0xB80)/mcycle(0xB00)（session.c:10–24），非 mtime、非软件计数 | 成立 |
| matmul 不落进任何 op 区间 | matmul 调用点 9 处：171,172,174,175,176,178,190,193,202，**全部在 generate 体内、两包装器之外**；mini_native_scalar_expert 用裸 int8 点积（:130–133, :140）而非 matmul | 成立 |

故 Σop 是三个两两不交区间的并集测度，残差 = session − Σop 是集合差，**不需要重算**。结论方向与实现者一致，但这是我自己读源码得出的，不是照抄。

### 5.2 tester 独立重算（不采信其算式）

| 变体 | session | Σop（我加） | 残差（我减） | 与 EVIDENCE §3:32–35 | 与 audit §5 |
|---|---:|---:|---:|---:|---:|
| baseline | 7,184,546 | 1,900,570 | 5,283,976 | 逐位同 | 逐位同 |
| stride | 7,007,122 | 1,876,638 | 5,130,484 | 逐位同 | 逐位同 |
| rne15 | 7,099,120 | 1,588,624 | 5,510,496 | 逐位同 | 逐位同 |
| stride+rne15 | 6,765,949 | 1,516,785 | 5,249,164 | 逐位同 | 逐位同 |

原始值取自 4 个封存 status.json.runs[0]（我直接 JSON 解析，未看任何 results.csv），见 evidence 02-G/H。

session 单跨度论证亦复核通过：ttft + Σdecode_intervals 与 session 在四变体上分别差 **229 / 229 / 228 / 228** cycles（非 0），故 session 必为单跨度而非分段求和（evidence 02-I）。

### 5.3 **与实现者表述不符之处（我独立核实出的）**

| 编号 | 实现者表述 | 我实测 | 影响 |
|---|---|---|---|
| **D1** | audit §2.3：「rounded 调用点 nano.c:44,52,68,169」 | 实际 **7 处**：44、52、68（**同行 2 次**）、169、**191**、**198**。实现者**漏列 191 与 198** | **结论不受影响**——191/198 位于 generate 的行循环内，同属"计数区外"，故"rounded 都在计数区外"仍为真。但该 file:line 枚举**不完整**，属证据瑕疵，应补 |
| **D2** | audit §4.3 称四变体数字取自「封存 status.json 的 runs[0]」 | 数字全部正确，但**未标注 stride 行取自哪个封存目录**。8-本轮实验/ 下有 3 个 stride 目录，其中 …1794284841727410711 与 …1794284958691878061 的 runs[0] 只有 error 字段、无计数，仅 …1794284999705911797 有 run 数据 | 数字可复现，但**可追溯性不足**；引用者按目录名去找会误判 BLOCKED |
| **D3** | counter-sites.csv 的 depth_in_scope 列 | 任务书字面定义是「该计数点是否位于**另一个计数区间**内」，按字面 S01–S04 落在 session 区间内应为 1、nested_parent=S05/S06。实现者在 audit §3.2 自行改定义为「位于另一个**计入 Σop 的被加项区间**内」，故全填 0 | **不构成隐瞒**（§3.2 明示口径），且该定义更贴合 Q3"重复计数"语义；但 **CSV 自身无图例**，单看 CSV 会与任务书字面冲突。建议 CSV 补注释或列 |
| **D4** | audit §4.1 处理"自测量膨胀"时只讨论 printf/串口与 counter() 的 do-while 重读 | 未显式量化**每次调用进出两次 counter(0) 读自身的开销**（在区间内，计入 op）。量级约 31 次调用 × 数十周期 ≈ 10^3 cycles，占 Σop 约 0.05%、占 session 约 0.02% | 不影响"可用"判定（远小于任何阈值）；属口径完备性建议 |

以上 D1–D4 均**不改变** §5 的"可用"判定，也不触发 SC1。

---

## 6 证据索引

| 文件 | 内容 |
|---|---|
| test/evidence/verify-01-integrity.txt | 三件冻结 SHA、三源 SHA、封存副本同源、进程/构建产物侧写、禁写产物计数 |
| test/evidence/verify-02-counts-and-sites.txt | 末行逐字节、禁用词扫描、CSV 结构与 7 个 site 逐行核对、调用点枚举、4 变体 status.json 原始值、我自己的 Σop/残差重算、229 尾巴、console 行号、解析器强制 3 op |

复现方式（全部只读，无副作用）：Get-FileHash -Algorithm SHA256、Get-Process Vsim,native_nano、
grep 'counter(0)' student_mini_native_session.c、直接 JSON 解析 status.json.runs[0]。

---

## 7 结论

三清单中凡 T-A 结构上可承担的条目（E3 / E4 / S5）**全部 PASS**；任务书 §6 的 T-A 专项 11 条 + 1 条追加自查**全部 PASS**；
其余 F/E/S 条目因 T-A 不产出变体、不构建、不仿真而判 NOT_APPLICABLE，责任归属已在表中逐条写明。
实现者的末行、CSV 表头与行数、7 个 file:line、零写入、未跑 Vsim、未写 验收结论.json/HTML，均由我独立复核为真。
「Σop 互不相交、每行只写唯一累加器」这一定性主张，我逐行读源码核实**成立**，故 §5 的"可用"判定有据。
发现 4 处与实现者表述不符或不足（D1 证据枚举漏 2 处、D2 stride 目录未标注、D3 depth 口径自定义、D4 自测量开销未量化），
**均不改变结论、不触发 SC1**，建议下次触碰该文件时一并修正。

VERDICT: PASS
