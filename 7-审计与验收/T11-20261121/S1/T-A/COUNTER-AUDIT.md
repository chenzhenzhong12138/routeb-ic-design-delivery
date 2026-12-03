# S1-T-A · 计数口径审计：`STUDENT_NATIVE_OPERATOR op=1/2/3`

    task_id:   S1-T-A
    role:      implementer（全新上下文，未 fork）
    round:     0
    date:      2026-11-21
    status:    FROZEN
    审计对象:  EVIDENCE.md §3 残差表（残差 = session − (P1+P2+P3)）能否直接引用
    方法:      纯静态。读源码 + 读已封存 console/status.json + grep/逐行 diff 计数。
              未启动 Vsim，未启动 native_nano，未重建 BIOS，未编译任何 RISC-V 代码，未改任何源码。

**被审计的两份源，与被封存 run 编译的那两份逐行相同（0 行差异）**

| 封存副本（baseline run 编译所用） | SHA-256 | 与参考源 |
|---|---|---|
| `8-本轮实验/nano-fixedrom-baseline-1794284177187099883/candidate-bios/student_mini_native_session.c` | `ba182e227fbacbbad8d71916c78e67191f954b925e010264e4d65d79b27518ce` | 与 `sources/integration/litex/native_nano_bios/student_mini_native_session.c` **逐字节相同**（89/89 行，0 差异） |
| `8-本轮实验/nano-fixedrom-baseline-1794284177187099883/student_mini_native_nano.c` | `3d45d0a4587ebcc0489f97835dd874781648d9c4561bbe0e044ad8e197cbd1e6` | 与 `sources/software/student_mini_native_nano.c` **逐字节相同**（214/214 行，0 差异） |

**来源绑定（追加证据）**：封存 baseline 的 `status.json` 中 `baseline_sha256` 与 `candidate_sha256` 均为 `3d45d0a4587ebcc0489f97835dd874781648d9c4561bbe0e044ad8e197cbd1e6`，
与本审计读的 `sources/software/student_mini_native_nano.c` 的 SHA-256 **逐字相同**。
**推断**：该字段即该 run 所用软件候选源的哈希；结合上面的逐字节比对，baseline 行的 7,184,546 / 1,900,570
与本文件所有 `nano.c:N` 行号指向的是**同一份代码**。该推断不影响结论：即使不看此字段，逐字节比对已足够。

> 下文的 `session.c:N` = `student-mini-v1-cpu-gpu/sources/integration/litex/native_nano_bios/student_mini_native_session.c`；
> `nano.c:N` = `student-mini-v1-cpu-gpu/sources/software/student_mini_native_nano.c`。
> 本文件所有结论均以这两份源的行号为准。

---

## 1 计数产生路径（Q1）

### 1.1 打印点与变量

| 项 | 位置 | 内容 |
|---|---|---|
| 打印 | `session.c:86` | `for(unsigned op=0;op<3;++op){ printf("STUDENT_NATIVE_OPERATOR op=%u cycles=",op+1); print64(timer.op_cycles[op]); }` |
| 格式化 | `session.c:25` | `print64` 输出 `hi:lo` 两段（`%lu:%lu`），即 64 位值拆成两个 32 位数 |
| 变量 | `session.c:26` | `typedef struct { uint64_t start, step[12], op_cycles[3]; } timings;` |
| 下标 | `session.c:86` | `op=1/2/3` ↔ `op_cycles[0/1/2]`，**一一对应，无偏移** |

结论：`op=N` 行打印的 `cycles` 直接来自 `timer.op_cycles[N-1]`，中间无换算、无派生。

### 1.2 累加点（全文件仅 3 处写、1 处读）

| 位置 | 语句 | 累加到 |
|---|---|---|
| `session.c:37` | `((timings*)user)->op_cycles[prefill?0:1]+=counter(0)-begin;` | op1（prefill≠0）/ op2（prefill==0） |
| `session.c:43` | `((timings*)user)->op_cycles[2]+=counter(0)-begin;` | op3 |
| `session.c:86` | 打印读出 | — |

