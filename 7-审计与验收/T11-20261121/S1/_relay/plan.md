# S1 · plan（包与步骤）· planner 冻结（**修订 r2**，2026-11-21T17:10+08:00）

    run_id: 20261121T0820Z-s1-measure
    revision: r2（依据 T-A 验收结果 + T-B 第一版失效复核 + lead 追加要求）
    上游：request.md（用户原话）/ relay/briefs/S1.md
    本文件所有数值都带公式与判据；不出现"约等于"。
    修订范围：§0 状态 / §1 排程 / §2.0（新增通则）/ §2.2（准入链）/ §2.3（σ 三口径）/ §2.4（S_instr、探针自测、两趟法）/ §3 / §4 / §5 / §6。
    **T-A 的结论不在本文件管辖内**：T-A 已出 `CONCLUSION: 口径正确，EVIDENCE §3 残差表可直接引用` 并经独立 tester 判 PASS，不得改写。

## 0. 当前状态与出口

| 包 | 状态 | 出口 |
|---|---|---|
| S1-T-A | **已完成**（PASS）。末行结论：`口径正确，EVIDENCE §3 残差表可直接引用` | 闸门放行，B/C 可做 |
| S1-T-B | **修复轮 1（Round 1）进行中**。第一版无效（见 §2.0 事故记录） | σ_core / σ_all / R_pp + 三档判定 |
| S1-T-C | 未开始（任务书已按 r2 改写） | 分块闭合 + max_block 四数 |
| S1-T-D | 未开始（任务书已按 r2 改写） | 12 行逐题台账 |

T-A 的 4 处表述不实（`rounded` 调用点 7 处非 4 处、stride 行未标目录、CSV `depth_in_scope` 用了自定义口径、探针自测开销未量化）
**不改变结论**，但其中第 4 条直接变成 T-C 的硬要求（§2.4 的探针自测扣除）。
T-A 的另一条事实被 T-C 直接采用：**`3d45d0a4` 的残差里含着 `matmul` 的全部 9 个调用点，其中 `MINI_LM_HEAD`(16→256) 每 token 一次。**

## 1. 包与排程

| task_id | 目标（一句话） | 依赖 | 语义步骤 | 交付主文件 |
|---|---|---|---:|---|
| `S1-T-A` | 核实 `operator_cycles` 的产生路径与嵌套性 | 无 | — | （已完成） |
| `S1-T-B` | 10 个仅落位变体 + V0，给出 σ 与三档判定 | T-A 通过 | 5 | `S1/T-B/results.csv` + `noise-floor.md` |
| `S1-T-C` | 两趟探针把 session 拆成互不相交的分块，闭合 + 最大块 | T-A + T-B 的 V0 | 5 | `S1/T-C/results.json` + `decomposition.md` |
| `S1-T-D` | 父版 12 题逐题台账（只采集） | 无 | 4 | `S1/T-D/parent-12.csv` |

**排程（严格串行，写死）**：`T-A(已完成) → T-B(修复中) → T-C → T-D`。
串行是硬约束不是建议：**每次 Vsim 运行前 `pgrep -c Vsim` 必须为 0，运行中最多 1**；禁止 `&` / `xargs -P` / 后台 job。
T-D 虽然不依赖 B/C，但**不得与 B/C 并行运行**（同一台机上 Vsim 单实例是 E4/S6 的判据）。

## 2. 全局判据

### 2.0 通则 P0：等价性实验的「落地证明」（**本轮新增，最高优先级**）

> **任何"语义等价、只改 X"的实验，X 的落地必须用产物级 SHA 证明。不能用"源码不同 / 编译日志不同 / 时间戳变了"代替。编译器会把改动吃掉。**

编译器吃改动的四种典型吃法：函数编排归一（两个函数在 .text 中的相对顺序被重排成同一结果）、对齐被抹平
（`aligned(N)` 在段已自然对齐时无效）、`nop` 被折叠或被判为不可达而删除、未被引用的 `static const` 填充表被整体丢弃（`-ffunction-sections`/`--gc-sections`）。

