# S13-B 修复轮 2 窄复测（同一 tester，round=2）· 只核 E1–E3

```
范围 : E1（缺锚点必须大声失败 + 12 条锚点逐字）、E2（resume.md 行数）、E3（cost-model 头部 round）
未动 : D1–D6 与 U1/U2/U3/U5/U7 不重测；candidate/diff/estimate/notes 的 mtime 仍停在 round1（19:39–19:42），未被本轮触碰
环境 : 本轮再次尝试执行 → 仍不可得（WSL 被拒 / 无 bash），故 E1 的"执行实证"只能取静态证据，见 §E1-B
```

## 0 结论

| 项 | 结论 | 落点 |
|---|---|---|
| E1 缺锚点失败路径 | **静态闭合** | 4 条决策分支齐备，缺锚点默认 `exit 1`、开关只降级为 WARN；措辞与 protocol §2.1 一致 |
| E1 12 条锚点 | **闭合（12/12 逐字）** | 与我读的 S7 封存 `runs/M0/q00..q11/run.json` 的 `digest` 逐字相同，无一抄错 |
| E2 resume.md 行数 | **闭合** | 91 行 + 口径说明，且口径算式与我实测的 diff 组成一致（2+4+85） |
| E3 cost-model round | **闭合** | 第 4 行 `round: 2`，文件其余字节未变（9401 B 与 round1 同） |
| **执行实证** | **BLOCKED(env)** | 无 bash、`wsl.exe -e` 返回 0xFFFFFFFF；脚本本身不能在此机运行 |

**verdict：E1–E3 全部按 repair-r2 的冻结判据闭合（PASS）；其中"E1 执行实证"这一子项因环境不可得判 BLOCKED(env)，不得记为已验证。**

## E1-A · 缺锚点的失败路径（逐分支）

脚本现 149 行（7445 B）。开关解析（`:14–23`）只接受字面量 `--allow-missing-anchor` 置 `ALLOW_MISSING=1`，
其余参数原位进 `POS` 再用 `set -- ${POS[@]+"${POS[@]}"}` 还原——空表时安全（`set -u` 下不炸），
不可能被位置参数误置。锚点表 `:37–50`，取用 `:51` `printf '%s' "${ANCHORS[$1]:-}"`（缺键在 `set -u` 下取空，安全）。

四种组合的真值表（`:124–144`，我逐行读出的控制流）：

| 有锚点 | digest | ALLOW_MISSING | 行为 | 行号 |
|---|---|---|---|---|
| 是 | 相等 | 任意 | `digest OK`，继续 | 135, 143 |
| 是 | 不等 | 任意 | 三行 stderr（期望/实际/判据）+ `exit 1` | 136–142 |
| 否 | — | 0 | stderr `ANCHOR_MISSING q=<题>` + 提示 + `exit 1` | 129–133 |
| 否 | — | 1 | stderr `[WARN] ANCHOR_MISSING`（注明"仅摸底，不得用于验收"），继续 | 127–128 |

配套：`:8–9` 用法注释写明该开关"不得用于验收"；`protocol.md:94–98` 的"缺锚点的行为"三条与代码逐条对应
（默认大声失败 / 唯一例外且不得进验收证据 / 有锚点必对每个成员断言）。`:123` 的断言块注释仍写"对每个成员都做"，
而脚本按成员调用（M0/CTRL/CAND 各一次），故三成员均被断言覆盖 —— 与 round1 D2 结论一致，未回退。

**一处结构性小瑕疵（不影响 E1 判据，建议下一轮顺手改）**：`emit_row`（`:121`）在 digest 断言（`:124`）**之前**执行，
所以断言失败/缺锚点时，该题的指标行已经写进 `per-question.csv` 再 `exit 1`。脚本非零退出是对的，但残留行可能被后续脚本误读。
建议把 `emit_row` 挪到断言之后。

## E1-B · 12 条锚点逐字核对（我自己读文件比的，不看自述）

对 `T11/S7-artifact12/20261124T095634Z-t11-s7-artifact12/A/runs/M0/<qXX>/run.json` 的 `digest` 字段逐题比对：

