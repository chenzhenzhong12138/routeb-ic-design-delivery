# E/test/s13c1/round1-report.md · Round 1 窄复测（R1–R4 + 体积重计量）

- 被测 manifest：`frozen_at = 2026-11-28T00:48:40Z`，`round = 1`（round 0 为 `2026-11-28T00:24:55Z`）
- 本轮范围：按 `repair-r1.md` 只核 R1–R4 四项 + 体积重计量。**未重跑仿真、未改任何被测文件**。
- 承继依据（为什么可以不重跑）：新 manifest 的 `frozen_evidence` 33 条我**逐条复算，33/33 SHA 相符**（其中 14 条已移出 E，按 `moved_to` 目的路径校验），候选源 `80542997…ad1d7a`、`bios.elf ebc7c05f…42a472`、`bios.bin c47a4cf5…d3352a0` 均未变，`C/runs/CAND/per-question.csv` SHA 仍为 `f9b6f405…cd49` ⇒ round 0 的 F1/F3/F5 数值结论仍然绑定这份 manifest，不需要重测。
- **总判定：BLOCKED**（R1/R2/R4 PASS，R3 通过但归属句需订正；E4 仍超阈值，未闭合）

---

## 1 R1 manifest 按 WORKFLOW `6 逐字段（我按 `6 的字段表自己核，不采信转述）

| 字段 | `6 要求 | 实得 | 判定 |
|---|---|---|---|
| `schema_version` | number 1 | `1` | OK |
| `task_id` | string | `"s13c1"` | OK |
| `frozen_at` | ISO8601 | `"2026-11-28T00:48:40Z"`（可解析） | OK |
| `workroot` | string | `"D:/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"` | OK |
| `candidate.touched_files` | array<string> | 4 条，全在 profile `5 白名单 | OK |
| `candidate.source_sha256` | {path: sha} 字典 | 2 键 → 均为 64 位 hex，值均 `80542997…`（我复算两者一致） | OK |
| `candidate.image_sha256` | sha 字符串 | `c47a4cf5…d3352a0` | OK |
| `candidate.binary_sha256` | sha 字符串 | `ebc7c05f…42a472` | OK |
| `candidate.build_command` | 一字不差的命令 | `cd /mnt/d/RouteB-work/…/software/bios && export COURSE_ROOT=… && make` | OK |
| `candidate.diff_lines` | number | `91`（与 candidate.diff 91 行一致） | OK |
| `frozen_evidence` | array<{path,sha256}> | 33 条，**33/33 SHA 相符**；14 条带 `moved_to` 且目的地校验通过 | OK |
| `no_running_processes` | 布尔 | `true`（notes 另附 `pgrep` 原文） | OK |
| `tokens` | 数组 | `[0]` | OK |
| `notes_path` | run 相对路径 | `"candidate/notes.md"`（文件存在） | OK |

**R1 = PASS。** 字段、类型、必需项、`frozen_evidence` 自洽四项全部满足。

附加字段（`parent`/`run_command`/`hunks`/`runs`/`layers`/`build_note`/`pgrep_at_freeze`/`moved_out_rebuildable`）```repair-r1` 允许保留，未影响上表。

---

## 2 R2 抽样核对（只移不删）

