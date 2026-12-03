# B/prototype/ · P2-A 最小可测原型（补丁文本，未编译、未运行）

## 1 文件

| 文件 | 内容 |
|---|---|
| `p2-a-rne-pow2-identity.patch` | 相对 S12 父版 `cand_q02_s12.cu` 的 1 个 hunk（+9 −2），`patch -p1` 可直接吃 |
| `README.md` | 本文件：应用步骤、编译命令逐字、预期 Δinsn、验证清单 |
| `static-count.md` | 父版反汇编静态计数（518 条、0 条 divu/remu、10 个外部调用点、2^-16 常量） |

**补丁副本同时落在 W**：`D:/RouteB-work/T11-S14-GPU-20261130T070000Z/prototype/`（含 `apply.txt`）。本包**没有编译、没有运行**——按任务书 §3，本包全程静态；编译留给下一轮开工第一步（编译不算仿真，但要占用 GPU 工具链会话，本包不占）。

## 2 补丁做了什么（一句话）

`old==32768` 时，372/373 两行「乘 2^15 再 RNE 除 2^15」整段消失，退化成整数加；其他情况**逐字保留原式**。位一致论证见 `A/candidates.md` P2-A（状态量全程等式，不是误差可忽略）。

## 3 编译命令（逐字取 S12 `B/build.csv` 第 7 列，只换源码名 / 输出名）

```sh
/home/czz/t11s9gpu-20261125T195013Z/tools/chipstar/bin/cucc -O2 -ffp-contract=off -fno-fast-math \
  -fno-builtin -fno-builtin-abs -fno-builtin-labs -std=c++17 \
  -DVX_CFG_NUM_CORES=1 -DVX_CFG_NUM_WARPS=2 -DVX_CFG_NUM_THREADS=4 -DVX_CFG_FPU_TYPE=STD \
  --offload-pointer-width=32 --hip-path=/home/czz/t11s9gpu-20261125T195013Z/tools/chipstar \
  -L/home/czz/t11s9gpu-20261125T195013Z/tools/chipstar/lib \
  -Wl,-rpath,/home/czz/t11s9gpu-20261125T195013Z/tools/chipstar/lib \
  -Wl,-rpath-link,/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build/sw/runtime \
  -Wl,-rpath-link,/home/czz/t11s9gpu-20261125T195013Z/tools/pocl/lib \
  -Wl,-rpath-link,/home/czz/t11s9gpu-20261125T195013Z/tools/llvm-vortex/lib \
  -O2 -I. "cand_p2a_q02.cu" -o "bin/p2a/cand_p2a_q02" \
  -L/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu -l:libOpenCL.so.1 -lpthread
```

**前置核对（下一轮开工必须先做，缺一即 BLOCKED(env)）**：① `/home/czz/t11s9gpu-.../tools/chipstar/bin/cucc` 存在且可执行；② WSL 发行版与 S12 相同；③ 父版源码 sha 与 `cand_q02_s12.cu` 逐字一致（`2ee4f6dba4408efdedcc1ec825e1cb9b501c4e00b99bf21184e0300c6b56a102`）。本包未核这三项（未开 WSL）。

## 4 预期 Δinsn（静态，必须按「不是判据」读）

| 项 | 值 | 来源 |
|---|---|---|
| 父版整函数静态指令数 | **518**（独立 TU、clang-20 riscv32、-O2） | static-count.md §1 |
| 父版 `divu`/`remu` 条数 | **0** —— 64 位除法全走外部调用 | static-count.md §2 |
| 父版外部调用点 | **10** 个 `auipc+jalr` | static-count.md §2 |
| 本补丁**静态** Δinsn | **约 +12（增加）**：快路块约 10–14 条（比较 + 分支 + 1 次加 + 8 次乘加），兜底分支把原两行整体保留 | 手数（未编译验证） |
| 本补丁**运行期**每命中 token 少执行 | 9 次 64 位除法调用（`__udivdi3`/`__umoddi3` 体内数百条指令） | 结构推断 |

**两个必须写死的口径**：
1. **Δinsn 不能用来判 P2-A**：静态指令数反而增加。判据只有 cycles（`PERF:` 行的 `cycles`）。
2. Δinsn 反而是**命中率的间接观测**：每命中一次省掉 9 次库调用，其体内指令数可在设备二进制上 objdump 数出来 ⇒ `命中数 ≈ Δinstrs ÷ (9 × 每次库调用指令数)`。下一轮用它反推 `A/candidates.md` §2 期望的 81% 是否成立。

## 5 落地后必须自查的 4 条

1. `patch --dry-run` 退出码 0，且 `diff -u` 只出 1 个 hunk。
2. 打好补丁的源码除这 1 个 hunk 外与父版逐字节相同（`cmp` 除补丁行外无差异 / `sha256` 比对 diff 文本）。
3. **补丁不得落到 S12 工作区**：`cp -p` 出来的副本在 W 下编辑；S12 源只读。
4. 若 `old==32768` 分支在真实数据上从不命中（可用 Δinstrs 判），本候选等值于「无改动」——此时按 `C/measure-plan.md` §6 放弃，不要改判据。
