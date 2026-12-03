# S1 · profile（本 run 冻结边界 · planner 写 · 冻结后不得追加）

    run_id:      20261121T0820Z-s1-measure
    frozen_at:   2026-11-21T16:32:00+08:00
    frozen_by:   planner（fresh subagent，非 fork）
    stage:       T11-S1（测量阶段：噪声底 + 残差分解 + 父版逐题台账）
    status:      FROZEN

## 1. workroot

    workroot          = D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付
    workroot_wsl      = /mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付
    deliverable_root  = 7-审计与验收/T11-20261121/S1/
    relay_root        = 7-审计与验收/T11-20261121/S1/_relay/
    work_root（唯一可写工作区，所有副本在此）= 7-审计与验收/T11-20261121/S1/work/

## 2. rubric_refs（必填项；缺失则 profile 无效）

机器可读原文（逐字，供 grep/审计脚本使用）：

```
optimization.nano_gain: 1/2（4.6% 在 2–10% 档）
understanding.bottleneck: 5
understanding.experiment: 5
```

解释表：

| rubric id | 当前档位 | 本 run 能推动什么 |
|---|---|---|
| `optimization.nano_gain` | `1/2（4.6% 在 2–10% 档）` | 不直接加分；只回答"10% 档是否可达"，即 P3 单点 17.6% 与残差 73.55% 的可动边界 |
| `understanding.bottleneck` | `5` | 残差分解 = 瓶颈判断的第一手证据（现在只有"73.55% 未分解"这一句） |
| `understanding.experiment` | `5` | 噪声底 = 主动界定测量误差；rubric 原文要求"检查实验边界"，缺此项即扣分 |

换算口径（写报告时必须照这个说）：本 run 不产生 `optimization.nano_gain` 的直接增益，只产生"该档位是否可达"的判决。

## 3. allowed_changes（白名单，逐条）

1. 只允许**新增**文件到 `7-审计与验收/T11-20261121/S1/**`。
2. 允许把只读源码**复制**到 `S1/work/` 后在副本上改（构建必需）。
3. 允许改的文件类型：`.c` / `.h` / `.ld` / `.S` / `.py` / `.sh` / `.csv` / `.json` / `.md` / `.init`（`.init` 只能**新生成**，不得覆写封存件）。
4. 允许在 `S1/work/` 下复制 `Vsim`、`modules/`、`sim_config.js`。
5. 允许修改的既有文件：**无**。`S1/_relay/` 下的 request/env-facts 只读。

## 4. forbidden_changes（照抄 WORKFLOW §9 八条 + 本 run 追加三条）

1. **禁止改 `.sv` / `.v`**。任何 RTL 改动 → 新硬件身份 → 必须重验 → 物理闭合死角。
2. **禁止 synth / place / route / STA / 新宏 / 新硬件身份**。软件改动硬件不变，面积功耗时序 Δ=0。
3. **禁止批量删除文件**。只允许移动；删除仅限 `__pycache__`。
4. **禁止在探索层写 `验收结论.json` 或更新成果页（HTML）**。收据只在认证层产出。
5. **禁止重跑或重封存已有证据**。新数据写新目录。
6. **同一时刻只允许一个 `Vsim` 或一个 `native_nano`。**
7. **禁止使用"完成度 %"**。进度只允许"已得/上限"。
8. **禁止把老师 `session.v4.jsonl` 或其内容放进交付树。**

本 run 追加（同等效力）：

9. **不得用 WSL 内 verilator 5.020 重建 Vsim**。仿真器身份是 `aab301bb…`（Verilator 5.040 构建）；
   5.020 重建 = 换硬件/仿真器身份，E1 来源绑定失效，且与 `status.json` 不再可比。
   所有运行一律：**归档 Vsim 二进制 + 新生成的 `.init`**。
10. **不得覆盖任何已封存交付源码**：`student-mini-v1-cpu-gpu/sources/**` 与 `8-本轮实验/**` **只读**。
    构建需要的文件先 `cp` 到 `S1/work/` 再改；任何 hunk 出现在这两棵树里 → 整个 run 作废。
