# S6-B · 独立测试报告（attempt 2 / 2 · 不可行性独立复核）

- task_id: **S6-B**，role: **tester**（fresh，非 fork），run: `2026-11-23T111836Z-t11-s6`
- 被测冻结件: `S6/B/candidate/manifest.json`（`status=stopped`、`stop_code=SC5_PIN_INFEASIBLE`、`frozen_candidate=null`）
- 我的构建根: `D:\RouteB-work\T11-20261121-S6\tc`（自建；**未读** `tb/`，**未读** `S6/B/test/` 任何残留——本轮开始时该目录不存在）
- 判据来源: `run/profile.md` §3 / §5 / §9-SC5 / §11（P1 细化在 2026-11-23T20:02 与 20:26 两条变更记录里）
- 用时: ~11 min（20:46→20:57+08:00），tool_calls ≈ 28

## 状态：**完成**

## 0. 结论摘要

| 项 | 判定 |
|---|---|
| **B-claim（负结论 PIN_INFEASIBLE 是否成立）** | **PASS**（不可行性 airtight；我给不出任何满足 P1 的落点） |
| **「跳过第 2 次填充构建」是否违规** | **不违规**（正确的 SC5 遵守，不是偷懒；依据是结构性证明，我独立复核成立） |
| 三件重建是否复现 | **是**（三件 rom_bytes + bios/init SHA 与 manifest 逐字节一致） |
| §2.5 ① q08 prompt_tokens=9 | **B 没记错**；9 与 11 是两个量（prompt 长度 vs count） |
| §2.5 ② 三条归档 digest | **全对**（逐字符一致） |
| 发现的缺陷 | 1 个数值错（「matmul 起 129 个」实为 **93** 个）+ 2 个非材料瑕疵（见 §7）；**不影响** B-claim |
| status | **PASS** |

一句话：**实现者的负结论站得住，我无法给出满足 P1 的落点；它少建一次 245 s 的填充构建是省在正确的判断上，不是省掉工作。**

## 1. 自建 tc 根与三件重建（§2.1）

```
cp -r S4/{chain,course,src,tools,preflight}  D:/RouteB-work/T11-20261121-S6/tc/
cp  b/src/combo_nano_pad_h92_t40.c          tc/src/            # 只复制，未改
python3 tools/s4a_build.py --root <tc> --src 'src/combo_nano.c'             --bid C0
python3 tools/s4a_build.py --root <tc> --src 'src/V6_nano.c'                --bid B0
python3 tools/s4a_build.py --root <tc> --src 'src/combo_nano_pad_h92_t40.c' --bid Cp
```

| build | 我的 rom_bytes | 我的 bios_sha256 | manifest 记录 | 一致 |
|---|---:|---|---|:--:|
| C0（父版裸建） | **45,996** | `026855f4…909f248` | 45,996 / `026855f4…` | ✅ 逐字节 |
| B0（V6 裸建） | **46,524** | `56bf2972…4f5ef2fd` | 46,524 / `56bf2972…` | ✅ 逐字节 |
| Cp（父版+92w+40w） | **46,524** | `27a42d83…cb8b88ba1` | 46,524 / `27a42d83…` | ✅ 逐字节 |

- 源码 SHA：`combo_nano.c b3ccf5cb…`、`V6_nano.c e5ddcad1…`、填充源 `99535f5e…3c27920` —— 三者与 manifest / profile §6 一致（我自算）。
- 工具 SHA：`s4a_build.py 3f556197…`、`gen_init.py c50f1e0c…`、`norm_console.py 873dba0f…` —— 与 manifest `tool_sha256` 一致，说明实现者没有改工具。
- 填充源与父版源码的完整 diff **只有 2 行新增**：`.rept 92`（expert 首行）与 `.rept 40`（`return 0;` 之前）；没有别的改动（`evidence/pad_source.diff`）。
- 原始输出：`evidence/build_summary.txt`、`evidence/build_*.json`。

## 2. 符号表与三条算术（§2.2）——全部由我自己的 nm 表重算

