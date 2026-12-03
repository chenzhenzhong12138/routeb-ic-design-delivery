# 任务书 · S1-T-B（落位噪声底 σ_layout）

    task_id: S1-T-B
    batch_id: null
    round: 0
    role: implementer（全新上下文，禁止 fork）
    workroot: D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付
    预算: 30 tool_calls / 45 min
    前置: S1-T-A 的 `CONCLUSION` 不是"需重算"

## 1. 背景

`rne15` 只改了两个除法常量，却让**未改动**的残差多出 `+226,520 cycles（+4.29%）`。这说明"代码落位"
是一个量级 3% 的自由变量，正在污染所有单变量结论。S1 要做的**不是搜索，是测噪声底**：
造 10 个语义等价、只有落位不同的变体 + 1 个 V0，各跑一次，算 session_cycles 的散布 `σ_layout`。

判决口径（`ROUTE.md §4`，不许改）：`σ_pp < 0.5` → 布局不是杠杆；`0.5–2.0` → 需协变量；`>2.0` → 历史结论需重测。

## 2. 输入路径（只读）

| 用途 | 路径 |
|---|---|
| C 源（未改动，V0 的输入） | `student-mini-v1-cpu-gpu/sources/software/student_mini_native_nano.c` |
| BIOS 构建入口 | `student-mini-v1-cpu-gpu/sources/integration/litex/native_nano_bios/Makefile` |
| 已生成的构建头（复制走） | `8-本轮实验/nano-fixedrom-baseline-1794284177187099883/soc/software/include/generated/` |
| 归档 Vsim | `8-本轮实验/nano-fixedrom-baseline-1794284177187099883/soc/gateware/obj_dir/Vsim` |
| `.init` 与 `sim_config.js` | 同目录 `soc/gateware/*.init`、`soc/gateware/sim_config.js` |
| 启动必需的 modules | `8-本轮实验/NanoCPU可搬移运行包-20261109/clean-runtime/00/modules/` |
| 封存 baseline console（V0 锚点） | 同 baseline 目录（`runner.log`/`console.log`，主控已跑通并留档） |
| 判据全文 | `S1/_relay/plan.md` §2.1 `bit-exact-v1`、§2.2 `layout-equivalent-v1`、§2.3 σ 公式 |
| 环境事实 | `S1/_relay/env-facts.md` |

## 3. 允许改什么

- 只允许新增到 `S1/T-B/`（交付物）与 `S1/work/{build,runs}/<variant>/`（构建与运行目录）。
- 只允许在 `S1/work/build/<variant>/student_mini_native_nano.c`（**副本**）上做落位类改动。
- 允许新增脚本：`S1/T-B/tools/{gen_init.py, norm_console.py, check_layout.py, run_one.sh}`。

## 4. 步骤（≤5）

**S1 搭链 → V0**：复制源码 + Makefile + `include/generated/`；设 `COURSE_ROOT`、`SOC_DIRECTORY`、
`COURSE_NATIVE_IMAGE_DIR`；用 `riscv64-unknown-elf-gcc` 13.2.0 重建**未改动**源码 → `bios.elf`/`bios.bin`；
写 `gen_init.py` 把 `bios.bin` 转 `sim_rom.init`（每行 8 位 hex、小端字序、11,505 行 ± 增量）。
编译口径必须是 `-ffp-contract=off -fno-fast-math`，其余 flags 从 `variables.mak` 取，**不得改 `-O` 等级**。

**S2 跑 V0 过 F2**：`S1/work/runs/V0/` 放 `Vsim` + `modules/` + `sim_config.js` + 新 `.init`；
`timeout 300 ./Vsim > console.log 2>&1`；用 `norm_console.py` 生成 `console.norm` 与 digest；
**必须与封存 baseline console 的 digest 相等**。不等 → 依次查：`.init` 行数/字序、`ptq.npz` SHA、
`modules/` 是否复制、是否误用 5.020 Vsim；仍不等 → 停下写 `BLOCKED`（不得强行进入下一步）。

**S3 造 10 变体**：按 `plan.md §3 S1-T-B` 的 V1–V10 配方逐条实现。每个变体：
- 过 L1（hunk 归类 W1–W4，`check_layout.py` 校验函数指纹多重集相等）；
- 构建后过 L2（`objdump -d --no-show-raw-insn` 归一化多重集相等，剔除 nop）；
- 检查 `bios.bin ≤ 131,072 B`（E6），超了作废 `ROM_OVERFLOW`；
- 记 `nop_words`、`rom_bytes`、五个 SHA。

**S4 串行运行 + 逐位闸门**：逐个跑（先 `pgrep -c Vsim` 必须为 0，`timeout 300`），
每个变体与 V0 比 `bit-exact-v1`；不等 → `status=VOID` 并取 `diff` 第一处分歧写入 `voided.csv`。
**作废变体的 session_cycles 绝不进入 σ。**

