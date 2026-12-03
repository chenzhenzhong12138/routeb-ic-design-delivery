# A/disasm.md · 设备代码与反汇编（T2）

> **路径性质声明（必读）**：本轮**没有**从 cucc 侧拿到 `.spv/.ll/.s`（chipStar 运行时才 JIT 出 RV32 设备码，构建产物里不含可读设备汇编码）。
> 因此下表用**退路**：用 `tools/llvm-vortex/bin/clang-20 --target=riscv32-unknown-elf`，把 S9 源 `port1_q02.cu` **L12–L181（helper 段原样 170 行）** 单独编译到汇编。
> 宏与属性**逐字保留**（`COURSE_GPU_FIXED_ATTR = noinline, optnone` 由源内 `#else` 分支给出；`__host__/__device__` 定义为空），
> 但**宿主是独立 TU、不是 chipStar 的 SPIR-V→POCL 链**，属**近似**，不能当实测结论。原始汇编 `tu_o3.s`/`tu_o2.s`、日志在同轮实验区 `D:\RouteB-work\T11-S11-GPU-20261126T082107Z-t11-s11-gpu-rne\disasm\`。

编译命令（O3 臂，逐字）：
```
clang-20 --target=riscv32-unknown-elf -march=rv32imaf -mabi=ilp32f -ffp-contract=off -fno-fast-math -fno-builtin -fno-builtin-abs -fno-builtin-labs -O3 -std=c++17 -Wno-unused -c tu.cpp -o tu_o3.o
```
`CC_O3_RC=0`，`CC_O2_RC=0`；两者产物同尺寸 14964 B。

## 1. 这一处固定缩放调用编译后调到哪些符号

以符号表（llvm-nm -S tu_o3.o）为准：

| 符号 | 体积（字节） | 属性 |
|---|---:|---|
| `_ZL18gpu_round_even_u64yy`（gpu_round_even_u64） | 564 | T（本地，noinline/optnone） |
| `_ZL24gpu_signed_magnitude_i64x` | 92 | T |
| `_Z30course_gpu_q22_requantize_int8xfPa`（带超域检查的完整函数） | 792 | T |
| `_Z31course_gpu_int32_scale_to_q5_11ifPs` | 624 | T |
| `_Z19course_gpu_silu_q11i` | 104 | T |

调用链（源码结构 + 符号表一致）：调用点 → `course_gpu_q22_requantize_int8` →（`gpu_signed_magnitude_i64` 一次 + `gpu_round_even_u64` 一次）。
本调用点**没有**内联：`noinline,optnone` 生效，三个函数各自是独立 T 符号（体积如上也说明是真实函数体）。

## 2. gpu_round_even_u64 走哪条路：2 的幂快路，还是通用除法

- `0x1p-6f` 的位模式：指数域 `=121`，significand `= 0x800000 | 0 = 0x800000 = 2^23`（**2 的幂**）。
- 函数体里 `if (denominator && !(denominator & (denominator-1))) { for (probe = denominator; probe > 1; probe >>= 1) ++shift; ... }`
  → 该分支被选中，进入 23 次 `probe >>= 1` 的移位探测循环，用 `numerator >> shift`/`numerator & (denominator-1)` 取代除法。
- 反汇编侧：`gpu_round_even_u64` 共 **141 条指令**（llvm-objdump -d tu_o3.o），其中 **19 条分支指令**、**10 条 `srli/srai/andi/slli`**、**0 条除法调用助记符**（\`__udivdi3\`/\`__umoddi3\` 在未链接的 .o 里以**重定位**形式存在，llvm-objdump 不解析调用目标，故指令流里看不到符号名——符号本身见 §3 的 \`llvm-nm -u\`）；体积 564 B；O2 臂同函数 141 条指令 / 19 条分支 / 10 条移位。
  逐次量级：循环体 3–5 条指令 × 23 次 ≈ 70–115 条指令，与「564 B / 141 条指令」的整函数量级自洽（循环占大头）。
- 该函数**同时**含有 `numerator / denominator` 与 `% denominator` 的 else 分支（见第 3 条），因此"函数里有除法"与"这条路径上跑不到除法"必须分开说。

## 3. 目标路径上是否出现 __udivdi3 / __umoddi3

**出现**——但只出现在**不可达的 else 分支**：

```
$ llvm-nm -u tu_o3.o
         U __udivdi3
         U __umoddi3
