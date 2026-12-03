# C/summary.md · q02/q06 三臂对照（父版 M0 / CTRL / 候选 CAND）

测量协议：上一轮冻结的 `run_s13.sh` 原样复制到 `relay-runs/20261127T235600Z-s13-cpu-r2/tools/run_s13.sh`（sha256 `9ca134e2d9d9e979759f7a3c4740c511f63ef4401ee8ae9026ca3c22e36cc43d`，与本轮未改前逐字节相同），**断言未放宽**。
仿真器 `bin/Vsim`，Linux ELF64，WSL Ubuntu-24.04，串行，每次运行前后 `pgrep -x -c Vsim` 均为 0（原始记录在每题目录 `pgrep_before.txt`/`pgrep_after.txt`）。
原始值见 `C/per-question.csv`（三臂 × 两题 × 10 指标）与各题 `run.json`/`console.log`。

## 1 逐题原始值与同单位差值（cycles / insn / byte）

### q02（4 步，token 23,52,109,4）

| 指标 | 封存 M0 | CTRL | CAND | Δ = 封存M0 − CAND | δ_layout = 封存M0 − CTRL |
|---|---:|---:|---:|---:|---:|
| session_cycles | 3,260,783 | 3,260,783 | 2,689,727 | **571,056** | 0 |
| ttft_cycles | 1,485,680 | 1,485,680 | 1,311,054 | **174,626** | 0 |
| decode_cycles_per_token | 591,624.3333333334 | 591,624.3333333334 | 459,481.3333333333 | **132,143.0000** | 0 |
| instructions | 1,747,453 | 1,747,453 | 1,544,881 | **202,572** | 0 |
| ibus_bytes | 1,214,336 | 1,214,336 | 748,608 | **465,728** | 0 |
| dbus_bytes | 457,124 | 457,124 | 419,796 | **37,328** | 0 |
| ops1 | 81,289 | 81,289 | 78,933 | 2,356 | 0 |
| ops2 | 87,644 | 87,644 | 87,115 | 529 | 0 |
| ops3 | 520,358 | 520,358 | 495,534 | 24,824 | 0 |
| digest | `324c7cb8…f7b0` | 同 | 同 | 0 | — |

### q06（11 步，token 67,69,84,97,90,56,71,51,82,8,4）

| 指标 | 封存 M0 | CTRL | CAND | Δ = 封存M0 − CAND | δ_layout = 封存M0 − CTRL |
|---|---:|---:|---:|---:|---:|
| session_cycles | 11,951,180 | 11,951,180 | 7,984,561 | **3,966,619** | 0 |
| ttft_cycles | 3,654,347 | 3,654,347 | 3,096,707 | **557,640** | 0 |
| decode_cycles_per_token | 829,660.3 | 829,660.3 | 488,762.5 | **340,897.8** | 0 |
| instructions | 6,238,699 | 6,238,699 | 4,570,138 | **1,668,561** | 0 |
| ibus_bytes | 5,025,568 | 5,025,568 | 2,294,080 | **2,731,488** | 0 |
| dbus_bytes | 1,539,824 | 1,539,824 | 1,237,600 | **302,224** | 0 |
| ops1 | 274,597 | 274,597 | 264,941 | 9,656 | 0 |
| ops2 | 477,591 | 477,591 | 498,348 | **−20,757** | 0 |
| ops3 | 1,555,164 | 1,555,164 | 1,480,240 | 74,924 | 0 |
| digest | `88953f84…28c0` | 同 | 同 | 0 | — |

题集合计（逐题原始值求和后再相减）：session Δ = 571,056 + 3,966,619 = **4,537,675**；TTFT Δ = 732,266；insn Δ = 1,871,133。

## 2 判定（按 profile §4 判据 ①②③④）

| 判据 | 结果 |
|---|---|
| ① digest 与锚点逐字相同 | **是**，M0/CTRL/CAND 两题共 6 次运行全部命中 `C/runs/*/per-question.csv` 中的锚点；`n_token`/`n_hidden`/`n_logits` 亦相同（q02 4/64/1024，q06 11/176/2816） |
| ② \|Δ\| ≥ 10×\|δ_layout\| | δ_layout 实测 **0**，Δ(q06)=3,966,619、Δ(q02)=571,056 均满足 |
| ③ \|Δ\| 与 \|δ_layout\| 同量级 | 否（差 6 个数量级以上） |
| ④ 单题 session/TTFT/decode 回退 >5% | **无回退**：两题三项全部下降（见下表） |

**结论：两题均判「可区分」。**（这是测量判定，不是收益登记；收益由 tester 与后续认证层判定。）

### 2.1 δ_layout = 0 的含义与边界（必须与结论一起读）

CTRL 臂的 `bios.bin` 与封存 M0 **逐字节相同**（`5aa7a54d…`），因此 CTRL 在仿真里执行的指令流与 M0 完全一致，δ_layout 必然是 0。这说明：

- **可用**：证明「同一硬件身份 + 同一 make 入口 + 未改源」的重编不引入任何周期差，A/B 的编译/链接环节本身无噪声；
- **不可用**：它**不能**为「代码落位不同的两个变体」给出噪声地板。CAND 的 `.text` 确实不同（`bios.bin` 46,332 → 47,004 B），profile §4 引用的 S2「8 个等价变体极差 5.7484 pp」在地板上没有被本轮 CTRL 复现。
- 是否需要更窄的对照（例如把 CAND 的死代码填充成等长变体做配对）由 planner/tester 决定；本包只如实报 δ_layout = 0。

### 2.2 复现性

