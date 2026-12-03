# S3-B · 受控对照方法 pair-equal-size-v4（k=3）

    task_id: S3-B   round: 0   k: 3   T: 46228   status: frozen
    work_root: D:\RouteB-work\T11-20261121-S3（全部构建/运行在交付树外）
    Vsim: aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf（归档件，未重建）
    pp 分母 X0 = 7,184,546（profile §2.2，唯一分母）

## ① 六步法执行记录

**S1 链路**：`chain/software`（S2 归档的 litex/int/bios 对象）+ `course/` 树整目录复制到 `build/<bid>/`；`S3_REBUILD_OURS=1` 只重建 `student_mini_native_nano.o` 与 `operator_scalar.o`，其余对象复用 → 复现 Q2 link set。

**S2 裸建（E6：先建全部成员，再取 T）**

| 成员 | build | bare_rom_bytes | bios sha256(前12) | rom init sha256(前12) |
|---|---|---:|---|---|
| C | C0 | 45996 | 026855f44d76 | 0deae0f18130 |
| A | A0 | 46132 | 125210f59af1 | 0ffa4842ef09 |

**S3 定 T**：`T = max(45,996, 46,132) + 96 = 46228`；46228 % 4 == 0 → **调整 0 次**。

    comp(C) = T - 45,996 = 232 B     (>=0, %4==0)
    comp(A) = T - 46,132 = 96 B      (>=0, %4==0)
    差分 = comp(C) - comp(A) = 136 B = 34 words，落在尺寸变了的那个函数体内首行

**S4 填充**：`K = 96 B = .rept 24 × .word 0x00000013` 写在锚点函数体首行，两侧同位同量；
差分 136 B 写在 `mini_native_scalar_expert` 首行（A 侧就是它变大：`nm -S` 548 B → 684 B，+136 B；
`nm -n` 的第一个地址分歧点是它之后的 `mini_native_scalar_attention.part.0`：C 13,052 / A 13,188，+136）。

| 上下文 | K 放在 | 调用次数（填充执行量） | C 侧填充 | A 侧填充 |
|---|---|---:|---|---|
| c=matmul | matmul 首行 | 26 | 232 B（K 96 + expert 136） | 96 B（K 96） |
| c=norm | norm 首行 | 31 | 232 B（K 96 + expert 136） | 96 B（K 96） |
| c=rope | rope 首行 | 26 | 232 B（K 96 + expert 136） | 96 B（K 96） |

**S5 三项验证**

| c | rom_bytes C/A | init sha 不同 | pin_common（公共 .text 符号地址） | bit-exact digest | count/p1/p2/p3 |
|---|---|---|---|---|---|
| matmul | 46228 / 46228 | 是 | 132 个公共符号，0 处不等（size 也全等） | 1b815094d7fc…c868e7d8 | 5/1/4/26 |
| norm | 46228 / 46228 | 是 | 132 个公共符号，0 处不等（size 也全等） | 1b815094d7fc…c868e7d8 | 5/1/4/26 |
| rope | 46228 / 46228 | 是 | 132 个公共符号，0 处不等（size 也全等） | 1b815094d7fc…c868e7d8 | 5/1/4/26 |

排除集：**空**（`sym_excluded = none`）。本包与 S2 的差别：v3 里 matmul 是唯一变大点、补偿在 C 侧；
本包 A 侧变大点在 expert，把 136 B 补进 C 的 expert 首行后 expert 的 size 也恰好相等（684 = 684），
因此 134 个 .text 符号里 132 个公共符号（含 `mini_native_scalar_expert`）地址与尺寸全部一致，无需排除任何符号。

**S6 串行运行**：6 次（3 上下文 × 2 成员），每次 `pgrep -x -c Vsim` 前/后落盘，全部 0/0；
`./Vsim < /dev/null`，cap 90 s（`CPU_COMPLETE count=5` 出现后 1.5 s 收尾，不等 litex> 提示符超时）。

## ② 逐对出数（F1/F2/F3）

pp(x) = 100·(x − 7,184,546)/7,184,546 ；Δ_gain(c) = pp(C_c) − pp(A_c) ；r_op3(c) = 1 − op3(A_c)/op3(C_c)

| c | session(C) | pp(C) | session(A) | pp(A) | **Δ_gain** | op3(C) | op3(A) | r_op3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| matmul | 7260890 | +1.0626 | 6926184 | -3.5961 | **+4.6587** | 1251789 | 917295 | 0.2672 |
| norm | 7258594 | +1.0307 | 6923929 | -3.6275 | **+4.6581** | 1251775 | 917252 | 0.2672 |
| rope | 7199064 | +0.2021 | 6864470 | -4.4551 | **+4.6571** | 1251763 | 917284 | 0.2672 |

    median Δ_gain = +4.6581 pp     spread = 0.0016 pp     sigma_th = max(0.0066, spread) = 0.0066 pp
    median r_op3   = 0.2672          spread = 0.000033
    adjusted       = median − pp(known_offset) = +4.6581 − 0.0630 = **+4.5952 pp**

**已知偏移（known_offset）**：C 侧补偿 232 B = 58 words，落在每次 P3 调用都必经的 expert 首行 → 58 × 26 = **1,508 条**；
按 3 cycles/instr 折算 4,524 cycles = **0.0630 pp**。K=96 B 两侧同有（各 24 words × 26 = 624 条），严格差分只有 34 words × 26 = 884 条；
本包按任务书取 C 侧全量 1,508 条（更保守，扣得更多），差值 0.026 pp 记在 results.json 的 `known_offset.strict_differential`。

## ③ 与 S2 的口径衔接（F3 的分子到底是什么）

    F3 的 Δ_gain 是「相对基线 X0 的累计 session 降幅」，不是「相对控制组的增量」。
    累计（受控链接） = 4.5235（S2 冻结的 combo 受控值） + adjusted = **+9.1187 pp**
    绝对水位（不可采信，S2 F2 已证跨布局 ±2.12 pp） = +3.6275 pp
    模型（profile §2.2：Δ = 4.5235 + 16.146·r） = +8.8379 pp

## ④ 失败配方与偏差记录

1. r0 配方（独立 used/noinline 填充函数）：**作废**（S2/A 已证 `-Os` 把填充函数排到 .text 末尾，C1 与 C3 产物逐位相同）。本包直接用 v3 的「写进函数体首行」。
2. S2 的 C4 需要 96→88 B 调整一次；本包 3 个上下文首次即命中 T = 46,228，**0 次调整**。
3. k 取 3 而非 S2 的 5：F2/F3 只需 k>=3 的中位数 + spread；剩余预算花在逐段指令探针（mechanism.md），不重复同一实验。
4. T 按 E6：先裸建 C 与 A（45,996 / 46,132），再 T = max + 96；没有一次「差不多大」。
5. 探针 build（V5P，46,212 B）只用于机制分摊，其 cycles/指令总量不进任何交付数（布局不同，同 S3-A 的 C3P 处置）。

## ⑤ 声明

本包不改候选源码（`candidate/touched_files = []`）；6 个 build 全部 bit-exact（digest `1b815094…c868e7d8`，`count=5 p1=1 p2=4 p3=26`）；
所有数值来自 6 份真实 console（`B/runs/<bid>/console.log`），无一处插值或沿用。