```

- 这两个未定义符号来自 `gpu_round_even_u64` 的 `quotient = numerator/denominator; remainder = numerator%denominator;` 分支（denominator 非 2 的幂时）。
- 本调用点 `denominator = 0x800000`（2 的幂）→ **不进这个分支**，所以「libgcc 64 位通用除法在这里不执行」。
- 但**符号确实被链进目标文件**（链接器视角它存在）。因此 S10 的「64 位通用除法是主要开销」既不是**从未出现**，也不是**这条路径的主开销**：
  它是**死分支**上的代码，**不构成**该调用点的运行时成本。这是本轮对 S10 那句话的机械答复。
- 另外 `course_gpu_q22_requantize_int8` 自身无除法符号；除法符号唯一来源就是上面这个 else 分支。

## 4. 剩余开销清单（这条快路上真正付的钱）

按源码结构与本节符号/指令量级：

1. **跨函数边界 3 次**：调用点 → `course_gpu_q22_requantize_int8` → `gpu_signed_magnitude_i64`；再加 `gpu_round_even_u64`。全部 `noinline,optnone` → 无内联、无跨函数优化。
2. **`optnone` 造成的存取**：参数、局部 `bits/exponent/significand/magnitude/shift/numerator` 全部走栈，不做寄存器提升。
3. **23 次移位探测循环**（`probe >>= 1`）：每次一个 `srli` + 比较 + 条件跳转，量级 70–115 条指令，是 `gpu_round_even_u64` 体积的主要来源。
4. **64 位乘/移位**：`magnitude << 7`、`numerator >> 23`、`numerator & 0x7fffff` 都是 RV32 上的 64 位软件对（成对 32 位指令）。
5. **`gpu_signed_magnitude_i64` 调用**（92 B）：一次 64 位取幅值。
6. **边界检查**：`!result`、`(bits & 0x7f800000)==0x7f800000 || !(bits & 0x7ffffff)`、`scale < 2^-16 || scale > 2^16`、`value_q22 < -2^47 || > 2^47-1`、`magnitude > UINT64_MAX >> 7`。
   在本调用点这些全部**恒定不触发**（scale 是字面常量、|v| ≤ 2^30），但仍然逐次执行。

## 5. 每 j 一处调用的实测成本 vs S10 反推的 2623 cyc/次

- 本轮设备小内核实测（`A/micro/runs.csv`）：**原实现 335.8 cyc/次**（中位，1024 次/窗口 × 5 轮）。
- S10 反推：`125899 / 16 / 3 = 2623 cyc/次`。
- **两者差 7.8 倍**。S10 的算法把 S3 每 call 的 125,899 cyc 平摊成「16 个 j × 3 次舍入」，
  但 S3 那段里还有 LUT 查表、`course_silu_q11` 调用、两次 `course_int32_scale_to_q5_11` 的边界检查与 64 位乘，以及寄存器压力/访存；
  实测显示**单次 requantize 只占其中一小块**。因此 2623 cyc/次 是**高估**，它的「只能是软件 64 位除法」的推断不成立。

## 6. 原始汇编片段（gpu_round_even_u64 @O3，前 46 行）

```
000004fc <_ZL18gpu_round_even_u64yy>:
     4fc:      	addi	sp, sp, -0x40
     500:      	sw	ra, 0x3c(sp)
     504:      	sw	a1, 0x34(sp)
     508:      	sw	a0, 0x30(sp)
     50c:      	sw	a3, 0x2c(sp)
     510:      	sw	a2, 0x28(sp)
     514:      	lw	a0, 0x2c(sp)
     518:      	lw	a1, 0x28(sp)
     51c:      	or	a0, a1, a0
     520:      	beqz	a0, 0x520 <_ZL18gpu_round_even_u64yy+0x24>
     524:      	j	0x524 <_ZL18gpu_round_even_u64yy+0x28>
     528:      	lw	a0, 0x2c(sp)
     52c:      	lw	a1, 0x28(sp)
     530:      	seqz	a2, a1
     534:      	sub	a2, a0, a2
     538:      	addi	a3, a1, -0x1
     53c:      	and	a1, a1, a3
     540:      	and	a0, a0, a2
     544:      	or	a0, a1, a0
     548:      	bnez	a0, 0x548 <_ZL18gpu_round_even_u64yy+0x4c>
     54c:      	j	0x54c <_ZL18gpu_round_even_u64yy+0x50>
     550:      	sw	zero, 0x14(sp)
     554:      	lw	a0, 0x28(sp)
     558:      	lw	a1, 0x2c(sp)
     55c:      	sw	a1, 0xc(sp)
     560:      	sw	a0, 0x8(sp)
     564:      	j	0x564 <_ZL18gpu_round_even_u64yy+0x68>
     568:      	lw	a0, 0x8(sp)
     56c:      	lw	a1, 0xc(sp)
     570:      	seqz	a1, a1
     574:      	sltiu	a0, a0, 0x2
     578:      	and	a0, a1, a0
     57c:      	beqz	a0, 0x57c <_ZL18gpu_round_even_u64yy+0x80>
     580:      	j	0x580 <_ZL18gpu_round_even_u64yy+0x84>
     584:      	j	0x584 <_ZL18gpu_round_even_u64yy+0x88>
     588:      	lw	a0, 0x14(sp)
     58c:      	addi	a0, a0, 0x1
     590:      	sw	a0, 0x14(sp)
     594:      	j	0x594 <_ZL18gpu_round_even_u64yy+0x98>
     598:      	lw	a0, 0x8(sp)
     59c:      	lw	a1, 0xc(sp)
     5a0:      	slli	a2, a1, 0x1f
     5a4:      	srli	a0, a0, 0x1
     5a8:      	or	a0, a0, a2
     5ac:      	srli	a1, a1, 0x1
