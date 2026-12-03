# candidate/notes.md · S2-T-B（round 1）

## 改了什么

- 只在 work_root 的副本上改：D:/RouteB-work/T11-20261121-S2/build/<bid>/course/software/student_mini_native_nano.c
- 三个只读算术源码逐字复制（SHA 见 sha-before.txt），只插入不改变语义的 volatile asm 填充（.rept n + .word 0x00000013 = nop）。
- 未改任何 .sv/.v；未重建 Vsim（SHA aab301bb…f224cf）；未跑 synth/place/route/STA；未写 8-本轮实验/** 与 student-mini-v1-cpu-gpu/**。

## 五个 build 的填充配方（T = 46,140）

| build | 算术 | 上下文锚点 | rne15 体内 | quantize 体内 | 上下文函数体内 | rom_bytes | dInstr vs control |
|---|---|---|---|---|---|---|---|
| R1 | rne15 | matmul | 48 | 4 | matmul 116 | 46140 | -98960 |
| R2 | rne15 | matmul | 48 | 4 | matmul 20 | 46140 | -98960 |
| K1 | combo | matmul | 24 | 28 | matmul 92 | 46140 | -223525 |
| K2 | combo | norm | 24 | 28 | norm 92 | 46140 | -223447 |
| K3 | combo | rope | 24 | 28 | rope 92 | 46140 | -223442 |

总填充：rne15 168 B（= 96 上下文 + 24 镜像补偿 + 48 自身尺寸差）；combo 144 B（= 96 + 24 + 24）。
与任务书的 δ 口径一致：δ(rne15) = 46,140-(45,972+96) = 72 = 24+48；δ(combo) = 46,140-(45,996+96) = 48 = 24+24。
52 B 放在 matmul 起点之前（rne15 48 + quantize 4；combo 24 + 28），使 matmul 起点与对照全等。

## 为什么这样放（以及为什么不可能完全钉住）

见 verdicts.md §2 的代数：quantize 要求 p1=160，matmul 要求 p1+p2=52 -> p2=-108。这不是搜索没做好，是 T=46,140 下的结构不可能。
完全钉住需要 T >= 46,228（rne15）/ 46,252（combo）。本包按任务书锁 T=46,140，故如实登记 pin_common-v1 = fail。

## 预期收益 / 已知风险

- 本包不产出收益、不出候选、不写收据；所有 Delta 是测量量，不是承诺。
- 风险 1（已确认）：quantize 位移 -112/-136 B 是配对内的系统项，上下文 spread 捕获不到；UB 因此附带条件（algebra.md H1）。
- 风险 2：v3 手法把填充放在被调用函数体内（matmul/norm/rope/quantize），这些 nop 会真的被执行，故 dInstr 含填充分量：
  例 R1：matmul 体内 116 B = 29 nop × 26 次调用 = 754 条；quantize 体内 4 B = 1 nop × 142 次 = 142 条。
  这与 S2/A 的 known_offset_e = 3×(120-96)/4×26 = 468 cycles 同源；本次未逐项折算 known_offset（runs 里没有 call 计数探针）。
- 风险 3：本包只测一个输入（V0 同一 prompt/session），不是对输入空间的证明。

## 复现入口

- 构建：tools/b_build.py、tools/b_k3.py（重用 S2/A 的 tools/stage1.py 链条，未重搭）
- 运行：tools/b_run.sh（单实例；pgrep 前/后各一行；早退于 CPU_COMPLETE count=5）
- 取数：tools/b_extract.py；交付：tools/b_emit1.py、tools/b_emit2.py、tools/b_manifest.py

