# S8-A｜独立复核报告（tester，round 0）

    task_id: S8-A   role: tester（本轮唯一一次，全新上下文）   run: 20261125T114711Z-t11-s8
    判据来源: profile.md §5 §6 §10 + tasks/S8-A/test.md
    复核对象: 7-审计与验收/T11-20261121/S8/20261125T114711Z-t11-s8/A/（实现者 S8-A 证据包）
    复核时刻: 2026-11-25T20:10–20:35+08:00（硬截止 21:50）

## 0. 一句话结论

**PASS** —— 六题 × 两成员共 12 条记录，全部可由原始 console.log 独立重算：117 个对照格与实现者表差 0，digest/步数/token 序列/hidden/logits/CPU_COMPLETE/status 全对，r(q) 逐题用该题自己的 Q0 周期作分母，D1/D2/D3 与三态结论一致；F1–F6、E1–E6、S1–S4 全 PASS（E1 有一处记录缺口，见 §4 备注 1，不影响判定）。

## 1. 六题三指标（tester 自算，取数：console.log 的 STUDENT_NATIVE_CPU 绝对累计 cycles 与 TOKEN 行 elapsed）

| q | Q0 session | M0 session | Δsession | r(q) % | Q0 TTFT | M0 TTFT | ΔTTFT % | Q0 decode | M0 decode | Δdecode % | Q0/M0 digest 一致 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| q00 | 4,128,638 | 4,019,696 | 108,942 | 2.638691 | 2,179,333 | 2,104,068 | −3.453580 | 649,687.3333 | 638,466.0000 | −1.727190 | 是（b32cfaa8…） |
| q02 | 3,343,862 | 3,260,783 | 83,079 | 2.484522 | 1,535,937 | 1,485,680 | −3.272074 | 602,560.6667 | 591,624.3333 | −1.814976 | 是（324c7cb8…） |
| q03 | 6,729,428 | 6,577,412 | 152,016 | 2.258974 | 2,501,471 | 2,413,256 | −3.526525 | 704,619.0000 | 693,987.6667 | −1.508806 | 是（bb19729f…） |
| q06 | 12,179,715 | 11,951,180 | 228,535 | 1.876358 | 3,791,209 | 3,654,347 | −3.609983 | 838,826.3000 | 829,660.3000 | −1.092717 | 是（88953f84…） |
| q08 | 11,075,245 | 10,868,518 | 206,727 | 1.866568 | 3,135,836 | 3,024,341 | −3.555511 | 793,916.6000 | 784,394.7000 | −1.199358 | 是（57d5ba63…） |
| q09 | 6,468,466 | 6,306,442 | 162,024 | 2.504829 | 3,466,397 | 3,340,766 | −3.624253 | 750,456.5000 | 741,361.5000 | −1.211929 | 是（c66bd521…） |

- 聚合（六题等权）：mean r = **2.271657%**，median = **2.371748%**，min = **1.866568%（q08）**；无题变慢。
- 相对变化口径：TTFT/decode 为 (M0−Q0)/Q0，负 = 更快；session 列给的是 Q0 减 M0 的正收益 r(q)，分母逐题为该题 Q0。

### 判停（D1/D2/D3）

| # | 条件 | tester 实测 | 判定 |
|---|---|---|---|
| D1 | 12 条记录 digest == freeze-12q §5 冻结值，且步数/hidden/logits/token/CPU_COMPLETE/status 全对 | 12/12；步数 4/4/7/11/11/5；每步 hidden 16、logits 256；token 序列逐题等于冻结序列；CPU_COMPLETE 各 1 行且 count=步数；status=0 | **成立** |
| D2 | 每题 r(q) ≥ 1.00% | 2.6387 / 2.4845 / 2.2590 / 1.8764 / 1.8666 / 2.5048，最小 1.8666 ≥ 1.00 | **成立 6/6** |
| D3 | session/TTFT/decode 任一题回退 ≤5% | 18 个相对变化全部为负（−1.0927% … −3.6243%），无正值 | **成立 6/6** |
| 结论 | D1∧D2∧D3 | 结论 A：推荐 M0 为后续开发候选，V5 留作回退（不改变晋升 HOLD） | **与实现者一致（agree）** |

