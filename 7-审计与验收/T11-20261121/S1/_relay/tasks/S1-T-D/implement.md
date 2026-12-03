# 任务书 · S1-T-D（父版 12 题逐题台账 · 只采集不下结论）· **修订 r2**

    task_id: S1-T-D
    batch_id: null
    round: 0
    role: implementer（全新上下文，禁止 fork）
    预算: 30 tool_calls / 45 min
    前置: 无（不依赖 A/B/C；但**不得与 B/C 并行运行**）

> r2 变更：① 题面必须逐字照抄并落 `question_sha256`；② 每题必须落 `decode_intervals` 原始数组；
> ③ 公式改为 `per_token_decode = mean(intervals)` 且必须先复算封存值；④ 每题必须核 `CPU_COMPLETE` 与 host-golden。
> 列名 `per_token_decode_x100` **取代** `profile.md §7` 里的 `decode_x100`（同一物理量，按 lead 要求改名，此处为准）。

## 1. 背景

`PARENT-CHAIN.md` 的 G4（单题回退 ≤5%）标"未测"，G8（`instructions`/`ibus`/`dbus` 副作用）标"父版无同口径计数"。
补这两项的唯一办法：父版 `stride_rne15`（`b3ccf5cb…`）在 12 道冻结题上**逐题**跑一次。
**本任务只采集**：不写"优于/劣于/回退"，不算百分比，不给建议。判断留给 S4。

## 2. 输入（只读）

| 用途 | 路径 |
|---|---|
| 12 题冻结记录 | `8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703/00..11/case-status.json` |
| 每题运行产物 | 同目录 `runner.log`、`*.init`、`sim_config.js` |
| 父版归档 | `8-本轮实验/nano-fixedrom-final-stride_rne15-1794285560216420872/`（`candidate_sha256 b3ccf5cb…`） |
| 三指标公式约束 | `S1/_relay/plan.md` **r2** §2.5（`per_token_decode = mean(decode_intervals)`，`n_steps=5`） |
| 归档 Vsim / modules | `.../soc/gateware/obj_dir/Vsim`、`8-本轮实验/NanoCPU可搬移运行包-20261109/clean-runtime/00/modules/` |

## 3. 允许改什么

- 新增到 `S1/T-D/`（交付）与 `S1/work/T-D/runs/q<k>/`（每题独立目录，禁止共享 cwd）。
- 新增脚本 `S1/T-D/tools/{norm_console.py,derive_metrics.py,run_all.sh}`。

## 4. 步骤（≤4）

1. **反解公式 + 复算**：从封存 baseline `status.json.runs[0]` 取 `decode_intervals`，
   验 `per_token_decode == mean(intervals)`（误差 ≤0.005），并验 `ttft == t_0`、`session == 末尾 elapsed`。
   4 个封存变体（baseline/stride/rne15/stride_rne15）**全部**通过才算公式成立；任一不过 → 三指标整列 `DERIVED_PENDING`。
2. **题面逐字落盘**：从每题 `case-status.json` 取题面原文，写 `S1/T-D/questions/<qid>.txt`（UTF-8，**不改写、不 trim 语义、不加标点**），
   并算 `question_sha256`（对 txt 字节）。
3. **串行跑 12 次**：每次前 `pgrep -c Vsim` 必须 0；`timeout 300 ./Vsim > console.log 2>&1`；记 `rc`。
   每题失败最多重试 1 次，仍失败记 `note=FAILED(rc=N)` 并继续下一题。**不顺延、不跳过、不丢弃 console。**
4. **抽取 + 落表**：抓 `TOKEN` 行（token / hidden / logits / elapsed_cycles）、`OPERATOR op=1/2/3`、`CPU_COMPLETE`；
   核 `CPU_COMPLETE` 存在性；token 与 host-golden 比对（golden 来源见 §5）；填 `parent-12.csv`。

## 5. host-golden 的来源（必写清）

优先级：① `case-status.json` 里的期望 token（若字段存在）；② 同题的 `runner.log` 中主机侧 `native_nano` 输出的 token 序列；
③ 该题的冻结 `.init` 对应的 `验收结论`/冻结记录里的 token 数组。
三者都取不到 → `token_match_host_golden = n/a` 并在 `note` 写"无 host-golden 来源"，**不许编造**。
`bit_exact_vs_frozen` 用 `bit-exact-v1` 的逻辑部分（token/hidden/logits，丢弃 cycles）与冻结记录比。

