# progress-c2.md · s14c2 进度（掉线续跑用）

| 时间(+08:00) | 步骤 | 结果 |
|---|---|---|
| 15:26 | 接管 | 读卡与任务书完成 |
| 15:28 | 状态盘点（只读） | **任务书 §2.5 的"一个文件都没产出"已过期**：上一版 implementer 在 15:14–15:21 已建好四臂、跑完 PARENT/CAND q02/q06、落盘 E/src 三份源。缺口=PAD 两臂未跑、ABL q02 被打断（Vsim 副本截断）、ABL q06 未跑、E/C14 与 E/candidate 为空 |
| 15:29 | 补跑 PAD q02/q06 + ABL q02 | 三臂 rc=0；PAD digest 均命中锚点；ABL q02 首次成功。**注：该步所在程序在 120 s 处被工具超时打断，ABL q06 被截断** |
| 15:33 | 补跑 ABL q06 + CAND q02 确定性重跑 | ABL q06 rc=0；CAND q02 重跑与首跑**逐位相同**（2,660,439 / 1,434,860 / 916,352）⇒ Vsim 确定性成立；每次运行前后 `pgrep -x -c Vsim`=0 |
| 15:36 | 计算四臂读数 | `W/c2/scripts/collect2.py` 从 8 份 run.json 汇总；PARENT 逐项命中 §8.4；δ_PAD=23,403(q02)/64,855(q06)；Δ_CAND=29,288/100,566 ⇒ **关键结论：比值 1.25/1.55，判「未能判定」，不登记收益** |
| 15:37 | 落 E/C14 | 68 个小件（run.json/console.log/console.norm*/pgrep_*/bind_*.json）拷入 `E/C14/runs/<ARM>/q{02,06}/`；`per-question.csv`、`summary-q02q06.md` 写就；rom12 的 bind 也拷入 `C14/rom12/` |
| 15:38 | 落 E/B14、E/candidate | `build.md`（命令逐字 + 段表 + ROM 绑定）、`bios-sha.csv`、`notes.md`（两 hunk 位一致论证 + 实测 + 风险）；CAND `bios.bin` 拷入 `candidate/bin/`（47,220 B） |
| 15:40 | 冻结 | `candidate/manifest.json` 写完（WORKFLOW §6 字段齐全）；E 合计 127 文件 / 638 KB / 最大单文件 47,220 B；`pgrep -x -c Vsim`=0 |

## 当前结论（一句话）

正确性全过、指令数结构佐证成立，但**周期收益在 δ_PAD 噪声地板下不可区分，按 profile §4 判「未能判定」，不登记收益**；
本候选可冻结待测，12 题扩样与更强的对照设计需 planner 决定。

## 续跑起点

1. 12 题扩样：`W/c2/runs/{PARENT,CAND}/rom12/` 已有 q00..q11 的 ROM 与 bind，直接 `run1.py` 即可（12 题约 5 min）。
2. 若要重编任何一臂：`W/c2/build/M0` 当前放的是 **PAD 源**，按 `E/B14/build.md` §7 换源重编。
3. 全部中间物（构建树、Vsim、sim_mem*.init、console.raw、被打断的 ABL 目录）都在 `W/c2/keep/` 与 `W/c2/runs/`，未进 E。
## Round 1（H2 单独）· 15:43–15:55