- CAND q02 在同一 `bios.bin` 上复跑一次（`C/runs/CAND-rerun`）：digest、ttft、decode、session_cycles(2,689,727)、instructions 逐项相同 → 仿真器确定。
- 三臂每题都重生 ROM（`C/runs/*/rom/bind_*.json`，含 `init_sha256`），CTRL/CAND 的 `arch_equal=false` 是**预期**（归档映像来自封存 M0 的 bios.bin）；断言只认 digest。

## 3 四条位一致复核结论（F5）

| hunk | 复核结论 | 依据 |
|---|---|---|
| **M1** KV/index 增量量化 | **成立，保留** | `cache`/`index_cache` 是 `float[32][12]`/`float[32][8]` 连续数组（header 第 33 行），`&cache[0][0]` 扁平化合法；第 227/228/229 行只写 `start+row` 行，229 只改该行 `+8..+11`，故旧行在后续 step 不再被写，全量峰值单调不减；新增行峰值 ≤ 旧峰值 ⇒ `s=clamp(peak/127)` 不变 ⇒ 旧行 int8 逐元素不变；静态状态在 `start==0` 复位（同进程多次生成不带旧峰值）；峰值变量存**原始峰值**而非 scale，避免 clamp 后不可逆。**探针实证**：q02 4 步里全量路径只走 1 次（seg=0/1 calls=1），增量路径走 3 次（seg=6/7 calls=3） |
| **M2** 复用 router 的量化输入 | **成立，保留** | 父版 249 行 `matmul(MINI_ROUTER,…14?=16,…)` 内部 `quantize(x,in=16,a)` 与 251 行 `quantize(normalized[row],16,activation)` 同输入同 n ⇒ 同一 int8 与同一 scale；`matmul_q` 的 `s=as*m->scale[id]` 与 `matmul` 的 `quantize(...)*m->scale[id]` 同乘序、同累加、同 `rounded`。**探针实证**：router 落在 `matmul_q` 段（seg=32，7 calls），原 `matmul` 段不再出现 router id |
| **M3** 去掉 logits 的第二次 bf16 | **成立，保留** | `logits[j]` 由 `matmul` 第 82 行 `rounded()` 写出，`rounded(x)=bf(course_bf16_rne_bits(x))` 且 `bf` 只取高 16 位 ⇒ 值的低 16 位尾数为 0；`course_bf16_rne_bits` 返回类型确认为 `uint16_t`（`operator_scalar.h:20`，本平台经 `platform_numeric_runtime.h:146` 映射到 `course_promotion_bf16_rne_bits`，实现见该文件 73–79 行：lower=0 时原样返回 `bits>>16`，无 NaN/Inf 特判）；`result->logits` 元素类型为 `uint16_t`（header 第 42 行），`memcpy` 取高 16 位等价于再取一次 RNE。digest 逐字相同即为端到端证据 |
| **M4** norm 权重常量表 | **成立，保留** | `Mini_TENSOR` 具名 id 确为 `MINI_FINAL_NORM=2 / MINI_ATTN_NORM=3 / MINI_MOE_NORM=4`（header 第 8 行枚举顺序），三处调用点全部命中；表槽按 id 取值，其它 id 走父版原式兜底；`(float)weight*scale` 的乘积只由 id 与模型决定，同一对操作数同一顺序 ⇒ 逐位相同（编译禁用 fast-math 与 FP 收缩，见源文件第 3 行注释与 Makefile `-ffp-contract=off -fno-fast-math`）。表是函数内 `static`，单模型单进程有效（本题每进程一题） |

**未删任何 hunk。** 4 个 hunk 互相独立，全部通过 digest 与静态复核。

## 4 副作用（按 profile §8.3 S3 只报原始值）

| 项 | q02 | q06 |
|---|---|---|
| instructions | 1,747,453 → 1,544,881（−202,572） | 6,238,699 → 4,570,138（−1,668,561） |
| ibus_bytes | 1,214,336 → 748,608（−465,728） | 5,025,568 → 2,294,080（−2,731,488） |
| dbus_bytes | 457,124 → 419,796（−37,328） | 1,539,824 → 1,237,600（−302,224） |
| 硬件身份 | 未变：`bin/Vsim` 与 `bin/M0/bios.*` 未改；0 个 `.sv`/`.v` 改动 | 同 |
| 面积/时序/功耗/能耗 | **未测**（探索层不跑 synth/STA；功耗能耗不得写 0） | 同 |

## 5 `ops*` 分段的解释（**更正 round 0 的错误说法**）

`ops` 段由固件 `op_cycles` 只累计两处：`mini_native_scalar_attention`（prefill→`ops1`、decode→`ops2`）与
`mini_native_scalar_expert`（`ops3`）。**router 的调用点在 `mini_native_generate` 内、三个回调之外，`ops` 里根本没有 router 段。**
所以 round 0 把 q06 `ops2` +20,757 说成「M2 的口径迁移」是**事实错误**，在此更正：

- 三段 op 在候选上**同源同数据却全部变动**，且**符号不一致**：q02 −2,356 / +529 / −24,824；q06 −9,656 / **+20,757** / −74,924。
- 这说明 op 段对**执行上下文（I-cache 状态、代码落位）**敏感，属二阶噪声，不是「移除了多少工作」的度量。
- 因此：① `ops*` 的差值**不得**当作「移除了多少工作」的证据，也不得据此登记收益或回退；② 收益登记只用
  session / TTFT / decode 与 instructions / ibus_bytes / dbus_bytes。
- q06 `ops2` +20,757 既**不是**候选回退，也**不是** M2 的收益；三条 op 差值的归因**不确定**
  （结构证据见 `D/attribution.md` 与 tester 的 `test/s13c1/evidence/ops-mapping.md`）。