`grep op_cycles` 在被审计的 `native_nano_bios/student_mini_native_session.c` 内共 **4 处**：`session.c:26`（结构体声明）、
`session.c:37`（写 op1/op2）、`session.c:43`（写 op3）、`session.c:86`（读并打印）。**没有第 5 处**，故不存在第二个记账通道。

注：`combined_mini_bios_v2/student_mini_native_session_v2.c:98` 与 `bios/student_mini_session.c` 是**另外两个 BIOS 变体**，
各有一份自己的 `op_cycles`，但**不是本 run 的构建目标**（本 run 构建入口 = `sources/integration/litex/native_nano_bios/Makefile`，见 env-facts §2.3），
且其 `native_nano_bios` 对应文件与封存 run 编译的那份逐行相同（见文首对照表）。

### 1.3 时钟源与 CSR 编号

| 用途 | 宏 | 位置 | CSR |
|---|---|---|---|
| 周期 | `counter(0)` | `session.c:17-21` | `mcycleh` = **0xB80**、`mcycle` = **0xB00** |
| 指令 | `counter(1)` | `session.c:13-16` | `minstreth` = **0xB82**、`minstret` = **0xB02** |

读法（`session.c:10-24`）：先读 hi → 读 lo → 再读 hi，`do{...}while(hi!=again)` 不一致则整段重读，
最后 `return ((uint64_t)hi<<32)|lo;`（`session.c:23`）。

- 时钟源是 **mcycle（周期）**，不是 `mtime`、不是软件计数。
- CSR 名称来自 RISC-V 标准编号；两条 CSR 确实在推进，可由实测互证：
  `console-000.log:65` `cycles=0:7184546 instructions=0:3987658` —— 两者不同且各自单调，
  说明 `mcycle` 与 `minstret` 是两个独立递增的计数器，不是同一寄存器回读。

### 1.4 `session_cycles` 的 mcycle 包裹

| 端点 | 位置 | 语句 |
|---|---|---|
| 起 | `session.c:67` | `uint64_t inst=counter(1); timer.start=counter(0);` —（`timer.start` 即 mcycle 快照；`inst` 的 minstret 读发生在快照**之前**，落在区间外） |
| 止 | `session.c:69` | `uint64_t cycles=counter(0)-timer.start, instructions=counter(1)-inst;` —（`cycles` 先求值，`instructions` 的 minstret 读在 `cycles` 快照**之后**，落在区间外） |
| 区间内唯一实参 | `session.c:68` | `int status=mini_native_generate(...)` |

即 **session 区间 = `session.c:67` 的 `counter(0)` 读到 `session.c:69` 的 `counter(0)` 读**，是一次**单跨度（one span）**包裹 `mini_native_generate()` 全调用。

三条独立佐证：

1. `status.json.measurement_boundary` 原文：`"mcycle around mini_native_generate; excludes boot, input transfer, host tokenization; EOS included in decode intervals"`（四个变体同一句）。
2. 打印的 `cycles=` 与 `instructions=` 由同一行 `session.c:72-74` 输出；`assemble_student_mini_native_session.py:70-74` 要求该行恰好 5 个 `key=hi:lo` 对且键集为 `{cycles,instructions,ibus_bytes,dbus_bytes,dma_bytes}`，缺一或多一即抛错 → `session_cycles` 就是这一行的 `cycles`。
3. **session 不是"若干段相加"**：baseline 的 `ttft_cycles` 3,859,315 + `decode_intervals_cycles` 之和 (791,788+819,346+845,367+868,501 = 3,325,002) = **7,184,317 ≠ 7,184,546**，差 **229 cycles**。这 229 = 最后一个 `step_complete`（`nano.c:210`）之后到 `session.c:69` 快照之间的尾巴（`nano.c:211-213` 的 `break`/返回 + 快照本身）。若 `session_cycles` 是分段求和，该差必须为 0 —— 它不为 0，故 session 是单跨度。
   （229 / 7,184,546 = 0.0032%，对残差无实质影响，但它**证明了口径**。）

---

## 2 包裹关系与调用图（Q2）

### 2.1 两个计数包装器