**S5 算 σ 并落档**：按 `plan.md §2.3` 的公式算 `μ / σ_cycles / σ_rel / σ_pp`，`n_eff`；
给三档判定句；`σ_pp > 2.0` 时追加 `S1/T-B/affected-conclusions.md`（列出 stride / rne15 / stride_rne15 / 交互项
四条历史结论，每条给"是否需重测"与"重测最小运行数 = 2 布局副本 × 2 算术版本 = 4 次"）。

## 5. 输出（列名/键名不得改）

### `S1/T-B/results.csv`

    variant_id,kind,source_sha256,elf_sha256,bios_bin_sha256,sim_rom_init_sha256,Vsim_sha256,build_cmd_sha256,layout_class,nop_words,rom_bytes,bit_exact,digest_sha256,session_cycles,ttft_cycles,decode_x100,op1_cycles,op2_cycles,op3_cycles,delta_vs_V0_pp,status,void_reason

- 11 行（V0 + V1..V10），`kind` ∈ `{reference, layout}`；V0 的 `delta_vs_V0_pp=0`。
- `bit_exact` ∈ `{true,false}`；`status` ∈ `{OK,VOID}`；`decode_x100 = round(decode×100)`。
- 取不到的字段写 `n/a`，**不写 0**。
- `delta_vs_V0_pp = 100·(session_i − session_V0)/session_V0`，保留 4 位小数。

### `S1/T-B/voided.csv`

    variant_id,first_divergent_step,expected,got,reason

### `S1/T-B/noise-floor.md`

必须含：样本表（哪些变体入选、`n_eff`）、σ 的代入算式（把数字写进公式，不许只写符号）、
`σ_rel` 与 `σ_pp` 两个值、极差 `R_pp`（描述性）、**三档判定句**（照抄档位原文 + 结论）、
TTFT/decode 的同法伴随结果（描述性，不参与判定）。

### `S1/T-B/gates/<variant_id>/{console.norm,digest.txt}`

## 6. 完成判据

- [ ] 11 个变体都有运行目录与 console（作废的也要有，只是不进 σ）。
- [ ] `results.csv` 11 行、表头逐字一致、无空列。
- [ ] V0 的 `bit_exact` 为 `true` 且 digest 与封存 baseline 相等（F2）。
- [ ] `n_eff ≥ 5`；否则写 `σ=INSUFFICIENT` 并回 `BLOCKED`（不落三档判定）。
- [ ] `noise-floor.md` 有三档判定句，且判定与 `σ_pp` 数值自洽（0.5/2.0 为严格边界）。
- [ ] E2：每变体 5 个 SHA 齐全。

## 7. 禁止事项

- 不许改任何 `.sv`/`.v`；不许用 verilator 5.020 重建 Vsim（会换仿真器身份，全盘作废）。
- 不许改任何算术、常量值、运算顺序、循环边界；不许动 `-O` 等级、`-ffp-contract`、`-fno-fast-math`。
- 不许为了让变体"过关"而修改 `norm_console.py` 的归一化规则（规则在 `plan.md §2.1`，改规则 = 改判据 = 退化）。
  唯一例外：`FORMAT_ANOMALY`（字段宽度异常）可修脚本，但必须在 `noise-floor.md` 记一笔。
- 不许用 `&`/`xargs -P` 并行跑两个 Vsim。
- 不许把封存 2×2 的 rne15/stride 差（+226,520 / −153,492）当 σ 用（n=1，不是散布）。
- 不许把"同一镜像重启 3 次"的重复性当 σ_layout（那是 `σ_run`，只能作下界单独命名）。

## 硬约束（与本任务书同等效力，逐条生效）

1. 禁止改 `.sv` / `.v`；禁止 synth / place / route / STA。
2. 禁止改 `student-mini-v1-cpu-gpu/sources/**` 与 `8-本轮实验/**` —— **只读**。要改先 `cp` 到 `S1/work/` 的副本。
3. **禁止用 WSL 里的 verilator 5.020 重建 Vsim**。一律复用归档 Vsim（SHA `aab301bb…`）。
4. 禁止重跑/重封存已有证据；禁止写 `验收结论.json`；禁止更新任何 HTML。
5. 同一时刻只允许一个 `Vsim`：每次运行前 `pgrep -c Vsim` 必须为 0，运行中最多 1。禁止 `&` / `xargs -P`。
6. 禁止批量删除；删除仅限 `__pycache__`。
7. **没有真实 Vsim console 输出就不许填任何 cycles 数值**：取不到写 `n/a` 或 `BLOCKED`，不许插值、不许沿用、不许"约等于"。
8. 只用 `write` 写文件；交付路径不得改名。工具调用上限 30 次，墙钟 45 min。
9. 任务依赖：S1-T-A 结论非'需重算'。依赖未满足时停手并回 `BLOCKED`，不得自行补做上游任务。
