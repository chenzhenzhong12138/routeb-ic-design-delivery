# Route B · Relay Workflow（本项目定制版）

> 上游协议：[chenzhenzhong12138/relay-workflow](https://github.com/chenzhenzhong12138/relay-workflow)（MIT）。
> 本文件规定角色分工、派发与复审、课程验收和运行目录。
> 主控只转发；planner 审核现行规划、冻结边界并决定派发和后续路线；每个任务由全新的实现者和独立测试者承接，修复至多三轮。

---

## 0. 什么时候用

**当用户明确说"用 relay 执行"时启动**，形式见 §2。提问、讨论规则、引用本文件、让我评价这套流程，**都不启动**链路。

适用：一个可冻结、可独立验收、规模有界的工作包（P1–P4 的单项、组合、重构或重写候选，一次有明确判据的测量，或一次文档改写）。重构或重写可以拆成工作包，最终结果绑定同一整件候选。
不适用：探索性试错、需要人边看边改的调试、没有明确验收标准的事。**探索性工作直接用普通对话。**

---

## 1. 角色与 DSH 映射

| 上游角色 | 本项目（DSH）实现 | 独立性要求 |
|---|---|---|
| **main**（主控） | 根会话本身 | **完整契约见 [relay/MAIN-CARD.md](relay/MAIN-CARD.md)**。阅读白名单仅四类：MAIN-CARD、request.md、dispatch.json、派发回执和运行状态；不读本文件其余章节 |
| **planner**（规划审核与派发） | 一个 `subagent`（全新上下文） | 默认复用原会话，同一时刻只允许一人负责审核、派发和复审，接手条件见 §11 |
| **implementer**（实现者） | 每个 task 一个新 `subagent` | **禁止用 `subagent_fork`**，必须全新 |
| **tester**（测试者） | 每个 task 一个新 `subagent`，且 main 只起一次 | **禁止 fork**；禁止读实现者的推理过程，只读冻结清单与产物 |
| **修复回路** | `send_message` 给原来的 implementer / tester | 同一个 ID，不新建 |
| **结果回到 planner** | Agent Team 内由执行角色直发给原 planner；普通模式由 planner 直接读共享结果文件 | 同一 planner，main 只转交必要的运行状态 |

**分工与阅读入口**

| 文件 | 谁读 | 里面有什么 |
|---|---|---|
| [relay/MAIN-CARD.md](relay/MAIN-CARD.md) | **只有 main** | 一页机械流程 + 阅读白名单 + 三问自检 |
| [relay/PLANNER-BRIEF.md](relay/PLANNER-BRIEF.md) | planner | 角色说明书、profile 必填字段、dispatch 写法 |
| [优化第二阶段/ROUTE.md](7-审计与验收/优化第二阶段/ROUTE.md)、[优化第二阶段/PLAN.md](7-审计与验收/优化第二阶段/PLAN.md) | planner | 本阶段规则、方向排序、测量、预算和判停 |
| [T11 ROUTE.md](7-审计与验收/T11-20261121/ROUTE.md)、[T11 PLAN.md](7-审计与验收/T11-20261121/PLAN.md) | planner | 历史阶段规则与证据边界，仅引用 |
| [relay/IMPLEMENTER-CARD.md](relay/IMPLEMENTER-CARD.md) | implementer | 范围、冻结清单写法、修复轮规则 |
| [relay/TESTER-CARD.md](relay/TESTER-CARD.md) | tester | 独立性要求、逐条判据、必须自己重算的项 |

main 按 MAIN-CARD 把 `relay/PLANNER-BRIEF.md`、`WORKFLOW.md`、阶段的 `README.md`、`ROUTE.md`、`PLAN.md` **以路径形式**交给 planner。`relay/briefs/` 下的阶段简报只供追溯或恢复各自原 run。

**硬规则**

1. 子代理不得再委派子代理。当前会话提供 Agent Team 时，main 用 `spawn_teammate` 的 `fresh` 模式把 planner、实现者和测试者放在同一团队。角色保持独立，只有交付通知由同级成员互发。没有 Team 工具时沿用普通子代理模式。既有 run 沿用已记录的成员和路由。
2. main **不**解释需求、不拆包、不诊断、不实现、不测试、不写技术总结。
3. tester 与 implementer 必须是两个不同的 subagent，且 tester 启动前实现者必须已冻结。
4. 缺工具、缺权限、API 失败 → 受影响的动作回原 planner，由其厘清阻塞和可继续的工作。执行角色自行交付问题记录；main 只转发由运行时报告的状态。

---

## 2. 调用形式

本仓库没有 Skill 安装器，靠这句话触发：

```text
用 relay 执行：<本轮需求>
```

恢复已有 run：

```text
用 relay 恢复：<run 目录绝对路径>；本轮目标：<目标>
```

恢复时必须核对：原 run 的 `workroot`、原 task 台账、修复轮计数**不得重算**。

### 默认启动方式

用户只需给目标和当轮特殊限制，例如：

```text
用 relay 执行：按优化第二阶段当前规划推进下一项。
```

这句话触发 MAIN-CARD 的固定动作，也授权 planner 在本轮范围内审核、派发、复审和续跑。独立任务默认可并行，仿真按 §7.1 排队。现行规则与规划可以补齐的字段由 planner 核对并冻结。用户给出当轮预算或串行要求时，按当轮要求执行。兼容已有两段式请求，有「需求原文」块时只逐字登记该块，其余情况逐字登记完整请求。

用户明确要求「流程冒烟」时，使用 [流程冒烟模板](relay/briefs/FLOW-SMOKE.md)，范围限于新 run 内的虚拟任务和流程记录。仍使用真实 DSH 派发、回传和角色句柄。按点名的流程项冻结判据，虚拟产物用同一任务书中的预期 SHA 和结果回执绑定，候选验收类测试仍用独立 tester 和冻结清单。课程 rubric、真实仿真、打包和正式晋升记为不适用。冒烟 `profile.md` 可合并计划与判据，跳过 T11 技术规划和历史证据，只跑回传或接手时不必派 tester。模拟场景和真实运行证据分别标明。

---

## 3. 运行目录（本项目约定）

上游默认 `<workroot>/.relay-workflow/runs/`。本项目改为**可见目录**，因为要能被教师审阅、被 `audit_delivery.py` 忽略：

> 注意区分：**角色规范放在仓库根目录的 `relay/`**（MAIN-CARD / PLANNER-BRIEF / 角色卡），
> **run 目录只存本次运行产生的文件**。不要把规范复制进 run。
>
> 新 run 用 `7-审计与验收/relay-runs/<run_id>/`。既有 `<阶段目录>/_relay/` 在原位置恢复；正式证据按各阶段已冻结的路径引用。

```text
7-审计与验收/relay-runs/<YYYYMMDDTHHMMZ>-<slug>/
  request.md              # 用户原话，逐字，不得改写
  main-state.json         # 运行时句柄、分支事件、计数（main 维护）
  dispatch.json           # 当前唯一待派发动作（planner 写，main 照做）
  profile.md              # 本 run 冻结的边界（planner 写，见 §4）
  plan.md                 # 包与步骤（planner 写，流程冒烟可并入 profile）
  handoff.md              # planner 维护的当前状态和恢复入口
  user-summary.md         # 只由 planner 写，main 逐字转发
  tasks/<task_id>/
    implement.md          # 任务书（planner 写）
    candidate/manifest.json   # 冻结清单（implementer 写，见 §6）
    candidate/notes.md        # 改动说明
    repair-state.json         # 修复轮计数（implementer 写）
    results/<dispatch_id>.json # 每次派发的结果回执（执行角色写，planner 读）
    test/report.md            # 三清单逐项判定（tester 写）
    test/evidence/            # 测试原始输出
```

`relay-runs/` 和既有阶段 `_relay/` 属于过程记录，正式打包按 §5 的 E4 预检核实排除及证据引用。

---

## 4. `profile.md` 必须冻结的字段

planner 在动手前必须写死，之后不得追加：

| 字段 | 本项目要求 |
|---|---|
| `workroot` | `D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付` |
| `rubric_refs` | **必填**：对应的 rubric 项 id 与既有证据引用，如 `optimization.nano_gain`。流程冒烟填 `NOT_APPLICABLE` 并注明原因 |
| `optimization_target` | 优化 run 必填：选中的 P1–P4 单项或组合、改动范围（局部、重构或重写）、目标指标、计划检验的瓶颈或机制 |
| `comparison` | 有实测收益目标时必填：直接父版及身份、代表题、输入和运行条件、原始单位、逐题及汇总口径、证据复用条件、噪声与回退判据。登记基线和全题集按明确的比较目标或正式验收要求列入。纯静态包注明无实测对照。可拆组合说明各单项对照，不可拆候选说明整件对照 |
| `allowed_changes` | 按候选冻结软件路径与文件类型白名单。局部候选可限定为单文件，重写候选可包含独立的软件源码、头文件与构建脚本 |
| `forbidden_changes` | 见 §9 的硬约束，逐条抄进 profile |
| `prerequisites` | 已就绪的构建链、工具版本、输入 SHA |
| `acceptance` | 见 §5 的三清单，逐条冻结适用范围、判据和必测字段 |
| `evidence_plan` | 本次要产出的证据路径与格式 |
| `budget` | run 总墙钟、各包预算和角色单次派发限额，见 §8 |
| `stop_conditions` | 写清正确性失败、回退超限、测量无法区分增益与噪声、资源耗尽等条件及对应动作。有效的小增益按实登记 |

**没有 `rubric_refs` 的 profile 视为无效**。评分项引用用于关联证据。方向、顺序、判停和汇报只用可验证的原始计量值与同单位绝对差。既有单题回退保护独立执行。探索阶段可先验证代表题并登记对应结果。优先复用匹配的父版原始记录，差量补测；全题和课程基线按需要安排，详见 [优化第二阶段 ROUTE](7-审计与验收/优化第二阶段/ROUTE.md#1-优化口径)。

---

## 5. 三清单（本项目判据）

tester 对着**冻结清单**逐条判 PASS / FAIL / BLOCKED / NOT_APPLICABLE，不得抽样、不得"看起来没问题"。

### functional —— 算对了吗

| id | 检查 | 阈值 |
|---|---|---|
| F1 | 本轮已测题目的 token / hidden / logits 与冻结输出锚点逐位一致 | 完全相同 |
| F2 | 申报全题结论或进入要求该覆盖范围的认证时，冻结 12 题逐题通过 | 适用时 12/12。代表题探索标 `NOT_APPLICABLE` 并记实际覆盖 |
| F3 | 任单题性能回退保护，独立于正确性和增益登记 | ≤5% |
| F4 | 算子 1000 条对照（**仅认证层**） | 1000/1000 |
| F5 | 数值合同：int8→int32 精确性论证，或 RNE 等价证明 | 有证明 |

### engineering —— 别人能核吗

| id | 检查 | 阈值 |
|---|---|---|
| E1 | 来源绑定：verilator 版本+bin SHA+源码 HEAD+porcelain | 四项齐全 |
| E2 | 核对硬件身份及配置，所有修改路径都在冻结的软件白名单内 | 0 个 `.sv`/`.v` 改动，硬件身份和配置比对一致 |
| E3 | `python audit_delivery.py` 返回码 | 与基线一致 |
| E4 | T11 项目清场目标及课程打包限制，分别核对 | 项目展开 ≤1.2 GiB；课程展开 ≤3 GiB、压缩 ≤1 GiB |
| E5 | 探索层未写收据、未更新 HTML | 0 |
| E6 | 单实例串行：同一时刻只有一个 `Vsim`/`native_nano` | 有证据 |

E4 预检以实际打包清单为准。分别列项目清场目标、课程展开上限和课程压缩上限的字节数及状态；没生成压缩包时，压缩大小记「未测」。列清过程目录和正式证据的入选范围及各自字节数。默认 `package_delivery.py` 当前没有排除 `relay-runs/` 或 `_relay/`，清单若仍选中过程目录，或排除后有正式证据链接失效，记录为待处理，先检查引用和打包范围。工程方案可以单独通过，包体积和正式晋升按各自验收结果登记。预检不改、不移动封存证据。用 Python 导入交付树模块时用 `python -B` 或等价方式禁止写入缓存。

### system —— 在这门课里站得住吗

| id | 检查 | 阈值 |
|---|---|---|
| S1 | 报告 TTFT / decode / session，按冻结口径标明单位、测量状态和原始输出。GPU 现有无插桩输出缺少用于拆分 TTFT 和 decode 的字段，探索可标「未测」并说明原因 | 正式认证核对冻结的必测字段，缺项明确标出并判 `BLOCKED`，不得补估 |
| S2 | 有实测收益目标时按 `comparison` 复算逐题原始值、同单位差值、选定题集的汇总值、对照噪声与复现性，列出候选与直接父版对照，明确测试范围。登记基线只在本轮有该比较目标或正式验收要求时单列。受控与交付实测分别列出，缺项写明原因。组合候选按整体实测登记，机制归因另记。纯静态包的实测项标 `NOT_APPLICABLE` | 可复算并给出可确认的增益，测量不足时据实标注 |
| S3 | 副作用表：硬件身份、适用的面积/功耗/时序证据及实际测得的指令、访存等变化 | 列出来源。缺少对应测量时标「未测」，功耗、能耗以实测为准 |
| S4 | 一个没读过对话的人能在 20 分钟内复述结论与边界 | 抽查通过 |

> 任一 `functional` 项 FAIL，整体不得 PASS；`BLOCKED` 不等于 PASS；**不得把不同 manifest 的 PASS 拼在一起**。

---

## 6. 冻结清单 `candidate/manifest.json`

实现者停止一切可能修改候选的动作后写，缺字段视为未冻结：

```json
{
  "schema_version": 1,
  "task_id": "opt-p3-p4",
  "frozen_at": "<ISO8601>",
  "workroot": "<绝对路径>",
  "candidate": {
    "touched_files": ["<冻结的软件白名单下的路径>"],
    "source_sha256": { "<path>": "<sha>" },
    "image_sha256": "<sha>",
    "binary_sha256": "<sha>",
    "build_command": "<一字不差的命令>",
    "diff_lines": 0
  },
  "frozen_evidence": [{ "path": "<相对路径>", "sha256": "<sha>" }],
  "no_running_processes": true,
  "tokens": [0],
  "notes_path": "candidate/notes.md"
}
```

---

## 6.5 交接字段和文件边界

每次交接只传接收者定位工作所需的字段。任务目标、范围、预算、冻结身份、验收要求、报告和错误详情由对应角色在文件里写一次，后续引用路径。

| 从哪里到哪里 | 消息或派发字段 | 接收者读什么 |
|---|---|---|
| main → planner 开工 | run 路径和 MAIN-CARD 指定的入口路径 | 用户原话、现行路线和本轮所需证据 |
| planner → main → 执行角色 | `operation`、`dispatch_id`、`task_id`、角色、轮次、任务书路径；首次执行派发带 `deadline_at`，续跑带原句柄，涉及仿真带时段或名额 | main 照字段派发，执行角色自己读任务书。复测任务书指向本轮冻结清单和适用检查 |
| 实现者或 tester → planner | `dispatch_id` + 结果路径。路径已经明确时，只发 `dispatch_id`。若未能落盘，只在需要时附状态 | planner 打开对应回执；需要判断时再读报告或证据片段 |
| main → planner 运行通知 | 派发回执带 `dispatch_id`、实际句柄、状态；催收结果只带 `dispatch_id` 和就绪或异常状态 | planner 查已登记的结果路径或运行状态 |

文件各有唯一写入者和用途。planner 的 `dispatch.json` 只放当前指令，main 的 `main-state.json` 只放真实运行回执，执行角色的结果文件记录技术结论，planner 的 `handoff.md` 只记录恢复入口。台账引用结论与证据，不维护第二份运行清单。使用运行时或系统采样的时间戳。当前指令、运行回执和结果文件写完整后再发布通知；有原子写工具时使用它，避免接收者读到半份记录。

新派发的 `dispatch.json` 使用路径字段，任务正文和诊断写在任务书。实现者和 tester 先保存产物，再写下列结果回执到 `tasks/<task_id>/results/<dispatch_id>.json`。planner 在任务书给出回执路径和写入范围。结果回执与 main 用来登记句柄的 `output_path` 各自独立。

```json
{
  "schema_version": 1,
  "role": "planner | implementer | tester",
  "task_id": "<id>",
  "batch_id": null,
  "dispatch_id": null,
  "round": 0,
  "status": "ready | frozen | PASS | FAIL | BLOCKED | complete | stopped",
  "runtime": "dsh",
  "runtime_id": "<实际 handle；看不到就 null>",
  "artifact_paths": ["<相对 run 的路径>"],
  "next_dispatch_path": "<run>/dispatch.json",
  "problem": null,
  "usage": { "tool_calls": 0, "elapsed_seconds": 0 }
}
```

新派发的 `dispatch_id` 填当前派发标识；既有派发按原记录关联。

tester 额外带：`"dimension": "integrated"` 与
`"dimensions": {"functional": "...", "engineering": "...", "system": "..."}`。

`status` 语义：`frozen` 表示候选已冻结可测。`PASS/FAIL` 只由 tester 出。执行或复测中断、尚无判定时登记 `BLOCKED`，保留已完成检查和继续条件。突然退出来不及落盘时，原 planner 据运行状态记录未完成并安排下一步。

**交付路线**

- 当前会话可用 Agent Team 的 `send_message({ target, message })` 时，实现者和测试者用 planner 在该团队中的真实 `target` 直发交付通知。通知按上表发最少字段，原 planner 直接读已登记的结果回执。直发失败时保留结果文件，按下面的最小通知路径接续。主控仍按 `dispatch.json` 发起任务和跟进。技术回执不发给 `lead`，子任务的收尾答复也只留简短交付确认，避免 DSH 把收尾正文自动带入主对话。
- 普通 DSH `send_message({ agent_id, message })` 只支持直接父子。执行角色照常写结果回执，把必要的就绪通知压成 `dispatch_id` 和 `receipt_ready`。main 需要唤醒原 planner 时，只转交这两个字段；进程突然失败时只转交派发 ID 和运行状态。planner 按已知路径直接读取，不经 main 打开或转述技术结果。
- main 面向用户只转发 planner 明确标注需要用户处理的事项或最终摘要。运行时自动显示的任务事件不作为 main 的用户答复。

---

## 7. 回路与计数

`dispatch.json.operation` 只能是这五个（main 不认识第六个，遇到就回 planner）：

| operation | 谁发 | 含义 |
|---|---|---|
| `spawn_agent` | planner | 起一个新 implementer（或启动/恢复 planner，冒烟接手条件见 §11） |
| `spawn_single_tester` | planner | 候选冻结后，为该 task 起**唯一一次** tester |
| `followup_task` | planner | 用**已记录的真实 ID** 让同一 implementer 修 / 同一 tester 复测 |
| `return_to_planner` | 任意 | 提醒原 planner 处理已交付结果或异常运行状态，按 §6.5 接续 |
| `relay_to_user` | planner | 按 `summary_path` 指向本 run 的 `user-summary.md`，由 main 读取一次并原样转发 |

收口摘要正文只写在 `<run>/user-summary.md`。`relay_to_user` 在通用派发字段之外只传 `summary_path`，不用 `message_body_verbatim`，也不在唤醒消息里附摘要。main 校验路径是本 run 的摘要文件，再原样转发并登记收口回执。旧指令若同时带路径和内嵌正文，只按路径取文件；文件缺失或路径不匹配时回负责的 planner。

```
planner → implementer(fresh) → 冻结 → tester(fresh, 一次)
   tester PASS                → 回 planner（记台账 / 下一个包 / 收尾）
   tester FAIL, 余量内        → 同一 implementer 修 → 同一 tester 复测
   route_review: true         → 先回 planner，再决定修不修
   BLOCKED / 轮次耗尽 / 返回畸形 → 回 planner
```

**tester 返回后的固定路由（任何角色不得改写）**

| tester 返回 | 下一动作 | 目标角色 | 关键约束 |
|---|---|---|---|
| `PASS` | `return_to_planner` | 原 planner | 台账更新、派下一个包或收尾 |
| `FAIL` + 有余量 + `route_review: false` | `followup_task` | **同一个 implementer** | 用它记录的 `runtime_id`，**不新建** |
| `FAIL` + 有余量 + `route_review: true` | `return_to_planner` | 原 planner | 先由 planner 判断修不修、修什么 |
| `FAIL` + 轮次耗尽（Round 3） | `return_to_planner` | 原 planner | 记 `BLOCKED`，给恢复路径 |
| 执行中断、尚无判定 | `return_to_planner` | 原 planner | 核对已完成项和真实句柄，允许用原角色在原轮次接续 |
| `BLOCKED` / 返回畸形 / ID 失效 | `return_to_planner` | 原 planner | main 不自行重试或替换角色；planner 按 §7.2 复审 |

**修复回路使用同一对真实 ID**：同一个 implementer 修，同一个 tester 复测。确认首次启动未形成可恢复会话、没有候选或有效结果，且相关进程已退出时，planner 可用新的派发 ID 重发初次任务，留下原因。已有可恢复会话就续用原角色；已有修复回路而旧角色失效时，保留证据与轮次，交 planner 复审。

- **执行尝试**用 `dispatch_id` 区分。启动失败、运行中断或 tester 未给判定时，续跑使用新派发 ID 和原轮次，并记录重试原因。相同 ID 的重复通知只处理一次。
- **修复轮次**从 Round 0 初次验收开始。tester 已给出 `FAIL` 且 implementer 实际开始修复，才在 `repair-state.json` 记入 Round 1–3。同一轮的中断续跑沿用原计数。新尝试的结果回执、报告和证据写新路径，与先前记录按派发 ID 关联。
- **同方向两轮无决策性新证据 → 回原 planner 复审**，编辑量和重复表态不算新证据。
- 修复计数只由 `repair-state.json` 一处写，崩溃或换会话不得清零。

### 7.1 独立任务并行

- 项目默认允许 planner 并行派发同一 run 内依赖已满足、写入路径互斥的 task。先在 `plan.md` 写明依赖、任务目录、共享资源和仿真排队顺序。软件静态分析、隔离的实现或构建、只读证据复核可并行。用户当轮要求串行或运行时不支持并行时，由原 planner 排出串行顺序。
- `dispatch.json` 每次仍发布一条现有 operation；为每条动作分配唯一 `dispatch_id`，一经发布，原 ID 的动作、目标、轮次和路径就固定。main 发起启动前记录该 ID 的派发尝试，收到运行时回执后记录真实句柄与状态。重复看到同一 ID 时只回已有状态。启动结果不明时，先核运行时句柄或启动记录并标「待核」，禁止靠新 ID 猜测重发。planner 收到回执后可发布下一条动作，旧通知按原 ID 关联。
- 任务书分开写「可提前准备」和「可启动正式运行」。静态分析、隔离构建可提前做。正式运行等冻结依赖通过；如果独立 tester 已证实足够的更小证据范围，planner 先在 `plan.md` 登记放行范围、证据路径及仍待验证的项，再按该范围派发。硬约束和冻结的验收判据照常执行。
- 整个工作区的 `Vsim` 和 `native_nano` 共用一个运行名额。跨 run 使用同一把已验证的互斥锁，覆盖实际仿真进程从启动到退出。执行者记录真实进程标识、启动与退出，planner 确认释放后再发下一项。若共享锁尚不可用，由唯一调度方串行排队并确认前一仿真已退出；无法确认占用时，继续无需仿真的工作。独立的进程列表采样只用作证据，互斥由锁或唯一调度方保证。
- planner 负责安排并行量并核对各 task 回执。候选独立冻结，测试者只测各自已冻结的候选，验收结果绑定各自的 manifest。

### 7.2 途中复审

进入批量设备测量前，由实际执行角色在本次会话做最短通路预检，确认 WSL 或所需运行环境、工具链、输入身份、可写输出目录及一条短题的原始日志、解析字段和摘要对得上。短题与正式运行共用相同仿真名额。用构建参数改变对照时，核实际编译命令、对照产物身份及预期变化；未生效的对照单列。读数按直接测量、差额计算、推算标注，差额不计入直接测量覆盖。预检失败先缩小问题，相关批量测量暂缓，独立工作继续。

- planner 开工先对照 INDEX、ROUTE 和 PLAN，复核目标、收益估计、父版、对照公平性、验收边界、资源和依赖。证据够就冻结并派发，证据不够就安排窄测量，发现偏差就在范围内调整并写明依据。调查后的选方案、派实现、派独立测试和复审均属默认授权，直接执行。需要扩大用户目标、取得新权限或由用户解除外部阻塞时，才通过 main 转达需要用户解决的事项。用户需处理的事项写进紧凑返回的 `problem`，main 原样转达。仍可继续的独立任务照常推进。
- 结果异常、收益无法归因、单包卡住、修复轮或单次派发限额用尽时，回原 planner。由其决定补对照、缩小范围、调整依赖、换有新证据的方案，或继续独立工作。单包失败只记该包。同一修复回路保留角色 ID、冻结记录和计数。新方案须有新的决策依据和独立任务书，修复次数不能借此重置。
- 有合法下一步且仍在 run 总预算内时继续。到总预算，或 planner 复核后确认目标完成、无可验证的在范围内动作、或只剩需用户解锁的条件时，才允许整轮收口。收口前回收在途任务的状态，交接未完成项。

---

## 8. 限额（本项目）

| 项 | 上限 |
|---|---|
| 每轮验收目标 | 1 个，可为 P1–P4 单项、组合、重构或重写候选 |
| 每 run 工作包 | ≤4 |
| 每包语义实现步骤 | ≤5 |
| 每条派发 | 1 个动作；独立任务默认可按 §7.1 并行 |
| 单次角色派发 | ≤30 次工具调用 |
| planner 每次派发墙钟 | 15 min |
| implementer / tester 每次派发墙钟 | 45 min |
| 修复轮 | 3 |
| 信息补充 | 2（须有新的、决策相关的信息） |
| 超范围需求 | 只接一个依赖闭合的切片，余下记 ≤3 条后续议题，不自动执行 |

单次派发超限时保存进度并回原 planner，按 §7.2 处理。run 总墙钟从系统记录的创建时刻起算，包含准备和收口，并行期间按实际经过的时间计算。用户明确给出的预算时长按硬截止处理，只能由用户调整。用户明确说明仅作估计时，按该说明执行。planner 首次冻结同时记录 `deadline_at`，main 在首次执行派发前登记该值，并按同一截止检查启动与续跑。到截止只收回已落盘记录、整理摘要和交接，未完成项记未测；若实际转发超过截止，仍报实际耗时与超时。用户未给总预算时，由 planner 按范围在 `profile.md` 冻结。

---

## 9. 项目硬约束（写进每个 profile 的 forbidden_changes）

1. **禁止改 `.sv` / `.v`**。任何 RTL 改动都会把项目拖进"新硬件身份 → 必须重验 → 物理闭合"的死角。
2. **禁止 synth / place / route / STA / 新宏 / 新硬件身份**。软件候选核对沿用同一硬件身份。面积、时序引用该硬件的既有证据，功耗和能耗按适用实测报告。
3. **禁止批量删除文件**。只允许移动；删除仅限 `__pycache__`，且须在 profile 里显式列出。
4. **禁止在探索层写 `验收结论.json` 或更新成果页**。收据只在认证层产出。
5. **禁止重跑或重封存已有证据**。新数据写新目录。
6. **同一时刻只允许一个 `Vsim` 或一个 `native_nano`。**
7. **禁止使用"完成度 %"**。进度只允许用"已得/上限"。
8. **禁止把老师 `session.v4.jsonl` 或其内容放进交付树。**

---

## 10. 与优化第二阶段的对应

新 run 按 [优化第二阶段/ROUTE.md](7-审计与验收/优化第二阶段/ROUTE.md) 与 [优化第二阶段/PLAN.md](7-审计与验收/优化第二阶段/PLAN.md) 确定目标及切包。局部改动、跨段重构和端到端重写按预期可兑现的收益一起排序。可直接立重构或重写包，按可独立检查的步骤推进。组合及重写的总增益以同一输入和运行条件下的整件实测为准。T11/ROUTE 的优化口径与证据边界继续有效（由阶段 ROUTE 引用）。

`relay/briefs/` 的既有 S 阶段简报只供原 run 的历史追溯和恢复。新 run 或恢复后额外提出的新目标采用当前路线和计划。

---

## 11. 恢复

```text
用 relay 恢复：7-审计与验收/relay-runs/<run_id>；本轮目标：<目标>
```

### Planner 的恢复记录

在关键决定后、让出执行前或收到上下文压力提示时，planner 更新 `handoff.md`。控制在一页左右，只保留当前状态和所需文件路径：

- 本轮目标、冻结 `profile.md` / `plan.md` 的入口、最近决定及直接证据路径。
- 每个在途任务的 `task_id`、当前 `dispatch_id`、轮次、状态和结果路径。已处理的关键回执标明派发 ID，避免恢复后重发。
- 下一项可执行动作、依赖或阻塞、原始 `deadline_at`、仿真名额的占用者或退出记录。

`handoff.md` 的当前区每次整段更新。收口前和 `main-state.json`、最终结果回执核对一次：已处理的派发移出在途列表，已完成的动作从「下一步」移出。收口时写明仍在途的任务或「无」，再指向最终摘要。过去的检查点只按需在测试证据中留路径。

恢复时 main 核对自己的 `main-state.json` 和 `dispatch.json`，将 run 与 `handoff.md` 路径交给原 planner。若发现一条启动结果待核、一个旧通知晚到或任务已结束但结果刚落盘，按原派发 ID 核对；保留所有已确认的启动和计数。planner 先读 `handoff.md`，再按当前任务需要读取冻结清单、相关 `repair-state.json` 和结果回执；历史细节留在原任务文件。上下文紧张时先保存这份记录，有原生压缩能力就优先压缩并续用同一 planner。

**同一时刻只有一个 planner 写 `dispatch.json` 和 `handoff.md`。** 常规恢复仅在 DSH 明确确认原 planner 句柄不可恢复、且现有状态足以交接时，main 按恢复流程用全新上下文启动接手 planner。新 planner 先等 main 登记新句柄，再核对在途任务、最后一条实际派发和仿真占用；确认后才可发下一条。原任务回执仍从共享目录收取。旧派发的执行角色结束时，main 只把派发 ID 和运行状态转给接手 planner。已有角色句柄、冻结身份、轮次和剩余预算沿用原记录。确认不了当前运行状态时，只阻塞受影响的动作。运行中或空闲可唤醒的 planner 均沿用原句柄。

恢复沿用原 run、原 `request.md` 和原计数。main 从 DSH 启动回执或运行时成员列表登记实际 planner 句柄；拿不到时记 `null` 并标明句柄相关检查未测。实现者或 tester 的旧句柄失效时按 §7 回负责 planner 复审，同一修复回路保留原 ID。

用户明确要求测全新上下文接手时，仅在新的流程冒烟 run 允许一次主动交班。原 planner 保存 `handoff.md` 后，发布 `spawn_agent`、`role=planner`、`handoff_mode=smoke`，随即交出写权。main 确认原句柄本轮的实际退出事件后，按模板以 fresh 上下文启动接手者并登记真实新句柄，再解锁写入。只交 run 与 handoff 路径。交班是受控实验，失联或异常强退的恢复另行验证。

---

## 12. 反模式（看到就是退化）

| 症状 | 说明 |
|---|---|
| main 开始读源码、写方案、debug | 主控越界，relay 失效 |
| 实现者被测完之后又改候选 | 清单失配，PASS 作废 |
| tester 是 implementer 的 fork | 不独立，等于自测 |
| 把上一轮 PASS 拼到新候选上 | 禁止，必须重新绑定 |
| 为了"过"而改验收阈值 | 改阈值必须回 planner 且记入 profile 变更 |
| 每轮都新增收据/HTML | 过程膨胀，回到 27 GB 的老路 |
| 探索任务也套 relay | 误用，探索用普通对话 |

---

## 13. 变更记录

| 日期 | 变更 |
|---|---|
| 2026-11-21 | 由上游 relay-workflow 定制：角色映射 DSH subagent；新增 `rubric_refs` 必填；运行目录改为 `7-审计与验收/relay-runs/`；三清单按本项目重写；§9 写入路线硬约束。 |
| 2026-11-28 | 切换至 P1–P4 实际增益排序与登记，更新新 run 入口、候选冻结字段及验收判据。 |
| 2026-11-30 | 固化短请求入口、主控转发、planner 自主审核派发与续跑；独立任务默认可并行，仿真保持全局串行；技术结果按最少字段直接交付，planner 用 `handoff.md` 保存恢复状态。统一派发状态、正式运行放行、执行尝试与修复计数、证据复测和打包预检。添加短版冒烟模板、固定预算截止和受控接手检查，收口派发只传摘要路径。 |
| 2026-12-01 | 统一日常优化的代表题对照、课程基线按需引用和全题结论的覆盖口径。 |
