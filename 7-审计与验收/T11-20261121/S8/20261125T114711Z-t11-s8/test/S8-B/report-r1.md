# S8-B · r1 复测报告（test/S8-B/report-r1.md）

    task_id: S8-B   role: tester（同一个 test-s8b）   round: 1   run: 20261125T114711Z-t11-s8
    复核对象: B/ 的 r1 版本（identity.csv / gap.md / reconcile.md / s1-recompute-12.csv / evidence-r1.md）
    只读：未跑仿真、未编译、未改 A/ 与旧证据；只写 test/S8-B/

## 1. 结论

**PASS。** 三件必做全部由我独立复现：Vsim 本体确认在 baseline 包内（11,848,488 B / aab301bb…f224cf）、3 题从 S1 console 重算与 s1-recompute-12.csv 逐值差 0、B/ 已无「Vsim 不在包内 / G-3 记录缺失」的现行断言（只有带四栏留痕的历史原判）。B-F4、B-S1 修复成立，回归未破。

## 2. 三件必做（我自己做，不采信实现者转述）

### 2.1 Vsim 本体（核销 G-5 的事实基础）
- 我实算：`8-本轮实验/nano-fixedrom-baseline-…/soc/gateware/obj_dir/Vsim` = **11,848,488 B，SHA256 aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf**，mtime 2026-11-19T15:30:13（包内原件，非新拷）。
- B/identity.csv 第 1 行 vsim 列现在写的是「aab301bb…(11,848,488 B, 包内 soc/gateware/obj_dir/Vsim 实算)」，note 明确「r0 误判为『不在包内』, r1 核销」；reconcile.md §1 表与 §2 哈希行同步改正。
- 判定：identity.csv 已改写为包内路径+实算 SHA+字节，**不是删掉不提**。

### 2.2 从 S1 console 重算 3 题（q00/q03/q11）
| q | 我算 session | 我算 TTFT（step0） | 我算 decode（相邻差均值） | s1-recompute-12.csv | 差 |
|---|---|---|---|---|---|
| 00 | 4,629,536 | 2,538,186 | 697,040.666667 | 4,629,536 / 2,538,186 / 697,040.666667 | 0 / 0 / 0 |
| 03 | 7,419,025 | 2,921,362 | 749,572.500000 | 7,419,025 / 2,921,362 / 749,572.500000 | 0 / 0 / 0 |
| 11 | 5,821,936 | 2,916,162 | 726,386.500000 | 5,821,936 / 2,916,162 / 726,386.500000 | 0 / 0 / 0 |

- 数据源我取 `S1/T-D/console-lines/{00,03,11}.txt`（r1 任务书指定），实现者取 12q/<NN>/console.log；两者同轮同值，交叉成立。
- 绑定复核：12q/00/console.log 实算 SHA = 06d47800…644f3，与 s1-recompute-12.csv 的 console_sha 列、S1/T-D/raw/parent12.json 的 cases[00].runs0.console_sha256 三者相同；q03（2e4f8b86…f97bb7）、q11（14639768…af9713）同样三方一致。
- 判定：实现者「差 0」是真的 0（decode 与 parent-12 的 x100 列差 ≤0.003334 来自整数取整，CSV 已如实列出）。

### 2.3 短语 grep（是否「删掉不提」）
B/ 内命中「不在包内 / G-5 / 记录缺失 / G-3」的行共 11 处，逐处归类：
- **历史原判（留痕必需）**：gap.md:27、gap.md:57（G-5「不在包内」原文）、gap.md:28、gap.md:58（G-3「记录缺失」原文）、gap.md:60（identity 原 note）、evidence-r1.md:21（复述 r0 错在哪）。
- **现状更正**：gap.md:4、33、61（记录缺失 0 条）、evidence-r1.md:7、65、reconcile.md:16/28/49/54（包内 Vsim、parent12 绑定）。
- **无一处**把「Vsim 不在包内」「G-3 记录缺失」当作当前结论；且 gap.md §3/§6 保留「v0 原判 / r1 实测 / 现判 / 证据」四栏 = 留痕合格，不是只改措辞。

## 3. B-F4 = PASS

| 要点 | 判定 | 依据 |
|---|---|---|
| G-5 按实测核销 | 成立 | gap.md §3 第 1 行 + §6 第 1 行；实测 11,848,488 B / aab301bb，我复算一致 |
| G-3 按可读性重分类 | 成立 | gap.md §3 第 2 行；12 题重算差 0（我抽 3 题复现） |
| G-2 核销 | 成立 | 源码 11,195 / 11,721 实算，与我 r0 复算值相同 |
| 三类缺口归类 | 一致 | §4：记录缺失 0 条、从未跑过 1 条（G-1）、口径不符 1 条（G-4）、待确认 1 条（G-6） |
| §5 已得/上限 与结论一致 | 一致 | baseline Vsim 1/1、源码自复算 3/3、原始 console 通道 12/12、记录缺失 0 |

## 4. B-S1 = PASS

- evidence-r1.md §4 有「结论 → 证据（文件 + 字段/行 + 数值）」对照表；gap.md §2 每行新增「证据」列。
- 唯一仍是引用级的两格（C0/V5 的 bios.bin）明确写「引用 profile §4 / S7 A/identity.md」并带字节数，不是空断言；我 r0 已实算 build/C0 = 026855f4…/45,996、build/A0 = 125210f5…/46,132 与之相同，故不构成事实缺口，只标记录等级。
- 未发现新的无证据断言（rubric 引文仍在 contract-check.md，r1 未改该文件）。

## 5. 回归（r1 未改坏）

| 项 | 结论 | 证据 |
|---|---|---|
| B-F1 | 未破 | baseline src 3d45d0a4/10,684、C0 b3ccf5cb/11,195、V5 1f8ade4e/11,721 全部由我重算一致 |
| B-F2 | 未破 | reuse-audit.csv mtime 20:31:05 未改，12 行判定不变 |
| B-F3 | 未破 | baseline 0/12 结论未变（status.json runs=1、包内无 qNN） |
| B-F5 | 未破 | contract-check.md mtime 20:33:12 未改，引文核对沿用 r0 结论（11 条属实） |
| B-F6 | 未破 | term-manifest-12.csv mtime 20:31:05 未改 |
| B-E1 | 未破 | build_root 20:45 后 0 个新文件；无 Vsim/verilator/native_nano 进程 |
| B-E2 | 未破 | A/ 11 个文件 mtime 20:06–20:09 未变；旧 workroot combo/V5 源 mtime 2026-11-24T15:25:24 未变 |
| B-E3/E4 | 未破 | 20:31 后 T11 树内除 B/、test/ 外 0 个文件被改 |

## 6. 我证不了的项

1. C0/V5 的 bios.bin 本轮仍是引用值（来源 profile §4 / S7 A/identity.md），r1 未重算；我用 r0 的实算值交叉，但 identity.csv 的「引用」标记仍在。
2. WSL 侧 pgrep 未执行（只查 Windows 进程与 build_root 文件时间）。
3. 历史删除不可由产物证明；只证了「20:31 后无旧文件被改」。
4. B-E3（未进未授权目录）仍是产物反推，不能证明否定命题。
