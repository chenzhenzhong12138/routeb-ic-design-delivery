# S7 交接（三段）

    状态: **BLOCKED(env)** —— A1/A2 完成，A3–A5 因主机权限与 WSL 双重阻塞未开工；B/C/D 全部 NOT_RUN
    时间: 2026-11-23 21:42 → 22:58（约 75 min / 预算 5 h）
    交付影响: **零**（无新数字、无候选替换、既有证据零写入）

## 已确认（可当硬事实引用）

1. **三个已知源码身份一致**：combo `b3ccf5cb…8225b`（11,195 B）、quant `2b586357…29fc2`（11,887 B）、V5 `1f8ade4e…83512`（11,721 B），与 profile §3.1 及 S4/T10 登记值逐字符相同。证据：`S7/A/identity.md` §1。
2. **两条父链可机械复现**：从 combo 分别套 T10 patch / p3 patch，逐字节得到 `candidate.c` 与 `V5_nano.c`（`git apply` rc=0，须关 autocrlf）。证据：`S7/A/identity.md` §2、`S7/A/src/patches/normalized-*.patch`。
3. **叠加源 M0 存在且是正交叠加**：`S7/A/src/combined_nano.c` 12,413 B / `c20ddd35…284c0`；双差判据两条 PASS（反打回 V5 与 candidate 均逐字节相同）；planner 另行用 `git diff -U0` 行集复核，`combo→quant` 与 `V5→M0` 都是 34 行且完全相同。证据：`S7/A/merge.md`。
4. **阻塞是环境层，不是实现层**：①交付树外与交付树内**子进程**写都被拒（只有 DSH 写工具能落盘）②`wsl.exe -d Ubuntu-24.04` → `Wsl/E_ACCESSDENIED`（服务 Running、distro 已注册、vhdx 可读）③权限升级被运行时拒绝（`the user rejected escalating…`）。证据：`S7/A/self-check.md` §1/§6。
5. **本轮零副作用**：0 构建、0 运行、0 删除、0 次旧证据重跑；5 个受保护文件 SHA 前后一致（planner 复算同值）；归档 Vsim `aab301bb…f224cf` 未动。

## 给下一轮的输入

1. **解封条件（缺一不可）**：会话/人必须能（a）写 `D:\RouteB-work\T11-20261121-S7`（或任何可写的构建根，且构建根必须与 S4 同样的工具链）（b）启动 WSL `Ubuntu-24.04` 并跑 `riscv64-unknown-elf-gcc`。两条任一不满足，A3–A5 仍做不了。
2. **照抄即可的命令**：`S7/A/build-commands.md` 已把 A3–A5 写成可逐条执行的形态，解封后剩余工作量约 **15–20 min**（4 次裸建 + 4 次 q02 冒烟为主）。
3. **四组冒烟是 B 的入场券**：q02 的 4 份 digest 必须等于 `S4/C/runs/q02/C/console.norm.digest`；在此之前不许开 B。
4. **不要重算口径**：B 的配对三态（PIN_EXACT / PIN_FUNC_ALIGNED / REORDER_INFEASIBLE）、漂移门 `D = max(drift, 0.58) pp`、12 题等权平均、10% 只记录——都已冻结在 `run/profile.md` §3，直接用。
5. **两个坑**：git 默认 `autocrlf=true` 会把 `git apply` 写出 CRLF 造成假失败；中文路径经 pwsh `-Command` 传参会按 GBK 复编码，用 Python(UTF-8) 或带 BOM 的 .ps1。

## 仍未解

1. **四问全部未答**：量化复用增量、V5 增量、叠加是否优于 V5、12 题与 GPU——没有任何本轮的 cycles/digest/符号表。T10 的 +14.4% 与 S4 的 9.1012 pp **不得**当作本轮结论。
2. **M0 只是文本层成立**：未编译、未冒烟；§3.1 的数值合同（int8×int8→int32 精确 + quantize 确定性）缺运行级证据，A-F5 未写。
3. **配对是否可行仍未知**：需要符号表才能判 PIN_EXACT / PIN_FUNC_ALIGNED / REORDER；S6 已证「落位顺序不同 ⇒ 任何 T 无解」的先例，S7 的四个成员里 quant/combined 都插入了一个新函数，是否引发同样的序变化**尚未验证**。
4. **本会话的权限边界未变**：`workspace-write`、审批不可用；下一轮若仍是同一运行环境，不要重复「升级重试」，直接换执行环境或换人。
