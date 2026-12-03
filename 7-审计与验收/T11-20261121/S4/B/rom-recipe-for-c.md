# B/rom-recipe-for-c.md · 最终候选的逐题 rom 出法（C 照抄）

    B 的结论: 变体 V6 作废（裸建 46,524 B > T = 46,228），**最终候选 = V5**，裸建 **46,132 B**（SHA 125210f5…b177b）
    本文件 = S4-A2 `binding-recipe.md` 的复用版，只改「候选裸建长度」与两处必须的警告。

## 1. 常量

| 项 | 值 |
|---|---|
| 候选（V5）裸建 rom | **46,132 B**（11,533 words；`sim_rom.init` = 11,533 行 × 9 字符 = 103,797 B） |
| 父版（combo）裸建 rom | 45,996 B（11,499 words；`sim_rom.init` 103,491 B） |
| 等大目标 T | **46,228 B**（comp: 父 232 / 候选 96；锚点 `norm`，K=96 B） |
| patch 定位 | 必须**在符号范围内**扫描，不许用绝对偏移 |

## 2. 逐题 rom 的定位与改写（一字不差）

    # 2.1 取符号范围（候选侧）
    riscv64-unknown-elf-nm -S build/<bid>/software/bios/bios.elf | grep ' student_mini_native_session$'
    #    实测 @0x2728 size 0x5A8（走的是 t 符号；V5 变长的是其后的 mini_native_scalar_expert，本符号不变）

    # 2.2 在 [start, start+size) 内按 4 字节对齐扫 32 位字，收集
    #     opcode==0x13 (OP-IMM) && funct3==0 (addi) && rs1==x0 (zero)
    #     且 rd==x11(a1) || rd==x12(a2)
    #     且 imm==COURSE_NANO_PROMPT_TOKENS（构建时 = 9）
    #     实测恰好 2 条；C0 与 A0 都是绝对 0x29B0(rd=a1) / 0x29F4(rd=a2)（相对符号起点 0x288 / 0x2CC）
    #     命中数 != 2 → 立即失败，不许猜

    # 2.3 两个 imm 同时改成 len(image-manifest.json.prompt_tokens)
    # 2.4 重算尾 4 B：bios[-4:] = crc32(bios[:-4]).to_bytes(4,'little')
    # 2.5 写 sim_rom.init：每行 8 hex（小端 word），行数 = 字节数/4

参考实现：`D:/RouteB-work/T11-20261121-S4/tools/a2_patch.py`（单题）、`tools/a2_recipe.py`（12 题批量 + 自校验）。

## 3. 两条硬警告（A2 tester 已踩过）

1. **不许全文件扫描** `addi zero,9`：全文件会**多中 1 处**（`student_mini_native_session` 之外）。
   必须限定在符号范围 `student_mini_native_session` 内，且断言命中数 == 2。
2. **父版也必须逐题 patch**：否则父版跑的是 prompt_tokens=9 那一题（= q08），至少 23 次运行跑错题。
   父版 patch 后应断言「与归档 rom 逐字节相同」（12/12，这是最强自检）。

## 4. 逐题 prompt_tokens（来自归档 manifest）

| 题 | q00 | q01 | q02 | q03 | q04 | q05 | q06 | q07 | q08 | q09 | q10 | q11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tokens | 6 | 6 | 4 | 7 | 7 | 7 | 11 | 10 | 9 | 10 | 10 | 7 |

（候选 V5 侧同表；每题的 rom 长度恒为 46,132 B，只有 2 个 imm 与尾 4 B CRC 不同。）

## 5. 运行与完成判据

- 运行基座：`preflight/` 全量复制 + 当题 `sim_rom.init` + 当题 6 个 `sim_mem*.init`/`sim_sram.init`。
- **见到 `STUDENT_NATIVE_CPU_COMPLETE` 立即 `kill`**（Vsim 出完不退，等满 timeout 白烧墙钟；本包实测单次 ≈ 9–20 s）。
- 单 Vsim 串行；每次前/后落 `pgrep -x -c Vsim`（本包 2 次运行（A0/B0）全部 0/0）。
- 归一化：`tr -d '\r'` 前置 + `norm_console.py` **原样**。
- 单会话基准 digest（V5 与 V6 都相同）：`1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8`
  （`count=5 p1=1 p2=4 p3=26`）；12 题的 token 数逐题不同，**完成判据不得写死 count**。
