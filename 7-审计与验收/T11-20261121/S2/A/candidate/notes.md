# notes · S2-T-A（round 1）

## 改了什么
- 只改副本：D:\RouteB-work\T11-20261121-S2\build\<bid>\course\software\student_mini_native_nano.c
- 基线/stride 源码逐字复制（SHA 3d45d0a4… / 1b604eaf…），只在**既有被调用函数的第一条语句前**插入 volatile asm 填充块。
- 未改 .sv/.v；未重建 Vsim；未写 8-本轮实验/** 与 student-mini-v1-cpu-gpu/**；r0 产物只移动未删除。

## 相对 r0 的两处修正
1. 运行目录：整目录复制 soc/gateware（含 sim_sram.init / sim_mem*.init）+ 单独拷 Vsim + modules/，并 < /dev/null 运行。
   r0 只放 sim_rom.init → status=-1 → 卡 litex> → timeout。这是 r0 零 console 的唯一原因。
2. 填充定位：独立 used 函数会被 -Os 排到 .text 末尾（r0 的 C1 与 C3 逐位相同即证）；改为写进函数体首行后，
   5 对的 symvec 全部 0 处不等。

## del 怎么补的
del = +24 B 落在 matmul 内部，故把 24 B（6 words）补进**基线侧**的 matmul，使下游符号与 stride 侧对齐；
两侧再各加同位置同数量的 K=96 B。实测 10 个 build 全部 46140 B。（任务书原文把补偿写在 A 侧，与 T=46140 矛盾，已按自洽读法执行并留痕。）

## 已知偏移
填充必经执行：Δinstr 的纯填充分量 = 156 条（6 words × 26 次 matmul），按 3 cycles/instr 上界 468 cycles ≈ 0.0065 pp。
实测 Δinstr = -122015（5 对完全相同），其中 -122171 是 stride 算术本身的指令数效应，不是仪器偏移，未扣除。

## 仍可能不成立的假设
1. 「配对差只含算术效应」：实际上 padding 位置改变了执行指令数与取指足迹（C 族 instructions 3,988,335~3,990,928，
   ibus 2,665,760~2,896,832），所以 Δ_pair 里仍混有少量布局副作用；实测 Δ_pair 跨 0.0066 pp，说明这部分很小但非零。
2. 「3 cycles/instr」只是上界模型，未单独标定。
3. C4 的 K 用了 88 B 而非 96 B（为命中 46140），与其他四个上下文的 K 不同；对 F2 的影响未单独量化。
4. F2 用 5 个上下文的位置分布有偏（matmul/norm/rope/generate/expert 都是"高频-低频"混合），不代表全布局空间。
