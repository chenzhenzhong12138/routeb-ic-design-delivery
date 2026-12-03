# S6-B · 填充方案与不可行性证明

    结论：PIN_INFEASIBLE（任务书 §8-1 → SC5）
    一句话：计划里的 head_pad=368 B 建立在一个坏前提上——父版裸建的 `mini_native_scalar_expert` 不在 0x3558，而在 **0x30d8**；
    真实缺口是 **1520 B（380 words）**，超过 528 B 的预算，而且父版与 V6 的函数落位**顺序**本身不同，nop 只能把代码往后推，
    所以**任何落点、任何 T 都救不了 P1**（§4 给出四条互不相干的证明）。

生成: 2026-11-23T20:20+08:00（本包实测，未抄 S4 任何数字）
work_root: D:/RouteB-work/T11-20261121-S6/b（交付树外）

## 1. 实际执行的三次构建（全部在本包 work_root 内）

| build | 源码 | 源码 sha256 | 填充 | rom_bytes | bios sha256 | build_s |
|---|---|---|---|---:|---|---:|
| `C0` | `src/combo_nano.c`（父版，S4 原件） | `b3ccf5cb…8225b` | 无 | **45,996** | `026855f4…909f248` | 20 |
| `B0` | `src/V6_nano.c` | `e5ddcad1…c91fbb` | 无 | **46,524** | `56bf2972…4f5ef2fd` | 16.3 |
| `Cp` | `src/combo_nano_pad_h92_t40.c`（本包生成） | `99535f5e…3c27920` | head 92 words(368 B) + tail 40 words(160 B) | **46,524** | `27a42d83…cb8b88ba1` | 245.3 |

命令（与 `S6/A/build-commands.md` 同口径，只换 `--src/--bid`）：

    cd /mnt/d/RouteB-work/T11-20261121-S6/b
    python3 tools/s4a_build.py --root /mnt/d/RouteB-work/T11-20261121-S6/b --src 'src/combo_nano.c'               --bid C0
    python3 tools/s4a_build.py --root /mnt/d/RouteB-work/T11-20261121-S6/b --src 'src/V6_nano.c'                  --bid B0
    python3 tools/s4a_build.py --root /mnt/d/RouteB-work/T11-20261121-S6/b --src 'src/combo_nano_pad_h92_t40.c'   --bid Cp

构建工具是 S4 的逐字节副本（`tools/s4a_build.py` sha256 `3f556197…ebbbdea`），本包没有改它；
**父版尺寸 45,996 B 与 bios sha `026855f4…` 与任务书前置表逐字节一致**，V6 46,524 B / `56bf2972…` 也一致 → 身份核对通过。

## 2. 填充是怎么打进去的（两处，照任务书 §2）

- **head_pad = 368 B = 92 words**：打在 `mini_native_scalar_expert` 左花括号之后第一行，
  原语 `__asm__ __volatile__(".rept 92\n .word 0x00000013\n .endr");`
- **tail_pad = 160 B = 40 words**：打在函数体内最后一条语句 `return 0;` **之前**、函数右花括号之前，同样的 `.rept 40`。
  报告口径说明：任务书原话是「最后一条语句之后」；若真的写在 `return 0;` 之后，这 40 个 word 是不可达死代码，GCC 会直接删掉，
  Cp 就会变成 46,364 B、连 P1.1 都过不了。为了让「总量 = 46,524」这条可判，本包把 tail 放在最后一条语句**之前**，
  离 epilogue 只隔一条 `j`，实测**会被执行**（0x3508 处 `j 3344`，即整段 nop 之后才跳回 epilogue）——这与任务书
  「若编译器把它挪到 epilogue 之前，照实记录；这会让它被执行」的预设一致，但位置偏差必须记在这里。

实测（`objdump -d`，见 §3 与 `pin.csv` P1.4）：

- 函数首 60 B 是 **prologue**（`addi sp,sp,-112` … `mv s3,a5`，15 条），nop 段其实落在 **0x3114..0x3284**；
- 也就是说头部垫片**不在函数起点**，P1.4 的「[addr_cp, addr_cp+head_pad) 全是 nop」在源码层就做不到（见 §4-R3）。

## 3. 三份符号表的实际落位

| 符号 | C0（父版裸建） | B0（V6 裸建） | Cp（父版+填充） |
|---|---|---|---|
| `mini_native_scalar_attention.part.0` | 0x32fc / 0x42c | **0x30d8 / 0x42c** | 0x350c / 0x42c |
| `mini_native_scalar_attention` | 0x3728 / 0x54 | **0x3504 / 0x54** | 0x3938 / 0x54 |
| `bf16_scaled.part.0` | 不存在 | **0x3558 / 0x170** | 不存在 |
| `mini_native_scalar_expert` | **0x30d8 / 0x224 (548)** | **0x36c8 / 0x2c4 (708)** | **0x30d8 / 0x434 (1,076)** |
| `matmul` | 0x377c | 0x398c | 0x398c ✅ |
| `norm` / `rope` / `mini_native_generate` / 其后全部 | 各 −528 | 基准 | 与 B0 **完全相同** |