**机械判据**（每个变体必须过）：

    rom_sha(V_i) = sim_rom_init_sha256        # 实际喂给 Vsim 的那个 ROM 镜像的 SHA-256
    rom_sha(V0)  = 参照

    NOOP   : rom_sha(V_i) == rom_sha(V0)                  → 改动没落地，**不计入 σ**；仍算一次真实运行
    LAYOUT : rom_sha(V_i) != rom_sha(V0) 且 bit_exact      → 计入 σ
    VOID   : bit_exact == false                            → 作废（进 voided.csv）

**硬门**：`n_layout = |LAYOUT|` **≥ 5**，且这 ≥5 个变体的 `rom_sha` **两两不同**。
`bios_bin_sha256` 只作旁证；**判 NOOP 用 `sim_rom_init_sha256`**（它是真正进入仿真的字节序列，且经过 hex 转换，能暴露转换脚本吃掉改动的情况）。

**事故记录（必须逐字写进 `noise-floor.md`，作为方法学证据）**：

T-B 第一版报 `σ_pp = 0.0000 → 布局不是杠杆`。复核 `results.csv` 发现：
被判"合格"的 6 个变体，其 `bios_bin_sha256` 与 `sim_rom_init_sha256` **与 V0 逐字节相同** —— 代码一个字都没挪，`n_eff` 实为 **1**；
同时唯一真正挪了代码的 4 个变体，被"指令多重集（剔除 nop）相等"这条**错误的准入判据**全部作废。
两个错误叠加，恰好把信号与噪声同时抹掉，得到一个**看起来干净、实际全假**的 σ=0。

**根因**：把"落位不变"当成准入条件，而落位恰恰是本实验**要扰动的自变量**。该判据与实验目的自相矛盾。

### 2.1 `bit-exact-v1` —— 逐位一致（**未改**）

**输入**：运行目录里的 `console.log`（Vsim stdout+stderr 合并，原始字节）。

1. 按 `\n` 切行，去行尾 `\r` 与行尾空白。
2. 只保留以 `STUDENT_NATIVE_` 开头的行；其余全部丢弃。
3. 逐行重写：`TOKEN` 行只保留 `step token hidden logits`（**丢弃 `elapsed_cycles`**）；`OPERATOR` 行只保留 `op`（**丢弃 cycles**）；
   `CPU_COMPLETE` 行原样保留（`p1/p2/p3` 是调用次数，属语义身份）；其他 `STUDENT_NATIVE_*` 原样保留。
4. `\n` 连接 + 末尾补 `\n`，UTF-8，算 SHA-256 → `digest`。

**为什么丢弃 cycles**：cycles 是因变量。纳入比对则任何两个变体都不可能相等，σ 恒无定义。

**判定**：`digest(V_i) == digest(V_0)` → `bit_exact=true`；否则 `diff` 取第一处分歧写入 `voided.csv`，`status=VOID`。
`hidden` 非 16 hex / `logits` 非 256 hex → `FORMAT_ANOMALY`，同样 VOID。
必须报 `n_steps`（应 5）、`n_hidden`（应 80）、`n_logits`（应 1280）。

### 2.2 `layout-equivalent-v1` —— 「仅代码落位不同」的可核查定义（**r2 改：准入链重排**）

**准入链（按顺序，任一截断即定级）**：

| 序 | 检查 | 结论 | 依据 |
|---|---|---|---|
| L-R | `sim_rom_init_sha256` vs V0（§2.0） | 相同 → `NOOP`（不计 σ）；不同 → 继续 | 产物级 SHA |
| L-1 | 源码 hunk 全部归入 W1–W4 | 有无法归类的 hunk → `VOID`（`reason=UNCLASSIFIED_HUNK`） | 人工表 + `check_layout.py` |
| L-2 | `bit-exact-v1` 摘要 == V0 | 不等 → `VOID`（`reason=BIT_EXACT_FAIL`） | 可执行等价证明 |
| L-2 通过且 L-R 不同 | → `LAYOUT`，计入 σ | | |
| L-3 | objdump 归一化指令多重集（剔 nop） | **佐证，不作废** | 见下 |

