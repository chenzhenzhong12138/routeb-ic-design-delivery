# S2-T-A · 受控对照方法实测（pair-equal-size-v1）

    task_id: S2-T-A   round: 0   status: BLOCKED   runtime: dsh
    work_root: D:\RouteB-work\T11-20261121-S2   （全部构建/运行在此，交付树外）

## ① 五步法实际执行记录

1. 搭链：冷备完整构建树 soc/software（含各库 .a）+ 归档 include/generated/ + 课程 native_nano_bios/Makefile；
   SOC_DIRECTORY -> 安装版 litex 2024.12 的 soc（提供 bios 源与 common.mak），BUILDINC_DIRECTORY -> <build>/software/include，
   COURSE_ROOT -> <build>/course（课程源副本），COURSE_NATIVE_IMAGE_DIR -> 归档 image/。
   编译口径未改：riscv64-unknown-elf-gcc 13.2.0，-Os -march=rv32i2p0_m -mabi=ilp32 -ffp-contract=off -fno-fast-math。
2. 裸建基线 V0：bios.bin = 46020 B，SHA-256 = a785f1420368fbb5ba5932d17654975dd83fc5a1dbd9b1e8b01d8f71e823a59c（等于锚点）；
   sim_rom.init SHA-256 = 495d1ebdc636a907d198147ce83072ba0a7e57c52eeaef2639b38bac0abfc9c1（等于锚点）。链重建成功。
3. 裸建 stride（源码逐字复制，SHA 1b604eaf9d17240301c0dbe76e8343cae50147f88eb60b2e537f189dc66a8305）：
   rom_bytes = 46044，del = 46044 - 46020 = +24 B（与任务书预期一致）。
4. 符号位移定位（nm -n）：matmul 起点及之前符号偏移 0；自 norm 起 91 个符号偏移 +24。
   即 stride 的 +24 B 全部落在 matmul 内部，matmul 起点不动 —— 正是「在该点补 24 B 即可对齐后续符号」的理想结构。
5. 定 T 与六个 build：K = 96 B（24 words），补偿 24 B 置于 matmul 之后。
   C 侧 = 基线 + 96 B 上下文填充（head / tail / mid 各一）+ 24 B 补偿；A 侧 = stride + 同位置同数量 96 B。
   实测六者 rom_bytes 全部 = 46148（T = 46148；比 46020+96+24 多 8 B 的对齐余量）。

填充写法（两成员逐字相同，仅放置点不同）：

    __attribute__((used, noinline)) static void s2_pad_ctx(void) {
        __asm__ __volatile__(".rept 24\n .word 0x00000013\n .endr");
    }

## ② 三项证明（命令与输出摘要）

    make ... ; ls -l bios.bin                              -> 46148 (六个 build)
    python3 tools/gen_init.py bios.bin sim_rom.init        -> words=11537 bytes=46148
    riscv64-unknown-elf-nm -n --defined-only bios.elf | grep ' T ' | grep -v s2_pad_

(a) 等大：成立。rom_bytes(C_c) == rom_bytes(A_c) == 46148（c=1,2,3）；sim_rom_init_sha256 两两不同
    （C1/A1 = 74613422…/4a0990ad…，C2/A2 = 9bb7fec4…/744b761c…，C3/A3 = 74613422…/4a0990ad…），
    证明算术差异确实落地，不是 NOOP。
(b) symvec 相等：不成立（本包失败的直接原因）。C1 与 A1 的 145 个 .text 符号中 91 个地址不等，
    差值集合 = {-4, 0, +24}，第一处失配 norm: 14516(C) vs 14540(A)；symvec_sha256 不等（见 pairs.csv）。
(c) bit-exact / instructions：无法判定 —— 运行阶段全部超时（见 ⑤），instructions、session_cycles 一律 n/a，未填任何数值。

