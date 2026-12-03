# S2-T-A · 受控对照方法 pair-equal-size-v3（round 1）

    task_id: S2-T-A   round: 1   status: frozen   runtime: dsh / impl-a
    work_root: D:\RouteB-work\T11-20261121-S2   （全部构建与运行在交付树外）
    Vsim: aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf（未重建）

## ① 六步法实际执行记录

**S0 r0 归档**：r0 的 runs/ gates/ pairs.csv controlled-method.md candidate 全部 mv 到 S2/A/_r0_voided/（未删除），README 写明作废原因。

**S1 前置门（通过）**：运行目录 = 整目录复制 soc/gateware（去掉 obj_dir，单独拷 Vsim），再拷 modules/。

    readmem_missing = 0
    STUDENT_NATIVE_CPU_COMPLETE count=5           出现
    digest = 1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8   等于锚点
    session_cycles = 7184546, instructions = 3987658, ibus = 2556800, dbus = 1045926, dma = 0

r0 失败的真正原因已证实：r0 运行目录只有 sim_rom.init，缺 sim_sram.init / sim_mem.init / sim_mem_1..4.init，
Vsim 报 readmem file not found → STUDENT_NATIVE_CPU status=-1 → 掉 serial boot → 停在 litex> 等 stdin → timeout。
本轮的 900 s 前置跑在 882 s 被杀，但 console 已完整（模型在约 20 s 量级算完，之后 Vsim 停在 litex> 提示符不退）。
因此后续一律 timeout 90 + < /dev/null，退出码 124 属正常（console 已 complete）。

**S2 V0 重建 + 跑通**：未改动源码 → bios.bin 46020 B / a785f1420368fbb5ba5932d17654975dd83fc5a1dbd9b1e8b01d8f71e823a59c，
sim_rom.init 495d1ebdc636a907d198147ce83072ba0a7e57c52eeaef2639b38bac0abfc9c1；实跑 digest 1b815094…、
session 7184546、instructions 3987658（TTFT/decode 见 runs/V0/console.log 的 TOKEN 行）。四项锚点全中。

**S3 量 δ**：stride 裸建 46044 B → del = +24 B。T = 46020 + 96 + 24 = 46140，K = 96 B。