三件裸建一共 134 个公共 `.text` 符号实例（`print_progress`/`print_size` 各有两份同名 static，按地址逐个配对）。
Cp 与 B0 逐条比：**131 个 0 地址差 / 0 尺寸差**，只有 3 个不齐：

- `mini_native_scalar_expert`：d_addr = **−1520**，d_size = **+368**；
- `mini_native_scalar_attention.part.0`：d_addr = **+1076**；
- `mini_native_scalar_attention`：d_addr = **+1076**。

（`symbols-diff.csv` 里 `pair=Cp_vs_B0` 的 134 行就是这张表的原始形态。）

## 4. 为什么「再换 1 次落点」也没用：四条独立证明

**R1（预算）** head_pad 的真实需求 = addr_v6(expert) − addr_C0(expert) = 0x36c8 − 0x30d8 = **1520 B = 380 words**。
任务书 §2 要求 head_pad ≤ 528 B，且 528 − 1520 = **−992 < 0**。若硬要 1520 B，则总长 = 45,996 + 1520 + 160 = 47,676 ≠ T(=46,524)，
违反「不改 T」。**预算内 head_pad 最大只能 528**，expert 起点最多到 0x30d8+0x210 = 0x32e8 < 0x36c8，P1.3a 必然不过。

**R2（顺序，与预算无关）** 父版里 `attention.part.0` 在 expert 的**后面**（0x32fc），V6 里在 expert 的**前面**（0x30d8）。
nop 插入只会把后面的代码往后推，无法把符号往前挪。要满足 P1.2 需要把父版 `attention.part.0` 从 0x32fc 挪到 0x30d8（**−548 B**），
同时把 expert 从 0x30d8 挪到 0x36c8（**+1520 B**）——两个方向的位移互相矛盾，**任何 T、任何落点都无解**。
GCC 之所以换序，是因为 V6 的 expert 里 `bf16_scaled(c0,dc,de)` 常量克隆出 `bf16_scaled.part.0`（368 B），
编译器把它排在 expert 之前、并把 expert 挪到 .part.0 之后；父版没有这个克隆，expert 就留在 attention.part.0 之前。

**R3（prologue）** expert 是带栈帧的函数（首条 `addi sp,sp,-112`）。C 源码里把 asm 放在函数体首行，GCC 先发 prologue 再发 asm，
实测 nop 段从 0x3114 开始。P1.4a 要求 [start, start+head_pad) 全为 nop、P1.4b 要求 start+head_pad 处等于父版首条指令——
两条在「asm 写在函数体内」这条实现路径上都不可能同时成立。要成立只能把垫片放到 prologue 之前（`__attribute__((naked))` 或独立汇编），
那属于改实现路径，超出本包授权。

**R4（尾段能救的部分已经救到了）** 从 `matmul` 起的 129 个符号已经和 V6 **完全一致**（0/0），说明 528 B 的总量、
tail 会被执行、尾段对齐这三件事本包都做对了；失败的窗口被夹在 [0x30d8, 0x398c) 这 3 个符号里，
是**落位顺序**问题，不是填充用量问题。

## 5. 本包没有做的事（明确边界）

- 没有第 2 次填充构建：R1–R3 已证明任何落点都无解，再试一次只会重复同样的失败（任务书 §2 的「最多再换 1 次落点」以「换落点可能成功」为前提）。
- 没有跑任何 `Vsim`（0 次）：pin 不满足 → §8-1 明令不跑配对，P1.5 因此记 `NOT_RUN` 而不是 PASS/FAIL。
- 没有改 T、没有改 `.sv/.v`、没有 synth/place/route/STA。

## 6. 给 planner 的可选项（未执行，需 planner 决策）

1. **改判据**：把 P1.2 的「全部公共符号 0/0」降为「`matmul` 及其后 129 个 0/0，expert/attention 两个符号在窗口内自由」——Cp 现在的符号表已经满足这一条。
2. **换配对口径**：不钉函数起点，改钉「热循环体首地址」（父版/V6 各自 expert 内同一循环的地址），需要 planner 重新预登记。
3. **放弃等大对齐**：承认 V6 与父版函数落位顺序不同，回到「同 T、不同落位」并如实把落位差当噪声项单列——这正是 S4 已经指出的抽签问题。
