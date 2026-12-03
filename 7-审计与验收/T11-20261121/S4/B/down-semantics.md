# B/down-semantics.md · down 段那 16 次输出 requant 的精确语义

    来源: D:/RouteB-work/T11-20261121-S4/src/V5_nano.c（SHA 1f8ade4e…3512，248 行）
    镜像: 8-本轮实验/nano-fixedrom-baseline-1794284177187099883/image/image.bin（1,066,432 B）
    结论先行: **不是「整数 RNE 可以按构造等价」的情形**；而且**实测这 16 次转换根本不是 6,030 条的主要来源**（见 §4）。

## 1. 16 次转换各是什么（逐行号）

| 位置 | 源码 | 语义 |
|---|---|---|
| L148 | `const float gs=…, us=…, ds=0x1p-6f*m->scale[down];` | `ds` = **float**，= 2^-6 × `m->scale[MINI_DOWN]`（`m->scale` 是 `float scale[MINI_TENSOR_COUNT]`，见 `student_mini_native_nano.h:15`） |
| L147 | `wd=m->weight[down]+offset` | down 权重基址；`offset=expert*256`，expert==2 走 `MINI_SHARED_DOWN` |
| L166–173 | `for(jb=0;jb<16;jb+=2){ … 内层 k<16: c0+=hk*pd[0]; c1+=hk*pd[1]; }` | 每个输出 **16 次 int8×int8 MAC**（8 组 × 2 输出 = 16 个输出，合计 256 次 MAC/调用） |
| L174 | `out[jb]=course_bf16_rne_bits((float)c0*ds);` | **转换 1**：int32 → float（`__floatsisf`）→ × ds（`__mulsf3`）→ fp32→bf16 |
| L175 | `out[jb+1]=course_bf16_rne_bits((float)c1*ds);` | **转换 2**：同上 |

循环 8 次 × 2 处 = **16 次/调用**，与 `objdump` 的调用点一致（见 §4）。

### 1.1 有没有「乘一个 scale」，scale 从哪来

有。`ds` 是**非二进制（非 2 的幂）的 float 常量**，随镜像一起给出：

- `COURSE_NANO_SEGMENT_SCALES_FP32_OFFSET = 13824`，`COURSE_NANO_SCALE_DOWN_INDEX = 8`
  → image.bin[13824+8×4] = `0x3B9E1790` = **0.00482458621263504**（解码实测，非推算）。
- `ds = 0x1p-6f * 上述值`：仅动指数，**精确**，得 `0x389E1790` = **10,360,720 × 2^-37**。
- expert==2 的 shared 路径：`COURSE_NANO_SCALE_SHARED_DOWN_INDEX = 15` → `0x3BA80BC3` = 0.005128355231136084
  → ds2 = **11,013,059 × 2^-37**（同样精确）。

两个常量的有效位分别是 20 位（10,360,720 = 647,545×2^4）与 24 位（11,013,059）。

## 2. 值域上界（**任务书里的假设需要修正**）

任务书写「256·127·127 = 4,129,024 < 2^23」。**256 是一次调用 16 个输出合计的 MAC 数，不是单个累加器的 MAC 数。**
每个 `acc` 只做 **16 次** int8×int8 累加：

    |acc| <= 16 × 127 × 127 = 258,064 < 2^18    (单输出上界，实测有效)

两个上界都 < 2^24，所以 `(float)acc` **总是精确**（int→fp32 无损）。

## 3. 舍入模式

`course_bf16_rne_bits`（`platform_numeric_runtime.h:73`）：

    bits = float_bits(value); upper = bits>>16; lower = bits & 0xffff;
    if (lower > 0x8000 || (lower == 0x8000 && (upper & 1))) ++upper;
    return (uint16_t)upper;

即 fp32 的 24 位有效位 → bf16 的 8 位有效位，**RNE（ties-to-even）**。`rne15` 的证明（n/32768 的移位 RNE）
**不能直接借**：`rne15` 是「除以 2 的幂」，而这里是「乘以一个非 2 的幂的 float」——中间隔着一次 fp32 舍入。

## 4. 指令账（objdump 实测，A0 = V5 裸建）

    riscv64-unknown-elf-objdump -d build/A0/software/bios/bios.elf

`mini_native_scalar_expert` = **172 条指令**（684 B，`nm -S`），其中与 down 输出相关的调用点是 **2 组**：

    0x3348 jal __floatsisf      0x3350 jal __mulsf3      0x3354 jal course_bf16_rne_bits
    0x3360 jal __floatsisf      0x3368 jal __mulsf3      0x336c jal course_bf16_rne_bits

8 次循环迭代 × 这 2 组 = **16 次转换/调用**，与 L174/L175 对应。
libgcc 体量：`__floatsisf` 188 B、`__mulsf3` 532 B、`course_bf16_rne_bits` 52 B。

**实测对账（决定性）**：把 16 次转换整体换成整数 RNE（`bf16_scaled`，outlined 体 **368 B ≈ 82 条**）后，
同一会话 26 次 expert 调用的指令数是 **+1,490**（3,621,813 → 3,623,303），即

    Δinstr/转换 = +1,490 / (26×16) = +3.58 条/转换   （换掉的路径并未更贵，整数路径反而略贵）

由此可界：单次转换的实耗 ≤ 1(调用) + 82(体) + 少量参数搬运 ≈ **85 条**，16 次 ≤ **~1,360 条**，
占 down 段 6,030 条的 **≤22.6%**；其余 ≥4,670 条是 MAC 与指针/循环开销（≈18.2 条/MAC）。
**任务书假设「差额来自 16 次转换、可省 ≈4,279 条/次」与实测不符**：这 16 次转换的可省上限是 **≈0**（实测为负）。

## 5. 对后续的判定

1. 「整数直接 RNE（rne15 式移位）替换」**不成立**：ds 不是 2 的幂，`(float)acc*ds` 会先做一次 fp32 RNE，
   与「对精确乘积直接做 8 位 RNE」只有在**双重舍入无害**时才相同。
2. 但「对精确乘积 8 位 RNE」这件事**本身可以做到**（乘积 ≤ 42 位），代价是 **64 位乘法 + 归一化**，
   实测代码体 368 B（见 `equivalence-proof.md` §4 的穷举结论与 `rejected.md` 的尺寸门）。
3. 因此本方向既**不省指令**，又**撑不进 +96 B 的尺寸预算**（裸建 46,524 B > T=46,228 B）。
