# S1-T-C · 不相交划分证明（r2）

    行号基准: sources/software/student_mini_native_nano.c（214 行，sha256 3d45d0a4…cbd1e6）
    “L+” = 探针语句插在该行之后；文件 = nano.c
    depth 守卫: TC_E(k){ if(tc_depth) ++tc_overlap; tc_depth=1; t0=rdcycle(); }
                TC_X(k){ t=rdcycle(); cnt[k]+=t-t0; ++calls[k]; tc_depth=0; }
    违反时 dump 末尾输出 STUDENT_NATIVE_PROBE_OVERLAP（正常路径必须 0 行）。

## 1 第一级（顶层，closure 用的划分）

| block_id | enter | exit | 所在函数 | 说明 |
|---|---|---|---|---|
| generate_prologue | 147+ | 162+ | mini_native_generate | 入参校验 + memset + workspace 别名；区间内无任何其它探针 |
| step_loop | 163+ | 212+ | mini_native_generate | **裸时间戳对**（TC_OUT_B/TC_OUT_E），不参与 depth 守卫；外包整个 step 循环 |
| dump_printf | 212+ | 212+ | mini_native_generate | 一次性 dump；位于 step_loop 之后，与其不相交 |
| unattributed | — | — | — | 三者之外（nano.c:163 的 length=0、213 的 return、PROBE_TC4 报告 printf、session 尾部 229） |

## 2 第二级（step_loop 内部，20 个块）

| block_id | enter | exit | 所在函数 | calls |
|---|---|---|---|---|
| embed | 168+ | 169+ | mini_native_generate | 13 |
| mm_ckv / mm_kpe / mm_index_k / mm_q_nope / mm_q_pe / mm_index_q / mm_attn_out | 39+ | 45+ | matmul | 13 each |
| router_topk (a) | 39+ | 45+ | matmul（id==MINI_ROUTER） | 13 |
| router_topk (b) | 193+ | 194+ | mini_native_generate | 13 |
| lm_head | 39+ | 45+ | matmul（id==MINI_LM_HEAD） | 5 |
| norm | 47+ | 52+ | norm | 31 |
| rope | 54+ | 69+ | rope | 26 |
| quantize | 26+ | 34+ | quantize | 142 |
| attn_p1_prefill / attn_p2_decode | 77+ | 115+ | mini_native_scalar_attention | 1 / 4 |
| p3_expert0 / p3_expert1 / p3_expert2 | 122+ | 142+ | mini_native_scalar_expert | 3 / 10 / 13 |
| logits_argmax | 202+ | 209+ | mini_native_generate | 5 |
| loop_residual #1…#8 | 164+/166+, 167+/168+, 183+/184+, 185+/186+, 188+/189+, 190+/191+, 197+/198+, 209+/210+ | 同左 | mini_native_generate | 72 |

## 3 结构性论证

1. **同函数体内成对**：第二级每一对都落在同一函数体内（matmul 36–46、norm 47–53、rope 54–70、quantize 26–35、
   attention 72–117、expert 119–144、generate 146–214），enter 行 < exit 行。
2. **无包含（第二级）**：generate 内没有任何一对把 nano.c:171/172/174/175/176/178/190/193/202 这些 **matmul 调用语句**
   包进去——matmul 的探针在 `matmul()` 体内（39+/45+），因此"函数体内探针"与"调用点"不会互相嵌套。
   `loop_residual #4`（185+/186+）从 attention 调用**之后**开始；`#7`（197+/198+）从 expert 调用**之后**开始；
   `logits_argmax`（202+/209+）与 `#8`（209+/210+）在 209 行首尾相接。
3. **与第一级不嵌套**：step_loop 用**裸时间戳**而非 TC_E/TC_X，不参与 depth 守卫，因此不会与内层探针互相标记；
   它在 `closure` 里是一个**与内层互补**的外包区间（内层和 + loop_call_overhead = step_loop，恒等式已机器校验），
   **不会**把内层重复计入 Σblocks（Σblocks 用第一级，不含内层）。

## 4 运行时证据（原始输出）

    $ for b in empty passA passB; do echo -n "$b: "; grep -c STUDENT_NATIVE_PROBE_OVERLAP gates/$b/console.log; done
    --- grep -c STUDENT_NATIVE_PROBE_OVERLAP ---
    empty: 0
    passA: 0
    passB: 0

`PROBE_OVERLAP = 0`；且 Σblocks ≤ S_instr：passB 6,494,545 ≤ 6,505,088，
passA 7,250,877 ≤ 7,707,436，无重复计数（closure 均 ≤1.00）。