根因（已定位，非推测）：-Os 下 GCC 把 __attribute__((used, noinline)) 的填充函数排到该编译单元 .text 的末尾，
不随源码位置移动。证据：C1（head）与 C3（mid，源码放置点相差约 1 KB）编出的 bios.bin SHA 完全相同
（7461342243db…），二者 145 个符号地址 0 处不同。因此（i）「上下文位置」这一自由度实际不存在；
（ii）matmul 之后的 24 B 补偿也无法把后续符号推回原位，symvec 永远对不齐。
任务书 S4 的「缺一即该对作废」由此触发。

## ③ F2 与 control_method

    pp(x)      = 100*(x - 7184546)/7184546
    Delta_pair = pp(A_c) - pp(C_c)
    F2         = max_{i<j} |pp(C_i) - pp(C_j)|

分母 x_V0 = 7184546 已知，但 pp(C_i) 一个都取不到（六次运行均未产出任何 STUDENT_NATIVE_ 行）：

    F2 = max_{i<j} |pp(C_i) - pp(C_j)| = n/a   （被减数不存在，不能用 0 代填）

    CONTROL: 无（F2 不可计算；等大对因 symvec 不等已全部 VOID）

按 profile §9 S2-SC1 ①（造不出 rom_bytes 相等 + 符号地址向量相等 + 仅算术不同的对）本包应转 L1_fallback；
但 L1_fallback 的前提「k>=5 个不同位置的上下文」已被证伪（位置对布局无影响，五个上下文会退化成同一个二进制），
故 L1_fallback 同样不可执行。结论：受控方法在本 build 链上尚未成立 —— 不是「精度不够」，而是「对照对没造出来」。

## ④ Delta_pair 全表

| 上下文 | rom_bytes(C) | rom_bytes(A) | 等大 | symvec 相等 | Delta_pair |
|---|---|---|---|---|---|
| C1/A1 | 46148 | 46148 | 是 | 否（91/145 不等） | n/a |
| C2/A2 | 46148 | 46148 | 是 | 否 | n/a |
| C3/A3 | 46148 | 46148 | 是 | 否 | n/a |

## ⑤ 全部尝试过的配方（含失败）与失败原因

1. 配方 1（任务书原式）：K=96，位置 head/tail/mid，补偿 24 B 置于 matmul 之后。
   结果：等大 成立、init 不同 成立、symvec 不成立。原因见 ② 根因。
2. 配方 1 的旁证：C1 与 C3 二进制逐位相同 -> 「位置」自由度失效，填充被压到 .text 末尾。此条本身即证伪 L1_fallback 的可执行性。
3. 第二组配方（K=192，前后各 96）：未执行。理由：失败点不在 K（尺寸已精确等大），而在填充不可定位；
   同一 GCC 排放行为下换 K 属重复同一失败实验，45 min 预算内优先记录失败面。
4. 运行阶段：timeout 300 ./Vsim > console.log 在 V0 上超时（exit=124，298 s），console.log 内 0 条 STUDENT_NATIVE_ 行
   （norm_console.py 报 n_steps=0 n_hidden=0 n_logits=0，digest=1d604554… 为空流摘要，不等于 V0 锚点 1b815094…）。
   运行前 pgrep -x -c Vsim = 0，运行后 = 0，单实例未违规；但 300 s 内未出结果，7 次串行在本预算内不可完成。
5. 未做的事：未换/未重建 Vsim；未改 .sv/.v；未跑 synth/place/route/STA；未写 8-本轮实验/** 与 student-mini-v1-cpu-gpu/**；
   未生成 验收结论.json；未改 HTML；未把构建暂存放进交付树。

## ⑥ 声明

本包不产生任何收益，只给精度；而本轮精度未能给出（F2 = n/a）。

## 附：V0 锚点逐项

    bios.bin SHA-256      a785f142…833a59c   通过（46,020 B，words 11505）
    sim_rom.init SHA-256  495d1ebd…0abfc9c1   通过
    console digest        未取得（Vsim 300 s 超时、零 STUDENT 行）
    session_cycles        未取得（同上）
