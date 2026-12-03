# 任务书 · S1-T-C（残差分块分解）· **修订 r2**

    task_id: S1-T-C
    batch_id: null
    round: 0
    role: implementer（全新上下文，禁止 fork）
    预算: 30 tool_calls / 45 min
    前置: T-A 已 PASS（结论：口径正确，残差表可直接引用）；T-B 的 V0 已存在（提供 x_V0 与 V0 digest）

> r2 变更（三处，均为硬要求）：① 闭合分母改为插桩版自己的 `S_instr`；② 探针自测开销必须标定并扣除；
> ③ 区域与 `matmul` 调用点分两趟测（禁止同 build 混插）。分块覆盖清单与 max_block 四数同步加严。

## 1. 背景

会话 7,184,546 cycles 里 `P1+P2+P3 = 1,900,570`（26.45%），其余 73.55% 从未分解。
T-A 已确认两件事，直接决定本任务的做法：

1. `残差 = session − Σop` 是**代数恒等**，所以账单必须能闭合到 session，`≥0.98` 是可达的，**不是宽松阈值**；
2. `matmul` 共有 **9 个调用点**落在残差里（含 `MINI_LM_HEAD` 16→256，每 token 一次），它们**嵌在** P3 / 注意力 / lm_head 区域内部
   —— 这就是"区域探针"与"调用点探针"不能共存于同一 build 的原因。

## 2. 输入（只读）

| 用途 | 路径 |
|---|---|
| C 源（插桩基版） | `student-mini-v1-cpu-gpu/sources/software/student_mini_native_nano.c` |
| 计数口径事实 | `S1/T-A/COUNTER-AUDIT.md` + `S1/T-A/counter-sites.csv`（**先读**） |
| V0 基准 | `S1/T-B/results.csv` 的 V0 行（`session_cycles` = x_V0）+ `S1/T-B/gates/V0/digest.txt` |
| 构建链 | `S1/work/build/`（T-B 已搭好；不存在则按 T-B 步骤重建） |
| 判据全文 | `S1/_relay/plan.md` **r2** §2.1 / §2.4（(1)(2)(3)(4)(5) 五小节） |

## 3. 允许改什么

- 新增到 `S1/T-C/`（交付）与 `S1/work/instr/{empty,passA,passB}/`（三个独立插桩 build，**互不共享目录**）。
- 只改副本：`S1/work/instr/<pass>/student_mini_native_nano.c` 及同目录新增头文件。
- 交付 `S1/T-C/instr.patch`（`diff -u` 原始源码 vs 最终 Pass B 副本，Pass A 另存 `instr-passA.patch`）。

## 4. 三个 build（缺一不可）

| build | 内容 | 用途 |
|---|---|---|
| `empty` | 只插 1 个空探针（最外层 enter/exit 各 1 次 `mcycle` 读） | 标定 `c_read` |
| `passA` | 只在 **9 个 matmul 调用点 + 非 matmul 叶**（SiLU / softmax / RoPE / requant / embed 查表 / norm 内层 / logits+argmax）插探针 | 调用点绝对量 |
| `passB` | 只在**区域级**插探针：`embed` / `norm`(每层累计) / `RoPE` / `router_topk` / `p3_gate` / `p3_up` / `p3_down` / `p3_accum_requant` / `attn_p1_prefill` / `attn_p2_decode` / `lm_head` / `logits_argmax` / `loop_residual` | 区域份额 + max_block |

P3 的 gate-up-silu-down **可以合一也可以拆**：合一就把三个 id 并成 `p3_expert` 并在 note 写"已合一，含 SiLU"；
拆就必须三个都出现。**两种口径任选其一并写明**，不许只给一部分。

## 5. 步骤（≤5）

1. **标定 c_read**：跑 `empty` 一次 → `c_read = (S_empty − x_V0)/2`；若差值 < 1 cycle 记 `c_read < 0.5` 并说明分辨率不足。
   同时从源码与 `COUNTER-AUDIT.md` 交叉列出 9 个 `matmul` 调用点的 `file:line`（写进 `callsites.md`）。
2. **Pass A**：插探针 → 构建 → 跑（`pgrep` 前检 0，`timeout 300`）→ `bit-exact-v1` == V0 digest → `closure_A ≥ 0.98`。
3. **Pass B**：同上，`closure_B ≥ 0.98` 且 `overhead_B ≤ 0.05`。
4. **扣自测**：按 §2.4(2) 算 `probe_cost`、`closure_before`、`closure_after`、`block_corrected[]`、`unattributed`、`max_block` 四数。
5. **落档**：`results.json` + `decomposition.md` + 三份 patch + `callsites.md` + `disjointness.md`。

## 6. 不相交划分（硬要求，单独一份 `disjointness.md`）

必须给出**每个分块一行**的表：

    block_id | enter_file:line | exit_file:line | 所在函数 | 被谁调用 | calls | nested(必须 no)

外加两条论证：
1. **结构性**：所有 enter/exit 在同一函数体内成对出现；逐对核对任意两对之间不存在"一对完整包含另一对"的源码区间；
2. **运行时**：整趟 console 里 `STUDENT_NATIVE_PROBE_OVERLAP` 的 grep 计数 **必须为 0**（把命令与输出粘进来）。

单深度守卫写法：

    enter(k): if (depth) { P("PROBE_OVERLAP k=%d depth=%d", k, depth); abort(); }
              depth = 1; t0[k] = rdcycle();
    exit(k):  cnt[k] += rdcycle() − t0[k]; calls[k]++; depth = 0;

## 7. 输出（键名/列名写死）