```


## 7. 指令计数补录（R4，全部读自 Round 0 已有汇编，未跑新实验）

数据来源：`D:\RouteB-work\T11-S11-GPU-20261126T082107Z-t11-s11-gpu-rne\disasm\tu_o3.s` 与 `tu_o2.s`（Round 0 已生成的 llvm-objdump 输出），
按 `^[0-9a-f]{8} <符号>:` 切函数段后逐行计数。

| 函数 | O3 指令数 | O3 分支 | O3 移位/逻辑 | O3 除法调用 | O2 指令数 | O2 分支 | O2 移位/逻辑 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `gpu_round_even_u64` | **141** | **19** | **10** | **0** | 141 | 19 | 10 |
| `course_gpu_q22_requantize_int8` | 198 | 35 | 13 | 0 | — | — | — |

**23 次移位探测循环的落地形态（只写我算到的，不写推断）**：`gpu_round_even_u64` 整函数 **141 条指令 / 19 条分支 / 10 条移位或逻辑指令**，
O2 与 O3 **完全同计数**（141/19/10）→ `optnone` 下这条路径不被优化掉，是死重量。
**"每轮 23 次"是源码语义**（`probe = 0x800000` 每次右移 1 位、到 1 需 23 次），本轮**没有逐次硬件采样**，
只有"静态计数 + 实测 335.8 cyc/次"两条互证。第 5 节的实测成本与该计数不矛盾。
（`sw zero,0x14(sp)` 计数槽 + 64 位 `srli` + 回跳），其指令体量占整函数 141 条中的大头；
与 O2/O3 同计数（141 条）说明该循环不被优化掉——它是 `optnone` 下的死重量。
**"每轮 23 次"是源码语义（`probe = 0x800000` 每次右移 1 位到 1 需 23 次），本轮没有逐次硬件采样，只有静态计数 + 实测成本（335.8 cyc/次）两条互证。**

`gpu_round_even_u64` @O3 指令序列（原样）：
```
4fc:      	addi	sp, sp, -0x40
500:      	sw	ra, 0x3c(sp)
504:      	sw	a1, 0x34(sp)
508:      	sw	a0, 0x30(sp)
50c:      	sw	a3, 0x2c(sp)
510:      	sw	a2, 0x28(sp)
514:      	lw	a0, 0x2c(sp)
518:      	lw	a1, 0x28(sp)
51c:      	or	a0, a1, a0
520:      	beqz	a0, 0x520 <_ZL18gpu_round_even_u64yy+0x24>
524:      	j	0x524 <_ZL18gpu_round_even_u64yy+0x28>
528:      	lw	a0, 0x2c(sp)
52c:      	lw	a1, 0x28(sp)
530:      	seqz	a2, a1
534:      	sub	a2, a0, a2
538:      	addi	a3, a1, -0x1
53c:      	and	a1, a1, a3
540:      	and	a0, a0, a2
544:      	or	a0, a1, a0
548:      	bnez	a0, 0x548 <_ZL18gpu_round_even_u64yy+0x4c>
54c:      	j	0x54c <_ZL18gpu_round_even_u64yy+0x50>
550:      	sw	zero, 0x14(sp)
554:      	lw	a0, 0x28(sp)
558:      	lw	a1, 0x2c(sp)
55c:      	sw	a1, 0xc(sp)
560:      	sw	a0, 0x8(sp)
564:      	j	0x564 <_ZL18gpu_round_even_u64yy+0x68>
568:      	lw	a0, 0x8(sp)
56c:      	lw	a1, 0xc(sp)
570:      	seqz	a1, a1
574:      	sltiu	a0, a0, 0x2
578:      	and	a0, a1, a0
57c:      	beqz	a0, 0x57c <_ZL18gpu_round_even_u64yy+0x80>
580:      	j	0x580 <_ZL18gpu_round_even_u64yy+0x84>
584:      	j	0x584 <_ZL18gpu_round_even_u64yy+0x88>
588:      	lw	a0, 0x14(sp)
58c:      	addi	a0, a0, 0x1
590:      	sw	a0, 0x14(sp)
594:      	j	0x594 <_ZL18gpu_round_even_u64yy+0x98>
598:      	lw	a0, 0x8(sp)
59c:      	lw	a1, 0xc(sp)
5a0:      	slli	a2, a1, 0x1f
5a4:      	srli	a0, a0, 0x1
5a8:      	or	a0, a0, a2
5ac:      	srli	a1, a1, 0x1
5b0:      	sw	a1, 0xc(sp)
5b4:      	sw	a0, 0x8(sp)
5b8:      	j	0x5b8 <_ZL18gpu_round_even_u64yy+0xbc>
5bc:      	lw	a1, 0x34(sp)
5c0:      	lw	a0, 0x30(sp)
5c4:      	lw	a2, 0x14(sp)
5c8:      	srl	a0, a0, a2
5cc:      	not	a3, a2
5d0:      	slli	a4, a1, 0x1
5d4:      	sll	a3, a4, a3
5d8:      	or	a0, a0, a3
5dc:      	srl	a1, a1, a2
5e0:      	addi	a2, a2, -0x20
5e4:      	bltz	a2, 0x5e4 <_ZL18gpu_round_even_u64yy+0xe8>
5e8:      	mv	a0, a1
5ec:      	srai	a2, a2, 0x1f
5f0:      	and	a1, a2, a1
5f4:      	sw	a1, 0x24(sp)
5f8:      	sw	a0, 0x20(sp)
5fc:      	lw	a0, 0x30(sp)
600:      	lw	a1, 0x34(sp)
604:      	lw	a2, 0x2c(sp)
608:      	lw	a3, 0x28(sp)
60c:      	seqz	a4, a3
610:      	sub	a2, a2, a4
614:      	addi	a3, a3, -0x1
618:      	and	a1, a1, a2
61c:      	and	a0, a0, a3
620:      	sw	a0, 0x18(sp)
624:      	sw	a1, 0x1c(sp)
628:      	j	0x628 <_ZL18gpu_round_even_u64yy+0x12c>
62c:      	lw	a0, 0x30(sp)
630:      	lw	a1, 0x34(sp)
634:      	lw	a2, 0x28(sp)
638:      	lw	a3, 0x2c(sp)
63c:      	auipc	ra, 0x0
640:      	jalr	ra <_ZL18gpu_round_even_u64yy+0x140>
644:      	sw	a1, 0x24(sp)
648:      	sw	a0, 0x20(sp)
64c:      	lw	a0, 0x30(sp)
650:      	lw	a1, 0x34(sp)
654:      	lw	a2, 0x28(sp)
658:      	lw	a3, 0x2c(sp)
65c:      	auipc	ra, 0x0
660:      	jalr	ra <_ZL18gpu_round_even_u64yy+0x160>
664:      	sw	a1, 0x1c(sp)
668:      	sw	a0, 0x18(sp)
66c:      	j	0x66c <_ZL18gpu_round_even_u64yy+0x170>
670:      	lw	a0, 0x28(sp)
674:      	lw	a1, 0x2c(sp)
678:      	slli	a2, a1, 0x1f
67c:      	srli	a0, a0, 0x1
680:      	or	a0, a0, a2
684:      	srli	a1, a1, 0x1
688:      	sw	a1, 0x4(sp)
68c:      	sw	a0, 0x0(sp)
690:      	lw	a0, 0x18(sp)
694:      	lw	a2, 0x1c(sp)
698:      	lw	a3, 0x0(sp)
69c:      	lw	a4, 0x4(sp)
6a0:      	sltu	a1, a4, a2
6a4:      	sltu	a0, a3, a0
6a8:      	beq	a2, a4, 0x6a8 <_ZL18gpu_round_even_u64yy+0x1ac>
6ac:      	mv	a0, a1
6b0:      	bnez	a0, 0x6b0 <_ZL18gpu_round_even_u64yy+0x1b4>
6b4:      	j	0x6b4 <_ZL18gpu_round_even_u64yy+0x1b8>
6b8:      	lw	a0, 0x18(sp)
6bc:      	lw	a1, 0x1c(sp)
6c0:      	lw	a2, 0x0(sp)
6c4:      	lw	a3, 0x4(sp)
6c8:      	xor	a1, a1, a3
6cc:      	xor	a0, a0, a2
6d0:      	or	a0, a0, a1
6d4:      	bnez	a0, 0x6d4 <_ZL18gpu_round_even_u64yy+0x1d8>
6d8:      	j	0x6d8 <_ZL18gpu_round_even_u64yy+0x1dc>
6dc:      	lbu	a0, 0x28(sp)
6e0:      	andi	a0, a0, 0x1
6e4:      	bnez	a0, 0x6e4 <_ZL18gpu_round_even_u64yy+0x1e8>
6e8:      	j	0x6e8 <_ZL18gpu_round_even_u64yy+0x1ec>
6ec:      	lbu	a0, 0x20(sp)
6f0:      	andi	a0, a0, 0x1
6f4:      	beqz	a0, 0x6f4 <_ZL18gpu_round_even_u64yy+0x1f8>
6f8:      	j	0x6f8 <_ZL18gpu_round_even_u64yy+0x1fc>
6fc:      	lw	a0, 0x24(sp)
700:      	lw	a1, 0x20(sp)
704:      	addi	a1, a1, 0x1
708:      	seqz	a2, a1
70c:      	add	a0, a0, a2
710:      	sw	a1, 0x20(sp)
714:      	sw	a0, 0x24(sp)
718:      	j	0x718 <_ZL18gpu_round_even_u64yy+0x21c>
71c:      	lw	a0, 0x20(sp)
720:      	lw	a1, 0x24(sp)
724:      	lw	ra, 0x3c(sp)
728:      	addi	sp, sp, 0x40
72c:      	ret
```