| 包装器 | 入口（BEGIN） | 出口（END） | 区间内唯一被调函数 | 计数器 |
|---|---|---|---|---|
| `attention()` `session.c:32-39` | `session.c:35` `uint64_t begin=counter(0);` | `session.c:37` `op_cycles[prefill?0:1]+=counter(0)-begin;` | `session.c:36` `mini_native_scalar_attention(0,...)` | op1（`prefill!=0`）/ op2（`prefill==0`） |
| `expert()` `session.c:40-45` | `session.c:41` `uint64_t begin=counter(0);` | `session.c:43` `op_cycles[2]+=counter(0)-begin;` | `session.c:42` `mini_native_scalar_expert(0,...)` | op3 |

两个包装器体内除 `counter(0)` 与被测函数调用外**没有第三条语句**（`session.c:35-37`、`session.c:41-43` 各 3 行）。
op1/op2 共用同一个源码区间，由形参 `prefill` 选择累加器；一次调用只会命中其中一个。

### 2.2 调用图（标注 在 session 内 / 在 op 区间内）

```
student_mini_native_session()                       session.c:55          [ROOT]
│ :65 printf CPU_BEGIN                                    OUT(session)      ← 串口输出在计时区外
│ :66 cpu_traffic_reset_write                             OUT
│ :67 timer.start=counter(0)      ◀━━━ SESSION BEGIN      （mcycle 0xB00/0xB80）
│ :68 mini_native_generate()          nano.c:146            IN(session)  OUT(all op)
│   │
│   │ ── 每个 step、每个 row ─────────────────────────────────────────────
│   │ :169 embedding / :170 norm(ATTN_NORM)
│   │ :171 matmul(CKV,16→8) :172 matmul(KPE,16→4) :173 rope()
│   │ :174 matmul(INDEX_K) :175 matmul(Q_NOPE) :176 matmul(Q_PE) :177 rope()
│   │ :178 matmul(INDEX_Q)                                  OUT(op)
│   │ :180-183 quantize()×4 ; :184 clamp()×2                OUT(op)
│   │
│   ├─ :185 attention(user, step==0, rows, length, ...)     IN(session)  OUT(op)
│   │     └ session.c:32 attention() 包装器
│   │        :35 begin=counter(0)      ◀━━━ P1/P2 BEGIN
│   │        :36 mini_native_scalar_attention()  nano.c:72   IN(P1/P2)
│   │             :84 :98  int8 点积
│   │             :85 :99  course_int32_scale_to_q5_11
│   │             :87-93   可见集选择/排序（topk 内联，仅 prefill 分支）
│   │             :105     course_exp_neg_q15（softmax 内联）
│   │             :106 :107 :112  rne_div()        ← rne15 的收益落点
│   │             :113     course_bf16_rne_bits
│   │        :37 op_cycles[prefill?0:1]+=…       ◀━━━ P1/P2 END
│   │
│   ├─ :186 p1_calls/p2_calls++                             OUT(op)（计次数，不计周期）
│   │
│   ├─ :190 matmul(ATTN_OUT, 8→16)                          OUT(op)
│   ├─ :191 hidden += projected
│   ├─ :192 norm(MOE_NORM)                                  OUT(op)
│   ├─ :193 matmul(ROUTER, 16→2)                            OUT(op)
│   ├─ :195 quantize(normalized,16,activation)              OUT(op)
│   │
│   ├─ :196 expert_fn(user, expert, ...)   ──┐               IN(session)  OUT(op)   ×2
│   │     └ session.c:40 expert() 包装器    │
│   │        :41 begin=counter(0)          ◀━━━ P3 BEGIN
│   │        :42 mini_native_scalar_expert()  nano.c:119      IN(P3)
│   │             :130-133 int8 点积（gate/up，16×16）
│   │             :134-135 course_int32_scale_to_q5_11
│   │             :136     course_silu_q11（SiLU）
│   │             :136     course_q22_requantize_int8
│   │             :140     int8 点积（down，16×16）
│   │             :141     course_bf16_rne_bits
│   │        :43 op_cycles[2]+=…           ◀━━━ P3 END
│   ├─ :196 expert_fn(user, 2, ...)（shared expert）          IN(P3)  同一 op3 累加器
│   ├─ :197 p3_calls+=2                                     OUT(op)
│   └─ :198 hidden += routed+shared                          OUT(op)
│   │
│   ├─ :201 norm(FINAL_NORM)                                OUT(op)
│   ├─ :202 matmul(LM_HEAD, 16→256, transpose=1)            OUT(op)   ★ 与 P3 共用"矩阵乘"形态，但不在 P3 区间内
│   ├─ :204-209 bf16 转换 + argmax                          OUT(op)
│   └─ :210 step_complete → session.c:27 step_done → :30 counter(0)   IN(session) OUT(op)
│
│ :69 cycles=counter(0)-timer.start  ◀━━━ SESSION END
│ :70-71 cpu_traffic_capture + 读回                              OUT
└ :72-86 printf 全部输出                                        OUT
```