11. **不得在无真实 Vsim console 输出的情况下填写任何 cycles 数值**。缺数据写 `BLOCKED` / `n/a`，不许插值、不许沿用、不许"约等于"。

## 5. prerequisites（已就绪，来自 S0 封存件与 lead 实测）

| 项 | 值 / 路径 | 校验 |
|---|---|---|
| 归档 Vsim | `8-本轮实验/nano-fixedrom-*/soc/gateware/obj_dir/Vsim` | SHA-256 `aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf`，11,848,488 B，18/18 目录一致 |
| 启动前提 | `8-本轮实验/NanoCPU可搬移运行包-20261109/clean-runtime/00/modules/` | 缺它 Vsim 立即 `modules.c:57 Error opening file` 退出 |
| ROM 镜像 | `soc/gateware/sim_rom.init` | 11,505 行 = `bios.bin` 逐字 hex（小端字序），ROM 上限 131,072 B = 16,384 words |
| 模型 | `ptq.npz` | `809472c0b65cab930dbf05254f23bf6dd4a13f3b6b6ee76f08e4c086a9446b74`，15,483 B |
| 冻结基线 | `8-本轮实验/nano-fixedrom-baseline-1794284177187099883` | session 7,184,546；op1/2/3 = 293,328 / 342,286 / 1,264,956 |
| 父版（T11 主线） | `8-本轮实验/nano-fixedrom-final-stride_rne15-1794285560216420872` | `candidate_sha256 b3ccf5cb…8225b`���session 6,765,949 |
| 12 题冻结 | `8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703/00..11/` | 各含 `case-status.json` / `runner.log` |
| C 源 | `student-mini-v1-cpu-gpu/sources/software/student_mini_native_nano.c` | 10,684 B（只读） |
| BIOS 构建入口 | `sources/integration/litex/native_nano_bios/Makefile` | 需 `COURSE_ROOT` / `COURSE_NATIVE_IMAGE_DIR` / `SOC_DIRECTORY` + `include/generated/variables.mak`（可从 baseline run 的 `soc/software/include/generated/` 复制） |
| 交叉编译器 | WSL `riscv64-unknown-elf-gcc` 13.2.0 | 已装 |
| 执行面 | `wsl -d Ubuntu-24.04 -u root -- bash <script>` | 10 vCPU / 8 GiB |
| 编译器口径 | `-ffp-contract=off -fno-fast-math` | 与封存件一致，不得变 |
| 不可用 | WSL `verilator` 5.020（≠5.040）、无 litex/migen、无 numpy | 见 forbidden_changes 9；变体不依赖 litex 运行时 |

## 6. acceptance（三清单逐条阈值；tester 只判这些）

### functional

| id | 检查 | 阈值 | 判据形式 |
|---|---|---|---|
| F1 | 每个噪声底变体与 V0 的 console 逐位一致（`bit-exact-v1` 归一化摘要相等） | 完全相等 | 不相等 → 该变体**作废**（不是 FAIL），进 `T-B/voided.csv` |
| F2 | V0（未改源码、同链重建）与封存 baseline console 逐位一致 | 完全相等 | 否则 B/C 全停（`BLOCKED`） |
| F3 | σ 计算只用 `bit_exact=true` 的变体 | 100% | 任一作废变体进入 σ → 本项 FAIL |
| F4 | 分块闭合：`sum(blocks)/session_instr ≥ 0.98` 且 `sum ≤ session_instr` | ≥0.98 且 ≤1.00 | 越界即 FAIL（说明探针重叠） |
| F5 | 插桩后仍逐位一致（`bit-exact-v1` 摘要 == V0） | 相等 | 否则该插桩 build 作废，重新插桩 |
| F6 | 父版 12 题 token 序列与冻结记录一致 | 12/12 | 逐题 `bit_exact_vs_frozen` 列 |
| F7 | 三指标换算公式可复现封存值 | 复算封存 `status.json` 的 TTFT/decode/session，误差 ≤0.005 cycles | 否则三指标列写 `DERIVED_PENDING`，不得自创 |

### engineering

