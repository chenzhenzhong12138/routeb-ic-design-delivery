# _r1_hotregion · S2-T-B round 1 归档（被 round 2 取代）

本目录是 r1 的全部产物（pairs.csv / verdicts.md / algebra.md / family.csv / gates/ / runs/ / candidate/ / sha-*.txt），**未删除、未改写**。

## r1 做了什么

- 在 T = 46,140（A 的 stride 目标）上造 rne15（k=2）与 combo（k=3）的等大对，量到 rne15 m=+1.3089、combo m=+3.0487 pp。
- 采用「热区钉住」折中：matmul 起点与对照全等，91 个下游符号差 -4 B，quantize 差 -112 B（rne15）/ -136 B（combo）。

## 为什么被取代（planner r6 裁定，plan §15）

1. T=46,140 太紧：rne15 需要 172 B、combo 需要 148 B 的累计补偿，而 46,140 只给 168/144（各缺 4 B），且对齐方程要求 p2 = -108 < 0。
   这不是放置失误，是 T 的结构性不可能；验收（plan §13.2 公共符号地址相等）不可降级。
2. r1 的 quantize 位移 112-136 B 意味着被测对象里最贵的函数（34.25%）布局没钉住，Δ 含不可由 spread 捕获的系统项，UB 只能带 H1 条件。
3. r1 把 160 B 填充放在 rne15 体内，rne15 被调用约 566 次，变体多执行约 22,640 条 nop，Δ 被低估。

## r2 怎么修的

- T 抬到 46,252（结构最小可行值）；3 个新控制 + 5 个变体全部 144/144 公共符号地址相等，排除集仅 {rne_div, rne15}。
- 160 B 移到 session 包装函数 attention 首行（每 token 5 次），残余执行偏移 65 条 ≈ 0.002 pp。
- UB 无条件：UB_arith_pp = 4.5308 pp；5.827 = 1.3035（布局/尺寸）+ 4.5235（算术，<= 4.5308）。

**结论：r1 的数值一律作废，仅供考古；引用请用 r2 的 S2/B/*.md 与 S2/B/pairs.csv。**

