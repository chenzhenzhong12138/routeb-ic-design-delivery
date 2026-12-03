# S1-T-D · candidate notes（采集包，不含代码改动）

    task_id:  S1-T-D
    role:     implementer
    status:   FROZEN
    date:     2026-11-21

## 1 本次产出是什么

父版 `stride_rne15`（`candidate_sha256 b3ccf5cb…8225b`）在 12 道冻结题上的**逐题台账**：
token 序列、三指标、原始 decode 区间、三个算子周期、四个目标侧 logical counter（`instructions`/`ibus_bytes`/`dbus_bytes`/`dma_bytes`），
外加三项独立复算校验（公式 / console 完整性 / 横切一致性）。

## 2 改了什么

**没有改动任何被测量的对象。** 本任务 `touched_files = []`：

- 未改 `.sv` / `.v`，未跑 synth / place / route / STA；
- 未改 `8-本轮实验/**` 与 `student-mini-v1-cpu-gpu/sources/**` 的任何字节（只读打开）；
- 未新增/覆写任何 `.init`；未重跑、未重封存任何证据；
- 唯一新增的是 `S1/T-D/` 下的采集脚本与交付物（CSV / MD / JSON / 逐题题面与 console 行）。

## 3 为什么这样取数

- 12 个封存目录里**没有** `.init`，因此这 12 题不可重跑；若强行重跑只会得到不同的输入，破坏"同输入"前提。
  故采用"从封存证据采集 + 独立复算"的路径，符合"不重跑或重封存已有证据"。
- 12 份 `case-status.json` 的 `runs[0]` 已含全部所需量，且与同目录 `console.log` 可逐项互证（token 行 / OPERATOR 行 / CPU 行）。
- 每个数字都有两处独立来源（`case-status.json` 与 `console.log`），另有第三处（总账 `status.json.records[i]`）。
  三者一致才写入 CSV；任一不一致会写 `DERIVED_PENDING`/`MISSING` 并说明 —— 本次实际**没有**出现不一致。

## 4 用途（不构成判断）

本包只提供"与父版同口径的逐题原始计数"，供 S4 自行判定 G4 / G8 能否回答。
本包不含任何变体之间的比较性表述，不含与 baseline / stride / rne15 的对照，不含百分比，不含建议。

## 5 已知风险与需要下游注意的点

1. **`session_cycles` 不是 `ttft + Σdecode_intervals`**：恒差 228 cycles（封存变体 229/229/228/228），
   即最后一次 `step_complete` 之后到 `session` 快照之间的尾巴。引用时不要用 `ttft + Σdi` 反推 session。
2. **同 token 序列 ≠ 同指标**：4 组（00–02 / 03–05 / 06–08 / 09–11）补全序列逐位相同，但 11 项指标中仅 `dma_bytes`（恒 0）相同。
   组内 `prompt_tokens` 并不相同（如 G3 为 11/10/9），本包只登记数值，成因不在本任务范围。
3. **`dma_bytes = 0` 是封存值**，不是缺数据占位；其余列无 `n/a`。
4. **CSV 为 UTF-8（无 BOM）**，题面含中文；Excel 直接双击可能乱码，请按 UTF-8 读取。
5. 12 题全部 `console_sha256_ok = true`、`formula_recheck_ok = true`；若 S4 需要复核，
   重跑 `tools/collect_parent12.py` 会打印同样的自检行（输出确定性一致）。
