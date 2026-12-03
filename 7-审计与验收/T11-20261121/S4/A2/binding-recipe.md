# S4-A2 · 逐题 rom 生成规程（BINDABLE，C 包可照抄）

    判定: status = frozen   BINDABLE: YES
    依据: 步1 两题 archive-rom+archive-mem 重放 token 逐 step 相同；步3 候选侧逐题 rom 同样相同；12/12 规程可复现归档 rom 字节

## 0. 一句话

12 题**共用一份代码**，逐题只差两件事：**prompt token 个数**（2 个 `li` 立即数）和**末尾 CRC32**。
所以 C 包的 12 题不再需要 12 次构建，只需要 **2 次构建（父/候选）× 12 次两字节改写 + 重算 CRC**。

## 1. 定位规则（按符号 + 指令模式，不许按裸偏移）

候选 `V5_nano.c` 让 `mini_native_scalar_expert` 长 136 B，`.text` 里 expert 之后的地址全移，
所以**绝对偏移不可用**。用下面的规则定位（a1/a2 两个立即数在 `student_mini_native_session` 内）：

    # 1) 取符号范围
    riscv64-unknown-elf-nm -S build/<bid>/software/bios/bios.elf | grep ' student_mini_native_session$'
    #    C0/A0 都是 @0x2728 size 0x5A8（session 本身不变，变的是后面的 expert）

    # 2) 在该函数体内按 4 字节对齐扫描 32 位字，收集满足下列条件的指令：
    #    opcode==0x13 (OP-IMM) 且 funct3==0 (addi) 且 rs1==x0 (zero)
    #    且 rd==x11(a1) 或 rd==x12(a2)
    #    且 imm 等于「该次构建的 COURSE_NANO_PROMPT_TOKENS」（C0/A0 构建时 = 9）
    #    实测恰好 2 条（C0/A0 均为绝对偏移 0x29B0(rd=a1)、0x29F4(rd=a2)；相对符号起点 0x288 / 0x2CC）
    #    若命中数 != 2 → 立即失败，不许猜

    # 3) 逐题把 imm 改成 len(image-manifest.json.prompt_tokens)（两个都改）

    # 4) 重算末尾 4 B：bios[-4:] = zlib.crc32(bios[:-4]).to_bytes(4,'little')

    # 5) 写 sim_rom.init：每行 8 个 hex（小端 word），行数 = 字节数/4

参考实现：`D:/RouteB-work/T11-20261121-S4/tools/a2_patch.py`（A0）、`tools/a2_recipe.py`（12 题批量 + 自校验）。

## 2. 逐题参数（12 题，全部来自归档）

| 题 | prompt_tokens | 候选裸建 rom 长度 | 候选 rom 的 CRC32 尾 |
|---|---:|---:|---|
| q00 | 6 | 46,132 | 873fc362 |
| q01 | 6 | 46,132 | 873fc362 |
| q02 | 4 | 46,132 | 43bf25fc |
| q03 | 7 | 46,132 | e57fb02d |
| q04 | 7 | 46,132 | e57fb02d |
| q05 | 7 | 46,132 | e57fb02d |
| q06 | 11 | 46,132 | ff7105dd |
| q07 | 10 | 46,132 | 9d317692 |
| q08 | 9 | 46,132 | 3bf1e343 |
| q09 | 10 | 46,132 | 9d317692 |
| q10 | 10 | 46,132 | 9d317692 |
| q11 | 7 | 46,132 | e57fb02d |

（父版 C0 侧同理，prompt_tokens=9 时它逐字节等于 q08 的归档 rom。）

## 3. 必须给 C 包的警告（口径变化，影响 plan C2）

> **C 不能「1 份 rom 跑 12 题」**：12 题的 rom 必须逐题生成（2 字节 + CRC 不同），
> 与 mem 逐题配对。C2 的「parent/候选各建 1 次」仍然成立（构建 2 次），但**每次构建后要出 12 份逐题 rom**，
> 且**父版也必须逐题 patch**（否则父版测的是 q08 的 prompt 长度）。否则 24 次运行里至少 23 次跑错题。

## 4. 证据一：规程能逐字节复现 12 题归档 rom（零运行）

    C0(45,996 B) + 两个立即数改成 manifest 长度 + CRC32 重算  ==  该题归档解码 rom
    → 12/12 逐字节相同（ALL_12_C0_PATCH_EQ_ARCHIVE: True）
    → 12/12 归档 rom 的两个立即数 == manifest.prompt_tokens 长度（ALL_12_ARCH_IMM_EQ_MANIFEST_LEN: True）

即：**归档 rom = C0 + 题号对应的 prompt_tokens + CRC32**，没有第三个未知量。

## 5. 证据二：候选侧逐题 rom 实跑，token 序列 == 归档

运行基座 = `D:/RouteB-work/T11-20261121-S4/preflight`（归档 Vsim aab301bb…，全量复制）+ 当题 rom + 当题 6 个 mem 文件；单 Vsim 串行。

| 运行 | rom | prompt_tokens | token 序列 | 归档序列 | 判定 |
|---|---|---:|---|---|---|
| cand_q00 | A0 裸建 46,132 + patch | 6 | 23 52 109 4 | 23 52 109 4 | **相同（4/4 step）** |
| cand_q07b | A0 裸建 46,132 + patch | 10 | 67 69 84 97 90 56 71 51 82 8 4 | 同左 | **相同（11/11 step）** |
| cand_q07（负对照） | A0 + patch 到 6（故意错） | 6 | 4（count=1） | 11 个 token | 不同 → 证明该立即数是载荷，不是噪声 |

候选侧 CPU_COMPLETE：cand_q00 `count=4 p1=1 p2=3 p3=18`（= 归档 q00）；cand_q07b `count=11 p1=1 p2=10 p3=40`（= 归档 q07）。

## 6. 证据三：H1/H2 的分离（步 1）

| 题 | 运行目录 rom | mem | 本次 token | 归档 token | 逐 step |
|---|---|---|---|---|---|
| q00 | images/q00/sim_rom.init（**归档原文本**） | 归档 mem | 23 52 109 4 | 23 52 109 4 | 4/4 相同 |
| q07 | images/q07/sim_rom.init（**归档原文本**） | 归档 mem | 67 69 84 97 90 56 71 51 82 8 4 | 同左 | 11/11 相同 |

→ **H1 成立**：冷存 7 个 .init 就是合法开跑镜像；A 包 P2 的 FAIL 是「用了 C0/C-norm 的 rom（prompt_tokens=9）」造成的，
不是「mem 是后置状态」。H2 被排除。

## 7. 照抄命令（C 包）

    W=/mnt/d/RouteB-work/T11-20261121-S4        # 换成 C 自己的 work_root 也行
    # 7.1 建 2 次（父/候选），拿 bios.bin 与 nm 范围
    python3 $W/tools/s4a_build.py --root $W --src 'src/combo_nano.c' --bid C0
    python3 $W/tools/s4a_build.py --root $W --src 'src/V5_nano.c'    --bid A0
    # 7.2 逐题出 rom（12 份/成员）：调 a2_recipe.py 的 apply 逻辑，参数 = 该题 manifest.prompt_tokens 长度
    # 7.3 每份 rom 落盘前断言：patch 后立刻用同一 CRC32 复算尾 4 B；
    #     若是父版，还应断言「与归档 rom 逐字节相同」——这是最强自检，应为 12/12
    # 7.4 运行：preflight 全量 + 当题 rom + 当题 sim_mem*.init/sim_sram.init，单 Vsim 串行，前后落 pgrep