**W1–W4 白名单（未改）**：

| 类 | 允许 | 机械判据 |
|---|---|---|
| W1 | 函数定义块整体重排 | 每个 `static`/`static inline` 函数的函数体 token 流 sha256 作为指纹；两侧指纹**多重集相等** |
| W2 | `__attribute__((noinline))`、`aligned(N)`（N ∈ 4/8/16/32/64） | 且必须 L-R 显示 ROM 变了；否则视为被编译器吃掉 → NOOP |
| W3 | `__asm__ __volatile__("nop");` 独立语句插在函数体首/尾或块边界 | 不得插在 `if/for/while` 的初始化式与条件式内；不得插在 `return` 与跳转目标之间；`nop_words` 单列 |
| W4 | `static const` 表与函数原型的相对次序 | 不得改任何常量的值/类型/维数；填充表必须**永不被引用**且**不被 gc-sections 丢弃**（L-R 兜底） |

**L-3 降级为佐证的正式理由（写进 noise-floor.md）**：
"指令多重集（剔 nop）相等"隐含假设"落位变化不改变指令多重集"，而落位（地址、函数边界、对齐）**必然**改变
`lui/addi/auipc/jal` 的立即数与 `nop` 的数量——即使按符号表归一化，函数重排也会改变跳转偏移的配对关系。
该判据在本实验中**不可能恒成立**，用它作准入等于要求"落位变了但落位没变"，逻辑自相矛盾。
故：L-3 只报告 `L3_DIFF` 标记，**不据此作废任何变体**；作废只有两个合法原因：`BIT_EXACT_FAIL`、`UNCLASSIFIED_HUNK`。

**L 级禁用清单（出现即 VOID）**：算术/常量值/运算顺序改动；循环边界或条件改动；`-O` 等级变化；段基址变化；增删函数体；
改 `-ffp-contract` / `-fno-fast-math`。

**"没改语义"的证明（两层）**：构造性（W1–W4 白名单）+ 实证性（`bit-exact-v1`：5 token / 80 hidden / 1280 logits 全等）。
文档必须写这句：静态检查负责"没偷偷改算术"，动态摘要负责"改了也没改语义"。

### 2.3 `σ_layout` —— 三分类与三口径（**r2 改**）

**样本集**（依据 §2.0 定级，V0 不入样本、只做分母）：

    S_layout = { V_i : rom_sha(V_i) ≠ rom_sha(V0) 且 bit_exact }     # 计入 σ
    S_noop   = { V_i : rom_sha(V_i) = rom_sha(V0) 且 bit_exact }     # 不计入 σ
    S_void   = 其余
    n_layout = |S_layout|        ← 这才是 n_eff；不是 |全部变体|

**三口径**：

    μ_core   = mean(S_layout)
    σ_core   = 100 · sd_pop(S_layout) / x_V0                       # 总体标准差 ddof=0；判定用这个
    σ_all    = 100 · sd_pop(S_layout ∪ S_noop ∪ {V0}) / x_V0        # 敏感性（混入与 V0 同 ROM 的样本，必然偏小）
    R_pp     = 100 · ( max(S_layout) − min(S_layout) ) / x_V0       # 极差，描述性
    pp_i     = 100 · (x_i − x_V0) / x_V0                            # 逐变体；分母统一 x_V0

**三档判定**（严格不等式，边界归下档；阈值来自 `ROUTE.md §4`，**未改**）：

    σ_core < 0.5          → 布局不是杠杆；历史单变量结论可信；副线关闭
    0.5 ≤ σ_core ≤ 2.0    → 布局是杠杆；需固定代码体积/落位作协变量后再比
    σ_core > 2.0          → 过去所有单变量结论需重测；先修测量再谈优化（触发 SC3）

