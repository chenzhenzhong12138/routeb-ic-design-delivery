# ops1/2/3 的真实计数口径（T3 第二问的依据）

固件源（三臂共用、未改动）：`D/probe/build/M0/course/integration/litex/native_nano_bios/student_mini_native_session.c`

```c
typedef struct { uint64_t start, step[12], op_cycles[3]; } timings;
static int attention(...){ uint64_t begin=counter(0);
    int code=mini_native_scalar_attention(...);
    ((timings*)user)->op_cycles[prefill?0:1]+=counter(0)-begin; return code; }
static int expert(...){ uint64_t begin=counter(0);
    int code=mini_native_scalar_expert(...);
    ((timings*)user)->op_cycles[2]+=counter(0)-begin; return code; }
for(unsigned op=0;op<3;++op) printf("STUDENT_NATIVE_OPERATOR op=%u cycles=",op+1),print64(timer.op_cycles[op]);
```

由此逐字固定：

| ops 键 | 计数范围 |
|---|---|
| ops1 | `mini_native_scalar_attention` 且 **prefill=1**（step 0）的 mcycle 差 |
| ops2 | `mini_native_scalar_attention` 且 **prefill=0**（step≥1）的 mcycle 差 |
| ops3 | `mini_native_scalar_expert` 两次调用（routed + shared）的 mcycle 差 |

M2 把 router 从 `matmul` 改成 `quantize + matmul_q`，这段代码在 `mini_native_generate` 函数体内、三个回调之外，**任何 op 段都统计不到**。因此「router 的调用从一段搬到另一段」在本固件上不可能发生：ops 里根本没有 router 段。（`run1.py` 只把 `STUDENT_NATIVE_OPERATOR` 行解析进 `run.json.ops`，不参与计数。）

## 结论

1. ops2 的 +20,757 **不是口径迁移**；C/summary.md `5 的机制说明与固件源不符。
2. 被包进的三个函数（attention / expert）源码在三臂间未改（candidate.diff 只动 norm、KV 量化、logits 写出、router 调用点），而 digest 逐字相同 ⇒ 这些函数收到的 int8 输入与 scale 相同。
3. 但三段周期全都动了：q02 ops1 −2,356 / ops2 +529 / ops3 −24,824；q06 ops1 −9,656 / ops2 +20,757 / ops3 −74,924。同源同数据不同周期 ⇒ 计数器对**执行上下文**（代码落位、取值历史/管线状态）敏感，而不对数据敏感。本轮无法进一步定位到具体机制（要定位需要在同一二进制上做出等长落位变体）。
4. 因此 ops 各段差值是**与 hunk 无关的二阶噪声**（2–5% 量级），既不登记为收益也不登记为回退；CTRL 臂因 `bios.bin` 与 M0 逐字节相同，δ_layout 结构性为 0，**无法**给出这个噪声带的地板。
5. F3 的 5% 护栏只管 session/TTFT/decode，三项两题全降，不触发；ops2 单项上升按「归因不确定」登记。
