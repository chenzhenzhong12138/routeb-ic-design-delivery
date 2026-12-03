# T11-S7 报告 · BLOCKED(env) 收口（一个性能数字都没有）

    run_id:   20261123T134255Z-t11-s7
    起止:     2026-11-23T21:42:55+08:00 → 2026-11-23T22:58+08:00（约 75 min / 预算 5 h）
    结论:     **BLOCKED(env)** —— A 包在 A3（四组裸建）前被主机层挡住两次，第二次是权限升级被运行时拒绝
    交付影响: **零**。没有新数字、没有替换候选、没有改动任何既有证据或交付件

## 0. 一句话

四个版本的「身份」对上了（三个已知源码一个字节不差、两条父版关系用补丁逐字节复现、叠加版第一次造出来并证明它正好是两个改动的叠加），
但**一次构建、一次仿真都没跑成**，所以本轮对「谁快、叠加值不值」没有任何回答；交付件仍是 V5，S4/S6 的数字一个没动。

## 1. 本轮要回答的四问，逐条给结论

| 问 | 本轮结论 | 依据 |
|---|---|---|
| 量化复用（T10 六路→1 次）自己值多少？ | **无数据** | P1 需要 C0/Q0 的受控配对与 q02/q06 运行；0 次构建、0 次运行 |
| T11 V5 自己值多少？ | **无数据（本轮）** | P2 同上；S4 的 9.1012 pp 是旧证据，不是本轮结果 |
| 叠加是否优于现行 V5？ | **无数据** | 叠加源已造出（§3.3），但未编译、未冒烟 |
| CPU 推荐保留哪版？ | **仍是 V5**（因为没出现能推翻它的新证据，不是因为它被证明更好） | S4 冻结候选；本轮未改任何数字 |
| 12 题扩测 / GPU 两题？ | **NOT_RUN** | C 依赖 B 的入围判据；D 依赖 C 收口，均未开始 |

⚠️ 任何「叠加 −x%」「量化复用省 y%」的说法，本轮都**没有**实测支撑。T10 的 +14.4% 与 S4 的 9.1012 pp 都不是本轮的数。

## 2. 时间线（谁在哪一步停的）

| 时间 | 事件 | 结果 |
|---|---|---|
| 21:42 | run 开，planner 冻结 profile/plan，dispatch #1 = spawn_agent(S7-A) | — |
| 21:50 | impl-a 起，A1/A2 完成（身份、父链、M0 构造与双差判据） | **PASS（文本层）** |
| 22:05 | A3 尝试建 `D:\RouteB-work\T11-20261121-S7` → UnauthorizedAccessException；A5 需 WSL → `Wsl/E_ACCESSDENIED` | **BLOCKED(env)** |
| 22:24 | planner 判定「环境层、非实现层」，发 followup_task round=1，一次性 `danger-full-access` | 派发 |
| 22:26 | 运行时报文：`the user rejected escalating this command to "danger-full-access"`，命令未执行 | **BLOCKED(approval_unavailable)** |
| 22:30–22:58 | planner 复核 A1/A2 与零写入，收口 | 本报告 |

## 3. 已完成且可复核的部分

### 3.1 身份（A1）

| 成员 | 文件 | 字节 | SHA-256 | 与 profile §3.1 |
|---|---|---:|---|---|
| C0 combo | `...S4/src/combo_nano.c` ≡ `T10/A/parent.c` | 11,195 | `b3ccf5cb…8225b` | 相同 |
| Q0 量化复用 | `T10/A/candidate.c` | 11,887 | `2b586357…29fc2` | 相同 |
| A0 V5 | `...S4/src/V5_nano.c` | 11,721 | `1f8ade4e…83512` | 相同 |
| M0 叠加 | `S7/A/src/combined_nano.c` | 12,413 | `c20ddd35…284c0` | 本轮登记 |

归档 Vsim `aab301bb…f224cf`（11,848,488 B）本轮**只读核对，未重建、未替换**（planner 复算同值）。

### 3.2 两条父链（A1）

- `combo + parent-to-candidate.patch` → 逐字节等于 `candidate.c`（11,887 B，SHA 2b586357…）。
- `combo + p3-v3.patch` → 逐字节等于 `V5_nano.c`（11,721 B，SHA 1f8ade4e…）。
- 两个原件的头部是 WSL 转义串/含注释行，不能直接 `-p1`；规整头后 `git apply` rc=0，且必须 `-c core.autocrlf=false -c core.eol=lf`（否则写出 CRLF 造成假失败——本轮首跑就踩到，已留痕）。

### 3.3 叠加版 M0 的构造与「双差判据」（A2）

- 起点 = V5；套 T10 的两个 hunk（新增 `matmul_q`；session 投影段 6 次 `quantize` → 1 次 + 6 次 `matmul_q`）。
- 判据：`dM.patch` 反打 M0 → 逐字节等于 V5；`dQ.patch` 反打 M0 → 逐字节等于 `candidate.c`。两条都 PASS。
- **planner 独立复核**：用 `git diff --no-index -U0` 取 `+/-` 行集，`combo→quant` 与 `V5→M0` 都是 **34 行、集合完全相同**，落点同在 `quantize` 之后与 `mini_native_generate` 投影段。
  ⇒ M0 是文本层的正交叠加，没有第三处改动。**但这只到文本层**：未编译、未运行、未做任何数值验证。

## 4. 未完成（全部 NOT_RUN，原因同一：构建链与仿真链同时缺失）