**跨档敏感性**：若 `band(σ_core) ≠ band(σ_all)`，报告必须写一行
`边界敏感：σ_core=<值>（<档A>） / σ_all=<值>（<档B>）`，**以 σ_core 落档**并注明原因（σ_all 混入 NOOP 会稀释散布）。
`R_pp` 只描述、不参与任何判定。

**样本充分性**：
- `n_layout ≥ 5` 且 `rom_sha` 两两不同 → 判定生效；
- `5 ≤ n_layout ≤ 9` → 判定仍生效，但报告必须带 `n_layout=k/10` 标注并写"样本不足，仅作量级判断"；
- `n_layout < 5` → `σ=INSUFFICIENT`，三档判定**不许落**，B/C 判 BLOCKED。

> 口径澄清（不是改阈值）：`profile.md §9 SC2` 的 `n_eff` 与本节 `n_layout` 是**同一件事**，r2 只是把它从"非作废变体数"精确化为"ROM 确实不同的合格变体数"。0.5 / 2.0 两个阈值一个字未动，`profile.md` 保持冻结不改。

同一套公式对 `ttft_cycles` 与 `decode_x100` 各算一遍，仅作**描述性**伴随结果（档位阈值是 session 口径）。

### 2.4 残差账单闭合（**r2 改：S_instr 自基准 + 探针自测扣除 + 两趟法**）

#### (1) 基准必须是插桩版自己

插桩本身会搬动代码、改变 I-cache 行为，所以**不能拿 V0 的 session 当分母**。定义：

    S_instr   = 该趟插桩运行**自己**报的 session_cycles（自己 console/status 的值）
    overhead  = (S_instr − x_V0) / x_V0        # 插桩开销，单列一栏，预期 0.001–0.01
    B_k       = 第 k 个分块累计 cycles
    sum_blocks = Σ B_k
    closure   = sum_blocks / S_instr           # ← 闭合率分母是 S_instr

闭合判据（三条同时成立）：`(a) closure ≥ 0.98`、`(b) closure ≤ 1.00`、`(c) overhead ≤ 0.05`。

#### (2) 探针自测开销必须量化并扣除

每次读 `mcycle` 的代价 `c_read`（T-A/tester 估 ≈10³ cycles/次，**必须实测标定，不许引用估计值当结果**）：

    N_probe   = 探针个数（enter/exit 对的数量）
    I_total   = Σ_k calls_k                          # 总进出次数
    probe_cost = c_read × 2 × I_total                 # 每对两读：进一次、出一次
    block_corrected[k] = B_k − c_read × 2 × calls_k    # 扣自测后的净块周期
    closure_before = sum_blocks / S_instr
    closure_after  = Σ block_corrected[k] / (S_instr − probe_cost)

**标定方法（必须落盘）**：插一个"空探针"（只在最外层 enter/exit 各 1 读、不做任何记账），跑一次；
`c_read = (S_empty − x_V0) / 2`（单次进出 2 读）。若 `S_empty` 与 `x_V0` 的差值 < 1 cycle，记 `c_read `<` 0.5` 并说明分辨率不足。
报告必须同时给 `closure_before` 与 `closure_after`，**两者都要 ≥0.98**；只给 one without the other 不算完成。
`probe_cost / S_instr` 单列一栏（预期 0.01%–0.5%，超过 1% 必须降级到粗分块）。

#### (3) 两趟法（解决"区域"与"matmul 调用点"的嵌套冲突）

T-A 已确认：`matmul` 有 9 个调用点，且它们**落在** P3 / 注意力 / LM_HEAD 等区域内部。
若同时插"区域探针"和"调用点探针"必然嵌套 → 单深度守卫 abort，或（若无守卫）重复计数。
故**禁止在同一 build 里同时插区域与调用点探针**，改用两趟：