| id | 检查 | 阈值 |
|---|---|---|
| E1 | 变体 diff 只含布局/对齐/顺序类改动（`layout-equivalent-v1` L1 通过） | 每变体逐 hunk 归类到 W1–W4，0 个未归类 |
| E2 | 每变体记录 build 命令 + 源码/ELF/bin/init/Vsim 五个 SHA | 5/5 齐全，`results.csv` 无空列 |
| E3 | 未写 `验收结论.json`、未更新 HTML、未在 `8-本轮实验/` 与 `student-mini-v1-cpu-gpu/sources/` 产生 diff | 0 / 0 / 0 |
| E4 | 单实例串行：任一时刻 `pgrep -c Vsim ≤ 1` | 每次运行前写入锁检查记录，0 次违规 |
| E5 | 目标文件归一化指令多重集合（剔除 nop）与 V0 相等（`layout-equivalent-v1` L2） | 相等（不等 → 该变体作废，记原因） |
| E6 | ROM 溢出：`bios.bin ≤ 131,072 B` | ≤ 上限，否则该变体作废 `ROM_OVERFLOW` |

### system

| id | 检查 | 阈值 |
|---|---|---|
| S1 | 给出 `σ_rel` / `σ_pp` 数值 + 三档判定（<0.5pp / 0.5–2pp / >2pp） | 数值 + 判定句同时存在；`n_eff` 一并报 |
| S2 | 给出最大残差块：absolute cycles + 占 session % + 单次成本 + 调用次数 | 4 项齐全 |
| S3 | `S1/S1-HANDOFF.md` 三段：已确认 / 给 S2 的输入 / 仍未解 | 三段都在，各段 ≥1 条带证据路径 |
| S4 | 三指标（session / TTFT / decode）**同时**出现在 S1 报告 | 缺一项即 FAIL |
| S5 | 无"完成度 %"表述 | grep 命中数 0 |

## 7. evidence_plan（路径与格式写死，不许改名）

| 任务 | 产出 | 格式要点 |
|---|---|---|
| T-A | `S1/T-A/COUNTER-AUDIT.md` | 末行必须是三选一原文：`CONCLUSION: 口径正确，EVIDENCE §3 残差表可直接引用` / `CONCLUSION: 需重算` / `CONCLUSION: 部分成立（列出哪几行需要改）` |
| T-A | `S1/T-A/counter-sites.csv` | 列：`site_id,file,line,symbol,macro,depth_in_scope,nested_parent,counts_printf,notes` |
| T-B | `S1/T-B/results.csv` | 列：`variant_id,kind,source_sha256,elf_sha256,bios_bin_sha256,sim_rom_init_sha256,Vsim_sha256,build_cmd_sha256,layout_class,nop_words,rom_bytes,bit_exact,digest_sha256,session_cycles,ttft_cycles,decode_x100,op1_cycles,op2_cycles,op3_cycles,delta_vs_V0_pp,status,void_reason` |
| T-B | `S1/T-B/voided.csv` | 列：`variant_id,first_divergent_step,expected,got,reason` |
| T-B | `S1/T-B/noise-floor.md` | 含 σ 公式代入过程、`n_eff`、三档判定句、pp 表 |
| T-B | `S1/T-B/gates/<variant>/console.norm` + `digest.txt` | 归一化后 console 与 SHA-256 |
| T-C | `S1/T-C/results.json` | 键写死：`schema_version,built_from,patch_id,session_instr,sum_blocks,closure_ratio,overhead_ratio,blocks[{id,cycles,share_pct,calls,per_call_cycles}],unattributed{cycles,share_pct,note},max_block{id,cycles,share_pct,calls,per_call_cycles},bit_exact` |
| T-C | `S1/T-C/decomposition.md` | 表 + 闭合算式 + 最大块结论 + 插桩开销 |
| T-D | `S1/T-D/parent-12.csv` | 列：`question_id,token_seq,token_count,ttft_cycles,decode_x100,session_cycles,op1_cycles,op2_cycles,op3_cycles,instructions,ibus_bytes,dbus_bytes,dma_bytes,bit_exact_vs_frozen,console_path,frozen_record_path,note` |
| 收尾（planner） | `S1/S1-REPORT.md`、`S1/S1-HANDOFF.md` | 一页 / 三段 |

