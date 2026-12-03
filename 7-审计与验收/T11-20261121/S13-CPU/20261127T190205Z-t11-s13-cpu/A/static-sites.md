# S13-A · 静态源级普查（附页：无仿真数据，不构成收益登记）

- 来源：`M0-candidate/source/M0_combined_nano.c`，SHA c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0，270 行
- 性质：**只读源码数行号与静态计数**。本轮 WSL 被沙箱拒绝（见 `A/preflight.md`），A2–A4 的实测全部未做。
  本页所有内容都是**代码结构事实**，不含任何周期/指令/访存数字；A5 的 `saved_low/high` 一行都没有。
- 用途：给 main 重派时省掉一轮源码定位；给 tester 做 T5 的「源码行号双证」提供起点。

## 1. 关键函数与行号

| 符号 | 行 | 静态结构（逐条可复核） |
|---|---|---|
| `quantize(x,n,out)` | 33–42 | 两遍扫描：34–35 求 peak（n 次比较 + 取绝对值）；36 `clamp(peak/127.0f)`（1 次 soft-float 除）；37–40 逐元素 `rne_float(x[i]/s)`（**每元素 1 次 soft-float 除**）+ 饱和 → 每 call ≈ 2n 次循环体 |
| `rne_float(x)` | 14–19 | 每元素：`(int32_t)x` 截断（soft-float→int）、`(float)q` 回 float、`x-(float)q` 减、`r>0.5f`/`r==0.5f` 两次比较 → 每元素 ≥3 次 soft-float 边界调用 |
| `matmul_q` | 43–62 | `s=as*m->scale[id]`；内层 53–58 纯 int32 乘加（in 次），每 out 元素 1 次 `rounded((float)acc*s)`：int32→float、乘、`course_bf16_rne_bits` |
| `matmul` | 64–84 | 先 `quantize(x,in,a)`（**内部一次量化**）+ `*m->scale[id]`，再同 matmul_q 的 int32 累加 |
| `norm` | 86–92 | 88 行 16 次 `x[j]*x[j]` 累加；89 行 `sum/16.0f`（1 除）；90 行 12 次牛顿迭代，**每轮 1 次 `target/root`（soft-float 除）**；91 行 16 次：`x[j]/root`（1 除）+ `(float)m->weight[id][j]`（int8→float）+ `*m->scale[id]` + 与前者相乘 + `rounded()` |
| `rope` | 93–109 | 2 个 pair；每 pair 两次 5 项多项式（s、c 各 5 次乘加）+ 4 次乘 + 2 次 `rounded()` |
| `attention`（scalar 后端） | 111–156 | 每 row：8 次 int32 点积（iq·ik）+ `course_int32_scale_to_q5_11`；每 count：12 次点积 + `course_exp_neg_q15` ×2 + `rne15`；每 row 收尾 8 次 `rne_div(numerator*65536, denominator)`（**64 位除法，RV32 无硬件 DIV → 库调用**）+ `course_bf16_rne_bits` |
| `expert`（scalar 后端） | 158–199 | 16×16 gate/up 双通道（170–180，内层 16 次 4 路乘加）；181–186 16 次 q5.11 缩放 + silu + requant；187–197 down 16×16 + bf16 |
| `mini_native_generate` | 201–270 | 外包：204–211 校验/清零（prologue）、219–268 step 循环、266 `step_complete`；**session 计时跨整个函数**（profile §4 计数边界） |

## 2. A3 互斥块的静态调用点（行号即证据）