## 6. 输出（列名写死）

### `S1/T-D/parent-12.csv`（12 行，q00→q11）

    question_id,question_sha256,question_text_path,token_seq,token_count,ttft_cycles,per_token_decode_x100,decode_intervals,session_cycles,op1_cycles,op2_cycles,op3_cycles,instructions,ibus_bytes,dbus_bytes,dma_bytes,cpu_complete_present,token_match_host_golden,bit_exact_vs_frozen,console_path,frozen_record_path,note

- `token_seq`：`|` 连接（如 `3|17|42|8|1`），无空格；分段数必须等于 `token_count`。
- `decode_intervals`：`|` 连接的整数数组（`n_steps−1 = 4` 个）。
- `per_token_decode_x100 = round(mean(decode_intervals) × 100)`（整数存储）。
- `cpu_complete_present` ∈ `{true,false}`；`token_match_host_golden` ∈ `{true,false,n/a}`；`bit_exact_vs_frozen` ∈ `{true,false,n/a}`。
- `instructions/ibus_bytes/dbus_bytes/dma_bytes` 取不到写 `n/a`，**不写 0**。
- 失败题也要有行：`note=FAILED(rc=N)`，其余列 `n/a`。

### `S1/T-D/derive-metrics.md`
① 公式与 4 个封存变体的复算表 + 每个误差；② 通过/不通过判定；③ 不通过时明确写 `DERIVED_PENDING` 及缺哪个量。

### `S1/T-D/console-lines/<qid>.txt`
该题 console 全部 `STUDENT_NATIVE_*` 行原文。

## 7. 完成判据

- [ ] 12 行齐全，`q00`–`q11` 无缺号（失败题也有行）。
- [ ] 每行 `console_path` 指向的文件存在且非空；`question_sha256` 与 `question_text_path` 文件字节一致（脚本自检）。
- [ ] `decode_intervals` 个数为 4，`per_token_decode_x100 == round(mean×100)`（脚本自检）。
- [ ] `derive-metrics.md` 有明确结论（通过含误差表，或 `DERIVED_PENDING`）。
- [ ] `CPU_COMPLETE` 在 12 份 console 里逐份检查过（`cpu_complete_present` 列）。
- [ ] **全文无判断句**：grep `优`/`劣`/`回退`/`改善` 命中数 0。
- [ ] 12 次运行每次都有 `pgrep` 前检记录（`run_all.sh` 日志）。

## 8. 禁止事项

- 不许改任何题的 `.init`（改了就换了输入）。
- 不许改写题干（逐字照抄；改写会让 S4 无法复核）。
- 不许自创 TTFT/decode 公式；复算不过就写 `DERIVED_PENDING`。
- 不许并行跑 12 题；不许把 `n/a` 写成 `0`。
- 不许写结论、不许算百分比、不许与 baseline 对比。
- 不许改 `.sv`/`.v`、不许重建 Vsim。

## 硬约束（与本任务书同等效力）

1. 禁止改 `.sv` / `.v`；禁止 synth / place / route / STA。
2. 禁止改 `student-mini-v1-cpu-gpu/sources/**` 与 `8-本轮实验/**`（只读）。要改先 `cp` 到 `S1/work/` 副本。
3. 禁止用 WSL 里的 verilator 5.020 重建 Vsim；一律复用归档 Vsim（SHA `aab301bb…`）。
4. 禁止重跑/重封存已有证据；禁止写 `验收结论.json`；禁止更新 HTML。
5. **每次 Vsim 运行前 `pgrep -c Vsim` 必须为 0，运行中最多 1**；禁止 `&` / `xargs -P` / 后台 job。
6. 禁止批量删除；删除仅限 `__pycache__`。
7. **没有真实 Vsim console 输出就不许填任何 cycles 数值**：取不到写 `n/a` / `BLOCKED`，不许插值、不许沿用、不许"约等于"。
8. 只用 `write` 写文件；交付路径不得改名。工具调用上限 30 次，墙钟 45 min。
9. 依赖：无（独立包；但不得与 T-B/T-C 的 Vsim 运行并行）。未满足即 `BLOCKED`，不得自行补做上游任务。
