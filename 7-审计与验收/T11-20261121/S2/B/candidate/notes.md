# candidate/notes.md · S2-T-B round 2

## 改了什么

- 只在 work_root 的副本上改：build/<bid>/course/software/student_mini_native_nano.c 与
  build/<bid>/course/integration/litex/native_nano_bios/student_mini_native_session.c。
- 三个只读算术源码逐字复制，只插入不改变语义的 volatile asm（.rept n + .word 0x00000013 = nop）。
- 未改 .sv/.v；未重建 Vsim（aab301bb…f224cf）；未跑 synth/place/route/STA；未写 8-本轮实验/** 与 student-mini-v1-cpu-gpu/**。

## 8 个 build 的配方（T = 46,252）

| build | 角色 | 源 | 包装函数 attention 首行 | matmul 体内 | 上下文函数体内 | .rodata 常量 | rom_bytes |
|---|---|---|---|---|---|---|---|
| G1 | control | base | 0 | 120 | matmul 120 | 4 | 46252 |
| G2 | control | base | 0 | 24 | norm 96 | 4 | 46252 |
| G3 | control | base | 0 | 24 | rope 96 | 4 | 46252 |
| W1R | rne15 | rne15 | 160 | 120 | matmul 120 | 0 | 46252 |
| W2R | rne15 | rne15 | 160 | 24 | norm 96 | 0 | 46252 |
| W1K | combo | combo | 160 | 96 | matmul 96 | 0 | 46252 |
| W2K | combo | combo | 160 | 0 | norm 96 | 0 | 46252 |
| W3K | combo | combo | 160 | 0 | rope 96 | 0 | 46252 |

闭合：variant = 45,972/45,996 + 160 + (K + m)；control = 46,020 + 108（attention.part.0 增长补偿）+ (K + c_m) + 4（.rodata 常量）。
两侧同为 46,252；8/8 实测等于 46,252，未触发 +4 递增重试。

## 为什么补偿放在 session 包装函数（r3 更正了 r1 的解释）

r1 曾把 r1→r2 的 1.4844 pp 跳变归因于「r1 把大段填充放在 rne15 体内、被执行几百次」。**该解释错误**：
r1 在 rne15 体内只放了 **48 B = 12 nop**（r1 manifest delta_bytes 72 = 24 + 48；r1 notes 表「rne15 体内 48」），
12 x 566 = 6,792 条，与指令账 r1(-98,960) - r2(-105,732) = **-6,772 条** 吻合到 20 条，折算仅 0.09-0.21 pp。
跳变主因是 **r1 的对照没钉住**（quantize 位移 -112 B / -136 B），与填充无关。详见 verdicts.md §3。

r2 的做法：把变体侧 160 B 补偿放到 session 包装函数 attention 的首行（0x2d88，quantize 之前最后一个符号，
每 token 调用 5 次）：40 x 5 = 200 条；控制侧 attention.part.0 补偿 108 B 由 return 前的 asm 实现，27 x 5 = 135 条。
残余执行偏移 65 条 x 3 cycles = 195 cycles = 0.0027 pp < sigma_th = 0.0066 pp。

## 4.5235 的名字（tester S2 修正）

combo 的对内取指差 Delta_ibus = -56,960 B，按 8.2506 pp/MB = -0.4700 pp；故 4.5235 是
「**代码改写贡献（少执行指令 227,747 条 + 少取指字节 56,960 B）**」，其中取指约 0.4700 pp、指令约 4.0535 pp。
UB_arith_pp = 4.5308 是这一贡献的上界。

## 已知风险 / 不做的事

- 本包不出候选、不写收据；UB 是上界不是收益。
- 填充仍在被调用函数内（包装函数 / matmul / norm / rope），会执行；已按上条量化其影响。
- 只测一个输入（V0 同一 prompt/session），不是对输入空间的证明。
- stride 用 A 的 46,140 对（cross-T，差 112 B），未重跑；可加性差 0.0033 pp。

## 复现入口

- 构建：tools/b2_one.py（控制）、tools/b2_wrap.py（变体，含 session 补丁）、tools/b2_build6.sh、tools/b2_buildw.sh
- 运行：tools/b2_run.sh（单实例，pgrep 前/后，早退于 CPU_COMPLETE count=5）
- 取数/交付：tools/b2_extract.py、tools/b2_emit1.py、tools/b2_emit2.py、tools/b2_final.py

