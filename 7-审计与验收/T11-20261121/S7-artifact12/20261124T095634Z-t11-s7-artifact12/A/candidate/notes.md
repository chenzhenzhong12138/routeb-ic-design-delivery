# A/candidate/notes.md · S7A-12q（12 题整件对照）

## 0. 本轮比的是什么（逐字适用）

**比较对象是两件固定可执行件的整体运行表现**：A0 = 现有 V5 裸建件（bios.bin 46,132 B，SHA 125210f5…）；
M0 = V5＋量化复用叠加版裸建件（bios.bin 46,332 B，SHA 5aa7a54d…）。

**不要求、也没有分离「算法改动」与「代码布局」各自的贡献**；代码布局属于该可执行件的整体特征。
允许报告整体周期变化，但**不得把整体变化全部归因于某一项算法或任何单一改写**。

旧 run 的结论原样保留，本文件不改写它们：P1/P3/P4 = NOT_MEASURED(REORDER_INFEASIBLE)，S7-followup-B = NO_GO(measurement)。
本轮不把旧 4.5235 / 9.1012 等累计 pp 与本轮任何数字相加。10% 只记录，不作门槛。

## 1. 做了什么

1. 全新两目录（结果 + 运行），未删任何一个文件、未复用旧目录。
2. 最小树：只复制 A0/M0 的 bios.elf + bios.bin、preflight/（Vsim 与 sim 件）、images/qNN 的 6 个 mem/rom init、tools 的 3 个脚本。
   **没有重新编译**，旧 build 的 .o/.d/.map 一件都没进新根。
3. 用 tools/rom12.py（照抄，未重写）为 A0/M0 各生成 12 题 ROM：24/24 自校验 imm=2（rd 恰 a1/a2）与 CRC32 自洽；
   prompt_tokens 全部取归档逐题 image-manifest.json，未硬编码。
4. q02/q06 四行复用前，逐行打开原始 run.json + console.norm 核 digest / ROM init SHA / Vsim SHA，四项全一致才复用
   （见 A/reuse-audit.csv）；其余 10 题本轮新跑 20 次，每次运行结束立刻落盘 runlog.csv / pairs.csv 与原始日志。
5. 单实例：每次运行前 pgrep -x -c Vsim 必须为 0，setsid 起、只 kill 自己 vsim.pid 里那一个进程组，未用 pkill。
6. 派生：A/per-question.csv（12 行）、A/results.json（mean/median/min/回退清单/J1–J5/verdict）。

## 2. 结果（逐题用该题自己的 V5 周期作分母）

    r(q) = 100 × (S(A0,q) − S(M0,q)) / S(A0,q)

- 等权平均 mean r = **10.55%**；中位 median r = 10.71%；最差题 q08 = 9.01%。
- 逐题回退清单：**空**（12 题全部为正，r(q) 区间 9.01% ~ 11.65%）。
- J1 输出逐位一致 12/12；J2 mean>0；J3 会话回退、J4 TTFT 回退、J5 每 token 解码回退：**均无题超过 +5%**（三者实测都是负值，即 M0 更快）。
- 三态结论（按 profile §7 机械给出）：**满足（建议 M0 作下一交付候选）**。最终采信由 tester 独立复核与后续认证判定，不由本文件拍板。

## 3. 已知限制（读数据时必须一起看）

1. **不归因**：上表是「两件固定可执行件整体」的差，其中量化复用改写与由此产生的代码布局变化混在一起，**不可拆账**。
2. q02/q06 两题两成员的 4 行周期数是**复用上一轮（S7-followup）已封存的原始 run**，不是本轮新跑；本轮贡献是重核身份与输出指纹（四项全一致）。
3. 每题只跑一次，**不取多次最小值**；本轮 24 行全部一次通过，voided=0，没有重跑行。
4. 计数器 instructions / ibus / dbus 只作副作用记录、无门槛；dma_bytes 全 0（该配置未用 DMA），不可据此推断别的配置。
5. 结论只适用于**这套固定模型、这 12 题、这套工具链和这个归档 Vsim**；不外推为真实芯片实测，也不外推到其它题集。
6. arch_equal=false 全 24 行属正常：归档 images/qNN/sim_rom.init 是 C0（combo_nano.c）口径的 ROM，与 A0/M0 源码不同，profile §5 已说明是「同一套冻结题面、不同可执行件」。

## 4. 复现入口

    cd RUN（D:/RouteB-work/T11-S7-artifact12-20261124T095634Z-t11-s7-artifact12）
    python3 tools/rom12.py --root RUN --bid A0 --questions 00,01,...,11 --out RUN/build/A0/rom   # 同 M0
    python3 tools/run1.py  --root RUN --bid A0 --q 08 --out runs/A0/q08                          # 24 次同构
    python3 tools/seq12.py        # 本轮实际用的串行驱动器（顺序写死，每题先 A0 后 M0）
    python3 tools/finalize12.py   # 派生 per-question.csv / results.json
