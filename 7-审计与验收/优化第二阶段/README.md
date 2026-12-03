# 优化第二阶段 · 入口

> 当前版本：CPU = S17 R2（12/12 题已测）+ 开发版本 `s2r1`（R2 + 专家段固定比例重量化内联，`.text` 33,584；上轮 tester 判 PASS、保留；q02/q06 实测 `net` +462,227 周期 / +233,560 指令，覆盖 2/12、12 题沿用 S17 记录；本轮无 CPU 实测）。GPU = S18 P2-B（q02/q06 已测）+ 开发版本 `cand_q02_s2r3` / `cand_q06_s2r3`（`final_hidden` 写回去掉第二次 BF16 舍入；本轮 tester 判 PASS、保留；q02/q06 合计 −19,491 周期 / −1,980 指令，覆盖 2/12）；上一刀 LM head 单次舍入为直接父版，q02/q06 合计 −311,986 周期 / −34,590 指令。

## 1 这一页是什么

`7-审计与验收/优化第二阶段/` 是优化第二阶段的唯一据点：当前版本、基线口径、怎么复现、两条代表性优化链、已验证/待补范围、首轮规划，全在这 7 个文件里。

新 run 的入口顺序：本页 → [ROUTE.md](ROUTE.md)（规则）→ [PLAN.md](PLAN.md)（规划）→ 任务书。

## 2 与 T11 的关系

T11（`7-审计与验收/T11-20261121/`）是**历史阶段**，原地保留、一个字节都不动。它的证据仍然可引用——本阶段两个锚点的原始记录就存放在 `7-审计与验收/relay-runs/` 里（与 T11 并列的过程记录目录，不是 T11 的子目录）——但 `7-审计与验收/T11-20261121/INDEX.md` 不再更新进度；当前进度只看本页顶部那一行。

## 3 当前版本与基线口径

| 平台 | 当前锚点 | 保留开发版本（未入锚） | 一句话 | 覆盖 |
|---|---|---|---|---|
| CPU | S17 R2 | 开发版本 `s2r1`（R2 + 固定比例重量化内联，`.text` 33,584，`bios.bin` `1bd34bc5…`，47,140 B）——上轮 tester 判 PASS，保留；本轮 0 实测 | S14 冻结候选 r1（`candidate14`，base 臂）+ 单 hunk：argmax 由软浮点比较改 bf16 位型整数单调键 | 12/12 题（开发版本 q02/q06，2/12） |
| GPU | S18 P2-B | 本轮候选 `cand_q02_s2r3`（`cb9493a9…`）/ `cand_q06_s2r3`（`dbd7fb3a…`），各 158,224 B——tester 判 PASS，保留；直接父版 = 上轮 LM head 单次舍入候选 `cand_q02_s2r1`（`375220b1…`）/ `cand_q06_s2r1`（`11571f76…`），各 154,128 B | 父版链 S15 P2-A → LM head 单次舍入 → 本轮两题同位置各 1 hunk（第 485 行）：`final_hidden` 写回删掉第二次 BF16 RNE | q02、q06（2/12） |

**基线分两套，不要混用**（机读版见 `anchors.json` 每个 anchor 的 `comparison` 块）：

- **回顾既有收益**（已冻结，只改表述不改数）：CPU 的 R2 对 **S14 冻结候选 r1**（`candidate14`，12 题全测时的 base 臂）；GPU 的 P2-B 对 **S15 P2-A**。
- **本轮实测对照**：GPU 本轮候选 `cand_q0{2,6}_s2r3` 对**上轮 LM head 单次舍入候选**（上一刀是 LM head 候选对 **S18 P2-B**）；CPU 本轮无实测，上轮 `s2r1` 对 S17 R2 的记录仍作参照。
- **下一刀**：CPU 对 **`s2r1`**（保留开发版本，不再回退到 S17 R2）、GPU 对**本轮 `cand_q0{2,6}_s2r3`**（保留开发版本；直接父版是上轮 LM head 候选）。之后每一刀都对**实际采用的直接父版**，父版在任务书里点名，不再回退到更早的锚点。
- **课程原版 C0** 只用于历史对账，不作日常对照。
- **代表题**按实际覆盖登记（CPU 锚 12 题、本轮候选 q02/q06 两题；GPU q02/q06 两题）；覆盖扩展到 12 题只在结论需要或正式验收要求时安排。

