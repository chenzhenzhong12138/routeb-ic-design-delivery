# A/equivalence.md · 候选不变式与 RNE 等价推导（T3）

候选（唯一）：把 `mini_native_scalar_expert` 内 L380 的
`course_q22_requantize_int8((int64_t)course_silu_q11(g)*u, 0x1p-6f, &intermediate[j])`
换成 `gpu_requantize_silu_q11_times_int16_scale_2m6(course_silu_q11(g), u, &intermediate[j])`。
新增 helper 与调用点之外的代码**一字未动**；`course_q22_requantize_int8` 函数体原样保留、仍可被其他路径调用；
`COURSE_PROMOTION_RUNTIME_INLINE`/`COURSE_PROMOTION_CANDIDATE_ID` 未改；未全局开 inline。

## 1. 输入域与不可达分支

- `course_silu_q11` 返回 `int16_t`；LUT 实测值域 `[0, 32767]`（hostdiff 打印 `S11_HOSTDIFF_LUT_RANGE min=0 max=32767`），故 `|silu| ≤ 32767`。
- `u` 是 `course_int32_scale_to_q5_11` 的 int16 饱和输出，`|u| ≤ 32768`。
- 因此 `|v| = |silu·u| ≤ 32767 × 32768 = 2^30 − 32768 < 2^30`，远小于原函数超域阈值 `2^47 = 140737488355328` → **`-3` 分支不可达**（穷举实测 `orig_minus3=0`）。
- `shift = 128 − exponent = 128 − 121 = 7 ≥ 0` 恒定；`magnitude > (UINT64_MAX >> 7)` 需要 `magnitude ≥ 2^57`，而 `|v| < 2^30` → **溢出分支不可达**。

## 2. 0x1p-6f 的 significand 是 2 的幂 → 原函数走快路

`0x1p-6f` 位模式 `0x3C800000`：指数域 `(bits>>23)&0xff = 121`；`significand = 0x800000 | (bits & 0x7fffff) = 0x800000 = 2^23`。
`gpu_round_even_u64` 的 `!(denominator & (denominator-1))` 成立 → 取 23 次 `probe >>= 1` 的移位快路，**不执行** `numerator/denominator`。
（反汇编层确认：除法符号只出现在该函数的 else 分支，见 `A/disasm.md` §3。）

## 3. RNE(mag·2^7 / 2^23) = RNE(mag / 2^16)

- 原函数：`numerator = magnitude << 7`，`rounded = gpu_round_even_u64(numerator, 2^23)`
  = `RNE(mag·2^7 / 2^23)` = `RNE(mag / 2^16)`（`2^7/2^23 = 2^-16` 精确，无中间舍入）。
- 平局规则逐位一致：`denominator = 2^23` 为偶数，`half = 2^22`；
  `remainder > half || (remainder == half && (quotient & 1))` → 恰好一半时取偶。
  候选写成 `remainder > 0x8000 || (remainder == 0x8000 && (quotient & 1))`，除数 `2^16` 同为偶数 → **同一规则**。
- 候选 `quotient = mag >> 16`、`remainder = mag & 0xffff` 就是同一除法/取余；`mag < 2^30` 使 32 位算术无溢出（`-product` 不会碰到 INT32_MIN）。

## 4. 符号与饱和逐步同构（正负阈值不对称，原样保留）

原：`if (value_q22 < 0) *result = rounded >= 128u ? INT8_MIN : (int8_t)-(int32_t)rounded;
     else *result = rounded >= 127u ? INT8_MAX : (int8_t)rounded;`
候选：`product = (int32_t)silu_q11 * (int32_t)operand`；`product < 0` ⟺ `value_q22 < 0`（原式 `value_q22 = (int64_t)silu*u`，符号只由乘积符号决定）；
负支阈值 128 → `INT8_MIN`，正支阈值 127 → `INT8_MAX`，符号在取整**之后**施加（`-(int32_t)quotient`），与原式同序。
`!result` 的 `-1` 返回值同样保留；scale 三项检查在本调用点是常量恒真，故省略不改变返回值（原函数在这三处也只是"不返回 -2"）。

## 5. 主机穷举差分（A-G1 / F1b）

`A/host-diff/s11a_hostdiff.c`（源码内注明原函数来源行号：L58–63 / L72–89 / L150–175），gcc 13 编译，主机侧运行 1.37 s。

| 项 | 结果 |
|---|---|
| 穷举域 | silu LUT 全部 2049 个可达 g × 全部 65536 个 int16 u |
| 组数 | **134,283,264**（与 2049×65536 严格相等，程序内断言） |
| int8 输出不一致 | **0** |
| 返回码不一致 | 0 |
| 原函数返回 -3 次数 | **0**（新实现同样 0） |
| 输出分布 | 负值 51,799,867；+127 饱和 34,147,406；−128 饱和 34,107,988 |
| 判定 | `S11_HOSTDIFF_VERDICT PASS` |

边界样本（A-G2 / F1c，26 条，全部 OK，逐条含期望值，原文见 `A/host-diff/run.txt`）：

零 / ±0.5 LSB 与两侧 / ±1.0 与两侧 / ±1.5 与两侧 / +127、+127.5、+128 / −127、−127.5、−128 /
`32767×32767` / `(−32768)×32767` / `(−32768)×(−32768)=2^30`。
其中 3 条**原始意图的乘积（65537、8388607、−65537）是素数、无法分解成 int16×int16**，已换成可达的邻近乘积
（65538=6×10923、8388096=512×16383、−65538），并在程序里打印 `BC_NOTE` 保留痕迹——这是测试程序构造上的修正，不是被测实现的失败。

> 结论（数值侧）：在**本调用点可达的全部输入域**上，候选与原实现**逐值一致**，且原实现的 −3 分支从未触发。
