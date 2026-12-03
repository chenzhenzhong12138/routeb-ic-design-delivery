# B/prototype/static-count.md · 父版反汇编静态计数（独立 TU 近似）

> 对象：S12 父版 `mini_native_scalar_attention` 的独立 TU 反汇编 `disasm/attn_O2.s`（**S12 工作区既有件，只读引用，本包未重编**），
> 命令与 S11 `A/micro/verdict-A.md` A-G4 披露的同一套退路近似（独立 TU + clang-20 riscv32），**不是** chipStar 的 SPIR-V→POCL 链。
> 因此：**绝对值只作结构佐证，不能当 Δ 的预算**。真正的 Δinsn 必须下一轮在 `cucc` 产出的设备二进制上 objdump 再数一次。

## 1 总量

| 项 | 值 |
|---|---|
| 符号 | `_Z6attn_dPvjjjPKaS1_S1_S1_fffPt`（attention 单独 TU） |
| 指令总数 | **518** |
| 主要构成 | `sw` 63、`lw` 55、`lb` 49、`addi` 48、`add` 46、`slli` 31、`mul` 27、`li` 17、`mv` 15、`j` 13、`auipc` 10、`jalr` 10、`srai` 11、`flw` 4、`fsw` 4、`fmul.s` 2、`fcvt.s.w` 1 |

## 2 关键结构事实（本包全部候选判断都建在这上面）

1. **`divu`/`remu` 出现 0 次**。整数除法条数为 0，而 `rne_div` 在源码里做 `a/d` 与 `a%d`：⇒ 64 位除法在设备代码里**全部走外部库调用**，不是几条 `div` 指令。这解释了为什么 `cyc_softmax` 占 decode 52.66%：负担在「调用 × 库体内数百条指令」，不在「源码里多写了几个乘加」。
2. **10 个 `auipc+jalr` 外部调用点**，地址 `0xc7c / 0xd4c / 0xd70 / 0xe9c / 0xecc / 0xf08 / 0xf2c / 0xfbc / 0x1144 / 0x115c`（重定位未解析，objdump 只能印成符号+偏移）。按源码结构，它们覆盖 64 位除/取余、`exp_q15` LUT、`int32_scale_to_q5_11`、`bf16_rne_bits` 这几类。
3. **`2^-16` 常量已在**：`lui a4,0x37800` → `fmv.w.x fs3,a4`，0x37800000 即 `2^-16`。也就是说源码的 `/65536.0f` **已被编译器折成 `fmul.s ×2^-16`**（该除法在 IEEE 下精确，属允许的严格等价变换）。⇒ 候选 P2-E（把除法改成乘）**可删工作为 0**，已在 `A/candidates.md` §3 标为排除项。这是本包用静态手段**关掉的一个假候选**。
4. 每个 token 的 12 次 `lb` 打分在反汇编里可见（`lb` 49 条静态 = 12 + 8 + 12 + 其余），与本包「打分不是 decode 的瓶颈」的判断一致。

## 3 对原型补丁的静态预期（手数，未编译）

- 快路块：`if(old==32768)` = 1 条比较 + 1 条分支；`denominator+=added` = 1 条；8 lane 的 `+= keys*added` = 每 lane `lb`+`mul`+`add` 3 条（循环形式）⇒ 约 **10–14 条静态指令**。
- 兜底分支：原 2 行（含 2 个 `auipc+jalr` 调用点）整体保留 ⇒ 静态调用点数**不变**。
- 净静态 Δ：**约 +12（增加）**。**结论：静态指令数不能作为 P2-A 的判据**，只有 cycles 能；Δinstrs 的用途是反推命中数（见 README §4）。

## 4 复现命令（下一轮，只读，不重编）

```sh
llvm-objdump -d --print-imm-hex tu_O2.o | sed -n '/attn_d/,/^$/p' | grep -c $'\t'      # 指令总数
llvm-objdump -d tu_O2.o | grep -cE '\b(divu|remu)\b'                                   # 应为 0
llvm-objdump -d tu_O2.o | grep -c auipc                                                # 10
```