身份（SHA、字节、构建命令、运行入口、输入、覆盖、tester 判定）见 [ANCHORS.md](ANCHORS.md)；机器可读的身份权威是 `anchors.json`。

## 4 怎么跑

复现入口是**固定目录** `7-审计与验收/relay-runs/s2-entry/`（**不是 run 目录**）：脚本与锁住在这里，
运行产物一律写调用方 `--task-dir` / `--out` 指定的**新目录**，入口目录本身不落产物、旧 run 与锚点目录 0 写入。
下文 `<repo>` = `/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付`。

### CPU（WSL）

```bash
# 0) 建工作镜像 + 逐题 .init + 清单（不启动仿真；Vsim 用符号链接引用，不复制 11.8 MB）
python3 -B <repo>/7-审计与验收/relay-runs/s2-entry/cpu_repro.py --prepare --task-dir <run>/tasks/<task>
# 1) 干跑：打印生效固件 / 源码路径与 SHA、Vsim 路径、运行目录
python3 -B <repo>/7-审计与验收/relay-runs/s2-entry/cpu_repro.py --q 02
# 2) 真跑单题（自己取锁，持有到 Vsim 真实退出；--out 必须是新目录）
python3 -B <repo>/7-审计与验收/relay-runs/s2-entry/cpu_repro.py --q 02 --execute --task-dir <run>/tasks/<task> --out <新目录>
# 3) 离线校验已有产物（不启动、不取锁、不写目标目录；重算 digest + 校验 run.json）
python3 -B <repo>/7-审计与验收/relay-runs/s2-entry/cpu_repro.py --q 02 --validate <目录>
```

`--bios/--bios-sha` 覆盖固件与期望 SHA（不符即退出码 2、不启动）。
**CPU 扩到 12 题按结论或正式验收需要安排**；本轮不重跑，覆盖仍按既有 12/12 记录引用。

核对冻结身份（不重建，别调用旧构建脚本）：

```bash
# 源码绝对路径 + 期望 SHA（17,071 B）
sha256sum '/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/work/patched/src/candidate14/student_mini_native_nano.c'
#   期望 112b1dff26c7906322726d1d14176beb660a90e4e2458088b23af77a6f7612df
# 产物绝对路径 + 期望 SHA（47,060 B）
sha256sum '/mnt/d/RouteB-work/T11-S17-CPU-20261130T172000Z/arms/r2/bios.bin'
#   期望 d8663444b3dea9107ae85b9ccfca96daa142e6acb9b9cbe48ddc1fafcc519b79
```

说明：旧 `build_arm17.sh` 会先 `cd "$W/build/M0/software/bios"` 再 `make`，并把产物 `cp -f` 回 `$W/arms/<arm>/`、同时覆盖构建树里的课程源码副本——**不在复现路径上直接调用**；要重建须另起 run、把产物目录指到新位置（需单独批准）。

### GPU（WSL，RTLSIM）

```bash
# 默认干跑：打印 cwd、16 项 env、实际生效的 bin/image 路径与 SHA、绝对路径命令
bash <repo>/7-审计与验收/relay-runs/s2-entry/gpu_repro.sh q02
# 真跑（--out 必须是新目录；cache 与 tmp 落在该目录内）
bash <repo>/7-审计与验收/relay-runs/s2-entry/gpu_repro.sh q02 --execute --task-dir <run>/tasks/<task> --out <新目录>
# 离线校验已有产物 / 只写清单
bash <repo>/7-审计与验收/relay-runs/s2-entry/gpu_repro.sh q02 --validate <目录>
bash <repo>/7-审计与验收/relay-runs/s2-entry/gpu_repro.sh q02 --manifest --task-dir <run>/tasks/<task>
```

