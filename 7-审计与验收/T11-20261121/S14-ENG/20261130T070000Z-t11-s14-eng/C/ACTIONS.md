# C/ACTIONS.md · 工程开放门一页动作表（s14e1）

## 冻结声明 · Round 1（2026-11-30T15:16+08:00）

| 项 | 内容 |
|---|---|
| round | **1**（Round 0 被 tester 判 FAIL，四条失败项） |
| 改了什么 | ① 删除 Round 0 误落的 `<workroot>/__pycache__/package_delivery.cpython-311.pyc`（16,956 B，sha256 `3c5e9adc…7121`）及删空后的空目录，前后清单见 `B/pyc-cleanup.txt`；② `B/c0-gap.md` 与本表 C0 行：C0 固件份数 2 → **3**（补 `frozen-combo-8` 那份，14 个候选逐个算 SHA 实核）；③ `A/e1-options.md`、`A/e1-probe.txt`、本表 E1 行：撤掉「vortex 有 HEAD/porcelain」的不可复现说法，改为「`.git` 存在但缺 `refs/`，HEAD/porcelain 不可复现」；④ `B/e4-measured.txt` §0 补 `python -B`/`PYTHONDONTWRITEBYTECODE=1` 纪律，§5 自述清单按事实改写（6 份 33,413 B + 1 个 pyc，现已归零） |
| 没改什么 | 三份方案的结论、数字、推荐顺序一律未动（E1 仍推荐方案 C；E4 仍推荐移 16 份 `obj_dir/Vsim`；C0 仍判「可补」）；未动交付树其它任何文件；未 `git init`；未跑 `Vsim`；未改源码；未写 `验收结论.json`；未更新 HTML/INDEX；未冻结 manifest |
| SHA 清单 | Round 0 **未写过** sha 清单文件，故无清单需要更新；本轮新增证据 `B/pyc-cleanup.txt` 内含被删 pyc 的 SHA 与前后 `ls` 原文 |

> 产出者 `s14e1`，2026-11-30。**本包只出方案，未执行其中任何一项**：未 `git init`、未移动/删除交付树任何文件、未跑 `Vsim`/`native_nano`、未改源码、未写 `验收结论.json`、未更新 HTML/INDEX。
> 数字来源：`A/e1-probe.txt`、`A/e1-options.md`、`B/e4-measured.txt`、`B/e4-options.md`、`B/c0-gap.md`。

