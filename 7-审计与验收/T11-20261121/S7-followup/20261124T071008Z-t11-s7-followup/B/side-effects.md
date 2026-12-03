# B · 副作用与纪律记录

## 1. 硬件与源码：零改动

| 项 | 结论 | 证据 |
|---|---|---|
| .sv / .v | 未改（本包一个字节都没碰） | 全程只读 src/*.c、只写构建根 |
| 四个算法源 | 未改；C0/Q0/A0/M0 的 SHA 与 profile 第 3 节一致（A 包已核，本轮只读复用） | A/identity.md |
| synth / place / route / STA / 宏 / GPU | 未跑（一次都没有） | 本包命令只有 gcc/make/nm/objdump/rom12/run1/Vsim |
| Δarea / Δpower / Δtiming | 0（软件侧只改 ROM 内容，硬件身份不变） | 同上；不跑物理是红线 |
| 正式版本 / 报告 / INDEX / WORKFLOW / relay | 未改 | 只新增 run 目录下 B/ 与构建根下 B/ |

## 2. 上游只读：A 包与 S4/S7 零写入

- A/** 只读过 builds.csv / smoke.csv / bind.csv / disasm.md / symbols-*.csv / candidate/manifest.json / preflight.md；
  本轮**没有重跑 A 的 q02**、**没有重建 A 的四份裸建**（q02 计数直接引用 smoke.csv，q06 只补跑）。
- 未修改 A/tools/ 下任何文件。pad 分支的 bug 用**新增** B/build4b.py 绕过（见第 5 节）。

## 3. 交付树体积与禁用产物

- B/ 树内没有 *.o / *.elf / *.vcd / *.init / *.bin / Vsim：机械扫描结果 **NONE**。
- S7-followup/20261124T071008Z-t11-s7-followup 全树：**80 个文件 / 0.27 MiB**（上限 20 MiB）。
- 唯一 *.init / bios.bin 都在构建根 D:/RouteB-work/... 下，未进交付树。

## 4. 进程与删除纪律

- 14 次有效运行全部单实例串行；每次运行前后 pgrep -x -c Vsim 均为 0/0（B/pairs.csv 的 pgrep_before/after 列逐行可查）；
  每条 run1.py 用 setsid 起进程、只 kill 自己记录的 PID/进程组，从未按名字杀进程。
- **需要披露的中断事件**：第一次驱动脚本被外层 120 s 工具超时截断，留下 1 个 Vsim（pid 4572，记录在我自己的
  runs/B/C0-q06-bare/vsim.pid）。发现后按该 PID 对进程组执行 kill -TERM，pgrep 归 0 后才继续后续 10 次运行。
  全程同一时刻 Vsim 数 ≤1（E5 未违反，SF-SC5 未触发）；被中断的那次运行作废，C0-q06 重新跑过。
- 删除：0 次（未用 rm -rf / rmtree / find -delete；未按名 pkill）。
- 允许的例外删除：4 次成功构建各清掉副本内 bios/*.o|*.d 39 个（build4.py 的既有行为，逐次 od_removed_count=39 已记录在
  build 输出与 out/build_*.json），全在 build/&lt;bid&gt;/software/bios/ 内，未通配到副本外。
- 改名（不删）：4 个首轮失败构建目录被 build4.py 改名为 build/&lt;bid&gt;.superseded-20261124T161136Z / 161205Z / 161234Z / 161304Z；
  C0-q06-bare 因 run1.py 的「目录已存在」分支，新一次运行的产物写进了 runs/B/C0-q06-bare.superseded-20261124T161641Z，
  旧目录（含被中断那次的半成品）原地保留未删。两处都在构建根，不进交付树。

## 5. 工具链偏差（必须让 tester 知道）

- A 的 tools/build4.py 的 pad 分支有**转义 bug**：生成的 C 源里 .rept 模板中的换行是真换行而不是转义序列，
  gcc 报 missing terminating " character。A 的四条裸建 comp_words=0，从不走该分支，所以 A 包没暴露。
- 处理方式：**不改 A 的工具**，新增 B/build4b.py（importlib 载入 build4.py，只替换 pad_src_text 一个函数，
  其余 build / bios / 符号 / 落盘逻辑逐行复用）。修好后 C0p/A0p 的 bios SHA 与 S4 钉住件逐字节相同，
  证明配方（24 words@norm + (comp-words−24) words@expert）与 S4 完全一致，**不是**我另凑了一个配方。
- 首次 4 次构建失败（无产物）计入构建次数：本轮共构建 8 次（4 失败 + 4 成功），未超 profile E6 的总建 ≤16。

## 6. 越界自查

「我这一次改动，超出任务书一个字了吗？」→ 没有：没有改 .sv/.v、没有跑物理、没有删文件、没有改 A 包与旧证据、
没有写验收结论.json、没有更新 HTML、没有把 NOT_MEASURED 写成「没有收益」、没有把 Δinstr 换算成 pp。