| 趟 | 探针集合 | 单深度守卫 | 给出什么 |
|---|---|---|---|
| **Pass A**（叶级） | 9 个 `matmul` 调用点 + 非 matmul 叶（SiLU / softmax / RoPE / requant / embed 查表 / norm 内层 / logits+argmax） | 必须 0 次 overlap | `matmul` 9 个调用点各自的绝对 cycles 与调用次数 |
| **Pass B**（区域级） | embed / norm(每层累计) / RoPE / router_topk / P3（gate、up、down 分或合，写明）/ attn P1 / attn P2 / lm_head / logits+argmax / loop_residual | 必须 0 次 overlap | 区域份额 + max_block |

规则：
- 两趟**各自**用自己的 `S_instr`、各自满足 `closure ≥ 0.98`；
- **禁止把两趟的数相加**（不同 build、不同 S_instr，相加即重复计数）；
- Pass A 的 9 个调用点之和 与 Pass B 中对应区域的 matmul 部分，只能**对照**，不能合并；
- 两趟都必须过 `bit-exact-v1`（F5）。任一趟 bit_exact 失败 → 该趟重插。

#### (4) 不相交划分的证明（硬要求）

必须交一张表，**每个分块一行**：

    block_id | enter_file:line | exit_file:line | 所在函数 | 被谁调用 | calls | 是否嵌套(必须 no)

外加两条论证：
1. **结构性**：所有 enter/exit 对都在同一函数体内成对出现，且任意两对之间不存在"一对完整包含另一对"的源码区间（逐对核对，不能只看注释）；
2. **运行时**：单深度守卫在整趟运行中 **0 次** `STUDENT_NATIVE_PROBE_OVERLAP`（console 里 grep 计数必须为 0）。

`unattributed = S_instr − sum_blocks` **永远单独成行**，`note` ≥3 个候选代码区（初始化/固件握手、路由簿记、canonical 序列化、循环分支与搬运）。
**禁止**把 unattributed 摊派给具名块、禁止归零；`sum > S_instr`（负未归属）→ 判 FAIL 并定位重叠对。

#### (5) 最大单块（四个数，少一个不算完成）

    i* = argmax_k (block_corrected[k] 或 B_k，须标注用哪个)
    (1) absolute cycles     = B_{i*}            （扣除前后都给）
    (2) share_pct           = 100 · B_{i*} / S_instr
    (3) calls               = calls_{i*}
    (4) per_call_cycles     = B_{i*} / calls_{i*}

**分块必须覆盖的最低集合**（可合并相邻小项，但下列 id 必须出现或合并后可在 note 中追溯）：

    embed / norm(每层) / RoPE / router_topk / P3(gate-up-silu-down) / attn_p1_prefill / attn_p2_decode /
    matmul_@<9 个调用点> / logits+argmax / loop_residual / unattributed

P3 的 gate-up-silu-down **可以合一也可以拆**，但必须在 `decomposition.md` 里写明选了哪种，并给拆/合两个口径的对应关系。

### 2.5 三指标（**r2 改：per_token_decode = mean(intervals)**）

封存值：baseline TTFT 3,859,315 / decode 831,250.50 / session 7,184,546；`CPU_COMPLETE count=5` → `n_steps = 5`、`decode_intervals` 4 个。

    decode_intervals = [ t_1 − t_0, t_2 − t_1, ..., t_{n−1} − t_{n−2} ]   # t_i = 第 i 个 token 的 elapsed_cycles
    per_token_decode = mean(decode_intervals)                            # 这就是 831,250.50 的口径
    ttft_cycles      = t_0                                                # 首个 token 的 elapsed_cycles
    session_cycles   = elapsed_cycles（最后一处 / CPU_COMPLETE 处的总跨度）

**必须自证**：用封存 baseline `status.json.runs[0]` 反推，复算三指标误差 ≤0.005；复算不过 → 三指标整列写 `DERIVED_PENDING`，
只填 `session_cycles` 与 `decode_intervals` 原始数组，**不许硬填、不许自创公式**。