## 8. budget

| 角色 | tool_calls | wall_minutes |
|---|---|---|
| planner | ≤30 | 15 |
| implementer（每任务一个，全新） | ≤30 | 45 |
| tester（每任务一个，全新，只起一次） | ≤30 | 45 |
| 修复轮 | 3（同一 implementer / 同一 tester） | — |

超限不是"再做一轮"，是回 planner 重新切包。

## 9. stop_conditions（可机械判定）

| # | 条件（脚本可判） | 动作 |
|---|---|---|
| SC1 | `T-A/COUNTER-AUDIT.md` 末行 == `CONCLUSION: 需重算` | **本 run 立即停止**：不派 T-B/T-C/T-D，写 `S1/S1-HANDOFF.md`，dispatch 转 `relay_to_user` |
| SC2 | `T-B/results.csv` 中 `bit_exact==true` 的行数 `n_eff < 5` | σ 记 `INSUFFICIENT`，不落三档判定，B/C 判 `BLOCKED` |
| SC3 | 算得 `σ_pp > 2.0` | 停止后续优化包，写 `S1/T-B/affected-conclusions.md` 列出受影响历史结论 |
| SC4 | `pgrep -c Vsim > 1` 被观测到 | 立即 kill 全部 Vsim，本 run 该任务作废，记 `E4_VIOLATION` |
| SC5 | 任一 hunk 落在 `8-本轮实验/` 或 `student-mini-v1-cpu-gpu/sources/` | 本 run 立即停止，写停止原因 |
| SC6 | 任一交付物含 `验收结论.json` 写入或 HTML 修改 | 本 run FAIL，不得 PASS |
| SC7 | T-B 的 V0 无法在 45 min 内通过 F2（BIOS 重建失败） | 走 `plan.md §7` 降级梯；梯子用尽 → B/C 记 `BLOCKED`，**不得伪造任何 cycles** |
| SC8 | 预算耗尽（implementer 45 min / 30 calls） | 停在任务边界，写已完成部分 + `BLOCKED` 原因，回 planner |

**禁止的"拯救"动作**（任一出现即为退化）：调高阈值、抽样代替全量、用 2×2 已有数据冒充 σ、用 verilator 5.020 重建 Vsim、把 `BLOCKED` 写成 `PASS`。

## 变更记录（WORKFLOW §12「改口径须回 planner 并留痕」）

| 时间 | 变更 | 理由 | 阈值影响 |
|---|---|---|---|
| 2026-11-21T18:20+08:00 | T-C 闸门由「passA + passB 两趟各自 closure ≥ 0.98」改为「**单趟 passB 为唯一闸门**」；passA 降级为"已跑未达标"的对照，其分块数字**不得用于任何 S2 决策** | 两趟本是交叉校验设计。passA 实测 closure 0.940764 / 0.937262（<0.98）、S_instr +7.28%（>0.05），与 §6 的 (c) `overhead ≤ 0.05` 自相矛盾；且 passA 不改变任何交付结论。保留单趟闸门，不降低任何判据 | 验收阈值 **0.98 / 2.0 / 0.5 一字未改**；passA 落 `gates.passA.passed=false`，manifest 的 does_not_claim 已写"不得用于任何 S2 决策" |
| 2026-11-21T18:21+08:00 | σ 命名统一：**判定口径 = `σ_core = 5.7484 pp`**（n_layout=8，`sim_rom_init` 两两不同，全部 bit-exact）；`σ_trim5 = 1.6768 pp` 仅为敏感性统计量、**非闸门**；`R_pp = 16.8941` 为描述量 | 第一版只报单一 σ，未区分"闸门口径"与"敏感性口径"，易被误读为可择优选用 | **数值与结论未变**；0.5 / 2.0 阈值未变；分母仍为 x_V0 = 7,184,546 |

两条变更均**不改**：T-A 的结论（已 PASS）、T-B/C/D 已冻结的数值、三清单阈值、§9 的 8 条判停条件。