## 2. F/E/S 逐条判定（明细与证据文件见 evidence/gates.csv）

| id | 判据 | tester 实测 | 判定 |
|---|---|---|---|
| F1 | 六题 Q0/M0 digest == 冻结值 | sha256(console.norm) 12/12 等于 b32cfaa8…/324c7cb8…/bb19729f…/88953f84…/57d5ba63…/c66bd521… | PASS |
| F2 | 步数/hidden/logits/token/CPU_COMPLETE/status | 全对（见 D1）；另有 run.json n_hidden/n_logits 逐值交叉核对一致 | PASS |
| F3 | r(q) 可复算且与实现者逐值一致（差 0） | 117 格全 0 差；反推分母 = 该题 Q0 周期（舍入内偏差 ≤3.03 cycle），**非共用常数分母** | PASS |
| F4 | D2/D3 判定与数据一致 | 一致（见 §1 判停表） | PASS |
| F5 | 复用记录合法且未改写（8 条，任务书写 6 条） | SHA/mtime 全部 2026-11-24（早于 19:55）；ROM 46,196(Q0)/46,332(M0) 且基线逐字节 == 成员 bios.bin；Vsim aab301bb… 全覆盖；归档↔workroot 副本同 SHA | PASS |
| F6 | 空 digest / 空步 / 异常宽度 | 0 例 | PASS |
| E1 | 来源绑定齐全 | WSL/Vsim/bios×2/源码×2 实测一致；题面 6 份 manifest 直读 prompt_tokens 与 bind.csv 逐题一致。缺口：未落盘 manifest SHA256（§4 备注 1） | PASS |
| E2 | .sv/.v 改动数 | 0（三个根下 2026-11-25 之后无 RTL 写入；sim.v 三处同 SHA） | PASS |
| E3 | ≥6 个旧文件 SHA 与开工前一致 | 18 个（含 A0 12 题记录 q02/q06 的 sim_rom.init 对 a12 reuse-audit 预存值） | PASS |
| E4 | 单实例串行 | pgrep 前后 0；PID 26756/26782/26810/26836；时间线不重叠；复核时 pgrep=0 | PASS |
| E5 | 未写验收结论.json、未改 HTML/INDEX/技术报告 | 0 处（mtime 全早于本轮） | PASS |
| E6 | 证据在新目录、无清理式批量删除 | A/ 仅 11 个文本文件；旧目录无 19:55 后写入 | PASS |
| S1 | 三指标绝对+相对同时报告 | per-question.csv + bare.csv + verdict §3，六题齐 | PASS |
| S2 | 结论落三态之一、措辞合 rubric | 「结论 A：推荐 M0…V5 留作回退」，HOLD 不变，1%/5% 分列 | PASS |
| S3 | 副作用表逐题齐 | Δinstr/Δibus/Δdbus/Δdma 六题齐，tester 复算六个 Δ 全等 | PASS |
| S4 | 边界段：不归因/不外推/不混算 | verdict §7 逐字采用 profile §3；旧数字仅作独立对照，7184546 未出现 | PASS |

## 3. 副作用（tester 复算，与 verdict §5 逐个相等）

| q | Δinstructions | Δibus_bytes | Δdbus_bytes | Δdma_bytes |
|---|---:|---:|---:|---:|
| q00 | −96,366 | +74,272 | −59,336 | 0 |
| q02 | −74,493 | +59,520 | −46,872 | 0 |
| q03 | −139,062 | +123,744 | −83,752 | 0 |
| q06 | −224,154 | +245,984 | −132,104 | 0 |
| q08 | −202,506 | +219,104 | −119,864 | 0 |
| q09 | −149,211 | +129,984 | −91,312 | 0 |

## 4. 与实现者表的不一致清单

**0 处。** 117 个对照格（12 条记录的 cycles/instr/ibus/dbus/dma、六题的 S/T/D 绝对与相对值、r 全精度值、三个聚合格）逐格差 0；bare.csv 12 行、per-question.csv 6 行、results.json 全字段均被覆盖。

记录性备注（**不改变判定**，供 planner/后续审计知悉）：

