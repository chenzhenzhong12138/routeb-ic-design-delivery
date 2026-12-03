# A/candidate/notes.md · 选了什么、为什么不选另一处、扰动、残留

## 选了什么（一处，函数内）

把 `mini_native_scalar_attention` 里「对全部可见 token 算筛选打分 scores[t]」（8 维 index 点积 + `course_int32_scale_to_q5_11`）
整段搬进 `if(prefill)` 分支；`ids[t]=t` 的顺序遍历留在分支外，decode 仍按 0..count-1 遍历。
diff：`A/onecut.diff` 24 行 = 1 hunk、+7/−7（两题同构，两文件仍只差原来那 3 行宏）。

## 为什么是这一处

- 定位数据：decode 每步仍为每个可见 token 算一遍打分（q06 decode Σvisible=165 次），而 scores 只在 prefill 排序里被读——纯冗余；
  删掉它不改变 decode 的任何输出/返回码（四条不变式见 `A/equivalence.md`）。
- 占比够大：decode 打分段占 q06 整题无插桩周期 3.46%（> 1% 门），每调用内占 15–21%。

## 为什么没选定价的后备（在线 softmax 固定 /32768 就近取偶）

A.3 只在「选定前」允许评估后备。本处一处改动已通过等价证明与小内核收益门，按 stop_conditions 第 5 条「选定后不得换第二处」，
没有实现也没把后备当第二刀。后备的潜在收益也小于本处（只省 softmax 内的除法，不省整段打分）。

## 扰动与不确定

- 小内核计时框每调用 ≈165 cyc（0.11–0.22%）；重复波动只在 rep0（冷启动）；见 `A/micro/perturb.txt`。
- 小内核降幅（3.65% @ len14）小于探针在整题里的分段占比（21% @ 同长度）：口径不同（热循环 vs 冷 cache 交替算子）。
  **整题收益必须由 B 包用无插桩周期判**，本包不声称整题收益。

## 残留风险

1. 可达域论证依赖调用点 `clamp(iqs*iks)`；若将来绕过 clamp 直接给 attention 传非法 scale，decode 下被跳过的 `-2` 会丢（prefill 仍报 -2）。
   当前调用点唯一，且 profile 禁止改宏/调用点。
2. `scores[32]` 移进 prefill 后 decode 栈帧少 64 B；已由 16 长度 × 5 重复 × 两臂逐位比较覆盖。
3. 本轮**未跑整题**（A 包边界）；候选二进制只做编译与 sha 记录，整题判定在 B 包。

## r1 重冻结原因（2026-11-27T16:55+08:00）

只修证据与清单，**未重编、未重跑设备、未改候选源码/二进制、gate_numbers 已有数值一个都没动**。原因两项：

1. `A/micro/runs.csv` 是冻结前残留：其 mtime（16:20:44）早于冻结二进制 `build.log`（16:21:41），160 格 cycles 与 `A/micro/run.log` 全不相同
   （orig 臂随长度 0.91%→4.48% 单调偏离，正是"打分循环被常量折叠"的指纹）。已把旧件**移动**到 `A/micro/superseded/runs-prefreeze.csv`（未删除），
   并从 run.log 重建 runs.csv（160/160 逐格相等，sha `3e448b22…e855d`）。
2. manifest 的 `frozen_at` 宣称 16:40，晚于实际写盘（16:32:28）与 tester 开工（16:37:23），属声明瑕疵；本轮改为实际重冻结时刻。