二进制 `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/bin/cand_q02`（`8f564aa1…`）+ 镜像 `/home/czz/t10/img/q02/image.bin`（`916941cb…`）；q06 同理。`--bin/--bin-sha`、`--image/--image-sha` 覆盖输入与期望 SHA；清单 `<run>/tasks/<task>/repro/gpu-entry.json`（16 项 env、二进制/镜像 SHA、tokenlines 参照）。构建命令见 `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/build/notes.md`。

**GPU 的 `PATH`**：冻结的 `launch.json` 只记 15 项 env，第 16 项 `PATH=/home/czz/t11s9gpu-20261125T195013Z/shim/llvm/bin:$PATH` 来自当初运行 shell；缺它 `-fuse-ld=lld` 找不到 `ld.lld`，运行期 `hipErrorNotInitialized`、`instrs=0/cycles=0`。

### 共用锁与退出码

- **CPU 与 GPU 共用一把** `7-审计与验收/relay-runs/s2-entry/sim-slot.lock`：`flock` 非阻塞，持有到子进程真实退出；
  取锁前与释放后各扫 `Vsim` / `native_nano` / `native_gpu`（含 Windows 同名进程），并对 `relay-runs/*/sim-slot.lock` 里其它 run 的锁让行，任一被占即不启动。
- 退出码（与 `s2-entry/README.md` 一致）：`0` 正常、`2` 输入身份不符、`3` 完成性/数值校验失败、`4` 名额被占、`5` 目标目录非空、`6` 超时、`64` 参数错误。
- 运行产物、`POCL_CACHE_DIR`、`TMPDIR`、逐题 `.init`、工作镜像、清单**一律写调用方指定目录，每次新目录**。

CPU 细节见 [CPU-R2.md](CPU-R2.md)，GPU 细节见 [GPU-P2B.md](GPU-P2B.md)。

## 5 两条代表性优化链

| 链 | 文档 | 回顾基线 → 改了什么 → 已测收益（同单位原始差值） |
|---|---|---|
| CPU | [CPU-R2.md](CPU-R2.md) | S14 冻结候选 r1 → argmax 由软浮点比较改 bf16 位型整数单调键 → 12 题合计 −310,687 周期；等长带 B 合计 21,959，扣除 B 后 288,728。**上一刀新链**：S17 R2 → 专家段重量化由通用函数改内联 `rne16_sat8`（`.text` +80 B）→ q02/q06 实测 `Δ_total` +135,567 / +372,572（合计 +508,139）、`B_cyc`（+80 B 等长臂）+3,534 / +42,378（合计 +45,912）、`net` +132,033 / +330,194（合计 **+462,227**）周期；指令 `Δ` +58,385 / +175,175（合计 +233,560，`B_instr` 0）；参考换算 `net`/R2 = 5.134% / 4.335% / 4.537%（**仅参考、覆盖 2/12、不外推**） |
| GPU | [GPU-P2B.md](GPU-P2B.md) | S15 P2-A → 2^15 除法改精确移位 + 内层 `else` 支重排 → q02/q06 合计 −71,878 周期（q02 7,564 + q06 64,314 的两题实测差）；扣波动参考值 4,575 后 67,303。**本轮新链**：上轮 LM head 单次舍入候选 → `final_hidden` 写回去掉第二次 BF16 RNE（两题各 1 hunk，第 485 行）→ q02/q06 实测 −4,905 / −14,586（合计 **−19,491**）周期、−528 / −1,452（合计 **−1,980**）指令；写回段每 lane 11→5 条，模块 124,032→127,284 B（+3,252，整段展开副作用） |

GPU 的 4,575 是 B 参考值：来自 **S17 邻点等长带（652 + 3,923）**，不是本尺寸点的实测，位置维度未采样。因此 67,303 只是「实测差 − 该参考值」的算术结果，不是增益下限，也不能反推成任何保底值。本轮 s2r3 候选的差与同一参考带比较：q02 4,905（7.5×）、q06 14,586（3.7×），**可与布局波动区分**；该带仍只作参考，不写成下限。`Δinstrs` 实测 132 条/step 与「整段展开后形态」推算吻合，比「纯每 lane 削减」推算多 20–36 条/step；机制归因只能分列（RNE 尾段消除 + 循环展开），**不得写成纯 RNE 削减**。