1. **题面 SHA 未落盘**：profile §10 E1 字面要求「12 题题面 SHA」，A/identity.csv 该行为 `-`/`-`，只写了路径与「可读」。tester 本次自读 6 份 `image-manifest.json`（SHA 见 evidence/term-manifest.csv，prompt_tokens 与 bind.csv 逐题一致），故**绑定实质成立**；但实现者证据里缺这一列，属记录缺口。test.md §4 的 E1 措辞只写「题面」未写「SHA」，与 profile 有措辞出入——若后续按 profile 字面严扣，需 planner 裁决，不必重跑。
2. **A/verdict.md 引用了旧轮数字**（10.5537%、4.9921 pp）与 2.2717% 并列，但明确写「相互独立、不相加、不相除、不互相替换」，且未作分母或结论数字；7184546（X0 分母）在证据中未出现。判为 S4 合规。
3. **F5 任务书写「六条复用记录」，实际复用 8 条**（Q0/M0 各 4 条）；tester 按 8 条全查，无遗漏、无不合规。

## 5. tester 独立核过的 SHA（全表见 evidence/sha-audit.csv，42 项全 MATCH/RECORDED）

旧文件（18 项，均 2026-11-24，早于本轮开工 19:55）：

| 文件 | SHA256 |
|---|---|
| 旧 workroot runs/Q0-q02 sim_rom.init | 6ffe5032bd80b34c42827d271b42b9fd61166385762c9ae00005f2d217d8f179 |
| 旧 workroot runs/M0-q02 sim_rom.init | 44bd474df9e0aac3e0d7fa0d1ad24eb133ed16bc84c64e77e698e20ebb65b371 |
| 旧 workroot B/Q0-q06-bare sim_rom.init | ef6537b8f723906c6af30ea7520a6bdf4fe52f813bb0df9e9b82eece3db58e61 |
| 旧 workroot B/M0-q06-bare sim_rom.init | 4e64a3c56b8ab4b605414e96159e202a5458245aa079ce391748984987112299 |
| 归档 S7-followup A/runs/Q0-q02 console.log | c3ac4727a8f75eb5764eb5d3233d9d58dfc4a531ca5e47ee49596e030f1908a2（与旧 workroot 同名文件同 SHA） |
| 归档 S7-followup A/runs/M0-q02 console.log | b69a2b72c83783ed1e473f9ba7837ffbf97bd547b3be5ab3578c04b0c122f1e0（同上） |
| 归档 S7-artifact12 A/runs/M0/q00 console.log | 824bd37a0137439730a5f7d8a63430b9b78895ea8f963d16e3f000172726a6f0（与该轮 workroot 同 SHA） |
| **A0 12 题记录** A/runs/A0/q02 sim_rom.init | fd24bea73b6f4b8bc4cabb7b65601b945358e1dc83677a4ddb73f457db6cb2a3（== a12 reuse-audit.csv 11-24 预存值） |
| A0 12 题记录 A/runs/A0/q06 sim_rom.init | 26de8159a05b4a219aa3a15a8355de47f3f9b616db8bddbb31d2dd524acc0e7d（== 同上预存值） |
| bios.bin Q0 / M0 | f19bdb63…5681（46,196 B）/ 5aa7a54d…6432（46,332 B） |