| 项 | 我的实测 | 判定 |
|---|---|---|
| E 现体积 | **228 个文件 / 5,801,321 B**（实现者报 5,801,117 B，差 204 B 为其后写入的 `E4-volume.md`/manifest 定稿） | 与"876→228 文件、≈5.8 MB"一致；`< 10 MB` 达成 |
| 移出目的地 | `D:/RouteB-work/T11-S13-CPU-20261128T0800Z/offloaded/` 实测 **650 个文件 / 559,195,824 B** | 与 `moved_out_rebuildable` 声明字节合计 **逐字节相同** |
| 是否"不删" | `moved_out_rebuildable` **197 条**：目的地在 **197/197**、E 下源路径已不存在 **197/197**；有 `sha256` 的 154 条中抽 6 条实算，**6/6 匹配** | 全部是"移动"而非删除 |
| 清单行数一致性 | `candidate/moved-out.tsv` 非空行 **197** ＝ manifest 移出条目 **197** ＝ 实际移出项 197 | 一致 |
| tester 产物是否被动 | `test/s13c1/report.md`（20,054 B）、`evidence/runjson-dump.json`、`rerun/runs/CAND/q02/{run.json,console.log,console.norm.digest}` 全部仍在 | 未被移、未被删 |
| 只读树 | 本轮未触碰 `M0-candidate/**`、`S7-artifact12/**`（未在其下写任何文件） | OK |

**R2 = PASS。** 抽核的三件（E 现体积、移出件仍在且完好、清单行数=实际移动数）全部成立，且 E/offloaded 两侧字节完全对得上。

（附注：`pkg/7-审计与验收/…` 那条回声路径是我 round 0 第一次 rerun 用相对包根产生的残留，被一并移出，属正确处理。）

---

## 3 R3 体积重计量（我自己按同一命令重跑）

命令（与 round 0 同工具同参数，仅 `--plan-output` 的目标不同）：
`cd <workroot> && python package_delivery.py --plan-output <run>/tools/package-plan-r1-tester.json`

| 项 | 实现者报 | 我独立实测 | 差 |
|---|---:|---:|---:|
| bytes | 1,305,197,329 | **1,305,267,876** | +70,547（0.005%） |
| files | 12,182 | 12,183 | +1 |
| status | PLAN_READY | PLAN_READY | 同 |

算式复核（全部成立）：

- 新值 − 阈值 = 1,305,197,329 − 1,288,490,188 = **16,707,141** ✔ 与 `B/E4-volume.md` 一致（按我的实测则为 16,777,688）。
- 本轮净增 = 新值 − 1,297,166,596 = **8,030,733** ✔。
- 移出量对得上：旧值 1,862,112,235 − 移出声明 559,195,824 = 1,302,916,411；新值 1,305,197,329 比它高 2,280,918 B，即本轮新写的文档（manifest 定稿、E4-volume、bios-sha、moved-out.tsv、package txt）——与"净增 8.03 MB = E 剩余 5.8 MB + 这批文档 2.3 MB"自洽。

复现差的来源（不确定项，如实写）：`package_delivery.py` 的 `EXCLUDED` 含 `'tools'`，故两次 `--plan-output` 都落在被排除目录、不参与计数；我自己写计划文件时未向被测树新增任何文件。最可能是实现者报数时点早于某件约 70 KB 的文件（候选 `candidate/manifest.json` 现值即 70 KB 量级）定稿。差 0.005%，**不改变"仍超阈值"的结论**。

**R3 = PASS（计量与算式可复核）。** 但 `B/E4-volume.md` `4 的**归属句有一处事实错误**，见问题 P-R1-1。

---

## 4 R4 两处订正

### 4.1 ops 解释（与固件源比对）

固件源 `D/probe/build/M0/course/integration/litex/native_nano_bios/student_mini_native_session.c`：`op_cycles[prefill?0:1]` 只在 `attention` 包装里累加（prefill→op1、decode→op2），`op_cycles[2]` 只在 `expert` 包装里累加（op3）。router 的 matmul→quantize+matmul_q 落在 `mini_native_generate` 体内、三个回调之外，**任何 op 段都统计不到**。

- `C/summary.md` 第 88–96 行：已改为"`op_cycles` 只累计 attention（prefill→ops1、decode→ops2）与 expert；router 不在任何 op 段内；ops2 +20,757 不是 M2 的口径迁移，也不是候选回退，三条 op 差值归因不确定"→ **与固件源一致，订正到位**。
- `candidate/notes.md` 第 5 条：同样表述 → **一致**。
- 全文再无"口径迁移"作为结论的表述（只剩 summary `90 那句"round 0 说成口径迁移是事实错误"的自我更正句，属正确用法）。

