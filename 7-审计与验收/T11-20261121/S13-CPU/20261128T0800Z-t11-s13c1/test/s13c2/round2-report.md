# test/s13c2/round2-report.md · task `s13c2` · Round 2 窄核（只核 P7）

> 复核对象：`candidate/evidence-sha.json`（refreshed_at 2026-11-28T09:47+08:00）、`B/r2/sha-selfcheck.txt`（24,459 B）、`C/ablation.md`、`C/summary-12.md`、`candidate/moved-out.tsv`、`tasks/s13c2/repair-r2.md`。
> 不重测其他项（按指令）。Round 1 的唯一阻塞项是 P7（`frozen_evidence` 两条 SHA/字节过期）。

## 1 结论

| 核项 | 我的实测 | 判定 |
|---|---|---|
| P7-a：`C/ablation.md` 条目 | 清单 `89086fcda294…` / 9,664 —— 与我重算完全一致 | **闭合** |
| P7-b：`C/summary-12.md` 条目 | 清单 `c01f95e50c23…` / 8,524 —— 与我重算完全一致 | **闭合** |
| P7-c：全量 204 条 `frozen_evidence` | 我逐条重算：**204/204 SHA+字节一致，missing=0，mismatch=0** | **闭合** |
| P7-d：14 条 `moved_out` | 与 `moved-out.tsv` 的 rel+sha+bytes **14/14 匹配**；且我按第 4 列 `/mnt/d/…` 换算到 offloaded 实际文件重算 SHA，**14/14 一致**；14 个文件均不在交付树内 | **闭合** |
| P7-e：正文未再改 | `ablation.md` 9,664 B / `89086fcda294…`、mtime 2026-11-28T01:33:55Z；`summary-12.md` 8,524 B / `c01f95e50c23…`、mtime 2026-11-28T01:34:04Z —— 与我在 Round 1 记录的 SHA/字节/时间**逐项相同**，一字未再改 | **成立** |
| P7-f：自检输出可信性 | 见 §2：218 行逐条实数（全 64 位 SHA）、无占位符、自指已显式排除 | **可信** |
| P7-g：未重跑/未改数值 | `E` 下 09:40 之后无其他文件变动；本轮只写 `evidence-sha.json`（25,810 → 28,792 B）与新增 `B/r2/sha-selfcheck.txt`（24,459 B）；`ablation.csv` 12,864 B、`per-question-12.csv` 33,622 B 未变 | **成立** |

**P7 闭合 → 本轮 status = PASS。** `s13c2` 这一包到此：functional PASS、system PASS（T6 于 Round 1 关闭、P7 于本轮关闭）、engineering 仍 BLOCKED（E1 git 缺口 + E4 既有/本轮超限，二者均不属候选本体）。

## 2 自检输出的可信性抽核（不采信它的结论行）

1. **逐条实数**：`sha-selfcheck.txt` 共 235 行，其中 218 行是 `OK  <path>  <64 位 sha256>  <bytes>` 形式，没有「…」省略、没有占位符、没有只给汇总不给明细。218 = 204（树内）+ 14（moved_out）。
2. **与清单交叉**：我把这 218 行解析出来，逐行与 `evidence-sha.json` 比对，**218/218 行的 SHA 与字节都与清单一致（0 行不等）**——即自检不是「结论行自说自话」，明细能反查回清单。
3. **与实际文件交叉**：其中 204 行指向交付树内文件，我逐条重算，**204/204 与磁盘一致**；另 14 行按文首声明「第 4 列为 /mnt/d/… 形式，自检时换算后实算 SHA」，我照此换算到 `D:/RouteB-work/T11-S13C-CPU…/offloaded/` 实际文件重算，**14/14 一致**（例如 `C/runs/CAND/runs/CAND/q02/sim_mem.init` 清单/自检/实际三方同为 `f39497a4…` / 51 B）。
4. **自指**：`sha-selfcheck.txt` **不在** 204+14 之内，文首第 5 行已明写「本文件是自检产出，不入清单（自指），故不在 204+14 之列」，与我在清单里的检索结果一致（`frozen_evidence` 无该路径）。因此不存在「写文件 → 哈希变化 → 清单自指失稳」的问题。
5. 结论行的 `mismatch=0 missing=0 extra=0` 与我独立重算的结果一致，**不是**未经验证的自我断言。

## 3 两条非阻塞缺陷（不影响 P7 闭合）

| # | 现象 | 差多少 | 建议 |
|---|---|---|---|
| D1 | `evidence-sha.json` 的 `refreshed_at` 写 **09:47+08:00**，但该文件实际落盘 mtime 是 **09:37:25+08:00**（`B/r2/sha-selfcheck.txt` 为 09:37:37） | 声明时刻比实际晚约 10 min | 改成实际落盘时刻，或去掉该字段只留 mtime；不影响任何哈希判定 |
| D2 | 新增的 `B/r2/sha-selfcheck.txt`（24,459 B）**不在** `frozen_evidence` 里（按自指规则有意排除），但也没在清单 `note` 或索引里登记其存在 | 1 个新证据文件未被索引；E4 体积 +24,459 B、`evidence-sha.json` 自身 +2,982 B | 在 `note` 或 `B/` 索引里提一句「自检产出见 B/r2/sha-selfcheck.txt，按自指规则不入清单」；体积增量可忽略，E4 判 BLOCKED 的性质不变 |

## 4 我没做的事

- 没有重跑 Vsim、没有重编、没有重算 12 题/四臂的测量值（按指令；且本轮 `run.json`、`console.log`、测量 CSV 的字节与 mtime 均未变）。
- 没有重新执行 `package_delivery.py`（E4 归属句未变，本轮增量仅 +27,441 B，不影响 C1 拆分）。