数据来源：`evidence/sym_C0.csv`(134 行)、`sym_B0.csv`(135 行)、`sym_Cp.csv`(134 行)，脚本 `evidence/analyze.py`，输出 `evidence/analysis.json`。

| 编号 | 验什么 | 实现者给的值 | 我独立重算 | 判 |
|---|---|---|---|---|
| V1 | 父版 expert | 0x30d8 / 0x224 (548) | **0x30d8 / 0x224 (548)** | ✅ |
| V2 | V6 expert | 0x36c8 / 0x2c4 (708) | **0x36c8 / 0x2c4 (708)** | ✅ |
| V3 | attention.part.0 父 vs V6 | 0x32fc vs 0x30d8 | **0x32fc/0x42c vs 0x30d8/0x42c** | ✅ |
| V4 | V6 独有 bf16_scaled.part.0 | 0x3558 / 0x170，紧邻 expert 之前 | **0x3558/0x170；0x3558+0x170 = 0x36c8 = expert 起点** | ✅ |
| V5 | 预算 | head_pad 需 1520；可用 528；缺口 992 | **1520 − 528 = 992；1520 = 380 words** | ✅ |
| V6 | 总量 | 45,996+1520+160 = 47,676 ≠ 46,524 | **47,676 ≠ 46,524** | ✅ |
| V7 | 顺序 | 父 expert < attention.part.0；V6 相反 | **父 0x30d8 < 0x32fc；V6 0x30d8(att.part.0) < 0x36c8(expert)** | ✅ |
| V9 | Cp 实测 | 134 实例：131 个 0/0，3 个不齐（expert −1520/+368、att.part.0 +1076、attention +1076） | **134 实例、131 个 0/0、3 个不齐，名字与差值全对**（符号方向：Cp−B0） | ✅（但「matmul 起 129」错，见 §7-D1） |
| V8 | 不可能性 | 「任何落点、任何 T 无解」 | **成立，见下**（airtight） | ✅ |

Cp vs B0 的 3 个不齐（我算，`d = B0 − Cp`，与实现者表格符号相反但事实相同）：

    mini_native_scalar_expert            0x30d8/0x434(1076) vs 0x36c8/0x2c4(708)  → d=+1520 / d_size=-368  ⇔ Cp−B0 = −1520 / +368
    mini_native_scalar_attention.part.0  0x350c/0x42c(1068) vs 0x30d8/0x42c(1068)  → Cp−B0 = +1076
    mini_native_scalar_attention         0x3938/0x54        vs 0x3504/0x54          → Cp−B0 = +1076
    matmul                               0x398c/0x11c        vs 0x398c/0x11c         → 0/0

**V8（我自己写的不可能性，两步互不依赖）**

- 前提（任务书授权内唯一的 Cp 构造方式）：Cp = 父版源码 + 插入 nop；nop 只把其后的代码**单调后移**。
  这一条不靠叙述：实测 134 个公共实例里 C0→Cp 的最小位移 = **0**，**没有任何符号前移**（`analysis.json:mono`）。
- **证明 A（与预算、与 T 都无关）**：P1.2 要求除 expert 外全部 0/0，其中含 `attention.part.0` ⇒ 需要 `addr_Cp(att.part.0) = addr_V6 = 0x30d8`。
  但父版里 `att.part.0` 在 **0x32fc**，而插入只会后移 ⇒ `addr_Cp(att.part.0) ≥ 0x32fc > 0x30d8`。**矛盾，无解**。
  这与填充用多少、打在哪里、T 是多少都无关；换任何落点都改变不了「父版 att.part.0 在 expert 之后、V6 在 expert 之前」这个序关系。
- **证明 B（预算）**：P1.3a 要求 `addr_cp + head_pad = 0x36c8`；实测 `addr_cp = 0x30d8` ⇒ head_pad = **1520**。
  P1.1 又要求 `rom_bytes(Cp) = 46,524 = 45,996 + 528` ⇒ head_pad + tail = 528 ⇒ 需 tail = **−992 < 0**。**矛盾**。