新跑 4 份 ROM（== build/Q0/rom/*.init == run 目录 sim_rom.init）：

| q | SHA256 |
|---|---|
| q00 | 346de765faca54dd6e261687c1f0c6146b499fb3baa238ad3cf5f5b17a1c87e3 |
| q03 | a469923d06b75bda8157d767e48c386d44f5efdeffab5c6267bf40450ab117a7 |
| q08 | 4e63bf41967cb98bebdde1b3132dd78ec38035e796814ae06634b106c67a63f3 |
| q09 | 3f21e629684e522b12af77a012275ce523e91f60ddb60e47b0d0332fbe8dcffc |

新跑 4 份 console.log（tester 现算，见 evidence/sha-audit.csv 末四行）：

| q | SHA256 |
|---|---|
| q00 | 37103dfadbde7a991cde008ad552289528e1f6994a7b8939e20d536d40ebd5a3 |
| q03 | 95e089029979da2299ac9693c89e7f46eec4c296b6c0d56973b31069ade1d55f |
| q08 | c10fa7d01f02b5fd90ff50d4c33e7fd164af37c20e125ae286f0fef7b5ec732e |
| q09 | caeb7796a8df2bf690d4f6825d56db6a09c58cde6298156d18c340272a6bd4ff |

Vsim：8 处（4 个旧 workroot 目录、a12 workroot M0/q00、a12 preflight、新 build_root preflight、新跑 run 目录）全部 = aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf。

## 6. 防糊弄三检查

1. **真跑还是抄的**：新跑四题（Q0 q00/q03/q08/q09）console.log 的步数 4/7/11/5 与 token 序列（23 52 109 4 / 67 73 58 30 68 8 4 / 67 69 84 97 90 56 71 51 82 8 4 / 92 16 15 8 4）逐题等于冻结值；run.json wall_s 17.7/26.1/39.1/22.0（和为 104.9 s，与 20:03:11→20:05:01 的 110 s 相容）、PID 四个互不相同、pgrep 前后皆 0；run.json 的 cycles/ttft/decode 与 console 重算逐值一致。**无交叉复用同一 pid 的迹象。**
2. **分母是不是每题自己的**：由 per-question.csv 的 r_pct 与 Δsession 反推分母，得 4,128,638.03 / 3,343,862.52 / 6,729,426.72 / 12,179,711.97 / 11,075,246.12 / 6,468,465.51，与各题 Q0 session 的偏差 ≤3.03 cycle（相对 2.5e-7），全部可由 r_pct 的 6 位小数舍入解释。**不是共用常数分母。**
3. **有没有混进 A0/C0**：`10.5537`、`4.9921` 仅出现在 verdict.md §7 边界段，且被明写为「相互独立、不相加、不相除、不互相替换」；`7184546`/`7,184,546` 在 A/ 与 evidence 中 0 次出现。**未作分母或结论数字。**

## 7. 我证不了的项（不写「应该没问题」）

1. **未重跑任何仿真**：受硬约束（不重跑/不重封存），tester 不产生新仿真数据；M0 侧 6 条记录无法在本机重放，只能靠 console.log/run.json/ROM 内容/CRC/Vsim 与 sim.v 的 SHA 及副本一致性佐证。
2. **题面 archive 的 SHA 未在实现者证据中落盘**：我补算了 6 份 manifest 的 SHA（evidence/term-manifest.csv）并核对 prompt_tokens，但这是 tester 的数据，不是实现者证据的一部分。
3. **Vsim 二进制本身不可反查**：只能核 SHA = aab301bb…，无法证明该二进制行为无篡改（与所有旧轮同一件）。
4. **「同一时刻只有一个 Vsim」**：只能由 pgrep before/after、PID 不同、时间区间不重叠、复核时 pgrep=0 推断；缺少运行期连续采样。
5. **「无清理式批量删除」（E6）**：无开工前全树快照，只能核旧 reuse 目录文件齐全、mtime 未变、无 19:55 后写入。
6. **bios 的编译过程**：bios.bin 是只读复用件，无法反推其编译链；身份只由 SHA 与 ROM 零差异（q08）成立。

## 8. 方法（可复现）

- 逐条读 `console.log`，正则抓 `STUDENT_NATIVE_CPU status=…` 行取绝对累计 cycles/instructions/ibus_bytes/dbus_bytes/dma_bytes；抓全部 `STUDENT_NATIVE_TOKEN step=… elapsed_cycles=…` 行取 TTFT（step0 累计值）与 decode（相邻 elapsed 差均值）；步数 = TOKEN 行数。
- digest：对每条记录的 `console.norm` 现算 sha256，与 freeze-12q §5 及 console.norm.digest 文件三方比对。
- 身份：`sim_rom.init` 每行 8 hex 视为 32-bit 小端字（11549 行 = 46,196 B / 11583 行 = 46,332 B），重组二进制后与成员 `bios.bin` 逐字节比对，并验尾部 CRC32；与 bind.csv 的 init_sha256 / crc32 对表。
- 未使用实现者的 per-question.csv/results.json 作为取数来源，仅作被核对象；run.json 只作交叉核对。