| 事项 | 现状 | 方案 | 前置条件 | 谁做 | 预计墙钟 | 验收判据 | 风险 | 本轮执行 |
|---|---|---|---|---|---|---|---|---|
| **E1 来源绑定** | workroot 及全部祖先目录**无 `.git`**；`git rev-parse --verify HEAD` 与 `git status --porcelain` 均 **exit 128**（fatal: not a git repository）。树内 `9-GPU复现/vortex/.git` 目录存在但**当前不可用**（缺 `refs/`），HEAD/porcelain **不可复现**（tester 实测；`S0/SOURCE-BINDING.json` 的 `b8c5a243…`/2,430 行是 2026-11-21 历史记录，本轮未复现）。S0 已判 `SOURCE_BOUND_BY_CONTENT`：①②③可得，④（HEAD/porcelain）恒不可得 | **C（推荐）**：外置 git-dir + 交付树作 work-tree（`git --git-dir=D:/RouteB-work/T11-binding-<stamp>.git --work-tree=<workroot> init/add/commit/rev-parse/status`），交付树零新增文件，字面拿齐四字段；**B（副证）**：补 `CONTENT-BINDING.json`（工具链版本串 + Vsim SHA + 改动文件 SHA + 构建命令 + 全树 12,402 行 path/bytes/mtime 快照）；**A（备选）**：workroot 内 `git init`，须用户批准且回退要删 `.git` | 用户点头 1 次（建立绑定仓库算改仓库状态）；写权限到 `D:/RouteB-work`；不得写交付树 | 用户点头 → 收口包 implementer（方案作者不执行） | **C 15 min + B 5 min = 20 min** | `E/A/git-binding.txt` 含 `rev-parse --verify HEAD` 的 40 hex + exit 0、`status --porcelain -- <子集>` 逐行原文 + exit 0、`--git-dir` 实参原文；tester 用同两条命令逐字复算一致 | ① 事后快照 ≠ 产出时刻身份，**必须写明不得据此改既有判据**；② A 的回退要删 `.git`，与"不删除文件"硬约束冲突；③ B 无 commit 语义，单独用仍可能判 NOT_APPLICABLE | **否** |
| **E4 展开体积** | 实测 **1,306,056,678 B**（12,402 文件），阈值 1,288,490,188，**超限 17,566,490 B**；其中既有超限 8,676,408 B（与 S13 记录逐字一致），自 S13 起点净增 8,890,082 B。超限主体是**证据本身**（`8-本轮实验` 981,989,077 B 占 75.19%），不是垃圾 | **A1（推荐）**：把 `8-本轮实验/*/soc/gateware/obj_dir/Vsim` 的 **16 份**（每份 11,848,488，同一 SHA）冷存 → 移出 189,575,808 B，移后 1,116,480,870 B，余量 172,009,318 B；**B**：冷存两个已被取代的 GPU 物理映射目录（188,854,682 B）；**D**：收口后冷存 `7-审计与验收/relay-runs`（26,452,682 B，AGENTS §6 本就不进包）；**E = A1 + D**（216,028,490 B） | 用户批准一次批量移动；按 `CLEANUP.md` §3 先出 `COLD-MANIFEST.csv` 与试运行清单；冷存目标 `D:\RouteB-cold\T11-<时间>\`；**不得删除任何封存证据** | 用户批准 → 独立执行包（1 人） | **60–90 min**（含清单、试运行、移动、`audit_delivery.py` 复验、回滚脚本） | 移动后重跑 `inventory()` 得 **≤1,288,490,188 B**；`python audit_delivery.py` 返回码与移动前一致；随机 20 条证据 SHA 复核通过；`COLD-MANIFEST.csv` + `RESTORE.ps1` 齐备 | ① 引用失效：某些 `status.json`/`验收结论` 指向 `obj_dir/Vsim` 路径 → 用 COLD-MANIFEST 记录补偿，不做断链；② 方案 B 需先核 `5-技术报告` 引用（**本包未核**）；③ 阈值本身是冻结判据，**不得改阈值凑 PASS** | **否** |
| **C0 缺 10 题** | 课程基线 C0（`combo_nano.c` `b3ccf5cb…8225b`，bios `026855f4…f248` / 45,996 B，bare）只覆盖 **2/12**（q02 = 3,729,137；q06 = 13,215,771），缺 `q00,q01,q03,q04,q05,q07,q08,q09,q10,q11` 共 10 题 | **可补，不需用户提供任何资料**：固件（树内 **3 份**，SHA 实核一致）、`bios.elf` 376,212 B、`rom12.py`、题面归档（74 文件 / 367,854 B，逐题 `image-manifest.json`）、`Vsim` `aab301bb…`、12 题 digest 锚点 **全部在位**。按 `rom12.py --bid C0 --questions 00,01,03,…` 逐题重生 ROM 后串行跑 10 次 | **独占 Vsim 名额**（当前被 `s14c1` 占用）；planner 派名额；先核 C0 `elf↔bin` 同源（`nm` 的 `student_mini_native_session` 唯一） | planner 派名额 → c2 或独立 e2 包 implementer | **10–15 min 运行 + 5 min 落盘 ≈ 20 min**（外推，非实测） | 10 题 digest **逐题**等于 12 题锚点；`run.json`/`console.log`/`rom_sha256`/`pgrep_before,after.txt` 齐全；`R(q)` 可按下式复算且分母为**该题自己的** C0 session；覆盖率 2/12 → 12/12 | ① 抢仿真名额（全局硬约束：同一时刻只一个 Vsim）；② 任一题 digest ≠ 锚点即 `voided`，最多重试 1 次，**不许拿 2 题冒充 12 题**；③ 单题超 180 s 必须 kill 并记 timeout；④ 新增证据须 <2 MB 以不恶化 E4 | **否** |

## 附：三条硬结论

1. **E1 不是缺证，是这棵树从来不是仓库。** 方案 C 能在**不改交付树**的前提下拿到真 HEAD/porcelain；但要接受"事后快照"这个语义限制，且判 PASS 权在 tester。
2. **E4 不可能靠"清垃圾"闭合。** 1.2 GiB 的门与"保留全部封存证据"直接冲突：全部可移项合计仅约 437 MB（A2+B+D 上限，含重叠），而证据本体约 1.09 GB。要么按 A1 移工具副本（可立即达标，余量 172 MB），要么由用户重新裁定阈值——**本包不改阈值**。
3. **C0 的 10 题完全是能力问题，不是资料问题。** 所有材料都在树内且 SHA 可核；唯一阻塞是全局唯一的仿真名额。

## 附：本包未做（防止误读）

- 未 `git init`、未建 `D:/RouteB-work/T11-binding-*.git`。
- 未移动/删除/重命名交付树内任何文件；未创建 `D:\RouteB-cold`。
- 未跑 `Vsim`/`native_nano`；未改任何 `.c/.h/.sv/.v/.cu`。
- 未运行 `audit_delivery.py`（避免其写入交付树；其返回码由 E4 执行包在移动前后各跑一次）。
- 未让 `package_delivery.py` 写进交付树（`--plan-output` 指向 `W_eng` 会被工具 assert 拒绝，改用等价驱动；见 `B/e4-measured.txt` §0）。