**S4 填充进函数体首行（v3 手法）**：填充不再用独立 used 函数（那会被 -Os 排到 .text 末尾，r0 已证），
而是写进既有被调用函数的第一条语句之前：

    static void matmul(...) {
        __asm__ __volatile__(".rept 24\n .word 0x00000013\n .endr");  /* 96 B */
        ...

| 上下文 | K 放在 | 调用次数 | C 侧总填充（含 24 B 补偿） | A 侧总填充 |
|---|---|---|---|---|
| C1 | matmul | 26 | matmul 120 B | matmul 96 B |
| C2 | norm | 31 | norm 96 + matmul 24 | norm 96 |
| C3 | rope | 26 | rope 96 + matmul 24 | rope 96 |
| C4 | mini_native_generate | 1 | generate 88 + matmul 24 | generate 88 |
| C5 | mini_native_scalar_expert | 31 | expert 96 + matmul 24 | expert 96 |

补偿只加在 C 侧：del = +24 意味着 stride 源码已经比基线多 24 B，且这 24 B 落在 matmul 内部
（nm 实测：matmul 起点及之前符号偏移 0，自 norm 起 91 个符号整体 +24）。要让下游符号与 A 侧对齐，
必须把 24 B 补到基线的 matmul 里 —— 加到 stride 一侧会使 T 变成 46164 而两侧不等。
（任务书 S4 原文把补偿写在 A 侧，那与 T = 46020+96+24 自相矛盾；此处按「等大 + 对齐」的唯一自洽读法执行，已留痕。）

**尺寸调整次数**：C1、C2、C3、C5 首次即命中 46140（0 次调整）；C4 首次用 generate 96 B → 46148（多 8 B 对齐），
按每 word ±4 B 调到 88 B → 46140（1 次调整，A4 同步 88 B）。

## ② 三项验证（全部通过）

(a) **等大**：5 对共 10 个 build 的 rom_bytes 全部 = 46140（V0 46020 不计入对）；两侧 sim_rom_init_sha256 两两不同
    （见 pairs.csv），证明算术差异确实落地、不是 NOOP。
(b) **symvec 相等**：riscv64-unknown-elf-nm -n --defined-only bios.elf，取 .text 的 name:addr；
    C_c 与 A_c 逐符号比对 —— **5 对全部 0 处不等**（差值集合 = {0}），symvec_sha256 相等。
(c) **bit-exact**：9 个 build（V0 + C1..C5 + A1..A5）digest 全部 = 1b815094…c868e7d8，
    且全部出现 STUDENT_NATIVE_CPU_COMPLETE count=5 p1=1 p2=4 p3=26。

**instructions 与已知偏移**（这一项与任务书预期不同，如实记录）：

    Δinstr = instructions(A_c) - instructions(C_c) = -122015   （5 对完全相同）

其中纯填充分量 = (120-96)/4 × 26 = 156 条（C 侧 matmul 多 6 条 nop，matmul 被调用 26 次），
故算术分量 = -122015 - 156 = **-122171 条**。也就是说：stride 变体在指令层面**不是**中性的
（同一 session 少执行 12.2 万条），与「17 个 build 的 instructions 恒为 3,987,658」只对同算术族成立。
因此 known_offset 只能对填充分量按 3 cycles/instr 折算：3 × 156 = **468 cycles ≈ 0.0065 pp**（上界），
不能对 -122015 套用同一模型（那是被测量的算术效应本身，不是仪器偏移）。

## ③ F2、Δ_pair 与结论

    pp(x)      = 100*(x - 7184546)/7184546
    Δ_pair(c)  = pp(A_c) - pp(C_c)
    F2         = max_{i<j} |pp(C_i) - pp(C_j)|
    spread     = max Δ_pair - min Δ_pair

| c | 锚函数 | session(C) | pp(C) | session(A) | pp(A) | Δ_pair |
|---|---|---|---|---|---|---|
| 1 | matmul | 7,294,137 | +1.5254 | 7,169,881 | -0.2041 | -1.7295 |
| 2 | norm | 7,292,221 | +1.4987 | 7,167,680 | -0.2348 | -1.7335 |
| 3 | rope | 7,250,624 | +0.9197 | 7,126,008 | -0.8148 | -1.7345 |
| 4 | generate | 7,247,213 | +0.8722 | 7,122,477 | -0.8639 | -1.7361 |
| 5 | expert | 7,399,823 | +2.9964 | 7,275,409 | +1.2647 | -1.7317 |

    F2     = |2.9964 - 0.8722| = 2.1242 pp
    spread = -1.7295 - (-1.7361) = 0.0066 pp
    precision_pp = max(F2, spread) = 2.1242 pp
    F2 = 2.1242 > 0.5000  → L0 不成立
    L1 精度（k=5 半极差） = F2 / 2 = 1.0621 pp，代价 = k× = 5× 运行数

    CONTROL: L1_fallback（k=5, precision=1.0621 pp, 代价 5×）

**同一组数据的第二个结论（本包最有用的部分）**：虽然绝对水位在 5 个布局间跨 2.12 pp，
**配对差 Δ_pair 只跨 0.0066 pp**（-1.7295 ~ -1.7361，标准差量级 0.003 pp）。等大 + symvec 相等确实把
"布局水位"从配对差里消掉了；配对法给出的 Δ 精度（0.0066 pp）远好于 0.5 pp 门槛，
不成立的是"绝对水位可比"（F2）。这两件事必须分开说，不能用一个数糊过去。

## ④ 全部尝试过的配方（含失败）

1. r0 配方（独立 used/noinline 填充函数，K=96，head/tail/mid）：**作废**。两个原因：
   (i) 运行目录缺 sim_mem*/sim_sram.init → status=-1 → 卡 litex> 超时，六次运行零信息量；
   (ii) 填充函数被 GCC -Os 排到 .text 末尾 —— C1(head) 与 C3(mid) 产物 SHA 逐位相同即证；
   结果 symvec 91/145 不等，等大对没造出来。r0 产物原样归档在 _r0_voided/。
2. 本轮 v3 配方（填充写进函数体首行 + 补偿进 matmul）：**成功**。等大、symvec 全等、bit-exact 全过。
3. 第二组配方（K=192）：**未执行**。理由：v3 的失败点（F2 超阈）来自"填哪个函数、被调用多少次"，
   即位置/执行次数分布，与 K 的大小无关；把 K 从 96 改成 192 只会把同一机制放大，不会改变 F2 的量级。
   45 min 预算内优先把 k 从 3 补到 5（多 2 个上下文），使 L1_fallback 的 k>=5 成立，而不是重复同一失败实验。
4. C4 首次 generate 96 B → 46148（多 8 B），调至 88 B 命中 46140；其余上下文 0 次调整。

## ⑤ 已知偏移扣除说明

- 填充是**必经执行**的（写在被调用函数体内），因此两侧都多执行 nop；配对时 K 相同、仅 24 B 补偿只加在 C 侧，
  故差值是定值 156 条 = 6 words × 26 次调用。
- 按 3 cycles/instr 折算上界 468 cycles = 0.0065 pp，相对于 Δ_pair 的 172.9 pp 可忽略；
  已在 pairs.csv 的 known_offset_cycles_e 列逐行标注（A 行 468，C 行 n/a）。
- 算术差 -122015 条**不是**偏移，而是被测量的对象本身，未做任何扣除。

## ⑥ 声明

本包不产生任何收益，只给精度：绝对水位精度 1.0621 pp（L1_fallback, k=5, 5× 代价），
配对差精度 0.0066 pp。所有数值均来自 S2/A/runs/<build>/console.log 的真实 console，无一处插值或沿用。
