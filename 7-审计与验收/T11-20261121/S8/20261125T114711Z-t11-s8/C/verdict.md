# S8-C 结论 · GPU 两道留出题（q02、q06）

## 结论：BLOCKED(env)

**具体阻塞**：T10 构建/运行所依赖的 GPU 工具链已从 `9-GPU复现/tools/` 消失，只剩 verilator：

| 件 | 任务书/脚本要求的路径 | 实测 |
|---|---|---|
| 编译器 cucc | `9-GPU复现/tools/chipstar/bin/cucc` | 不存在（`ls` rc=2；`which cucc` 空） |
| HIP 运行库 libCHIP.so | `9-GPU复现/tools/chipstar/lib/` | 目录不存在；`ldd` 报 `libCHIP.so => not found` |
| OpenCL 实现 pocl | `9-GPU复现/tools/pocl/lib/libpocl.so.2.14.0`（`~/t7-q0/icd/pocl.icd` 指向它） | 不存在 |
| LLVM/SPIR-V 工具 | `9-GPU复现/tools/llvm-vortex/bin/clang-20`、`llvm-spirv` | 不存在（`~/t10/bin` 与 `~/t7-q0/shim/llvm/bin` 全是指向该目录的符号链接，均为死链） |
| riscv32 工具链 / libc32 / libcrt32 | `9-GPU复现/tools/riscv32-gnu-toolchain`、`libc32`、`libcrt32` | 不存在 |

`9-GPU复现/tools` 目录 mtime = 2026-11-21 15:24，晚于 T10 成功构建（11-21 12:23）与成功运行（11-21 12:24–13:01），说明工具链是在 T10 收尾后被移除的；`toolchain-downloads.json` 里的 `chipstar/llvm-vortex/pocl` 归档在仓库内也已找不到。

因此：**C3（构建四个二进制）与 C4（串行跑四次）都无法开始**，不是「编译报错」，而是根本没有编译器与 OpenCL 实现。按任务书 §4 → `BLOCKED(env)`。

## 已完成的部分（可被下一轮直接复用）

1. **C1 预检**：WSL Ubuntu 24.04.5；RTLSIM 锁定件在位（`libvortex-rtlsim.so` 107,528 B / `83114d4c…11cf`，`librtlsim.so` / `81028deb…0e8c`）；q02/q06 镜像与头文件在位（`916941cb…4fda` / `94d74347…6d96`，各 1,066,432 B）；起跑前后 `ps` 均为空（无 GPU/rtlsim/Vsim 占用）。
2. **C2 派生（关键机械改造已解决并自证）**：
   - T10 的 per-question 差异确实只在题面宏块，实测 `diff ctrl_00.cu ctrl_03.cu` 只有 3 个宏变化（`COURSE_NANO_SEGMENT_USER_UTF8_SIZE`、`COURSE_NANO_SEGMENT_PROMPT_TOKENS_U32_SIZE`、`COURSE_NANO_PROMPT_TOKENS`），`ctrl_00 vs ctrl_09`、`port_00 vs port_03` 同样是这 3 个宏。
   - 把 `ctrl_00.cu`/`port_00.cu` 的宏块与 `img/qNN/student_mini_native_image.h` 的宏块整体比对：**恰好且仅有这 3 个宏不同**（其余 50+ 宏逐字相同）。
   - 宏值直接取自头文件，不手算：q02 → `USER_UTF8_SIZE 3u`、`PROMPT_TOKENS_U32_SIZE 16u`、`PROMPT_TOKENS 4u`；q06 → `24u`、`44u`、`11u`。
   - 已生成四个变体到构建根 `gpu/src/`（`ctrl_q02.cu` `6bbf015f…2846`、`port_q02.cu` `f21112fd…d042`、`ctrl_q06.cu` `1b6d412e…015c`、`port_q06.cu` `14e294a4…7d2d`），每个的 `diff` 恰为 6 行（3 对旧值→新值），见 `build.csv`。

## 未做的部分（等环境恢复）

C3 构建、C4 串行运行、C5 逐位对照（token/hidden/logits）与 cycles/instrs/IPC 比较——全部未做，因此**没有任何 GPU 数字**，pairs.csv 只有空结论行。

## 下一轮恢复所需（需 main/planner 决定，不是本角色能改的）

1. 重新取得 `9-GPU复现/tools/` 下的 chipstar（含 `bin/cucc` 与 `lib/libCHIP.so`）、pocl、llvm-vortex、riscv32 工具链（`toolchain-downloads.json` 有原始下载坐标）；该目录对本角色**只读**，我不能自行下载或写入。
2. 恢复后先跑 `ldd` 与 `cucc --version` 自证，再按 `gpu/scripts/`（已把 T10 gpubuild.sh/gpurun.sh 的等价命令参数原样固化思路记在 build.csv 的 `cucc_cmd` 列）构建四个变体。
3. 运行需把 `gpurun.sh` 里的 IMAGE 换成 `/home/czz/t10/img/qNN/image.bin`（T10 脚本用的是 `8-本轮实验/Nano冻结问题GPU目标-20261108/<NN>/image/image.bin`），并把 `IMAGE`/`OUT` 指到本构建根。

## 边界声明（必须原样保留）

**GPU 两题的设备端周期不能与 CPU 侧 2.2717% 相加或互换；本包不改变任何 CPU 结论与晋升状态（HOLD 不变）。**
本包不宣称任何 token/hidden/logits 一致性结论（未跑），不写 PASS/FAIL，不写晋升，不定档。