- **证明 C（P1.4a 的独立否决）**：我 objdump 复核，expert 首条是 `0x30d8: f9010113 addi sp,sp,-112`（prologue），nop 串实际从 **0x3114** 起、到 0x3284 止；
  0x3248 处是 `0x00000013`（nop），不是父版首条指令。把 asm 写在 C 函数体首行**永远**排在 prologue 之后 ⇒ `[start, start+head_pad)` 全 nop 做不到。
  要成立只能 naked/独立汇编/换 section —— 那是改实现路径，不是「换落点」。
- 我逐个试算过的落点（全部不可行）：(i) 528 B 全打 expert 首行（实测 Cp 就是这一种）；(ii) 头部拆成 expert 首行 + 他处（顺序不变 ⇒ 证明 A 照样成立）；(iii) 把垫片打到 expert 之前 ⇒ expert 与 att.part.0 同步后移，att.part.0 离 0x30d8 更远。
  ⇒ **我无法给出满足 P1 的落点，因此不触发「判 FAIL」的条件。**

**V8 判：airtight**（限「父版 + 填充」这个授权构造空间）。逃逸路径只有四类，全部越界：改源码结构/函数顺序、加 `__attribute__((section))`/naked、改编译选项、改 T（P1.1 会自相矛盾）。这些在任务书 §5 与 profile §5 forbidden 里都是禁止项，不能算「落点」。

## 3. 「不许有补出来的数」（§2.3）

| 项 | 实测 | 判 |
|---|---|---|
| `results.json`：`deltas.per_question` 三项、`delta_pp`、`delta_adjusted_pp`、`cumulative_pp`、`F3a`、`F3b`、`crossed` | 全 `null` | ✅ |
| `results.json`：`metrics.session/ttft/per_token_decode` | 全 `null` + note | ✅ |
| `results.json`：`runs.executed=0`、`roms_generated=0`、`T_attempts=0` | 与实测一致（0 次 Vsim、`B/roms/` 不存在） | ✅ |
| `pairs.csv` 6 行 | 全 `NOT_RUN_SC5`，`run_dir=NOT_CREATED`，digest `n/a` | ✅ |
| `per-question.csv` Δ/累计/F3/session 栏 | 23 列里除 `known_offset_main_pp` 外全 `n/a`；verdict=`NOT_RUN_SC5` | ✅ |
| `bare.csv` session/instr/ibus/dbus | 三行全 `NOT_RUN`（S4 数只作注释对照，未进数据列） | ✅ |
| pgrep 残留 | 我自己查：WSL `pgrep -x -c Vsim`=**0**、Windows `Get-Process Vsim`=**0** | ✅ |

- `known_offset_main_pp` 有值（0.1433 / 0.2095），但它是 profile §3.2 的**预登记常数**不是测量值，且文件里写明了；我重算：`100×3×132×26/7,184,546 = 0.14331` ✅、`p3=38 → 0.209449`（实现者写 0.2095，见 §7-D2）。不算「补出来的数」。
- 没有发现任何被填上的 Δ / cycles / instructions / 三指标。

## 4. 工程项 E1–E6（§2.4）

| 项 | 判 | 依据（原始观测见 `evidence/env_check.txt`） |
|---|:--:|---|
| E1 硬件零改动 | **PASS（限窗口内）** | 交付树内全部 `*.sv/*.v` 最新 mtime = **2026-11-19 18:05:12**，远早于 run 起点 19:18；**无 git，只能证窗口内未写**，不能证历史 |
| E2 `8-本轮实验/**`、S1..S4 零写入 | **PASS** | 最新写入：8-本轮实验 11-21 15:25、S1 11-21 20:33、S2 11-22 04:03、S3 11-22 19:20、S4 11-23 **17:37**，均早于 run 起点 |
| E3 `S6/` ≤20 MiB、无构建产物 | **PASS** | `S6/` 65 文件 **404,397 B = 0.386 MiB**；`S6/B` 下 `.elf/.bin/.init/.o` **0 个**；11 个 `.log` 全在 `S6/A`（profile §1 明确允许原始 console.log） |
| E4 受保护路径未改 | **PASS（限窗口内）** | WORKFLOW.md 11-21、`sources/**` 11-19、ROUTE/PLAN 11-21、EVIDENCE 11-22；`relay/**` 最新 11-23 **19:15**（briefs/S6.md，早于 run 起点 19:18，属 planner 预备） |
| E5 单实例 | **PASS** | 0 次 Vsim（本包与我这轮都没有跑）；无法回溯并发，但 0 运行使其退化；无 `E5_VIOLATION` |
| E6 `T_attempts == 0` | **PASS** | `T=46,524` 未变、`T_attempts=0`、`padding_build_attempts=1 ≤ 3`；三件 rom_bytes 只由填充解释（45,996+528） |

