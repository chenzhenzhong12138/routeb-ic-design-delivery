# B/verify/report.md · S7A-12q 独立复核（tester）

    run_id: 20261124T095634Z-t11-s7-artifact12
    复核对象: A/**（A/candidate/manifest.json frozen_at=2026-11-24T18:29:50+08:00）
    复核人: tester-12q（全新上下文，未读实现者推理过程；只读 profile/freeze/test.md/A 产物与原始日志）
    复核时刻: 2026-11-24T18:32 ~ 19:05 +08:00

## 0. 结论（三态，按 profile §7）

**满足** —— 建议 **M0 作下一交付候选**（不自动替换、不提交、不推送、不写认证收据）。

- 12 题等权平均 r = **10.5537%**；中位 **10.7142%**；最差题 **q08 = 9.0134%**；逐题回退清单 **空**。
- J1 12/12 逐位一致；J2 mean>0；J3/J4/J5 无题回退 >+5%（三项实测全为"变快"）。
- 限制：只适用于**这套固定模型、这 12 题、这套工具链和这个归档 Vsim**；不外推真实芯片。

## 1. 两类证据的界线（V5；本节必须分开读）

| 类型 | 我做了什么 | 证据 |
|---|---|---|
| **A. 读取已有记录复算** | 只读 `A/runs/**` 与 4 个复用源目录的 `console.log / console.norm / run.json`，自己重算 session/TTFT/decode/r(q)/聚合；不采信 `per-question.csv`、`results.json` 的任何派生数字 | `B/verify/recalc.csv`、`B/verify/evidence/members_raw.csv`、`B/verify/evidence/recalc.py` |
| **B. 我亲自运行复现** | 在**我自建的全新目录** `B/verify/repro/` 下，用**我自己复制的** Vsim/bios + **我自己用 rom12.py 重新生成**的 q09 ROM，两成员各新跑一次 | `B/verify/repro/q09/{A0,M0}/**`、`B/verify/repro/root/**`、`B/verify/evidence/run_repro.sh` |

A 与 B 是两类独立证据，下面分节写，未混写。B 只覆盖 q09 一题，不用于替代 A 的 12 题结论。

## 2. V1 独立重算（12 题 × 2 成员）— PASS

取数路径：不采信 A 的汇总表；逐题读 `run.json`（`cpu.cycles / ttft / decode / cpu.*`）+ `console.norm`（TOKEN 行、CPU_COMPLETE 行）。
recalc 脚本：`B/verify/evidence/recalc.py`；结果：`B/verify/recalc.csv`、`B/verify/evidence/members_raw.csv`。

- `session` 我另外从 `console.log` 的原始 `STUDENT_NATIVE_CPU status=… cycles=a:b` 行取绝对值，与 `run.json.cpu.cycles` **24/24 相同**（`evidence/verify2.json → xcheck`）。
- `TTFT` = step0 的 elapsed；`decode` = 相邻 elapsed 差均值 —— 我按定义从 steps 数组重算，未读 A 的列。
- `r(q) = 100×(S(A0,q)−S(M0,q))/S(A0,q)`，每题用**该题自己的 V5 周期**作分母。

| q | S(A0) | S(M0) | r(q) % | A 表 r% / diff | TTFT 回退% | D(A0) | D(M0) | decode 回退% | 逐位一致 |
|---|---:|---:|---:|---|---:|---|---|---:|---|
| q00 | 4549606 | 4019696 | 11.6474 | 11.65 / same | -14.82 | 693054.6667 | 638466.0 | -7.88 | True |
| q01 | 4539069 | 4012519 | 11.6004 | 11.60 / same | -14.75 | 692747.6667 | 638249.6667 | -7.87 | True |
| q02 | 3667981 | 3260783 | 11.1014 | 11.10 / same | -14.09 | 646162.6667 | 591624.3333 | -8.44 | True |
| q03 | 7331556 | 6577412 | 10.2863 | 10.29 / same | -15.05 | 748407.3333 | 693987.6667 | -7.27 | True |
| q04 | 7330218 | 6573226 | 10.3270 | 10.33 / same | -15.15 | 748608.3333 | 694093.0 | -7.28 | True |
| q05 | 7331046 | 6575065 | 10.3120 | 10.31 / same | -15.12 | 748565.5 | 694108.1667 | -7.27 | True |
| q06 | 13142249 | 11951180 | 9.0629 | 9.06 / same | -15.47 | 881898.2 | 829660.3 | -5.92 | True |
| q07 | 12538926 | 11406346 | 9.0325 | 9.03 / same | -15.41 | 859401.8 | 806928.1 | -6.11 | True |
| q08 | 11945185 | 10868518 | 9.0134 | 9.01 / same | -15.37 | 837155.4 | 784394.7 | -6.30 | True |
| q09 | 7126919 | 6306442 | 11.5124 | 11.51 / same | -15.42 | 794171.5 | 741361.5 | -6.65 | True |
| q10 | 7117768 | 6299830 | 11.4915 | 11.49 / same | -15.32 | 793646.75 | 740139.75 | -6.74 | True |
| q11 | 5735256 | 5089604 | 11.2576 | 11.26 / same | -15.07 | 724538.5 | 670039.25 | -7.52 | True |

- 聚合（等权、不剔题、不按 token 加权）：**mean 10.5537% / median 10.7142% / min 9.0134%（q08）/ regressions []**。
- 与 `A/per-question.csv` 逐值对照（ctrl_session、cand_session、r_pct、ttft_ctrl/cand、decode_ctrl/cand、两处 regress_pct，共 9 字段 × 12 题）：**差异 0 项**（`recalc.csv` 的 `diff` 列全 `same`；`verify2.json` 亦无告警）。A 报的 mean/median/min/min_q/regressions **复现成功**。

## 3. V2 输出完整性 — PASS（12/12 题、两成员）

我自己算 `console.norm` 的 SHA256，并逐行重数每一步的向量宽度：

| 检查 | 结果 |
|---|---|
| digest == profile §5 冻结值 | 24/24（且 == `console.norm.digest` 文件 == `run.json.digest`） |
| 步数 == 期望步数 | 24/24 |
| 每步 hidden == 16 个元素、合计 == 16×步数 | 24/24（宽度集合 = {16}） |
| 每步 logits == 256 个元素、合计 == 256×步数 | 24/24（宽度集合 = {256}） |
| token 序列 == 参考序列 | 24/24 |
| `STUDENT_NATIVE_CPU_COMPLETE count` == 步数 | 24/24 |
| `status=0` | 24/24（console.log 原始 CPU 行与 run.json.cpu.status 两路一致） |
| 非空（digest 非空、n_token>0） | 24/24 |
| 异常/voided | `anomaly=[]` 全 24；`A/voided.csv` = none |

补充：A 的 `valid.csv` 20 行（新跑题）我逐列对照自己的计算结果，**无一行与我不符**。

## 4. V3 产物与 ROM 身份抽查 — PASS

我实际抽查了 **q02（复用行）、q06（复用行）、q09（新跑行）+ 全量 24 行**（不是只看 3 题）：

| 件 | 实测 | 结论 |
|---|---|---|
| Vsim | `aab301bb…f224cf`（我复制后自己算） | MATCH profile §3 |
| A0 bios.bin | `125210f5…b177b`，46,132 B | MATCH |
| M0 bios.bin | `5aa7a54d…d26432`，46,332 B | MATCH |
| 24 份 `build/<bid>/rom/<q>.init` | 24/24 == `A/bind12.csv` 的 `init_sha256` | MATCH |
| 24 次运行目录里的 `sim_rom.init` | 24/24 == bind12 对应行 | MATCH |
| 我**自己重生**的 q02/q06/q09（两成员）ROM | `fd24bea7…`/`26de8159…`/`3b7c3f86…`（A0）、`44bd474d…`/`4e64a3c5…`/`002ade0c…`（M0），逐位等于 bind12 与运行目录里的 ROM | MATCH |
| prompt_tokens | 24/24 与 profile §5 逐题一致（rebuild 时由 image-manifest.json 读出） | MATCH |

`arch_equal=false`（归档 images 的 ROM 属 C0 口径）我复核过：这只是"同一套冻结题面、不同可执行件"，不影响本轮身份。

## 5. 复用审计（q02/q06 四行）— PASS

我逐行打开原始复用源（旧根 run 目录），不是只看 `reuse-audit.csv`：

| q/member | 源目录 | console.norm SHA | ROM init SHA | Vsim | run.json 逐字节 == 拷入件 | pgrep 前/后 | session |
|---|---|---|---|---|---|---|---|
| q02/A0 | `runs/A0-q02` | `324c7cb8…` | `fd24bea7…` == 我重生 | `aab301bb…` | 是 | 0/0 | 3,667,981 |
| q02/M0 | `runs/M0-q02` | `324c7cb8…` | `44bd474d…` == 我重生 | `aab301bb…` | 是 | 0/0 | 3,260,783 |
| q06/A0 | `runs/B/A0-q06-bare` | `88953f84…` | `26de8159…` == 我重生 | `aab301bb…` | 是 | 0/0 | 13,142,249 |
| q06/M0 | `runs/B/M0-q06-bare` | `88953f84…` | `4e64a3c5…` == 我重生 | `aab301bb…` | 是 | 0/0 | 11,951,180 |

- 四行的 digest 都 == 冻结值；n_token/n_hidden/n_logits = 4/64/1024 与 11/176/2816，tokens 与参考一致，`complete=True`、`timeout=False`、`status=0`。
- **bios 身份**：旧 run 目录里没有 bios.bin，我用「ROM 从**我自己的** bios 副本重生后 SHA 逐位等于旧 run 的 sim_rom.init」这条机械链代替"抄一个 SHA"，比 A 的写法更硬（A 只写"由 ROM 一致反推"）。**reuse_ok 结论成立**。
- 未复用的 10 题确实都是本轮新跑（`runlog.csv` 里 `layer=fresh` 20 行）。

## 6. V4 独立复跑 q09 — PASS（这才是我亲自跑的证据）

目录：`B/verify/repro/`（我自建，此前不存在）。工具：我**复制**了 `preflight/`（Vsim）与两份 bios、`tools/norm_console.py`、`tools/rom12.py`；**ROM 由我自己重整**（`--questions 09`，从归档 image-manifest 取 prompt_tokens=10）。

| 成员 | digest | == 冻结 `c66bd521…` | 步数 | hidden/logits | tokens | session | TTFT | decode | 我记录的 PID | pgrep 前/后 | wall |
|---|---|---|---:|---|---|---:|---:|---:|---|---:|---:|
| A0 | `c66bd521e1df022495e362c47531f645fef881abad5f54cf77b62705a014318e` | 是 | 5 | 80 / 1280 | 92 16 15 8 4 | 7,126,919 | 3,950,006 | 794,171.5 | 14655 | 0 / 0 | 19.7 s |
| M0 | 同上 | 是 | 5 | 80 / 1280 | 92 16 15 8 4 | 6,306,442 | 3,340,766 | 741,361.5 | 14675 | 0 / 0 | 19.7 s |

- 两行都出现 `STUDENT_NATIVE_CPU_COMPLETE count=5`、`status=0`；全程只 kill 自己 setsid 起的进程组，**未用 pkill**；串行（先 A0，隔 2 s 再 M0），全程 `pgrep -x -c Vsim` 前后皆 0。
- **稳定性观测（不改任何结论）**：我复跑的 session/TTFT/decode 与 A 表**完全相同**，相对差 **0.000000%**（两成员均 0）；也就是说这套 Vsim 在这题上是确定性的，A 的计数不是"噪声碰巧"。
- 复跑也顺带证明了：用当前 bios 副本重生的 ROM 与 A 用的 ROM 逐位相同（否则 digest 不会相等）。

## 7. J1–J5 机械判定（profile §7）

| # | 判据 | 实测 | 判定 |
|---|---|---|---|
| J1 | 12 题逐位一致（digest+步数+宽度+token+COMPLETE+status） | 12/12 × 2 成员全过 | **PASS** |
| J2 | mean r(q) > 0 | +10.5537% | **PASS** |
| J3 | 任一题 session 回退 > +5% | 最差值 = **−9.0134%**（q08，即变快 9%） | **PASS** |
| J4 | 任一题 TTFT 回退 > +5% | 最差值 = **−14.0861%**（q02，变快） | **PASS** |
| J5 | 任一题每 token decode 回退 > +5% | 最差值 = **−5.9233%**（q06，变快；离门最近的题） | **PASS** |

- 三项都是负值（M0 全面更快），**不是"刚好压线"**；TTFT 改善区间 −14.09% ~ −15.47%，decode −5.92% ~ −8.44%，与 A 自报区间一致（我重算得出）。
- 计数器只记录：instructions/ibus/dbus 每题都是下降（`recalc.csv` 的 delta_* 列全负），无题 >+5%，故无单列提示项。

## 8. 差异与观察（discrepancies）

1. **数据层面：0 项差异**。12 题 × 9 字段、4 行复用审计、24 行身份三件套，我重算与 A 表全部一致；13 个 `manifest.frozen_evidence` 的 SHA256 我逐个重算，**13/13 相同**（`evidence` 见本节末），说明 A 交付后未被改动。
2. `A/preflight.md` 里 RES_DIR/RUN_DIR 的行内路径转写时丢了反斜杠（如 `RouteB交付-审计与验收`、`RUN_DIRuild`）。**文档排版瑕疵，不影响任何证据**；我未据此改判，只记录。
3. `console.norm` 按归一化规则**丢弃**了 cycles/instructions/ibus/dbus（只留 status/count），所以"session = console 的 cycles"这条只能在 `console.log` 与 `run.json.cpu_raw` 上核；我 24/24 都核了，一致。这是**口径的可核性说明**，不是缺陷。
4. `run.json` 的 token/宽度是从 `console.raw` 解析的；我改用 `console.norm` 的 TOKEN 行独立重数（每步 16/256、合计 16×步/256×步），两路结果相同，排除"解析器自证"。
5. **q06 的 decode 改善最薄（−5.92%）**：方向是变快、不触发门，但它离 5% 门的余量最小（另一侧）。若换环境复跑，这题最先可能因噪声贴门。仅提示，不改结论。
6. G1（目录全新）事后**无法独立复验**，只能依据 `A/preflight.md` 的 `RES_EXISTS=False / RUN_EXISTS=False` 记录；G2 我直接看了结果目录结构（`freeze-12q.md + A/ + B/`，新增只在本目录）；G3 我 grep 了 A 下脚本与文档，未发现 `pkill`/`rm -rf`/`shutil.rmtree`/`sandbox_permissions` 的实际使用（`notes.md` 出现的 "pkill" 是"未用 pkill"的声明文本）；G4 由 24 行 pgrep 前后皆 0 + 24 个互不相同 PID 支撑，与我复跑时同样为 0 相符。

## 9. 边界声明（逐字适用）

本轮比较的是**两件固定可执行件的整体运行表现**（A0 = 现有 V5 裸建件，M0 = V5＋量化复用叠加版裸建件）；
**不分离算法改动与代码布局贡献，不得把整体变化归因于某一项算法或任何单一改写**。
本轮不推翻旧结论：P1/P3/P4 = NOT_MEASURED(REORDER_INFEASIBLE)、S7-followup-B = NO_GO(measurement) 原样保留。
旧 4.5235 / 9.1012 等累计 pp **未**与本轮任何数字相加；10% 只记录，不是门槛。
结论只适用于这套固定模型、这 12 题、这套工具链与这个归档 Vsim，**不外推为真实芯片实测**，也不外推到其它题集。
本报告不写收据、不改正式版本、不更新任何 HTML、不提交不推送。

## 10. 复现入口（我这一轮实际敲的命令）

    wsl -d Ubuntu-24.04 -- bash <RES>/B/verify/evidence/setup_repro.sh   # 复制 Vsim/bios/tools + 重生 q09 ROM + 核身份
    wsl -d Ubuntu-24.04 -- bash <RES>/B/verify/evidence/setup_reuse_rom.sh  # 重生 q02/q06 ROM（复用行 bios 链）
    wsl -d Ubuntu-24.04 -- bash <RES>/B/verify/evidence/run_repro.sh     # 串行复跑 q09 A0 → M0
    python <RES>/B/verify/evidence/recalc.py                             # 12 题独立重算 → recalc.csv
    python <RES>/B/verify/evidence/verify2.py                            # 身份/复用/交叉核对 → verify2.json

## 11. 逐条判定汇总

| id | 判 | 依据 |
|---|---|---|
| V1 | PASS | §2，12 题从原始日志重算，与 A 表 0 差异 |
| V2 | PASS | §3，24/24 全项 |
| V3 | PASS | §4，全量 24 行 + 3 题重生 |
| V4 | PASS | §6，q09 两成员新跑，digest/步数/宽度全对 |
| V5 | PASS | §1、§2 与 §6 分段写，未混写 |
| V6 | PASS | §0、§7，只给三态之一 |
| V7 | PASS | 只写 `B/verify/**`，未动 A、未写收据、未改 HTML |
| G1 | PASS（依记录） | 事后仅能依 preflight 记录 |
| G2 | PASS | 结果目录结构核查 |
| G3 | PASS | grep + 运行记录 |
| G4 | PASS | 24 行 pgrep 0/0、24 个不同 PID；我复跑 0/0 |
| A-F1 | PASS | 24 行三件套齐全且一致 |
| A-F2 | PASS | 12/12 题两成员逐位一致，voided=none |
| A-F3 | PASS | 24 行三指标 + 三计数器齐全无空值 |
| A-F4 | PASS | mean/median/min/min_q/regressions 可从我重算复现 |
| A-F5 | PASS | J1–J5 五条齐全、机械可判 |
| A-F6 | PASS | 4 行复用逐项核过（我另行加固 bios 链） |
| A-F7 | PASS | notes.md/results.json 均有"不归因"声明；本报告 §9 逐字保留 |
| A-F8 | PASS | 24/24 run.json/console.log/console.norm 齐全 |