包装器**确实生效**（不是死代码）的三条闭合证据：

1. `session.c:64` 建了非空 backend；`nano.c:152` 校验 `backend->attention`/`->expert` 非空；`nano.c:153-154` 把函数指针指到包装器。
   `nano.c` 内**没有**任何一处直接调用 `mini_native_scalar_attention`/`mini_native_scalar_expert`（只在 `nano.c:153-154` 作指针赋值，`nano.c:185`/`:196` 通过指针调用）。
2. `console-000.log:83` `STUDENT_NATIVE_CPU_COMPLETE count=5 p1=1 p2=4 p3=26`；`nano.c:186` 递增 p1/p2、`nano.c:197` 每次 `+2`。
3. 行数闭合：`console-000.log:63` `prompt_tokens=9` + 4 个 decode 步 = 13 行 ×2（routed+shared）= **26** = p3，
   `p1+p2 = 1+4 = 5 = count`。**每一次该被计数的调用都确实发生在计数包装器内部**，没有漏计/重计的入口。

### 2.3 任务书点名核查的六项（逐项给判据）

| 项 | 判据 | 位置 |
|---|---|---|
| `matmul()` 被 P3 与 `MINI_LM_HEAD` 共用 | **前提需修正为"权重张量共用、计数区间不共用"**：`matmul()`（`nano.c:36`）的调用点只有 `nano.c:171,172,174,175,176,178,190,193,202`，**全部在 generate 体内、两个包装器之外**。`mini_native_scalar_expert`（`nano.c:119-144`）用裸 int8 点积（`:130-133`、`:140`）而**不调用 matmul**。故 matmul 的周期**一个也不进 op1/2/3** | `nano.c:36`、`:119-144`、`:171-202` |
| `rne_div()` 是否在计数区内 | **在 op1/op2 内**（`nano.c:106,107,112`），**不在 op3 内**（P3 走 `course_q22_requantize_int8`，`nano.c:136`） | `:106,107,112,136` |
| `rounded()` / `quantize()` | **都在计数区外**：`rounded` 调用点 `nano.c:44,52,68,169`；`quantize` 调用点 `nano.c:39,180-183,195`。全部在 generate/ matmul/norm/rope 内，两个包装器体内没有 | `:12,26,39,44,52,68,169,180-195` |
| `rne15()` | 源码中**不存在**名为 `rne15` 的函数；`rne15` 是变体标签，被改的例程是 `rne_float`（`nano.c:14`）与 `rne_div`（`nano.c:20`）。`rne_float` 只被 `quantize` 调用（`nano.c:31`）→ 在计数区**外**；`rne_div` 见上行 → 在 P1/P2 **内** | `:14,20,31` |
| SiLU / softmax / topk 是否被 P3 包含又单独计一次 | 三者**都没有独立计数器**：SiLU = `course_silu_q11` `nano.c:136`（P3 内，只计一次）；softmax = `nano.c:94-114` 内联（P1/P2 内，只计一次）；topk/可见集 = `nano.c:87-93`（仅 prefill 分支，P1 内，只计一次）。全文件只有 3 个累加器（§1.2），不存在第二处计账 | `:136`、`:94-114`、`:87-93` |
| 是否还有第三个入口 | `define_init_func(student_mini_native_session)`（`session.c:89`）→ 一次启动一次执行；console 只出现 1 组 `CPU_BEGIN/CPU`（`console-000.log:63,65`），p1=1 也印证只跑了一次 | `session.c:89` |

