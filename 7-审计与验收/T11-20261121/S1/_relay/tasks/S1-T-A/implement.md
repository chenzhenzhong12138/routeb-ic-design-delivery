# 任务书 · S1-T-A（计数口径审计 · **本 run 的闸门**）

    task_id: S1-T-A
    batch_id: null
    round: 0
    role: implementer（全新上下文，禁止 fork）
    workroot: D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付
    workroot_wsl: /mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付
    预算: 30 tool_calls / 45 min

## 1. 背景（你必须知道的最小上下文）

`EVIDENCE.md §3` 的核心表是 `残差 = session − (P1+P2+P3)`，据此得出"73.55% 的会话周期从未被分解"，
并把 S2 的全部收益押在 P3 上（占会话 17.6%）。但同一文件 **§7 自认未验证**：
`operator_cycles` 由哪段代码产生、是否在算子入口/出口包 `mcycle`、是否存在嵌套重复计数，**从未核实**。
若存在嵌套重复计数，§3 的残差表要有几行重算 —— 而 S2 的"P3 −30% ⇒ 会话 −10.67%"整个算术都建立在它上面。

**因此本任务是闸门**：你不产出任何新周期数，只产出"这张表能不能用"的判定。

## 2. 输入路径（只读）

| 用途 | 路径 |
|---|---|
| 参考 C 源 | `student-mini-v1-cpu-gpu/sources/software/student_mini_native_nano.c`（10,684 B） |
| 参考头文件目录 | `student-mini-v1-cpu-gpu/sources/software/`（同目录 `*.h`） |
| BIOS 集成目录 | `student-mini-v1-cpu-gpu/sources/integration/litex/native_nano_bios/` |
| 封存基线副本（含 console） | `8-本轮实验/nano-fixedrom-baseline-1794284177187099883/` |
| 封存父版副本 | `8-本轮实验/nano-fixedrom-final-stride_rne15-1794285560216420872/`（`status.json`、`runs[0].target_logical_counters`） |
| 环境事实（已实测，直接采信） | `7-审计与验收/T11-20261121/S1/_relay/env-facts.md` |
| 待审计的表 | `7-审计与验收/T11-20261121/EVIDENCE.md` §3、§4、§5 |
| 复用脚本（可选） | `7-审计与验收/T11-20261121/S1/tools/probe-*.sh` |

## 3. 允许改什么

- 只允许**新增**文件到 `7-审计与验收/T11-20261121/S1/T-A/`。
- 允许在 `S1/work/T-A/` 下放临时脚本/反汇编转储。
- 允许读上面任何只读路径；**不允许写**它们，**不允许 `git checkout`/`sed -i` 动它们**。

## 4. 必须回答的四个问题（缺一不可）

**Q1 产生路径**：`STUDENT_NATIVE_OPERATOR op=1/2/3` 这行在哪里打印？它打印的 `cycles` 值从哪个变量来？
该变量在哪里累加？累加时用的时钟源是什么（`mcycle`/`rdcycle`/`mtime`/软件计数）？CSR 编号是多少？

**Q2 包裹关系**：`op=1/2/3` 的 `enter`/`exit` 分别包住了哪些函数？给出调用图（谁调谁），标注每个节点"在计数区内/外"。
特别核查这几处：`matmul()` 被 P3 与 `MINI_LM_HEAD`（16→256）共用；`rne15()`/`rne_div()`/`rounded()`/`quantize()` 是否在计数区内被调用；
SiLU / softmax / topk 是否被 P3 的计数区包含又被单独计一次。

**Q3 嵌套重复计数**：是否存在"计数区 A 内部又包含计数区 B"，使同一段周期被记两次？判据：对每个 `op=N`，
其 enter/exit 对之间的**源码区间**是否完整包含另一个 `op=M` 的 enter/exit 对（含跨函数的间接包含）。
另外核查 `session`（7,184,546）是否等于"顶层一次计数的总跨度"还是"若干段相加"——口径是否与算子列同源。

**Q4 三种污染**：
① `printf`/串口输出/忙等是否落在计数区内（自测量膨胀，会把 cycles 记到被测算子上）；
② 32 位累加是否可能回绕（`hi:lo` 拆分是否正确，单段最长多久，`op3=1,264,956` 是否安全）；
③ `operator_cycles` 的合计 1,900,570 与 P1+P2+P3 = 293,328+342,286+1,264,956 = 1,900,570 是否**同一个和**（若不等，说明还有第四个 `op`）。

