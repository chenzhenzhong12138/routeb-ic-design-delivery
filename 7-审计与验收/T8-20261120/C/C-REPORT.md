# T8 · 任务包 C 报告 —— 12 题正确性回归

- 日期：2026-11-20 21:22–21:37 (+08:00)
- **结论：PASS —— 12/12，81 个生成步全部命中冻结期望**
- 明细表：[C-TABLE.md](C-TABLE.md)

---

## 1. 做法

1. 先跑 q6（11 步、最长）做规模探针：`/usr/bin/time -v` 记到 **130.3 s 墙钟 / 173 MB 峰值 RSS / exit 0**。
2. 探针在预算内（单题 < 180 s，远低于 1800 s/题），因此剩余 9 题**串行单批**跑完，不再分包。
3. 全部使用 A 包的同一份 `run_question.py`（字节相同，见 §4），只改 `--qidx` 与 `--out`；每个题一个独立输出目录，任一时刻只有一个 `native_nano` 进程（GPU 仿真串行）。

## 2. 结果

| 指标 | 值 |
|---|---|
| 通过题数 | **12 / 12** |
| 生成步合计 | **81**（= 冻结口径 `total_compared_steps`） |
| 退出码 | 全部 0 |
| 超时 | 0 次 |
| 总目标周期 | 132,644,823 |
| 墙钟合计 | 968.3 s ≈ 16.1 min（12 题串行） |
| 单题墙钟范围 | 43.0 s（q2）– 130.3 s（q6） |
| 每步平均周期 | 1,637,590（区间 1,342,685（q2）– 2,098,926（q10）；5 步题因 10 token prompt 无 KV 复用而单步最贵） |

逐题的 token、步数、cycles、指令数、缓存命中、日志路径都在 [C-TABLE.md](C-TABLE.md)，每行可点回 `run.log`。

## 3. 对账口径

- **token 序列**：与 `8-本轮实验/Nano冻结问题双端验收-20261108/completion.json` 的 `records[].tokens` 逐项比对（不是比对我自己写的 result.json）。
- **hidden/logits**：**已闭合**。把 12 题 `run.log` 里的 `STUDENT_NATIVE_TOKEN` 行（每行含 16 个 hidden + 256 个 logits 的十六进制）与 `8-本轮实验/Nano冻结问题双端验收-20261108/<NN>/gpu-console.log` 的对应行**逐字节**比对：**12/12 完全相同**，合计 81 行、1,296 个 hidden、20,736 个 logits。脚本与结果：`C/compare-lines.py`、`C/compare-lines.txt`、`C/lines-diff.json`。
- **步数**：等于 `completion.json` 的 `target_steps`，合计 81。

## 4. 一致性

- q0、q3 直接复用 A 包（同二进制、同镜像、同环境、同脚本），未重跑；其余 10 题本轮新跑。
- 12 题的 `warm-up` 差异只在 chipStar 模块缓存：**7 题命中、5 题未命中**（命中 q0/q1/q4/q5/q9/q10/q11），但**命中与否不改变 token 与 cycles**（同题对比见 q0 与 T7：两次都 6,689,926；最终验收现场跑 q8 命中缓存，cycles 仍与 C 记录逐位相同）。
- q3 与 q4 的 token 完全相同（67,73,58,30,68,8,4），cycles 相差 7,709（0.073%）—— 差异来自 prompt 不同（7 token 相同但内容不同，attention 路径不同），不是随机性。

## 5. 未闭合 / 边界

1. ~~hidden/logits 只对 q0 逐位~~ → **已补全**：12/12 题逐行相同（见 §3）。注意这只证明「RTLSIM 的输出与已验收的 SimX 记录一致」，不证明「RTLSIM 与 RTL 逐周期等价」（后者仍需波形级对照）。
2. **per-token 边界不可得**：见 D 包——生成是单次 kernel，host 端拿不到中间时刻。
3. 本轮只跑 baseline，没有优化变体；`performance_eligible` 仍为 false。

## 6. 证据

| 路径 | 内容 |
|---|---|
| `C/runs/C-q01…C-q11/, C-q6/` | 10 份新跑的 meta/run.log/timings.json/result.json/ramulator.stats.log |
| `C/run_question.py` | 与 A 同字节的运行器 |
| `C/run-Cbatch.sh`、`C/run-C6.sh` | 批跑与探针脚本 |
| `C/C-batch.txt`、`C/C-q6.time` | 批跑流水与 q6 的资源记录 |