---

## 3 嵌套与重复计数（Q3）

### 3.1 判据与逐对检查

判据（任务书）：对每个 `op=N`，其 enter/exit 之间的**源码区间**是否完整包含另一个 `op=M` 的 enter/exit 对（含跨函数间接包含）。

| 被检查的包含关系 | 结论 | 判据 |
|---|---|---|
| P1 ⊃ P2 | 否 | 两者共用同一 enter/exit（`session.c:35/37`），按 `prefill` 二选一累加；`nano.c:185` 传 `step==0`，故一次调用只会写一个累加器；**同一区间不会同时给 op1 和 op2 记账** |
| P1/P2 ⊃ P3 | 否 | P1/P2 区间内唯一被调函数是 `mini_native_scalar_attention`（`session.c:36`）；其调用链（`nano.c:72-117`）只触达 `course_int32_scale_to_q5_11`、`course_exp_neg_q15`、`rne_div`、`course_bf16_rne_bits`，**不调用** `expert()` 或 `mini_native_scalar_expert` |
| P3 ⊃ P1/P2 | 否 | P3 区间内唯一被调函数是 `mini_native_scalar_expert`（`session.c:42`）；其调用链（`nano.c:119-144`）只触达 `course_int32_scale_to_q5_11`、`course_q22_requantize_int8`、`course_silu_q11`、`course_bf16_rne_bits`，**不调用** `attention()` |
| 任意 op 区间 ⊃ 另一个 op 区间（跨函数间接） | 否 | 全文件只有 3 个 `op_cycles` 写点（`session.c:37`、`session.c:43`），且都在这两个包装器的 END 行；被调用的 `course_*` 全是纯数学例程，不访问 `timings` |
| 三个 op 区间是否都完整落在 session 区间内 | **是** | 唯一入口链 `session.c:67 → :68 mini_native_generate → nano.c:185/:196 → session.c:32/:40`；`session.c:69` 才关区间，故 op 区间是 session 的真子区间（数值上 Σop = 1,900,570 ≤ session = 7,184,546，四个变体均成立，见 §4.3 表） |

**结论：不存在任何嵌套，不存在重复计数。** 三个区间两两不相交（调用点 `nano.c:185` 与 `nano.c:196` 是同一循环体内的先后两条语句，不存在相互调用路径），
因此 `Σop = |op1 区间 ∪ op2 区间 ∪ op3 区间|` 是**不相交并集的测度**，没有一段周期被记两次。

### 3.2 `depth_in_scope` 的定义（与 `counter-sites.csv` 对齐，防误读）

`counter-sites.csv` 的 `depth_in_scope` 定义为：**该计数点位于另一个"计入 Σop 的被加项区间"内的层数**。
session 区间是**分母（总跨度）**而不是被加项，因此`op1/op2/op3 区间虽然几何上落在 session 区间内，`depth_in_scope` 仍记 0`。
若把"在 session 内"也算作嵌套，会与 Q3 要否证的"重复计数"混淆。本审计中所有 6 个区间端点均 `depth_in_scope=0`、`nested_parent` 为空。

### 3.3 残差为何是代数恒等（本任务的核心推理）

设 S = `[t(:67), t(:69)]` 为 session 跨度，O1、O2、O3 为三次计数区间的周期集合。

1. `O1、O2、O3 ⊆ S`（§3.1 第 5 行）；
2. `O1、O2、O3` 两两不交（§3.1 第 1–3 行）；
3. session 与 op 列**同源同跑**：同一 `counter(0)`（`session.c:17-21`，CSR 0xB00/0xB80），同一次 `mini_native_generate` 调用，同一条 console，同一份 `status.json`；且 session 是**单跨度**不是分段求和（§1.4 第 3 条，229 cycles 的差证明了这一点）。