## 5. 两处具体核对（§2.5）

### ① q08 `prompt_tokens=9` vs S4 的「11 步」

从 **S4 交付树归档**（`7-审计与验收/T11-20261121/S4/`，不是 workroot 的 S4）查：

- `S4/C/runs/q08/C/console.log`：
  - `STUDENT_NATIVE_CPU_BEGIN prompt_tokens=9 max_tokens=12`
  - `STUDENT_NATIVE_CPU status=0 **count=11** cycles=… instructions=… ibus_bytes=… dbus_bytes=…`
- `S4/C/roms/q08/C/meta.json`：`prompt_tokens: 9`，`patch_sites: [ {rel:648, rd:11, imm_from:9, imm_to:9}, {rel:716, rd:12, imm_from:9, imm_to:9} ]`
  → 正是任务书说的「`sim_rom.init` 里两个 `addi` 立即数 N」= **9**（两处都 9→9，未改）。

**结论：这是两个不同的量。** `prompt_tokens`（=9）是 prompt 长度参数 N；`count`（=11）是 `mini_native_generate` 的完成次数（p1=1 + p2=10）。任务书里「Q06/Q07/Q08 共 11 步」指的是 **count=11**。
B 的 `per-question.csv` 记 q08 `prompt_tokens=9` 与归档 `prompt_tokens=9` **一致，没有记错**，因此**不构成文档缺陷**；会看起来「对不上」是因为任务书把 count 写成了「步数」而 B 表列名是 prompt_tokens。
（附带：q0/q03 的 7 同为归档 prompt_tokens 口径；B 未把它们混成 count。）

### ② `pairs.csv` 注释里的三条归档 digest

| 归档 | pairs.csv 注释 | `S4/C/runs/<q>/{C,A}/console.norm.digest` 实测 | 判 |
|---|---|---|---|
| q0 | `1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8` | single/C 与 single/A 都是 `1b815094…e7d8` | ✅ 逐字符 |
| q03 | `bb19729f2e93869f8f57056de133bf0478b0e035d32ca43911151c8a9a5796d5` | q03/C 与 q03/A 都是 `bb19729f…96d5` | ✅ 逐字符 |
| q08 | `57d5ba63ff45789e354b95e33ac6a4f33319e4c295c2acadc828b131ece438e2` | q08/C 与 q08/A 都是 `57d5ba63…38e2` | ✅ 逐字符 |

（实现者写的`S4/C/runs/…`指交付树内的 S4，不是 workroot 的 `T11-20261121-S4`；按前者核对全对。workroot 的 S4 里 12 题 run 目录不存在，只有 `runs/C0` 这类单次运行，别读错源。）

## 6. 三清单判定