### 4.2 bios-sha.csv 三行

| 成员 | CSV 的 elf SHA / bytes | 我实算 | CSV 的 bin SHA / bytes | 我实算 |
|---|---|---|---|---|
| M0 | `d467e36b…97108` / 377,888 | 同 | `5aa7a54d…26432` / 46,332 | 同 |
| CTRL | `f070ef4b…3e941` / 378,228 | 同 | `5aa7a54d…26432` / 46,332 | 同（与封存值逐字节相同，CSV 如实写了） |
| CAND | `ebc7c05f…42a472` / 382,784 | 同 | `c47a4cf5…d3352a0` / 47,004 | 同 |

三行 × 6 项（elf/bin 的 SHA 与字节）**全部与我自算一致**。源 SHA 列（M0/CTRL=`c20ddd35…`、CAND=`80542997…`）也与我的复算一致。

**R4 = PASS。**

---

## 5 问题清单（本轮）

| 编号 | 问题 | 差多少 | 建议 |
|---|---|---|---|
| **P-R1-1** | `B/E4-volume.md` `4 把残余 `16,707,141 B` 全部写成"既既有开放门"，并据此判 `BLOCKED(pre-existing)`。实际：**既有部分 = 1,297,166,596 − 1,288,490,188 = 8,676,408 B**；**另一半 8,030,733 B 是本轮保留证据的净增**（E 5.8 MB + 本轮文档 2.3 MB） | 把既有份额说大约 1.93 倍（16.7 MB vs 8.68 MB） | 归属句改成"既有约 8.68 MB + 本轮 8.03 MB"；`repair-r1.md` `1 里"既有开放门约 14.6 MB"同样算错（按其自己的数应为 8.68 MB），建议 planner 一并订正。**结论"仅凭既有开放门就已超线、本候选不承担"方向仍成立**（8.68 MB > 0），故 BLOCKED 的性质不变，只是数字要说对 |
| **P-R1-2** | 同一命令重跑不逐字节复现：1,305,197,329 → 1,305,267,876（+70,547 B / +1 文件） | 0.005% | 量级不影响判定；若要求逐字节可复现，需规定采样时点（测量前不再向树内写文件） |
| **P-R1-3** | `E4 的 1.2 GiB 阈值与工具内置 3 GiB 门仍不一致（round 0 P2 未变） | — | 仍需 planner 裁决；本轮已按"不改阈值 + 减量 + 报残余"执行 |

---

## 6 本轮结论

| 项 | 判定 |
|---|---|
| R1 manifest 按 `6 重写 | **PASS** |
| R2 体积减量（只移不删） | **PASS** |
| R3 重计量 | **PASS**（归属句需订正，P-R1-1） |
| R4 ops 订正 + bios-sha 补行 | **PASS** |
| E4 是否闭合 | **未闭合**：1,305,197,329 B / 1.734→1.216 GiB，仍超 1.2 GiB 阈值 16,707,141 B |

**总 status = BLOCKED**：三项机械修复全部达标，体积已从 1.734 GiB 降到 1.216 GiB 但仍在阈值之上；残余中约 8.68 MB 属既有开放门（不由本候选承担），约 8.03 MB 是本轮保留证据。

## 7 自检

- 这些判定是我算的还是他说的？→ R1 的 14 个字段、33 条 frozen_evidence、197 条移出项、E/offloaded 两侧字节、R3 的 bytes、R4 的 6 项 SHA **全部我自己算/自己跑**；只有"70,547 B 差异的成因"我没能确证，已标为不确定。
- 本轮测的 manifest 与 round 0 是同一份吗？→ 不是（`frozen_at` 变了）。但候选源与两份二进制 SHA 未变、33 条冻结证据 SHA 未变，故 round 0 的数值结论仍可绑定；本轮新增的判定只针对 R1–R4。