| block_id | 行 | 每 step 调用次数 | 覆盖规模 |
|---|---|---|---|
| q_actq | 226 | rows | n=16 |
| q_cache_full | 236 | 1（每 step） | n=length*12 |
| q_idx_full | 237 | 1（每 step） | n=length*8 |
| q_queries | 238 | 1 | n=rows*12 |
| q_iq | 239 | 1 | n=rows*8 |
| q_activation | 251 | rows | n=16 |
| q_in_mm·attn_out | 67（调用点 246，in=8） | rows | n=8 |
| q_in_mm·router | 67（调用点 249，in=16） | rows | n=16 |
| q_in_mm·lm_head | 67（调用点 258，in=16） | 1 | n=16 |
| norm_attn | 225 | rows | — |
| norm_moe | 248 | rows | — |
| norm_final | 257 | 1 | — |
| rope_cache | 229 | rows | — |
| rope_q | 233 | rows | — |
| mm_ckv / mm_kpe / mm_indexk | 227 / 228 / 230 | rows | out=8 / 4 / 8 |
| mm_qnope / mm_qpe / mm_indexq | 231 / 232 / 234 | rows | out=8 / 4 / 8 |
| mm_attn_out / mm_router / lm_head | 246 / 249 / 258 | rows / rows / 1 | out=16 / 2 / 256 |
| embed | 224 | rows | 16 元素 |
| argmax | 259–264 | 1 | 256 元素 + 16 次 final_hidden bf16 |

其中 `rows`：step 0 为 `prompt_count`，step≥1 为 1（220 行）；`length` 每 step 累加 rows（221 行）；循环在 step 12 或 best==4 时结束（267 行）。

## 3. A4 四个冗余机制的静态半证（缺实测，故不作结论）

1. **M1 KV 重量化**（236/237）：每 step 对 `0..length*12` / `0..length*8` **全量**重算 peak 与 int8。旧行 `cache[start..]` 在后续 step 不再被写（227/228 只写 `start+row`，229 只改该行的 `+8..+11`），所以前缀元素不变 ⇒ 峰值单调不减、旧行 int8 结果不变。**构造性论证成立**；「能省多少元素」仍需 A4.1 的 step 级 peak/equal_row_prefix 实测。
2. **M2 同输入二次量化**（249 内部 67 行 vs 251 外层）：两处输入都是同一个 `normalized[row]` 数组、n 都是 16，且 67 行内部的 int8 `a[]` 只由 `quantize` 自身的 peak/127 决定（不掺 `m->scale`，见 67 行 `quantize(x,in,a)*m->scale[id]` 的乘法在返回后），因此 249 内部 `a[16]` 与 251 的 `activation[16]` **逐字节相同**。源码双证：第 249 行 + 第 251 行 + 第 67 行。实测 16/16 待 A4.2。
3. **M3 logits 二次 bf16**（262 vs 258→82 行 `rounded()`）：`matmul` 已在 82 行对每个 logits 元素做过 `bf(course_bf16_rne_bits(...))`，即写入 `logits[j]` 的值已经是 bf16 可表示数（低 16 位尾数为 0），再取一次 RNE 为恒等 ⇒ 256/256 幂等。实测待 A4.3。
4. **M4 norm 常量重算**（91 行）：每 call 16 次 `(float)m->weight[id][j]*m->scale[id]`；涉及 soft-float：int8→float 16 次、乘法 32 次（16 次 weight*scale + 16 次再乘）、除法 17 次（89 行 1 + 91 行 16）、外加 90 行牛顿环 12 次除法。**注意：per-call 省下的应只是「16 次 int8→float + 16 次乘」，除法与牛顿环不在此项内**（那是另议的 norm 算法改动，属跨段重构，不在 M4 定义里）。可省周期 = 该静态计数 × 实测 norm per_call 的对应占比，仍待 A3/A4 实测。

## 4. 缺口（本页不能替代的东西）

- 没有 q02/q06 的 `prompt_count` 与逐 step `length`，因此**每题的量化元素数没有落数**（公式已给：cache 总元素 = Σ_{step} 12·length_{step}）。
- 没有 `c_read`、`probe_cost`、`closure`、`δ_layout`、`per_call`，因为 Vsim 跑不了。
- 没有 objdump：`riscv64-unknown-elf-objdump` 不在 Windows PATH（`MISSING`），软浮点调用点只能从源码推，不能从 .text 数。