| 清单 | 项 | 判定 | 理由 |
|---|---|---|---|
| F | F1 逐位一致 | **NOT_APPLICABLE** | 0 次配对运行、无 console、无 Cp/B0 对，逐位比对无对象 |
| F | F2 12 题 | **NOT_APPLICABLE** | 12 题 rom 一份未生成（`B/roms/` 不存在） |
| F | F3 5% 回退 / 双尺 | **NOT_APPLICABLE** | 无 Δ ⇒ `F3a/F3b/crossed` 均 null；不得用裸建水位或 S4 12 题表顶替 |
| F | F4 1000 条 | **NOT_APPLICABLE** | 无运行 |
| **B-claim** | 负结论 PIN_INFEASIBLE 是否成立 | **PASS** | §2.2 V8 证明 A/B/C 三条独立成立，且我给不出满足 P1 的落点；B 的前提与算术（V1–V7、V9）我全部独立复算一致 |
| S | S1 机制未定位是否如实 | **PASS** | `mechanism.md` 写「机制未定位」，没把「落位顺序不同」当收益归因（只当 pin 失败的前提）；Δinstr/Δibus/Δop3 = n/a 与 0 运行一致 |
| S | S2 / S3 | **NOT_APPLICABLE** | 无 console ⇒ 无三指标、无副作用表实测（Δarea/power/timing=0 是结构性结论，本包未宣称别的） |

**B-claim 附带裁定（任务书要求明确写出）**：**implementer 跳过第 2 次填充构建是正确遵守 SC5，不是偷懒。**
理由：再建一次的落点只可能改变 nop 的位置/数量，而证明 A 与二者无关（序关系），证明 B 只与总量相关；第 2 次构建的**信息量为零**。
留痕的流程差异：SC5 字面是「填充落点尝试 ≤3 次后仍有差」才停，本包只试了 1 次就停——用**证明**代替了**尝试**。我复核该证明成立，故不判流程违规；建议 planner 在收尾报告里写明「1 次尝试 + 结构性证明」这个替代关系。
（另注：我这一轮复建 Cp 只用了 **17.6 s**，与此前 245.3 s 的差异是宿主负载，不是产物差异——SHA 完全一致。）

## 7. 缺陷清单（均不影响 B-claim）

- **D1（数值错，需改）**：`pad-scheme.md §4-R4`、`results.json:pin.infeasibility_proofs[3]`、`candidate/notes.md` 都写「从 `matmul` 起的 **129** 个符号 0/0」。实测 **93**：`symbols-diff.csv` 的 `Cp_vs_B0` 共 134 行，`matmul` 在第 **42** 行（0-based 41），其后 = 134−41 = **93**；我另用地址阈值复核 `B0` 中 `addr ≥ 0x398c` 恰为 **93**（134−41）。
  定性结论仍成立（这 93 个确实全 0/0，含 `norm/rope/generate` 及其后），但数字是错的；且 **129 与任务书 V9 一字不差**，说明是抄了 planner 的预判而不是自算 —— 这正是「证据准确性」该扣分的地方，只是它不影响 pin 判定。
- **D2（末位小数）**：`known_offset_main_pp(p3=38) = 0.2095`；我重算 `100×3×132×38/7,184,546 = 0.209449` → 应为 **0.2094**。p3=26 的 0.1433 正确。属 planner 预登记常数、且本轮无 Δ 可用，非材料。
- **D3（计数口径易误读）**：`pin.csv` P1.2 的 expected 写「133/133 全 0/0」、observed 写「131/133…不齐 2 个」，而 `pad-scheme.md`/profile 说「134 实例、131 ok、3 不齐（含 expert）」。两者自洽（P1.2 把 expert 排除在外），但同一包里 133 与 134 并存，建议统一成「134 实例：131 ok + expert 自身 3 条等式 + att.part.0/attention 各 +1076」。
- **D4（非缺陷，已说明）**：`tail_pad` 放在 `return 0;` **之前**（任务书字面是「之后」）。我 objdump 验证：40 words 后 0x3508 处 `j 3344` 跳回函数体，**确实被执行**；若放「之后」会被 GCC 当死代码删掉、总量就不是 46,524。实现者在 `side-effects.md §4` 显式列了这个偏差 → 属如实偏差记录，不是隐瞒。

## 8. VERDICT

**status: PASS** —— B 的 `SC5_PIN_INFEASIBLE` 负结论独立成立（V1–V8 全对、V8 airtight），实现者停得对；但**收尾前必须改掉 D1 的 129→93**（不改判定，只改数字）。

dimensions: functional = **NOT_APPLICABLE**（0 运行）、engineering = **PASS**（E1–E6）、system = **PASS**（S1 如实；S2/S3 NOT_APPLICABLE）。
