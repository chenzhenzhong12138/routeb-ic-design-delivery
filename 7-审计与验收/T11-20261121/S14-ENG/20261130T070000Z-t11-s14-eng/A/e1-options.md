# A/e1-options.md · E1（来源绑定）补齐方案

> 产出者 `s14e1`（2026-11-30）。**只出方案，不执行任何 git 写操作**；交付树零改动。
> 实测原文见同目录 `e1-probe.txt`（命令 + 退出码 + 输出逐字）。

## 1 现状（实测，可复算）

| 项 | 实测 | 原文 |
|---|---|---|
| git 版本 | `git version 2.54.0.windows.1` | `e1-probe.txt` §git --version |
| `git rev-parse --verify HEAD` | **exit 128**，`fatal: not a git repository (or any of the parent directories): .git` | 同 |
| `git status --porcelain` | **exit 128**，同一条 fatal | 同 |
| workroot 及**全部祖先目录** | 均无 `.git`（脚本自 cwd 逐级上溯到盘根） | 同 §向上查找 .git |
| 树内 `9-GPU复现/vortex/.git` | **目录存在但当前不可用**：缺 `refs/`，git 直接判 `not a repository`，**HEAD 与 porcelain 都拿不到**（tester Round 0/1 实测）。`S0/SOURCE-BINDING.json` §gpu.source 里记的 `b8c5a243…` 与 2,430 行是 **2026-11-21 的历史记录**，本轮**未复现**，不得当作现有事实引用 | tester 实测；历史记录见 `S0/SOURCE-BINDING.json` |
| S0 已下的结论 | `cpu.git.repository = false`，CPU 侧改用内容寻址，verdict = `SOURCE_BOUND_BY_CONTENT` | `S0/SOURCE-BINDING.json` §cpu.git / verdict |

E1 要四个字段：① Vsim SHA ② 源 SHA ③ 工具链版本串 ④ **git HEAD / porcelain**。
①②③ 有成熟取法（S13 `A/identity.md` 已取到，本轮 c1 同法重取）；④ 在 workroot 层面**恒不可得**——
不是本轮缺证，是这棵树从未是仓库。S13 记的 `exit 128` 与本轮实测逐字一致。

## 2 方案 A · 在 workroot 内 `git init`

- **改了什么**：在 `<workroot>` 新建 `.git`；`.gitignore` 排除重资产（`8-本轮实验/**`、`9-GPU复现/tools/**`、`student-mini-v1-cpu-gpu/**`、`__pycache__`）；只 `git add` 绑定所需最小子集（判据文档 + 工具脚本 + 源 + 候选源 + 本轮 E_*/relay 记录）。
- **能拿到**：真 `HEAD`（40 hex）、真 `porcelain`；且 `.git` 在 `package_delivery.py` 的 `EXCLUDED` 内，不计入 E4 展开体积。
- **代价**：交付树里新增一个隐藏目录（状态变更，非内容变更）；首提交要扫 12,402 个文件 / 1.30 GB，预计 3–8 min（本机为网盘挂载盘，偏慢）；`.git/objects` 另占约 0.3–0.9 GB 磁盘。
- **风险**：① 这是**事后快照**——commit 时间晚于全部证据产出时间，不能证明"证据产出时树是什么状态"，只能证明"收口时树是什么状态"；② 排除目录后 porcelain 覆盖不到它们，绑定不完整；③ 回退要删 `.git`，而"不删除文件"是全项目硬约束，删除动作须用户单独批准。
- **可回退性**：中（依赖一次被批准的删除）。

## 3 方案 B · 不建仓库，用内容寻址绑定（S0 已在用）

- **改了什么**：不建仓库。把 S0 的 `SOURCE-BINDING.json` 扩成每轮一份 `CONTENT-BINDING.json`：工具链版本串 + Vsim SHA + 全部改动文件 SHA + 构建命令逐字 + 时间戳 + **全树状态快照**（可直接复用 `package_delivery.py` 的 `selected_files`：12,402 行 `path/bytes/mtime_ns`，本轮已落盘 `D:/RouteB-work/T11-S14-ENG-20261130T070000Z/plan.json`）。
- **代价**：最低。无写交付树、无新目录、分钟级。
- **为什么可能不满足 E1**：E1 原文要的是「git HEAD/porcelain」四个字。
  1. 没有 commit 对象 ⇒ **没有 HEAD**，只有内容摘要；
  2. 没有 index ⇒ **没有 porcelain 语义**（无法区分"已跟踪被改 / 新增未跟踪 / 已删"）；
  3. JSON 可事后重写并重算 SHA ⇒ 无 commit 链的不可否认性；
  4. 清单可被截断，"未声明的文件没被改"无法自证。
- **可回退性**：最高（纯新增文件）。

## 4 方案 C · 外置 git-dir + 交付树作 work-tree（**推荐**）

```
git --git-dir=D:/RouteB-work/T11-binding-<stamp>.git --work-tree="<workroot>" init
git --git-dir=... --work-tree=... add -- WORKFLOW.md AGENTS.md package_delivery.py audit_delivery.py \
    "7-审计与验收/T11-20261121/ROUTE.md" "…/PLAN.md" "…/INDEX.md" "…/S0/SOURCE-BINDING.json" \
    "<本轮候选源>" "<本轮 E_*/A/*.md>"
git --git-dir=... --work-tree=... commit -m "S14 收口绑定快照"
git --git-dir=... --work-tree=... rev-parse --verify HEAD
git --git-dir=... --work-tree=... status --porcelain -- <同一子集>
```

- **能拿到**：真 HEAD + 真 porcelain，**交付树里不新增任何文件**（`.git` 在 `D:/RouteB-work` 下），因此不触碰"只读交付树"与"不删除"两条硬约束。
- **代价**：一次 15 min 的 implementer 动作 + 一次用户点头（"建立绑定仓库"属于改仓库状态，按任务书须用户批准）。
- **风险**：仍是**事后快照**（同方案 A 的 ①）。必须在记录里写明：「该 commit 记录的是收口时刻**受管子集**的状态，不是证据产出时的 commit，不替代产出时刻身份」。
- **可回退性**：最高（删外部 git-dir 即可，交付树零影响）。

## 5 推荐

**推荐方案 C 为主证 + 方案 B 为副证，方案 A 仅在用户明确要求"交付树自带 .git"时采用。**

理由：C 是唯一同时满足「E1 字面四字段」+「交付树零改动」+「完全可回退」的选项；B 已经在 S0 存在（`SOURCE_BOUND_BY_CONTENT`），补一份 per-run 快照的成本是分钟级，正好补上 C 的"事后快照"弱点（两者时间戳一致、互为旁证）。

- **谁做**：用户点头（1 次，C 的 `init` 动作）→ 收口包 implementer 执行（C 15 min，B 5 min）。
- **预计墙钟**：C 15 min + B 5 min = 20 min。
- **验收判据**：`E/A/git-binding.txt` 内含 `rev-parse --verify HEAD` 的 40 hex 与退出码 0、`status --porcelain -- <子集>` 的逐行原文与退出码 0、以及 `--git-dir` 路径的实参原文；tester 用同两条命令逐字复算，HEAD 与 porcelain 行数完全一致。
- **注意**：无论选哪个方案，**都不许**把"事后 commit"写成"产出时的 commit"，也不许据此改 S13/S14 的既有判据；E1 的判 PASS 权仍在 tester。