| 时间 | 步骤 | 结果 |
|---|---|---|
| 15:45 | 出 H2-only 源 + 编 CAND | `mk_h2.py` 只改父版第 90 行；diff **1 个 hunk**；`.text` 33,472（父版 33,448，+24 B），`.rodata` 未变 |
| 15:46 | 编 PAD（H2 版） | N=3 个 NOP 一次成型：`.text` 33,476，与 CAND 差 **4 B**（≤16 B 达成） |
| 15:49 | 跑 r1_CAND / r1_PAD × q02/q06 | 4 次运行 rc=0，前后 `pgrep -x -c Vsim`=0；四份 digest 全命中锚点 |
| 15:50 | 汇总裁定 | **Δ = 111,272(q02) / 331,676(q06)；δ_PAD = 17,230 / 69,289；比值 6.46 / 4.79** ⇒ 仍 <10×，按判据「未能判定」，不登记收益 |
| 15:52 | 落盘 | `src/candidate14/`（H2 源 + diff）、`src/pad_r1/`、`C14/per-question-r1.csv`、`C14/summary-r1-q02q06.md`、`C14/runs/{r1_CAND,r1_PAD}/`、`B14/build-r1.md`、`B14/r1_PAD-bios.bin` |
| 15:54 | 冻结 | `candidate/manifest.json` 重写（含 PARENT/CAND/PAD 三个二进制 sha256）、`candidate/notes.md` 重写；Round 0 的 H1+H2 源移到 `src/round0_h1h2/`（未删） |

**Round 1 结论**：H2 单独仍判「未能判定」（6.46/4.79 倍地板），但比 Round 0 的 1.25/1.55 强得多；H1 已被实测否决并移出候选。
未做：12 题（tester 核）、H1-4x 探索臂。
## Round 2（补对照：落位噪声带）· 15:56–16:06

| 时间 | 步骤 | 结果 |
|---|---|---|
| 15:58 | 造 4 个填充变体 | v1 top+8 B / v2 gen+32 B / v3 top+96 B / v4 gen+192 B；`.text` 增量与目标**逐字节相等**（误差 0 B）；源在 `src/pad_r2/` |
| 16:02 | 跑 4 变体 × q02/q06（8 次） | 8/8 `complete=true`，前后 `pgrep`=0/0；**4/4 digest 全等于 PARENT 锚点** |
| 16:04 | 出带 | Δinsn **4/4 精确为 0**；Δcycles：v1 −23,361/−86,471、v2 −487/−728、v3 −1,404/−2,728、v4 −1,156/−1,409 |
| 16:05 | 算倍数 | 带宽 max\|Δcycles\| = **23,361（q02）/ 86,471（q06）**，中位数 −1,280 / −2,068.5，极差 22,874 / 85,743；CAND 的 Δcycles 111,272 / 331,676 → **4.76× / 3.84×** 带宽；CAND 的 Δinsn 31,966 / 95,005 → 分母为 0，**比值无定义** |
| 16:06 | 落盘 | `C14/pad-variants-r2.csv`、`C14/summary-r2-pad-band.md`、`src/pad_r2/`；**候选源与 manifest 未动** |

事实要点：四个变体全部比 PARENT 快（全为负差），带宽由 v1 一个样本撑起；动态指令数对落位完全免疫。
## Round 3（记账补登，不动候选、不跑仿真）· 16:38–16:44

| 时间 | 步骤 | 结果 |
|---|---|---|
| 16:39 | 自算 5 个对照臂的 SHA | pad_v1..v4 + ABL 的 `bios.elf`/`bios.bin` 共 10 条，**本实现者重算，未抄 tester 的 CSV**；同时复核候选三 SHA |
| 16:40 | 候选身份复核 | 源 `21697dbd…`、`bios.bin` `fc684ab9…`、`bios.elf` `65bed3ed…` —— **与 rev1 逐字相同**，候选未被动过 |
| 16:42 | manifest rev2 | 加 `manifest_rev: 2` 与 rev2 note；`arms` 从 3 臂扩到 **8 臂**（补 pad_v1..v4 + ABL，每臂含 name / elf sha / bin sha / 字节数 / `.text` 相对 PARENT 的字节差 / 用途）；notes.md 的 sha 同步更新为改后的值，并追加同样一句声明 |
| 16:44 | 出 diff | `B14/manifest-rev2.diff`（rev1 → rev2，81 行）；`pgrep -x -c Vsim` = 0（本轮未跑任何仿真） |

未做：未跑 Vsim、未重编、未改 `src/`、未动 `C14/runs`。