## 3. 任务步骤

### S1-T-B（修复轮 1，5 步）

1. **补造变体**：让 `sim_rom_init_sha256` 真正不同。已证实"A 类手法"（函数重排/对齐）会被编译器归一，优先改用**必定改变 ROM 字节**的手法：
   ① 在函数体首部插 `nop` 且**放在不会被优化掉的语句边界**（`__asm__ __volatile__` 不会被删，但要确认它没被移到函数末尾）；
   ② 改**只读常量表的定义次序**并确认真被引用（否则 gc-sections 丢弃）；
   ③ 追加一个**被引用但永不执行**的 `static const` 表（如 `if (0) use_table()` 会被 DCE 掉，改用 `volatile` 指针或 `__attribute__((used))`）；
   ④ 调整**栈/局部分配顺序**（改变 `addi sp` 序列长度）。
2. 每造一个先构建、**先比 `sim_rom_init_sha256`**：相同 → 立刻换手法重做，**不要白跑 Vsim**（省时间的关键）。
3. 凑够 `n_layout ≥ 5`（目标 6–8 个 LAYOUT，留余量），`rom_sha` 两两不同。
4. 逐个串行跑 + `bit-exact-v1`；填 `results.csv`（新增 `class` 列 ∈ `{reference,LAYOUT,NOOP,VOID}`）。
5. 按 §2.3 算 `σ_core / σ_all / R_pp` 与三档判定；`noise-floor.md` **必须含 §2.0 的事故记录**。

> 排程注：T-B 修复轮若在 45 min 内凑不到 5 个 LAYOUT，**不许为凑数把 NOOP 标成 LAYOUT**；走 §5 R3 降级（记 INSUFFICIENT）。

### S1-T-C（5 步，两趟法）

1. 标定 `c_read`（空探针一趟）+ 明确 9 个 `matmul` 调用点的 file:line 清单（从 `COUNTER-AUDIT.md` 与源码交叉确认）。
2. **Pass A**：只在 9 个调用点 + 非 matmul 叶插探针 → 构建 → 跑 → `bit-exact` + `closure_A ≥ 0.98`。
3. **Pass B**：只在区域级插探针（embed/norm/RoPE/router/P3×3/attn P1/attn P2/lm_head/logits+argmax/loop_residual）→ 构建 → 跑 → `bit-exact` + `closure_B ≥ 0.98`。
4. 扣探针自测（§2.4(2)），算 `closure_before/after`、`overhead`、`unattributed`、`max_block` 四数。
5. 落 `results.json`（两趟分节）+ `decomposition.md`（含不相交划分表与叙事论证）。

### S1-T-D（4 步）

1. 反解三指标公式（`per_token_decode = mean(intervals)`），复算封存值误差 ≤0.005；不过 → `DERIVED_PENDING`。
2. 从 `case-status.json` **逐字**取 12 道题面，落 `questions/<qid>.txt` + `question_sha256`（不改写题干）。
3. 逐题串行跑（`pgrep -c Vsim` 前检为 0），核 `STUDENT_NATIVE_CPU_COMPLETE` 出现、token 与 host-golden 一致。
4. 落 `parent-12.csv`（列名见任务书），不一致记 `MISMATCH` 并**保留 console**，不丢弃。

## 4. 时间线与预算

| 段 | 预算 | 状态 |
|---|---|---|
| planner r1/r2 | 15 min / 30 calls | r1 完成，r2 ≈修订 |
| T-A | 45 min | 完成（PASS） |
| T-B | 45 min × (1 + 修复轮 ≤3) | 修复轮 1 进行中 |
| T-C | 45 min | 未开始；两趟法 = 3 次构建 + 3 次运行（空探针/PassA/PassB） |
| T-D | 45 min | 未开始；12 次运行 |

