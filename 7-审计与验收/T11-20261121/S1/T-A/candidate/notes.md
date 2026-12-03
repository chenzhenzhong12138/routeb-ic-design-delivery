# candidate/notes.md · S1-T-A（静态审计，无代码候选）

## 这是什么

本 task 的交付物是一份**判定**（`T-A/COUNTER-AUDIT.md`）与一份**计数点清单**（`T-A/counter-sites.csv`），
不是代码补丁。故 `touched_files` 为空、`diff_lines` 为 0：`student-mini-v1-cpu-gpu/sources/**` 与
`8-本轮实验/**` 均**零写入**（本任务只读；两份源与封存 run 编译的那两份逐行相同，见 audit 文首对照表）。

## 做了什么

1. 逐行读 `native_nano_bios/student_mini_native_session.c`（89 行全部）与 `software/student_mini_native_nano.c`（214 行全部）。
2. 定位 3 个 `op_cycles` 写点、1 个读点（共 4 处 `op_cycles` 命中，无第 5 处）与 session 的 mcycle 包裹端点。
3. 把封存 `nano-fixedrom-baseline-1794284177187099883` 的 `candidate-bios/student_mini_native_session.c`
   与 `student_mini_native_nano.c` 同参考源逐行 diff：**0 行差异**（89/89、214/214）。
4. 读封存 `console-000.log` 的 `:63/:65/:77/:79/:81/:83` 六行，与四个变体 `status.json` 的
   `runs[0].session_cycles` / `runs[0].operator_cycles` 逐位核对（四行全部一致）。
5. 用 `ttft + Σdecode_intervals ≠ session`（差 229 cycles）证明 session 是单跨度而非分段求和。

## 没做什么（硬边界自查）

- 未启动 `Vsim`、未启动 `native_nano`、未跑任何仿真。
- 未重建 BIOS、未编译任何 RISC-V 代码、未调用 WSL 工具链。
- 未改 `.sv/.v`、未跑 synth/place/route/STA、未写 `验收结论.json`、未更新任何 HTML、未删除任何文件。
- 未重跑/重封存任何已有证据：所有 cycles 数值均**照抄**封存件，本任务不产生任何新周期数。

## 预期收益

不是周期收益，而是**解除 S2 的算术前提**：确认 `残差 = session − Σop` 是集合差恒等，
故 EVIDENCE §3 的"73.55% 未分解"与 §5 的"P3 −30% ⇒ 会话 −10.67%"可以建立在该表上。

## 已知风险 / 引用时必须带的两条注记

1. 残差里含 `matmul()`（9 个调用点，含 `MINI_LM_HEAD` 16→256）——EVIDENCE §4 的行标签漏列，
   引用时应写全，否则读者会低估残差里的可优化空间。
2. 残差**跨变体变化**的成因（I-cache/布局 vs 真实工作量）本任务**不判**，交 S1/T-C 分块插桩。
   EVIDENCE §3 对 rne15 行 +226,520 的解释仍属**推断**，本审计不为其背书。

## manifest 中 null 字段的理由

- `image_sha256` / `binary_sha256` / `build_command` 为 `null`：本任务不产出镜像与二进制、不构建。
  任何填值都会伪装成"存在一个候选二进制"，故留 `null` 并在 `candidate_kind` 标注 `static-audit`。
- `tokens` 为 `[0]`：schema 缺省占位；本任务不产出 token。实际比对用的封存 token 序列是
  `[92,16,15,8,4]`（`status.json.runs[0].tokens`，四个变体相同）。