```
q00 b32cfaa8…  q01 faf7a435…  q02 324c7cb8…  q03 bb19729f…  q04 1c1f52e5…  q05 0ca6d6f0…
q06 88953f84…  q07 d9c3b34e…  q08 57d5ba63…  q09 c66bd521…  q10 80caa891…  q11 c6bc4e13…
结果：12/12 逐字相同，错抄 0，缺文件 0（12 份 run.json 全部存在）
```

表内无空项，与 `protocol.md:91–92`"12 题都能静态抄到、无 `# TODO`"一致；追源路径为目录模板
`.../runs/M0/<qXX>/run.json`（判据要的是"可追到封存文件路径"，模板 + 我已逐文件核对 12/12 成立；
严格意义上"逐题对照表"只做到模板级，若要求 12 行表格可在下一轮追加）。

## E1-C · 为什么"执行实证"做不到（本轮实测，非沿用旧结论）

| 尝试 | 结果 |
|---|---|
| `bash --version`（PATH） | 退出码 1（`C:\Windows\System32\bash.exe` = WSL 启动器，非真 bash） |
| Git Bash / MSYS2 / Cygwin 四处常见路径 | 全部**不存在** |
| `wsl.exe -e bash -n <脚本>` | 退出码 **0xFFFFFFFF（-1）** |
| `wsl.exe -e echo ok` | 退出码 **0xFFFFFFFF（-1）** |
| `C:\Program Files\Python311\python.exe` | 存在（但无 shell 可驱动脚本） |

因此"跑一遍看 exit code"在本会话不可能。替代证据是上面 E1-A 的逐行控制流与真值表 + E1-B 的 12/12 锚点核对；
这两项合起来能排除"条件写反 / 静默跳过 / 锚点抄错"三类错误，但**不能**替代真实执行（例如 `declare -A` 在
bash 4 以下不可用、`${POS[@]+...}` 的具体展开等只能由真 bash 验证）。按 tester 卡，此项记 **BLOCKED(env)**，
在具备 WSL 的会话里第一条命令应为 `bash -n tools/run_s13.sh` + 用假包根跑一次无锚点题。

## E2 · resume.md 行数 — 闭合

- `resume.md:13` 现为"4 hunks / 91 行（口径：`wc -l` 计 diff 文件全部行 = 2 行文件头 + 4 行 `@@` 头 + 85 行正文；不含末尾空行）"。
- 我实测：diff 文件 91 个换行、6198 B；逐行分类 = 文件头 2 + `@@` 4 + 上下文 25 + 新增 54 + 删除 6 = **91**，
  正文（上下文+增+删）= 25+54+6 = **85** —— 与它写的口径算式逐项吻合。
- 顺带核对：diff 的 sha256 仍为 `8b037eda…`、mtime 19:39（未在 round2 被改）。

## E3 · cost-model 头部 — 闭合

`cost-model.md:4` = `task_id: S13-B   round: 2   status: static-only-unmeasured`；文件 9401 B、136 个换行，
字节数与 round1 完全相同（只改了这一个数字位），其余内容未动。

## 5 本轮新发现（不属 E1–E3，未判负，需 planner 授权）

1. **`resume.md:12` 仍写候选源 sha256 `ebf44070…e5f9`（round0 的值）**，现候选为 `8054299774…1d7a`
   （round1 起）。这一行不在 repair-r2 允许改动范围内，实现者没错；但它出现在交接入口的"先确认你手上有什么"表里，
   下一位接手的人会拿错校验值。建议下一轮把它列入白名单。
2. `run_s13.sh` 的 `emit_row` 早于 digest 断言（见 E1-A 末段），断言失败的题会留下 CSV 行。
3. `cost-model.md` / `notes.md` 的候选行数/行为 round1 口径（318 行），本轮未改，仍正确。

## 6 状态边界（未变）

仍未编译、未仿真：`compiled:false / measured:false / simulation_performed:false`（repair-state.json 与 manifest 一致）；
F1/F2/F3、S1–S3 实测面、δ_layout、E6 单实例实测 = **BLOCKED(env)**；M1/M2 的 `[推算]` 区间与 M3/M4 的次数不得当收益登记。