CPU 的 `B_cyc` 全部来自上轮 `s2r1-padmimic`（+80 B 等长臂，`.text` 33,584 与候选等长）的两题实测，不沿用 R2 的 +32 B 带；`net` 是实测差值，既不写下限/保底，也不与其它 manifest 的结论拼接。证据：`7-审计与验收/relay-runs/20261202T062738Z-s2-r2-cpu/tasks/s2r2-cpu/test/report.md` §1–§2。

## 6 已验证 / 待补

已验证：CPU 开发版本 `s2r1` 的 q02/q06 各 2 重复（候选 + `s2r1-padmimic` 等长臂共 8 腿）逐位相同，8 腿 `console.norm` 的 SHA256 全部命中锚点（q02 `324c7cb8…`、q06 `88953f84…`）；12 题沿用 S17 记录（36/36 腿 digest 与 `console.norm` 相同）；GPU q02/q06 各 2 重复逐位相同、tokenlines 逐字节相同。本轮 GPU 候选两重复逐位相同（q02 4,773,077/485,120、q06 15,823,119/1,593,195），两题 tokenlines 与冻结锚点逐字节相同（q02 `b506fb8b…`、q06 `e9f4b104…`）；父版锚腿 2 腿逐位复现 `4,777,982/485,648`、`15,837,705/1,594,647`。CPU 本轮只做静态：0 构建、0 仿真、0 名额。

入口能力（本轮修复，独立 tester 12 条用例判 PASS）：`--validate` 自己重算 `console.norm` 的 SHA256，并与 `console.norm.digest`、`run.json.digest`、冻结期望三处比对；从 `console.raw` 复算 norm 再逐字节比对（上一轮「raw 截断而 norm 完好」的盲点已关闭）；`run.json` 须可解析、关键字段齐全且与日志一致；q02/q06 三处全值期望已登记（q06 digest `88953f84…`）。语义仍是**不启动、不取锁、不写目标目录**。

待补与状态：

- CPU 开发版本 `s2r1` 覆盖 2/12（q02、q06），**不外推**到 12 题；扩测按结论或正式验收需要另安排；
- CPU 本轮只做静态：`s2r1.c` 中 `course_q22_requantize_int8` 调用点 0 个，`expert2x` / `lm_head` / `attention` / `rope` 四段无同型点；`.text` 的 +80 B 用源码写法收不掉（偏置加法 RNE 估算持平 ±8 B、饱和段重排最多 1–3 条）。**本轮没有可测的 CPU 下一刀**，未登记任何 CPU 收益；下一方向（`course_int32_scale_to_q5_11` 的 4 个运行期 scale 点、段回收的新布局基线）未排入本轮；
- GPU 覆盖 2/12（q02、q06），**不外推**；
- GPU TTFT / decode 未测，只有无插桩设备 session 周期与指令数；
- 功耗 / 能耗未测；
- E1（版本可追溯）**BLOCKED**——交付仓库根缺正式版本记录（无 `.git`）；
- E4（工作区体积）超限：1,341,390,283 B，超 1.2 GiB 门（1,288,490,188 B）52,900,095 B；本轮不重测、不重打，**不改打包与验收状态**；
- 正式晋升 **HOLD**；
- 收据 0 / HTML 改动 0。

## 7 规则与规划入口

- 规则：[ROUTE.md](ROUTE.md)（优化口径、P1–P4 方向、对照规则、覆盖口径、工程与证据边界）
- 规划：[PLAN.md](PLAN.md)（首轮两条线：GPU 专家计算与词表输出层、CPU 备选热点；本轮之后的两条下一步见其 §0 与 §2）
- 锚点：[ANCHORS.md](ANCHORS.md)（人读 + 原始腿索引）/ `anchors.json`（机读）
- 三条最常踩的硬约束：不改 `.sv` / `.v`；不跑 synth/place/route/STA；同一时刻只有一个 `Vsim` 或一个 `native_nano`。
