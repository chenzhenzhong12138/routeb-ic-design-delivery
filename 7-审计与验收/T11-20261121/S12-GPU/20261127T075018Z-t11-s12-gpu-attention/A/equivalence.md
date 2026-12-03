# A/equivalence.md · 唯一一处改动的等价性（四条不变式逐条证据）

> 改动文件：`A/candidate/src/cand_q02_s12.cu` / `cand_q06_s12.cu`（两文件仍只差 3 行宏：USER_UTF8_SIZE / PROMPT_TOKENS_U32_SIZE / PROMPT_TOKENS）。
> 差异：`A/onecut.diff` 共 24 行 = 1 hunk、+7/−7，全部落在 `mini_native_scalar_attention` 函数体内，**无其他调用点、无宏改动**。

## 改动内容

原（S11 PASS 候选）：先无条件对每个可见 token 算 `scores[t]`（8 维 index 点积 + `course_int32_scale_to_q5_11`），
再 `if(prefill){ 排序 + if(count>4) count=4; }`。

改后：`for(t<visible) ids[t]=t;` 无条件保留；`if(prefill){ int16_t scores[32]; 同一段打分逐字搬入; 排序与截断逐字; }`。

## ① prefill 的排序、截断、平分规则代码逐字保留

- 排序双重循环与平分条件 `if(scores[ids[j]]>scores[ids[i]] || (scores[ids[j]]==scores[ids[i]] && ids[j]<ids[i]))` 在 `onecut.diff` 里是**上下文行**（以空格开头），没有 +/- 行。
- `if(count>4) count=4;` 同样只出现在上下文里，未增删。
- prefill 下执行次序不变：先全部打分（失败仍 `return -2`），再排序，再截断。
- 实测：小内核在 4 个长度（1/5/12/32）用 prefill=1、rows=length 跑两臂，8×rows 输出逐位相同、返回码相同（`A/micro/run.log` 的 `S12_MICRO_CMP mismatches=0`）。

## ② decode 的可见 token 遍历顺序仍是 ids[t]=t、t=0..count-1

- `for(unsigned t=0;t<visible;++t) ids[t]=t;` 在 decode 与 prefill 下都无条件执行；decode 不进排序分支，故 ids[t]=t 原样、count=visible 不变（decode 无截断）。
- softmax 循环仍 `unsigned token=ids[t];`，token 依次 0..count-1，与改动前相同。
- 实测：decode 每长度 5 次 × 8 维输出两臂逐位相同，返回码全 0。

## ③ scores 在 decode 下对输出与返回码无贡献

- `scores[]` 的唯一读者是 prefill 分支的排序；decode 分支不读它。
- 输出只由 numerator/denominator/value_scale 决定，numerator 只由 query·keys 的新 score 与 `course_exp_neg_q15` 决定。
- 返回码：改动前 decode 唯一可能多出的是打分循环里的 `return -2`，其不可达见 ④。
- 实证：小内核两臂 0 条不一致。

## ④ 前置错误返回与「decode 下 -2 不可达」的可达域论证

前置三条 `if(!rows || rows>length || length>32) return -1;` 未动，实测两臂同为 -1（`errs=-1,-1,-1,-1,-1,-1`，覆盖 rows=0 / rows>length / length=33）。

被跳过的 `course_int32_scale_to_q5_11` 只有一处 `return -2`（源码 L131–137），条件为：位模式 NaN/Inf、零、或 `scale < 0x1p-16f`、`scale > 0x1p16f`。

可达域（调用点 `mini_native_generate` L451–452）：

1. `float index = clamp(iqs*iks);`，`clamp`（L269）= `x < 0x1p-16f ? 0x1p-16f : x > 0x1p16f ? 0x1p16f : x`。
2. `iqs/iks` 来自 `quantize()`（L285 附近）：`s = peak ? clamp(peak/127.0f) : 1.0f;`。peak 是有限整数幅值，`peak/127.0f` 有限非 NaN；
   `clamp` 输出 ∈ [2^-16, 2^16]；peak==0 时取常数 1.0f，也在区间内。**故 iqs、iks ∈ [2^-16, 2^16]，有限且 >0。**
3. 乘积 ∈ [2^-32, 2^32]，有限、正、非零。
4. 再过 clamp → 仍 ∈ [2^-16, 2^16] 的有限正数。
5. 检查用**严格**不等号，取端点值通过；NaN（输入有限）/Inf（|积|≤2^32）/零（积≥2^-32）都不可达。
   ⇒ **真实调用点可达域内该函数恒返回 0，decode 下不可能返回 -2。**
6. 若将来绕过 clamp 直接传非法 scale，本论证不覆盖（写进 `notes.md` 残留风险）。

**结论**：四条不变式成立；等价性由「代码逐字对照 + 可达域论证 + 小内核两臂逐位比较」三重支持。