裁剪顺序（唯一合法）：T-D → 减少 LAYOUT 变体数（硬下限 5）→ 合并 T-C 分块。
**不允许**裁剪：`bit-exact` 比对、闭合判据、探针自测扣除、`pgrep` 前检。

## 5. 风险与降级梯

### R0（本轮新增，最高）"等价只改 X"的 X 根本没落地 / 被错误判据作废
症状：`σ=0.0000` 或 `n_layout=1`、`results.csv` 里多个变体 SHA 相同、大批 `VOID` 集中在"多重集不等"。
处置：① 按 §2.0 三分类重标；② L-3 不再作废；③ 换"必定改变 ROM 字节"的手法（§3 T-B 步骤 1 的四种）；
④ `noise-floor.md` 记事故。**绝不允许**把 NOOP 标成 LAYOUT 充数。

### R1 BIOS 无法重建 → 无变体、无插桩
L0 Makefile + 封存 `include/generated/` → L1 直编 `crt0`+`-nostdlib` 裸链接（链接脚本从归档 `bios.elf` 的 `readelf -l` 反推）
→ L2 `objdump` 反汇编→重汇编→原链接脚本重链 → L3 记 `BLOCKED(bios_rebuild_failed)`，σ 不填任何数值。
**否定项**：不得后处理 `bios.bin` 插 NOP（已重定位，插字节=改立即数=改语义）；不得用 verilator 5.020 重建 Vsim；
不得拿封存 2×2 差分当 σ（n=1）；不得拿重启重复性当 σ（那是 `σ_run`，只能作下界并单独命名）。

### R2 T-A 判"需重算"
已不适用（T-A 已 PASS）。若后续发现反证，回 planner 重估，不得就地改判。

### R3 `n_layout < 5`
先查 `class` 分布：若多数是 NOOP → 手法无效，换手法（不换判据）；若多数是 VOID(BIT_EXACT) → 手法改了语义，换手法；
若多数是 VOID(UNCLASSIFIED_HUNK) → 补白名单归类。补造**上限 10 个构建**（不许挑选样本）。
仍 <5 → `σ=INSUFFICIENT`（SC2），B/C 判 BLOCKED，写 handoff。

### R4 插桩开销 >5%
降级两次：① Pass B 合并到 6 块；② 改用"两趟粗/细"（粗版 3 段定位，细版只拆最大段）。两次不行 → T-C 记 `BLOCKED(overhead)`，
**已测到的粗分块仍要报**（带 overhead 标注）。

### R5 `σ_core > 2.0`
SC3：停优化包；写 `affected-conclusions.md`，逐条列 stride / rne15 / stride_rne15 / 交互项，给"是否需重测"与
"重测最小运行数 = 2 布局副本 × 2 算术版本 = 4 次"。

### R6 串行被破坏
每次运行前 `pgrep -c Vsim` 必须 0；观察到 >1 → SC4：`pkill -f Vsim`，该任务数据作废重跑。

## 6. 判停接线

    T-A 末行（已 PASS）        → 放行 B/C，本文件不再改其结论
    T-B 出 σ_core/n_layout      → 按 0.5 / 2.0 落档；n_layout<5 → INSUFFICIENT
    T-C 出 max_block 四数       → 直接作为 S2 输入（份额 × 单次成本 × calls）
    T-D 出 12 行                → 解 PARENT-CHAIN 的 G4（逐题回退）与 G8（父版计数）

## 7. 一致性声明

- σ 阈值 0.5 / 2.0 取自 `ROUTE.md §4`，**未改**；r2 只改样本计数口径（`n_layout`）与报告口径（三 σ）。
- 残差 73.55% 口径取自 `EVIDENCE.md §3`，T-A 已确认可引用。
- 12 题与父版身份取自 `S0/PARENT-CHAIN.md §1`，二进制 SHA 不重算、只复核。
- `profile.md` 保持冻结不动（r2 的口径澄清已在本文件 §2.3 声明，不追改 profile）。