| 步骤 | 内容 | 状态 | 原因 |
|---|---|---|---|
| A3 | 四组裸建（C0/Q0/A0/M0） | NOT_RUN | 构建根不可写；WSL 不可启动（无 riscv64 gcc） |
| A4 | `nm/objdump` 取证、4×12 逐题 ROM 绑定 | NOT_RUN | 无产物即无符号表；ROM 需 `bios.bin` |
| A5 | q02 冒烟 ×4、归一化、digest 比对 | NOT_RUN | 归档 Vsim 为 ELF64 x86-64(Linux)，Windows 无法执行 |
| B | 四组小板 + P1–P4 + 漂移 + 第二布局 | NOT_RUN | 依赖 A 的符号表与 4 组产物 |
| C | 12 题 + 独立复核 | NOT_RUN | 依赖 B 的入围判据 |
| D | GPU 两题 | NOT_RUN | 依赖 C 收口且有预算；本轮无 |

本轮 **0 次构建、0 次 Vsim、0 个 cycles、0 份 digest、0 张符号表**。

## 5. 阻塞的机械证据（三条闸，逐条有原样输出）

| # | 闸门 | 原样证据（出处） |
|---|---|---|
| 1 | 交付树外不可写 | `New-Item -Force D:\RouteB-work\T11-20261121-S7` → `UnauthorizedAccessException / 对路径的访问被拒绝`（A/self-check.md §1.1） |
| 2 | 交付树内**子进程**也不可写（只有 DSH 写工具能落盘） | `python _identity_check.py` → `PermissionError: [WinError 5]` 写 `S7/A/src`；同一脚本写 `%TEMP%` 全部成功（§1.2） |
| 3 | WSL 发行版不可启动 | `wsl.exe -l -v` / `-d Ubuntu-24.04 -- echo hi` → `Wsl/E_ACCESSDENIED`；同时 `WslService Running`、distro 已注册、`ext4.vhdx` 可读（§1.3） |
| 4 | 无 Windows 替代链 | `riscv64-unknown-elf-gcc / make / patch` 均无；归档 Vsim 首 20 字节 `7f 45 4c 46 … 03 00 3e 00` = ELF64 Linux x86-64（§1.4/§1.5） |
| 5 | 权限升级被运行时拒绝 | `the user rejected escalating this command to "danger-full-access"; it stays denied`（self-check §6） |

因为闸 1、2 是**进程级写权限**，把构建根换到交付树或 `%TEMP%` 都不解决闸 3/4（没有编译器、没有能跑的 Vsim）；
而换工具链/换仿真器会让数字与 S4/S6 不可比。这是本轮选择收口而不是绕路的原因。

## 6. 为什么不用旧数字补上四问

- T10 的 +14.4% 是在 T10 的工具链/镜像/二进制上测的，不是「C0 vs Q0 在本轮受控配对」的结果；
- S4 的 9.1012 pp 是 V5 vs combo 的 12 题结果，不是「叠加 vs V5」；
- 把两者拼起来回答「叠加值不值」会把三个不同 T、不同 manifest 的口径混成一个数——正是 WORKFLOW §12 与 profile §5-5 明令禁止的反模式。
- 因此本轮**宁可交白卷**。白卷也是结论：它说明这条路当前卡在环境，不卡在技术方案。

## 7. 边界与合规（自检）

| 项 | 事实 |
|---|---|
| 改 `.sv/.v` | 0（未打开、未改） |
| synth / place / route / STA | 0 |
| 删除文件 | 0 |
| 重跑/重封存既有证据 | 0（S4/T10/S6 全部只读引用） |
| 写收据 `验收结论.json` / 更新 HTML | 0 |
| 单实例 Vsim | 不适用（0 次运行） |
| 交付树内构建产物 | 0（构建根从未创建） |
| 受保护文件零写入 | 5 个文件 SHA 与 r0 前一致（见 A/self-check.md §7，planner 复算同值） |
| Vsim 身份 | `aab301bb…f224cf` 未变 |

一处**格式**缺陷（不影响内容）：A/self-check.md §6 的代码围栏被写成 `@@FS@@` 占位符，未替换成三反引号。planner 不改实现者证据文件，仅在此记录。

## 8. 下一轮唯一值得做的事（15–20 分钟能做完）

**只在「能写 `D:\RouteB-work\T11-20261121-S7` 且能启动 WSL Ubuntu-24.04」的会话/人手上**，照 `S7/A/build-commands.md` 跑 A3–A5：

1. 四组裸建（C0/Q0/A0/M0）+ 核对 `compiled_src_sha`；
2. `nm -n -S` 四份符号表 + `objdump` 核 `quantize` 调用点 6→1 与 `matmul_q`；
3. 4×12 逐题 ROM（C0 侧 12/12 应等于归档 ROM）；
4. q02 冒烟 4 次，digest 必须等于 `S4/C/runs/q02/C/console.norm.digest`。

四组冒烟齐了才允许开 B；B 的配对判据（PIN_EXACT / PIN_FUNC_ALIGNED / REORDER_INFEASIBLE）与漂移门 `D = max(drift, 0.58) pp` 已在 profile §3.3/§3.2 冻结，不用重议。

## 9. 复核入口

- 身份与父链：`S7/A/identity.md`、`S7/A/src/sha256.txt`、`S7/A/src/patches/`
- 叠加与双差：`S7/A/merge.md`、`S7/A/src/combined_nano.c`
- 阻塞实录：`S7/A/self-check.md` §1/§6/§7
- 冻结边界：`run/profile.md` §3/§9；包与步骤：`run/plan.md`；决策留痕：`run/handoff.md` §7