### `S1/T-C/results.json`（schema_version = 2，两趟分节）

    {
      "schema_version": 2,
      "planner_ref": "plan.md r2 §2.4",
      "built_from": "<原始源码 sha256>",
      "x_V0": <int>,
      "c_read": <float>,
      "c_read_method": "empty_probe",
      "passA": {
        "s_instr": <int>, "sum_blocks": <int>, "probe_cost": <int>,
        "closure_before": <float 6dp>, "closure_after": <float 6dp>,
        "overhead_vs_V0": <float 6dp>, "bit_exact": true,
        "matmul_callsites": [ {"id":"mm1","file":"...","line":<int>,"cycles":<int>,"calls":<int>,"per_call_cycles":<float 2dp>}, ... 共 9 条 ],
        "leaf_blocks": [ {"id":"silu","cycles":<int>,"calls":<int>}, ... ]
      },
      "passB": {
        "s_instr": <int>, "sum_blocks": <int>, "probe_cost": <int>,
        "closure_before": <float 6dp>, "closure_after": <float 6dp>,
        "overhead_vs_V0": <float 6dp>, "bit_exact": true,
        "blocks": [ {"id":"embed","cycles":<int>,"cycles_corrected":<int>,"share_pct":<float 2dp>,"calls":<int>,"per_call_cycles":<float 2dp>}, ... ]
      },
      "unattributed": {"cycles": <int>, "share_pct": <float 2dp>, "note": "<>=3 个候选代码区>"},
      "max_block": {"id":"...","cycles":<int>,"cycles_corrected":<int>,"share_pct":<float 2dp>,"calls":<int>,"per_call_cycles":<float 2dp>}
    }

自检：`passB.sum_blocks == Σ passB.blocks[].cycles`（逐位相等）；`share_pct` 分母是 `passB.s_instr`；
**禁止把 passA 的数与 passB 的数相加**（不同 build）。

### `S1/T-C/decomposition.md`

必须含：① 区域表（Pass B 全量，含 unattributed）；② 闭合算式把数字写进去（`before` 与 `after` 两条）；
③ `probe_cost` 与 `c_read` 标定过程；④ **max_block 结论句**（四数齐全）；⑤ 与 `EVIDENCE.md §3` 残差 5,283,976 的对账
（若本次 `unattributed` 与它不等，必须解释差在哪：插桩开销 / 新增探针代码 / 口径差）；⑥ 9 个 matmul 调用点的绝对量与 Pass B 对应区域的对照（只对照、不相加）。

### 其他
`S1/T-C/{instr.patch, instr-passA.patch, callsites.md, disjointness.md}`

## 8. 完成判据

- [ ] 三个 build（empty/passA/passB）都有 console 与 digest。
- [ ] Pass A、Pass B 各自 `closure_before ≥ 0.98` **且** `closure_after ≥ 0.98`，且 `≤ 1.00`。
- [ ] 两趟 `bit_exact == true`，digest 等于 `S1/T-B/gates/V0/digest.txt`。
- [ ] `overhead_vs_V0 ≤ 0.05`（两趟各自）。
- [ ] `max_block` 四数齐全（absolute / share% / calls / per_call）。
- [ ] 9 个 matmul 调用点逐条有 cycles 与 calls。
- [ ] `disjointness.md` 有逐块 file:line 表 + `PROBE_OVERLAP` 计数为 0 的原始输出。
- [ ] `unattributed` 单列、note ≥3 候选区、未摊派。
- [ ] `results.json` 可被 `json.load` 解析且 `sum_blocks` 自洽。

## 9. 禁止事项

- 禁止在同一 build 里同时插区域探针与调用点探针（必嵌套 → 重复计数）。
- 禁止把 unattributed 摊派给具名块或归零；`sum > S_instr` 必须判 FAIL 并定位重叠对，不许改判据。
- 禁止用 `mtime`/`clock()`/`gettimeofday` 代替 `mcycle`/`rdcycle`。
- 禁止在计数区内 printf（I/O 周期会被记进被测块）；只在末尾一次性 dump。
- 禁止拿插桩版当性能结论：插桩版只用于**占比**，绝对收益以 T-B/T-D 的无插桩运行为准。
- 禁止为了凑闭合率而减少分块（降级只能按 `plan.md r2 §5 R4` 的两级走，并记录）。

## 硬约束（与本任务书同等效力）

1. 禁止改 `.sv` / `.v`；禁止 synth / place / route / STA。
2. 禁止改 `student-mini-v1-cpu-gpu/sources/**` 与 `8-本轮实验/**`（只读）。要改先 `cp` 到 `S1/work/` 副本。
3. 禁止用 WSL 里的 verilator 5.020 重建 Vsim；一律复用归档 Vsim（SHA `aab301bb…`）。
4. 禁止重跑/重封存已有证据；禁止写 `验收结论.json`；禁止更新 HTML。
5. **每次 Vsim 运行前 `pgrep -c Vsim` 必须为 0，运行中最多 1**；禁止 `&` / `xargs -P` / 后台 job。
6. 禁止批量删除；删除仅限 `__pycache__`。
7. **没有真实 Vsim console 输出就不许填任何 cycles 数值**：取不到写 `n/a` / `BLOCKED`，不许插值、不许沿用、不许"约等于"。
8. 只用 `write` 写文件；交付路径不得改名。工具调用上限 30 次，墙钟 45 min。
9. 依赖：T-A 已 PASS；T-B 的 V0 已存在（x_V0 + V0 digest）。未满足即 `BLOCKED`，不得自行补做上游任务。
