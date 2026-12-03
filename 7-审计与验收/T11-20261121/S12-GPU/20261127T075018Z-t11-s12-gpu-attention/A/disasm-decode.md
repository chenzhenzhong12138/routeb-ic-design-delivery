# A/disasm-decode.md · decode 下筛选打分循环确实执行

> 采样时刻 2026-11-27T16:25+08:00。反汇编件：`A/disasm-tu.cpp`、`A/disasm-tu_O2.s`、`A/disasm-attn_O2.s`（脚本 `A/scripts/s12a_disasm.sh`）。
> 编译口径：`clang-20 --target=riscv32-unknown-elf -march=rv32imaf -mabi=ilp32f -ffp-contract=off -fno-fast-math -fno-builtin …-O2/-O3`（与 `POCL_VORTEX_CFLAGS` 的 -march/-mabi/-ffp-contract 一致；-O3 为设备侧实际档位）。

## 结论（两级证据）

1. **决定性证据（A-G2 允许的计数探针）**：探针在设备上逐步记录 `score_calls`，q02 各步 = 10/5/6/7、q06 各步 = 66/12/13/14/15/16/17/18/19/20/21，
   与同一步的 Σvisible **逐条相等**，即 decode 每步对每个可见 token 都执行了 1 次「8 维 index 点积 + course_int32_scale_to_q5_11 写 scores[t]」。
   循环在源码中位于 `if(prefill)` **之前**（无改动源码），所以 decode 必然执行它——探针的计数与之吻合。
2. **反汇编旁证**：`_Z6attn_dPvjjjPKaS1_S1_S1_fffPt`（未改源码的 attention）在 -O2 下 518 条指令、在 -O3 下 875 条，
   函数体内部保留 10 处 `jal`/`jalr` 调用点（`A/disasm-attn_O2.s`），以及两处对 `course_gpu_int32_scale_to_q5_11`（符号 `_Z31…ifPs`，0x230，0x270 字节）
   的调用序列；helper 与 `rne_div`（`_ZL7rne_divxx`，0xf0 字节）都是独立符号，未被内联进 attention。

## 为什么编译器没把这段消掉

- 打分循环的循环体调用 `course_int32_scale_to_q5_11`，该函数带 `__attribute__((noinline, optnone))`
  （`COURSE_GPU_FIXED_ATTR`，源码 L12–22 的宏分支），**不可内联**；它的第三个参数是指向 `scores[t]` 的可写指针，
  编译器无法证明该写无副作用，也无法跨不可内联调用做死代码判定。
- 循环里还有 `if(… ) return -2` 的可达返回路径，删循环会改变返回码集合。
- 要"消掉"只能是编译器把 `if(prefill)` 判断上提、把整个循环下沉进 prefill 分支（跨分支的循环下沉），
  这属于激进变换；本轮**未改源码**的设备构建没有做（探针计数证明它每步都执行）。

## 限制（显式披露）

`jalr` 调用的目标在 objdump 中按「最近前置符号 + 偏移」显示（如 `<…attn_d…+0x230>`），
本包**没有**逐条把每个调用点完全解析到符号名（也没做设备侧 vxbin 反汇编）；
因此 A-G2 以计数探针为主证据、反汇编为旁证，不反过来声称"反汇编逐条证明了语义"。
