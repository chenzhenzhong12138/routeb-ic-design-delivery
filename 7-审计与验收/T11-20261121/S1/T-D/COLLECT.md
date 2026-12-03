# S1-T-D · 父版 12 题逐题台账（COLLECT · 采集口径与校验记录）

    task_id:  S1-T-D
    role:     implementer（全新上下文，未 fork）
    round:    0
    date:     2026-11-21
    status:   FROZEN
    性质:     只采集 + 独立复算校验。本文件不含任何判定或结论。
    数据源:   已封存证据（12 题冻结记录 + 4 个封存变体 status.json）。未启动 Vsim，未启动 native_nano，
              未编译任何代码，未重跑、未重封存任何证据，未修改 8-本轮实验/** 与 sources/** 任何字节。

---

## 0 输入与产出

### 0.1 输入（只读）

| 用途 | 路径 | 说明 |
|---|---|---|
| 12 题台账 | `8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703/00..11/{case-status.json,console.log}` | 每题 1 个 run；`variant=stride_rne15`（父版） |
| 12 题总账 | 同上 `status.json`（`records[0..11]`） | 提供 `tokens` / `target_counts` / `console_sha256` / `frozen_image_sha256` |
| 公式复算 | `8-本轮实验/nano-fixedrom-baseline-1794284177187099883/status.json` | 封存 baseline |
| 公式复算 | `8-本轮实验/nano-fixedrom-stride-1794284999705911797/status.json` | 封存 stride |
| 公式复算 | `8-本轮实验/nano-fixedrom-final-rne15-1794285416597010558/status.json` | 封存 rne15 |
| 公式复算 | `8-本轮实验/nano-fixedrom-final-stride_rne15-1794285560216420872/status.json` | 封存 stride_rne15（父版归档） |

**父版身份核对（12/12）**：12 份 `case-status.json` 的 `variant` 均为 `stride_rne15`，
`candidate_sha256` 均为 `b3ccf5cb4f48245a32cb0a37995ad2cfce868f5c0408cb9c0fc2764f6658225b`（与 profile §5 的 `b3ccf5cb…8225b` 逐字相同）；
`baseline_sha256` = `3d45d0a4…b27518ce`；`checkpoint_sha256` = `809472c0…9446b74`；`simulator_sha256` = `aab301bb…39f224cf`。

### 0.2 产出

| 文件 | 内容 |
|---|---|
| `S1/T-D/parent-12.csv` | 12 行（`case_id` 00–11），22 列，列名按 lead 指定写死 |
| `S1/T-D/questions/<case_id>.txt` | 题面逐字落盘（UTF-8，无 BOM，无追加换行） |
| `S1/T-D/console-lines/<case_id>.txt` | 该题 console 全部 `STUDENT_NATIVE_*` 行原文 |
| `S1/T-D/raw/parent12.json` | 逐题原始抽取（`runs[0]` 全文 + console 解析 + 8 项校验布尔量） |
| `S1/T-D/raw/formula-recheck.json` | 4 个封存变体的公式复算表 + console 侧佐证 |
| `S1/T-D/raw/console-checks.json` | 12 份 console 的字节数 / SHA-256 / `STUDENT_NATIVE_*` 行计数 |
| `S1/T-D/raw/crosscheck.json` | 横切一致性矩阵（同 token 序列分组 × 11 项指标） |
| `S1/T-D/tools/collect_parent12.py` | 唯一采集脚本（只读封存件，可重复执行，输出确定性一致） |
| `S1/T-D/derive-metrics.md` | 公式与 4 变体复算表（对应 implement.md r2 §6 的 `derive-metrics.md`） |

---

## 1 采集口径（列名逐条定义，写死）

| 列 | 定义 | 来源 |
|---|---|---|
| `case_id` | `00`–`11`，等于封存目录名 | 目录名 |
| `question` | 题面原文，逐字照抄，不改写、不 trim、不加标点 | `case-status.json:question` |
| `question_sha256` | `sha256(questions/<case_id>.txt 的字节)`；文件 = 题面 UTF-8 编码字节，无 BOM、无追加换行 | 本任务自算 |
| `variant` | `stride_rne15` | `case-status.json:variant` |
| `candidate_sha256` | 父版候选源 SHA-256（全 64 hex） | `case-status.json:candidate_sha256` |
| `tokens` | 生成 token 序列，`|` 连接、无空格 | `runs[0].tokens`（并与 console `STUDENT_NATIVE_TOKEN` 逐位核对） |
| `n_tokens` | `len(tokens)` | 派生 |
| `ttft_cycles` | 首 token 周期 | `runs[0].ttft_cycles`（等于 console `TOKEN step=0` 的 `elapsed_cycles`） |
| `per_token_decode_x100` | `round(mean(decode_intervals) × 100)`，整数存储 | 由 `runs[0].decode_intervals_cycles` 复算 |
| `session_cycles` | `mcycle` 包裹 `mini_native_generate` 的单跨度周期 | `runs[0].session_cycles`（等于 console `CPU` 行的 `cycles`） |
| `decode_intervals` | 原始整数区间数组，`|` 连接；长度 = `n_tokens − 1` | `runs[0].decode_intervals_cycles` 原样 |
| `op1_cycles`/`op2_cycles`/`op3_cycles` | 三个算子累加器 | `runs[0].operator_cycles["1"/"2"/"3"]`（并与 console `OPERATOR op=N` 逐条核对） |
| `sigma_op_cycles` | `op1 + op2 + op3`（Σop，与 `T-A/COUNTER-AUDIT.md` §4.3 同口径） | 派生 |
| `instructions` | 目标侧 minstret 计数 | `runs[0].target_logical_counters.instructions`（并与 console `CPU` 行的 `instructions` 核对） |
| `ibus_bytes`/`dbus_bytes`/`dma_bytes` | 目标侧三条总线字节计数 | 同结构体（并与 console `CPU` 行逐字段核对） |
| `console_sha256_ok` | `sha256(console.log 字节) == runs[0].console_sha256` | 本任务自算 |
| `formula_recheck_ok` | 该题 `|mean(decode_intervals) − runs[0].per_token_decode_cycles| ≤ 0.005` **且** 区间长度自洽 **且** 4 个封存变体全部复算通过 | 本任务自算 |
| `notes` | 逐题可核对事实：`cpu_begin`、`cpu_complete`（count/p1/p2/p3）、行数、7 项一致性布尔量、`tail_after_last_step`、trace SHA 前缀、`frozen_image_sha256` 前缀 | 本任务自算 |

**取值约定**：`dma_bytes` 的 `0` 是封存值本身（`runs[0].target_logical_counters.dma_bytes = 0`），不是"缺数据写 0"；
其余字段全部真实取到，**本表无 `n/a`、无 `MISSING`、无 `DERIVED_PENDING`**。

**题面 SHA-256 的 12 个取值**（`question_sha256 = sha256(questions/<case_id>.txt 的字节)`，脚本对每题重算并断言相等）：

| case | 题面（逐字） | 字节 | question_sha256 |
|---|---|---:|---|
| 00 | 你好呀 | 9 | `d2033138c3b3be1321ad29d0aff15a4b1b47934a2b91afcea6f59b96a9fed115` |
| 01 | 早上好 | 9 | `3cc2e31eb28e33773214184e9f0edee2403745e6ffe40762d771c6ed8194c8a5` |
| 02 | 嗨 | 3 | `c2defdcad3028c95e4512ac22179c5edfd7dc268bec71c2e14082e7bb349c5d0` |
| 03 | 你叫什么 | 12 | `5339b933265e50797805e4a6e2514273614e2d6edb8f27fd7561c3b1e58b90a5` |
| 04 | 你是谁呀 | 12 | `6602e2f89c24776ccb526eaf296579783bb2e6acd85b306e41f86dbb451b0c6e` |
| 05 | 介绍自己 | 12 | `dc81cdf1483b7415466686e78cc467390e4fd91e7d78ea0cc4ac617476a21a1c` |
| 06 | 今天天气怎么样？ | 24 | `b275115781d4bf41acaa3817efbbb9067a164c732f440bcbb7d42a1c106b18d3` |
| 07 | 今天会下雨吗？ | 21 | `9189fe8938fa7c58dc30a7832352cb54d9a4ffe24db3c9cb754bf0fc158ea891` |
| 08 | 现在冷不冷？ | 18 | `39f94664524354e9c1b9371a9b66de30a84ade049c32319a8c809ff7c7416990` |
| 09 | 一加一等于几？ | 21 | `514a3cb3264c35503839ee9937442588502fde44a1a72869fb9cd13973074b2b` |
| 10 | 1+1是多少？ | 15 | `2eff4b2d7b2b80ea169e45ff7897fff9aa71f08140640a56b87e2a62a591012a` |
| 11 | 一加一？ | 12 | `64c56af818b0aba6948865fcd6b172e7919dfe27b6a635d72a19fa9dde59cffb` |

---

## 2 三项校验结果

### 2.1 校验一：指标公式复算

公式：`per_token_decode = mean(decode_intervals_cycles)`，容差 `|复算 − 报告| ≤ 0.005 cycles`。

**（a）4 个封存变体 `status.json.runs[0]` 各复算一次 —— 通过 4/4，误差全为 0.000000**

| 变体 | decode_intervals_cycles | 报告值 | 复算值 | 误差 | 判定 |
|---|---|---|---:|---:|---:|---|
| baseline | 791788, 819346, 845367, 868501 | 831250.5 | 831250.5 | 0.000000 | 通过 |
| stride | 766790, 793713, 818972, 841701 | 805294.0 | 805294.0 | 0.000000 | 通过 |
| rne15 | 776743, 801360, 824603, 844615 | 811830.25 | 811830.25 | 0.000000 | 通过 |
| stride_rne15 | 737176, 760965, 783551, 802515 | 771051.75 | 771051.75 | 0.000000 | 通过 |

**（b）12 题逐题复算 —— 通过 12/12，误差全为 0.000000**

公式成立，故 `per_token_decode_x100` 与 `formula_recheck_ok` 两列**逐题填实值**。逐题报告值 / 复算值 / 误差见
`raw/parent12.json` 中每个 case 的 `checks.formula_recheck`；`raw/formula-recheck.json` 存 4 变体表。

### 2.2 校验二：console 完整性

| 检查 | 通过数 | 说明 |
|---|---:|---|
| `sha256(console.log 字节) == runs[0].console_sha256` | 12/12 | 逐题实测，见 `raw/console-checks.json` |
| console `STUDENT_NATIVE_TOKEN` 的 token 序列 == `runs[0].tokens` | 12/12 | 逐位相等；行数 = `n_tokens` |
| console `STUDENT_NATIVE_OPERATOR op=1/2/3` == `runs[0].operator_cycles` | 12/12 | 每题恰 3 行，编号 {1,2,3} 各 1 行 |
| console `STUDENT_NATIVE_CPU` 的 4 条 logical counter == `runs[0].target_logical_counters` | 12/12 | `instructions/ibus_bytes/dbus_bytes/dma_bytes` 逐字段相等 |
| console `CPU` 行的 `cycles` == `runs[0].session_cycles` | 12/12 | — |
| console `TOKEN step=0` 的 `elapsed_cycles` == `runs[0].ttft_cycles` | 12/12 | 即 TTFT 的物理含义与首 token 一致 |
| `STUDENT_NATIVE_CPU_COMPLETE` 存在（每题恰 1 行） | 12/12 | 另每题恰 1 行 `CPU_BEGIN`、1 行 `CPU` |
| 总账 `status.json.records[i]` 的 `tokens` / `target_counts` / `console_sha256` 三方一致 | 12/12 / 12/12 / 12/12 | 与 `case-status.json` 冗余互证 |

**host-golden 口径**：12 份 `case-status.json` 的 `runs[0].token_match` 均为 `True`，
`paired_token_hidden_logits_bit_identical` 均为 `True`，且 `case-status` 的 `tokens` 与总账 `records[i].tokens` 逐位相同（12/12）。
本题面 token 序列与"冻结 golden"的比对结论沿用封存记录里的 `token_match=true` 字段，本任务未重算 golden 本体。

### 2.3 校验三：横切一致性

**同题面重复 case：0 组。** 12 个题面的 `question_sha256` 两两不同（distinct = 12），不存在同一题面的重复 case。

**同 token 序列的分组：4 组，每组 3 题。** 按 lead 指出的 00–03 / 06–07 / 10–11 线索实测，实际分组为：

| 组 | case | token 序列 | 11 项指标中逐位相同的项 |
|---|---|---|---|
| G1 | 00, 01, 02 | 23\|52\|109\|4 | 仅 `dma_bytes`（恒 0） |
| G2 | 03, 04, 05 | 67\|73\|58\|30\|68\|8\|4 | 仅 `dma_bytes`（恒 0） |
| G3 | 06, 07, 08 | 67\|69\|84\|97\|90\|56\|71\|51\|82\|8\|4 | 仅 `dma_bytes`（恒 0） |
| G4 | 09, 10, 11 | 92\|16\|15\|8\|4 | 仅 `dma_bytes`（恒 0） |

**组内指标的实测差异（原样列出，不取平均、不并条）**：

| 组 | session_cycles（三值） | 组内极差 | ttft_cycles 极差 | op3_cycles 极差 | instructions 极差 |
|---|---|---:|---:|---:|---:|
| G1 | 4629536 / 4617386 / 3729137 | 900399 | 763968 | 178958 | 491984 |
| G2 | 7419025 / 7416832 / 7416390 | 2635 | 3819 | 2230 | 727 |
| G3 | 13215771 / 12610685 / 11996095 | 1219676 | 773073 | 177733 | 653119 |
| G4 | 7238747 / 7224214 / 5821936 | 1416811 | 1148581 | 265518 | 771366 |

全部 11 项指标（`ttft` / `per_token_decode_x100` / `session` / `op1` / `op2` / `op3` / `sigma_op` / `instructions` / `ibus` / `dbus` / `dma`）的逐组数值矩阵见 `raw/crosscheck.json`。
**结论性判断不在本任务范围**；此处只登记"同补全序列、不同题面、指标不相同"这一事实与逐值差异。

---

## 3 异常与需要知情的清单（只记事实）

**A0 · 无法重跑（任务性质说明）**：12 个封存目录内**没有** `.init` 文件（目录共 74 个文件：`case-status.json` / `console.log` / `runner.log` / `rom-policy.json` / `rtl-reuse.json` / `image-manifest.json`），
故这 12 题不可重跑；本任务性质为"从封存证据采集 + 独立复算校验"，未启动 Vsim、未启动 native_nano。

**A1 · `session_cycles` 与末尾 `TOKEN` 的 `elapsed_cycles` 相差恒为 228**：
12/12 题均满足 `session_cycles − 末尾 TOKEN elapsed_cycles = 228`；4 个封存变体为 229 / 229 / 228 / 228。
（即 `ttft + Σdecode_intervals` 比 `session` 少 228 cycles；这与 `T-A/COUNTER-AUDIT.md` §1.4 记录的 229 cycles 尾巴同源。）
因此 implement.md r2 §4 步骤 1 中"验 `session == 末尾 elapsed`"按字面**不成立**；本任务按 lead 指定的公式口径
`per_token_decode = mean(decode_intervals)` 复算，未自创公式，也未因此把任何列置为 `DERIVED_PENDING`。

**A2 · 三个算子区间与 session 的关系**：每题 `Σop ≤ session_cycles` 成立（12/12），未出现 `Σop > session` 的行。
逐题 `session − Σop`（`Σop = op1+op2+op3`，即 CSV 的 `sigma_op_cycles`）：

| case | session_cycles | Σop | session − Σop |
|---|---:|---:|---:|
| 00 | 4629536 | 1033629 | 3595907 |
| 01 | 4617386 | 1029395 | 3587991 |
| 02 | 3729137 | 787436 | 2941701 |
| 03 | 7419025 | 1536132 | 5882893 |
| 04 | 7416832 | 1535299 | 5881533 |
| 05 | 7416390 | 1534126 | 5882264 |
| 06 | 13215771 | 2617440 | 10598331 |
| 07 | 12610685 | 2476239 | 10134446 |
| 08 | 11996095 | 2340331 | 9655764 |
| 09 | 7238747 | 1639223 | 5599524 |
| 10 | 7224214 | 1637170 | 5587044 |
| 11 | 5821936 | 1269199 | 4552737 |

**A3 · 同 token 序列不同题面的指标差异**：见 §2.3 表；G2 组内极差 2635 cycles，其余三组为 10^5–10^6 量级。
各组 `prompt_tokens` 实测为 G1: 6 / 6 / 4；G2: 7 / 7 / 7；G3: 11 / 10 / 9；G4: 10 / 10 / 7。
`STUDENT_NATIVE_CPU_COMPLETE` 的 `p3` 恒等于 `2 × (prompt_tokens + n_tokens − 1)`（12/12 成立），与 `T-A` §2.2 的行数闭合口径一致。

**A4 · 题面字符集**：12 个题面均为中文短语；其中 6 条以全角问号 `？` 结尾，1 条含 ASCII 数字（`1+1是多少？`），
UTF-8 字节长度 3–24 B。`question_sha256` 对 UTF-8 字节计算；CSV 以 UTF-8（无 BOM）写出，
用 Excel 直接双击可能显示乱码，请以脚本或明确 UTF-8 的读取方式打开。

**A5 · 无缺数据**：`parent-12.csv` 无空单元格，`console_sha256_ok` 与 `formula_recheck_ok` 两列 12/12 为 `true`。

---

## 4 本文件不含的内容（明确声明）

- 不含任何变体之间的比较性判断，不含与 baseline/stride/rne15 的对比，不含百分比，不含建议。
- G4（单题偏差幅度）与 G8（`instructions`/`ibus`/`dbus` 副作用）是否可回答，由 S4 依据本表判定；本任务只提供同口径原始计数。
- 未写 `验收结论.json`，未更新任何 HTML，未删除任何文件，未在 `8-本轮实验/**` 与 `student-mini-v1-cpu-gpu/sources/**` 产生任何字节改动。

---

## 5 复现

    python 7-审计与验收/T11-20261121/S1/T-D/tools/collect_parent12.py

脚本只读上述封存件，输出 `parent-12.csv` / `questions/` / `console-lines/` / `raw/`，末尾打印自检行：
`cases=12 sealed_variants=4 all_ok=True` … `SELF_CHECK_FAILS: none`（退出码 0 表示自检全过）。