## 5. 输出（路径与格式写死）

### `7-审计与验收/T11-20261121/S1/T-A/COUNTER-AUDIT.md`

结构固定四节 + 末行结论：

    ## 1 计数产生路径（Q1）
    ## 2 包裹关系与调用图（Q2）
    ## 3 嵌套与重复计数（Q3）
    ## 4 三种污染（Q4）
    ## 5 残差表逐行判定
    CONCLUSION: <三选一原文>

§5 必须是一张表，逐行判定 `EVIDENCE.md §3` 的 4 行（baseline / stride / rne15 / stride_rne15）的
`算子 cycles` / `残差` 两列：`可用` / `需重算` / `口径需注明`，并给依据（引用你 §1–§4 的编号）。

**末行必须是下列三行之一（逐字，不许改写、不许加标点）**：

    CONCLUSION: 口径正确，EVIDENCE §3 残差表可直接引用
    CONCLUSION: 需重算
    CONCLUSION: 部分成立（列出哪几行需要改）

选 "部分成立" 时，紧随其后必须补一行 `AFFECTED_ROWS: <行号列表>` 和一行 `FIX_FORMULA: <一句话规则>`。

### `7-审计与验收/T11-20261121/S1/T-A/counter-sites.csv`

    site_id,file,line,symbol,macro,depth_in_scope,nested_parent,counts_printf,notes

- `depth_in_scope`：该计数点是否位于另一个计数区间内（`0` = 顶层，`1+` = 嵌套层数）。
- `nested_parent`：若嵌套，写父 `site_id`，否则空。
- `counts_printf`：`true`/`false`。
- 一行一个计数点，含 enter 与 exit（`macro` 列区分 `..._BEGIN` / `..._END`）。

### 可选 `S1/T-A/evidence/`
反汇编片段、grep 原始输出、`status.json` 摘录。文件名自定，但 `COUNTER-AUDIT.md` 里必须引用到具体文件名。

## 6. 完成判据

- [ ] 四个问题都有答案，每个答案后面带 `file:line` 证据。
- [ ] `counter-sites.csv` ≥ 2 行（至少 P1/P2/P3 的 enter/exit 各一），列名与上面逐字一致。
- [ ] §5 的 4 行逐行有判定，无"待定"。
- [ ] 末行是三选一原文之一。
- [ ] 全文没有出现"可能""大概""约等于"作为**结论性**表述（描述性推测可以，但必须标注 `推断`）。

## 7. 禁止事项

- 不许跑 Vsim（本任务不需要仿真；跑了就是 OOM 风险 + 串行违规风险）。
- 不许重建 BIOS、不许改任何源码。
- 不许为了"让表可用"而放宽判据；你的结论为 `需重算` 是**完全合法**的产出，scenario 会直接停链。
- 不许只读 `EVIDENCE.md` 就下结论——必须以源码为证。

## 硬约束（与本任务书同等效力，逐条生效）

1. 禁止改 `.sv` / `.v`；禁止 synth / place / route / STA。
2. 禁止改 `student-mini-v1-cpu-gpu/sources/**` 与 `8-本轮实验/**` —— **只读**。要改先 `cp` 到 `S1/work/` 的副本。
3. **禁止用 WSL 里的 verilator 5.020 重建 Vsim**。一律复用归档 Vsim（SHA `aab301bb…`）。
4. 禁止重跑/重封存已有证据；禁止写 `验收结论.json`；禁止更新任何 HTML。
5. 同一时刻只允许一个 `Vsim`：每次运行前 `pgrep -c Vsim` 必须为 0，运行中最多 1。禁止 `&` / `xargs -P`。
6. 禁止批量删除；删除仅限 `__pycache__`。
7. **没有真实 Vsim console 输出就不许填任何 cycles 数值**：取不到写 `n/a` 或 `BLOCKED`，不许插值、不许沿用、不许"约等于"。
8. 只用 `write` 写文件；交付路径不得改名。工具调用上限 30 次，墙钟 45 min。
9. 任务依赖：无（本任务是链首）。依赖未满足时停手并回 `BLOCKED`，不得自行补做上游任务。
