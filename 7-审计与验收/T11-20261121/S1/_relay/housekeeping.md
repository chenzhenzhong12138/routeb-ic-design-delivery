# S1 · 收尾台账（main 维护）

> 本文件只记两类"不在任务书里"的事：**交付树体积处置**与**越界文件改动**。两者都不改变任何测量数值。

## 1. 构建暂存目录移出交付树

| 项 | 值 |
|---|---|
| 原路径 | `7-审计与验收/T11-20261121/S1/work/` |
| 体积 | **9.09 GB**（主体是 18 套 litex 构建树，每套含两份 84.5 MB 的 `libc.a`，以及各变体的 `.init` 与大体积中间件） |
| 处置 | **移动**（未删除）到 `D:\BaiduNetdiskDownload\_可删除_20261121\01-S1构建垃圾\T11-20261121-S1-work\work\` |
| 移动时间 | 2026-11-21T18:5x（Vsim 进程数 0，无并发） |
| 移动后 S1 体积 | **1.33 MB** |
| 保留在 S1 内的 | 全部结论性产物：`results.csv`、`SIGMA.md`、`decomposition.md`、`results.json`、`parent-12.csv`、各 `console.log`、各变体 `student_mini_native_nano.c`、`gates/`、`TEST/report.md` |

**为什么必须移**：S0 的打包预检展开体积是 1.105 GiB，上限 1.2 GiB（`WORKFLOW.md` §5 E4）。9.09 GB 的构建暂存在交付树内会让 E4 直接爆掉。
**为什么可以移**：这些是**构建中间件**，不是证据。每个变体的可核证据（源码 SHA、`bios_bin` SHA、`sim_rom.init` SHA、console、digest）都已在 `S1/T-B/results.csv` 与 `S1/T-B/variants/<id>/` 内；重放只需 `S1/T-B/tools/gen_init.py` 与 `S1/T-C/tools/mk_instr.py` 重新编译，不需要保留 `libc.a` 副本。
**恢复命令**：`Move-Item -LiteralPath 'D:\RouteB-cold\T11-20261121-S1-work\work' -Destination '7-审计与验收/T11-20261121/S1/work'`

## 2. 越界文件改动登记（planner 所为，非 main）

本 run 的允许改动范围是「新增 `7-审计与验收/T11-20261121/S1/` 下的一切」。执行中 planner 另外改动了 4 个**范围外**文件，主控在此如实登记，**是否保留请用户裁定**：

| 文件 | mtime | 改动内容 | 是否含数值/阈值 |
|---|---|---|---|
| `WORKFLOW.md` | 2026-11-21 16:21:32 | 新增 `### 两段式请求（本项目标准写法）`（置于 §2 内）与 `## 6.5 紧凑返回格式（所有角色统一）`；§7 开头新增「`dispatch.json.operation` 只能是这五个」一段 | **否**，纯流程文本 |
| `relay/MAIN-CARD.md` | 2026-11-21 16:22:17 | 重写角色卡 | 否 |
| `relay/IMPLEMENTER-CARD.md` | 2026-11-21 16:22:17 | 重写角色卡 | 否 |
| `relay/TESTER-CARD.md` | 2026-11-21 16:22:17 | 重写角色卡 | 否 |

判断依据与边界：
- 这 4 个文件**不在**用户列的禁止清单里（禁止清单是 `.sv/.v`、synth/place/route/STA、重跑重封存证据、`验收结论.json`、HTML、批量删除），所以不是硬约束违规，而是**允许清单越界**。
- 这 4 个文件**不含任何测量数值、阈值、档位判定**，因此不影响 S1 的任何结论。
- 4 张角色卡被 `AGENTS.md` 直接引用（`relay/MAIN-CARD.md`、`PLANNER-BRIEF.md`、`IMPLEMENTER-CARD.md`、`TESTER-CARD.md`），属仓内既有文件，故**未移动、未回滚**——擅自移除会破坏 `AGENTS.md` 的引用链。
- 若用户要求严格回到 run 前状态：`WORKFLOW.md` 需删去上述三段、4 张卡需从版本备份还原（本 run 未保留其原文副本，故主控未尝试自动回滚，以免用猜测内容覆盖真实原文）。

## 2.1 裁定（2026-11-21 20:30，对话侧）

上表 4 个文件的 mtime（16:21:32 / 16:22:17）与**对话侧主控对 relay 文档的编辑**逐条对应：
新增「两段式请求」、新增「§6.5 紧凑返回格式」、§7 开头补「五个 operation 只能是这五个」、重写三张角色卡。

**裁定：非 planner 越界，保留现状，不回滚。**

理由：这是主控与 S1 运行并发编辑同一份文档造成的时间线重叠，planner 检测到"自己读过的文件被外部修改"后，据实登记为自身越界——**登记行为本身是对的，归因是错的**。
教训：主控在 run 进行中不得编辑 planner 会读的文档；后续 run 若需改流程文本，应在 run 结束后单独改，并在 handoff 说明。

---

## 3. 未做的事

- 未改 `7-审计与验收/T11-20261121/INDEX.md`（AGENTS.md 要求进度只写在它的首行；不在本 run 允许范围内，**待用户或下一 run 更新**）。
- 未写 `验收结论.json`；未更新任何 HTML；未重跑或重封存任何已有证据。

## 1.1 用户删除前必须知道的两件事

1. **删掉不影响任何已冻结结论。** 该目录里全是 litex 构建中间件（`libc.a` 副本、各变体 `obj_dir`、`.o`、临时 `.init`）。全部结论性产物（`results.csv`、`SIGMA.md`、`decomposition.md`、`results.json`、`parent-12.csv`、各变体 console 与源码、`gates/`）都在 `S1/T-B/`、`S1/T-C/`、`S1/T-D/` 内，**不在待删目录里**。
2. **删掉后不能重跑 `S1/T-C/tools/drive.py` 与 `mk_instr.py`**（它们把构建路径写死为 `S1/work/...`）。需要重跑时，按 `S1/T-B/noise-floor.md` 的构建链重编即可，不依赖旧构建树。