于是 `残差 := session − (P1+P2+P3)` 恒等于 `|S| − |O1∪O2∪O3|` = **落在 session 内、且不在任何 op 区间内的周期数**。
这是一个**集合差**，不是三个不同口径的相减；在源码结构不变的条件下它是**代数恒等**，不需要也不会"重算"。

**口径上的两个必要附注（不改任何数字，但引用时必须一并写出）**

- 残差包含的是：embedding、`norm()` 的 3 个调用点（`nano.c:170,192,201`）、`rope()`、`quantize()`、`matmul()` 的 9 个调用点
  （含 `MINI_LM_HEAD` 16→256，`nano.c:202`）、logits 转换与 argmax（`nano.c:204-209`）、
  以及 `step_done` 的快照开销和最后一次快照后的尾巴（229 cycles）。
  EVIDENCE §4 的行标签写作"残差（embed/norm/lm_head/路由等）"，**漏列了 `matmul` 与 `rope/quantize/logits`**，
  其中 `matmul` 是残差里权重最大的一块（§2.3 已证 matmul 完全在 op 区间外）。数字不变，标签需补全。
- 残差**不含**任何串口输出（§4.1），因此"73.55% 未被分解"这一句描述的是纯计算周期，不含 I/O 自测量。

---

## 4 三种污染（Q4）

### 4.1 污染①：`printf` / 串口 / 忙等是否落在计数区内 —— **否，6 个计数点全部 `counts_printf=false`**

| 判据 | 证据 |
|---|---|
| `sources/software/` 整棵树 `grep printf` 命中 **0** | 内核源（`nano.c` 214 行）及其头文件不含任何 `printf`，故两个包装器体内不会有串口输出 |
| 包装器体只有 3 行 | `session.c:35-37`（enter / 被测调用 / exit）、`session.c:41-43`（同构），无第三类语句 |
| session 区间内 console 无任何输出行 | `console-000.log:63` 是 `CPU_BEGIN`（`session.c:65`，在 `:67` 之前）、`console-000.log:65` 是 `CPU ...` 汇总（`session.c:72`，在 `:69` 之后）；两行之间**没有内容** ⇒ `mini_native_generate` 执行期间串口零字节，session 区间不含 UART 时间 |
| 忙等 | 计数区内唯一的循环是 `counter()` 自身的 `do{...}while(hi!=again)`（`session.c:12-22`）。因全部读数 `hi=0`（console 的 `0:7184546`、`0:293328` 等），只在读过程中发生低位进位时才会重读一次。**推断**：实际重读次数 ≤1 次，开销为个位数量级周期 |

### 4.2 污染②：32 位回绕 —— **不会发生，且路径上不存在 32 位累加器**

- 累加器类型 `uint64_t`（`session.c:26`），累加表达式 `counter(0)-begin` 两侧均为 `uint64_t`（`session.c:23`），全程无 32 位截断。
- `hi:lo` 拆分只出现在**打印**（`session.c:25` 的 `print64`）与**拼接读**（`session.c:23` 的 `((uint64_t)hi<<32)|lo`），不参与累加。
- 单段最长 = session 7,184,546 cycles < 2^32 = 4,294,967,296，**即使 lo 只有 32 位也不会回绕**；op3 = 1,264,956 安全裕度约 3 个数量级；单次 op3 调用 1,264,956 / 26 = 48,652，裕度约 5 个数量级。
- 撕裂读：`session.c:12-22` 的 hi–lo–hi 重读（不一致则整段重来）是标准做法，能捕获读过程中 lo→hi 的进位。

### 4.3 污染③：`operator_cycles` 合计与 P1+P2+P3 是否同一个和 —— **是同一个和，不存在第四个 op**

| 判据 | 证据 |
|---|---|
| 打印循环上界为 3 | `session.c:86` `for(unsigned op=0;op<3;++op)` |
| 解析器强制恰 3 条且编号为 {1,2,3} | `assemble_student_mini_native_session.py:77-79`：`len(ops)!=3 or sorted(...)!=[1,2,3]` 直接 `raise ValueError('missing/duplicate operator cycles')` —— 若存在第 4 个 op，本 run 的 `status.json` 根本生成不出来 |
| 算术 | 293,328 + 342,286 + 1,264,956 = **1,900,570** = `status.json.runs[0].operator_cycles` 三项之和 |

