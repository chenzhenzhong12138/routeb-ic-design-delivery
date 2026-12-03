# S6-B · tester 证据清单（本轮第二次测试，attempt 2/2）

被测件：`S6/B/candidate/manifest.json`（status=stopped / SC5_PIN_INFEASIBLE / frozen_candidate=null）。
全部证据由 tester 在自建根 `D:\RouteB-work\T11-20261121-S6\tc` 重新构建后产生；**未读** `tb/` 与 `S6/B/test/` 任何残留（本轮开始时该目录不存在）。

| 文件 | 是什么 |
|---|---|
| build_summary.txt | 三件重建的 stdout 原文（尺寸 + bios/init SHA） |
| build_C0.json / build_B0.json / build_Cp.json | s4a_build.py 写出的完整构建记录（含整张符号表） |
| sym_C0.csv / sym_B0.csv / sym_Cp.csv | 我自己的 `nm -n -S --defined-only` 表（name,0xADDR,0xSIZE；只留 t/T） |
| analysis.py | 比对脚本（公共符号按名+地址序配对，算 d_addr/d_size、顺序、单调性） |
| analysis.json | 脚本输出：134 个公共实例、131 个 0/0、3 个不齐、三条算术、matmul 之后 93 个全 0/0 |
| objdump_C0_expert_head.txt | C0 的 expert 前 8 条（首条 `addi sp,sp,-112` = 0xf9010113） |
| objdump_Cp_expert_head.txt | Cp 的 expert 首部：prologue 在前、nop 串从 0x3114 起、0x3248 处是 nop |
| objdump_Cp_tail.txt | Cp 尾部：40 words nop 后 0x3508 处 `j 3344`（tail 会被执行） |
| pad_source.diff | 填充源 vs 父版源码的完整 diff：**只多 2 行 asm**（92 words 头 + 40 words 尾） |
| build_all.sh | 我实际执行的构建脚本（一次串行跑完三件） |
| env_check.txt | 进程 / 体积 / 交付树写入时间的原始观测（E1–E6 用） |

复跑方法：`bash build_all.sh`（WSL，root）→ `python3 analysis.py`。
