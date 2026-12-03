# candidate/notes.md · s13c1 候选

## 1 改了什么

单文件 `course/software/student_mini_native_nano.c`，4 个互不依赖的 hunk（见 `src/candidate/candidate.diff`，91 行）：

| hunk | 位置（父版行） | 改动 |
|---|---|---|
| M1 | 236/237 | KV 与 index_cache 全量重量化 → 峰值不变时只量化本步新增行；峰值改变时回退全量（同式同序）；静态状态在 `start==0` 复位，峰值存原始峰值 |
| M2 | 249/251 | router 直接复用 expert 那次 `quantize(normalized[row],16,activation)` 的结果，改走 `matmul_q` |
| M3 | 262 | logits 已是 bf16 可表示值，删掉第二次 `course_bf16_rne_bits`，改为 `memcpy` 取高 16 位 |
| M4 | 91 | norm 的 `(float)weight[id][j]*scale[id]` 按具名 id（FINAL/ATTN/MOE）建 3×16 常量表，其它 id 走原式兜底 |

## 2 为什么位一致

见 `C/summary.md` §3 的四条复核（M1 的「峰值单调 ⇒ scale 不变 ⇒ 旧 int8 不变」是必查项，含探针实证：全量路径 1 次、增量路径 3 次）。**没有删除任何 hunk**：4 条复核全部成立，且两题 digest 与封存锚点逐字相同。

## 3 预期收益（推算，不是结果）

profile §3 的推算是 q06 省 1.16M–2.39M、q02 省 143k–286k。**实测 Δ 高于推算上沿**（q06 3,966,619 / q02 571,056），因为 M1 之外 M2/M3/M4 与 `ibus` 的连带减少没有进推算。实测值才是结果，见 `C/summary.md`。

## 4 已知风险

1. **δ_layout 地板为 0**（planner 裁定本包不修，由结构证据 + 下一包消融替代）只证明了重编无噪声，**没有**为「.text 不同的两个变体」给噪声地板（`bios.bin` 46,332 → 47,004 B）。若后续要更强的因果结论，需要等长变体配对（plan §1 的 s13c3）。
2. M1 的增量路径假设「旧行不再被写」。这一条由父版 227/228/229 行的写法保证；**若将来有别的 step 回改旧行，M1 会静默失效**（不会报错，只会算错），必须在改动 attention 缓存布局时同步维护。
3. M1/M4 用了函数内 `static`：同一进程内多模型/多线程会串味。本题「每进程一题、单模型」成立；若将来改成多会话同进程，必须先改。
4. M3 依赖 `course_bf16_rne_bits` 在 lower==0 时恒等；本平台的 `course_promotion_bf16_rne_bits`（`platform_numeric_runtime.h:73`）确无 NaN/Inf 特判，但换平台时要重核。
5. q06 `ops2` +20,757 **不是口径迁移**：`ops` 段只包 attention（`ops1`/`ops2`）与 expert（`ops3`），router 不在任何 op 段内（见 `C/summary.md` §5 的更正）。三段 op 同源同数据却全部变动且符号不一致 ⇒ 执行上下文/落位敏感的二阶噪声；`ops*` 不得当作工作量证据，收益只用 session/TTFT/decode 与 insn/ibus/dbus。

## 5 构建与运行

- 源 SHA256：`8054299774836b01e247a03e80a81ce82c21436d35414147cfc6890444ad1d7a`（12,413 → 16,141 B，见 manifest 的 source_bytes）
- `bios.bin`：`c47a4cf5d36f5c1f17d4ea4f0718f7d5ff390ec572d93ec14b9c430dfd3352a0`（47,004 B）
- `bios.elf`：`ebc7c05fd86595e70ccfe4ce1a8335ee5999294606df3695a00c29165442a472`（382,784 B）
- 运行：`bash relay-runs/20261127T235600Z-s13-cpu-r2/tools/run_s13.sh <E>/pkg CAND 02,06 <E>/C/runs/CAND`