**四个变体逐一复核（全部直接取自封存 `status.json` 的 `runs[0]`，与 EVIDENCE §3 逐位相同）**

| 变体 | session_cycles | op1 | op2 | op3 | Σop | EVIDENCE §3 算子 cycles | 一致 |
|---|---:|---:|---:|---:|---:|---:|:--:|
| baseline | 7,184,546 | 293,328 | 342,286 | 1,264,956 | 1,900,570 | 1,900,570 | ✓ |
| stride | 7,007,122 | 282,716 | 322,164 | 1,271,758 | 1,876,638 | 1,876,638 | ✓ |
| rne15 | 7,099,120 | 197,977 | 156,299 | 1,234,348 | 1,588,624 | 1,588,624 | ✓ |
| stride+rne15 | 6,765,949 | 199,470 | 157,297 | 1,160,018 | 1,516,785 | 1,516,785 | ✓ |

附带核对（不改动任何数字，仅确认 EVIDENCE 内部自洽）：
§4 的 `P1+P2 = 635,614` = 293,328+342,286 ✓；`635,614 → 356,767` = 199,470+157,297（stride+rne15）✓；
§5 的 `当前 P3 1,160,018` = stride+rne15 的 op3 ✓。

---

## 5 残差表逐行判定

判定口径：`算子 cycles` 列 = `Σop`；`残差` 列 = `session − Σop`。
依据编号指向本文件 §1–§4。

| 行 | `算子 cycles` | `残差` | 依据 | 复核算式（本审计重算，与 EVIDENCE 逐位相同） |
|---|:--:|:--:|---|---|
| baseline | **可用** | **可用** | §1.2 / §1.3（三个累加器同源 mcycle）· §3.1（互不嵌套）· §3.3（集合差恒等）· §4.1–§4.3（无 printf、无回绕、恰 3 项） | Σop = 293,328+342,286+1,264,956 = 1,900,570；残差 = 7,184,546 − 1,900,570 = **5,283,976** ✓ |
| stride | **可用** | **可用** | 同上；另 §2.3（`matmul` 全程在 op 区间外，故 matmul 类改动只能落在残差，与 §3 读法"stride 的 session 收益 > 算子收益"结构一致） | Σop = 282,716+322,164+1,271,758 = 1,876,638；残差 = 7,007,122 − 1,876,638 = **5,130,484** ✓；Δ = −153,492 ✓ |
| rne15 | **可用** | **可用** | 同上；另 §2.3（`rne_div` 在 P1/P2 区间内、`rne_float` 在区间外，故 rne15 的算子里程碑落在 op1/op2 上、其布局副作用落在残差，与 §3 读法一致） | Σop = 197,977+156,299+1,234,348 = 1,588,624；残差 = 7,099,120 − 1,588,624 = **5,510,496** ✓；Δ = +226,520 ✓ |
| stride+rne15 | **可用** | **可用** | 同上 | Σop = 199,470+157,297+1,160,018 = 1,516,785；残差 = 6,765,949 − 1,516,785 = **5,249,164** ✓；Δ = −34,812 ✓ |

**引用时必须一并写出的两条口径注记（不改任何数字）**

1. **残差构成**：残差 = `matmul()×9（含 MINI_LM_HEAD 16→256）` + `norm()` + `rope()` + `quantize()` + embedding + logits/argmax + 快照开销（229 cycles 尾巴）。
   EVIDENCE §4 的行标签"（embed/norm/lm_head/路由等）"需补 `matmul` 一项 —— 这是**标签**问题，不是数字问题，故不构成"需重算"。
2. **不可从本表推出的东西**：残差跨变体的变化（−153,492 / +226,520 / −34,812）是"op 区间之外的周期数变了"，
   其成因（I-cache/布局 vs 真实工作量）**不在本审计范围**，需 S1/T-C 的分块插桩判定；§3 已自认这是推断，本审计不改变该状态。

---

CONCLUSION: 口径正确，EVIDENCE §3 残差表可直接引用
