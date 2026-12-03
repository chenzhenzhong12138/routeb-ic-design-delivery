# T8-B · 仿真版本与交付缺件只读核对（AUDIT）

- 日期：2026-11-20（+08:00）｜执行者：T8 任务包 B｜性质：**只读**
- 工作区：`D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付`；WSL 发行版 Ubuntu-24.04（内核 6.18.58.1-microsoft-standard-WSL2）
- 本轮新建文件：仅本文件与本目录 `EVIDENCE.txt`（原始哈希/版本输出摘录）；未修改任何既有文件
- 主要证据源：`9-GPU复现/rtlsim-optimization/`、`9-GPU复现/locked-verilator-5.040/`、`7-审计与验收/T7-20261120/`、`7-审计与验收/复现入口-20261120/`、`docs/routeb/课程要求快照.html`、`6-源码引用/原始参考包/SPEC.json`

## 0 摘要

1. **Verilator 不存在"版本偏离"**：本轮 RTLSIM 产物由 5.050 生成，而课程快照对 GPU RTLSIM 明确要求 5.050（CPU/加速器才是 5.040）。`rtlsim-optimization/status.json` 把"与课程锁不同"当作 `formal_eligible=false` 的第一条理由，**这条理由在 GPU 口径下不成立**（§1 第 1–3 行、§3.2）。
2. **真正的缺口是"产物—来源"绑定**：`librtlsim.so` / `libvortex-rtlsim.so` 的 SHA 在课程快照中 0 命中，只有一份自述 `status.json` 的 artifacts + 一份 build.log；构建时用的 `/tmp/routeb-verilator` 已不存在（是 `tools/verilator` 的 symlink，仅由脚本可推）。
3. **本机 audit rc=0 不是提交态的结论**：固定提交 28b520b 的 `report_evidence.py` 有 `load_frozen_delivery()`（第 68 行要求 `RouteB-复现验收冻结快照-20261114.zip`），本机该文件 17,511 B 且无该函数（提交版 19,858 B）。**本机跑的是去掉了冻结 ZIP 门的版本**。
4. **交付缺件表 4 项中，3 项本机其实存在且 SHA 与清单逐字节一致**，只是被 .gitignore/上传排除挡在公开快照外；只有 924 MB 冻结 ZIP 在本机确实不存在（工作区 >100 MB 的 zip 为 0 个）。
5. **计分资格结论**：本轮（含 C 包将跑出的 12 题）属于**开发验证（development validation）**，不是可提交的计分证据；见 §3。

## 1 表一 · 仿真版本与依赖对照

| # | 项目 | 本轮实际加载/使用的值 | 课程要求或本地锁文件的值 | 判定 | 影响（能否计分/能否复现） |
|---:|---|---|---|---|---|
| 1 | Verilator 版本 | `Verilator 5.050 2026-07-01 rev v5.050`（`tools/verilator/bin/verilator --version`，本轮实测；也是 `rtlsim-optimization/status.json` 字段 `verilator` 的自述值） | 课程快照：`CPU/加速器 5.040（已核对 commit 51cdf52…）；GPU 专用 5.050。见下方按用途实测表，不混用`；同表 `GPU RTLSIM / source export = Verilator 5.050 2026-07-01 rev v5.050` | **已匹配** | 版本口径合规。本地 `locked-verilator-5.040` 是 CPU 晋升回归口径（SPEC.json `verilator…version v5.040, required_for: promotion-regression`），不适用于 GPU RTLSIM |
| 2 | Verilator 二进制 SHA | `verilator fb2cc573b1055cf096c90e1efc9966fe56bdb4b265c83590cf2a49f7a0defcdf`、`verilator_bin 40a25f2221a514b53ccf4f1ca459f3b9f3060cb0bafd1d8b8f41016664c90586`（本轮 `sha256sum` 实测） | 课程快照 `GPU RTLSIM / source export` 行给出同名同值 | **已匹配** | 与课程冻结归档逐字节一致；但生成 librtlsim 时走的是 `/tmp/routeb-verilator`（现不存在），链路见第 3 行 |
| 3 | 构建时实际调用的 Verilator 路径 | `/tmp/routeb-verilator/bin/verilator`（`rtlsim-optimization/build.log` 第 4 行、`status.json` 的 `VERILATOR_PATH`）；该目录现已不存在（`ls` 报 No such file） | 无（课程只要求版本与二进制 SHA） | **缺证据** | 间接可推：`7-审计与验收/run_gpu_adapter_tb.py:5` 建立 `/tmp/routeb-verilator -> 9-GPU复现/tools/verilator` 的 symlink，故生成器应为第 2 行的 5.050；但 build.log 未记 `--version` 输出、无当时二进制 SHA，**事后无法直接复核** |
| 4 | Vortex 版本/commit | `b8c5a24336026d9d029a67197160eee6b017f262`（`9-GPU复现/vortex` git HEAD，提交时间 2026-09-30）；`VORTEX_VERSION=3.0` | 课程快照 6 处出现同一 commit；SPEC.json `vortex.commit = b8c5a24…`、`vortex-toolchain-prebuilt d0e3fed1… v3.0.1` | **已匹配** | commit 级绑定成立，可复现 |
| 5 | Vortex config（CORES/WARPS/THREADS） | `-DVX_CFG_NUM_CORES=1 -DVX_CFG_NUM_WARPS=2 -DVX_CFG_NUM_THREADS=4`（`rtlsim_config.stamp` 第 1 行；T7 `status.json` 字段 `vortex_config`） | SPEC.json `cores: 1 / warps: 2 / threads: 4`（第 59–61 行） | **已匹配** | 配置可对齐；学生包与 RTLSIM 同一形状 |
| 6 | Vortex config（FPU/TCU/NDEBUG/PERF/VM_TRACE） | `FPU=STD、TCU=TFR、-DNDEBUG、-DPERF_ENABLE、VM_TRACE=0`（`rtlsim_config.stamp`、`rtlsim_rt_config.stamp`、build.log 第 7 行 `-DVM_TRACE=0`） | 课程快照与 SPEC.json 均**未记录**这 5 项 | **缺证据** | 不影响功能正确性判断，但"计分口径的锁定硬件"缺少外部锚点，只能自证 |
| 7 | `librtlsim.so` | 2,138,824 B，`81028debeff2b9cd2ec1158701f868c27b681cb682b65fc3e997fee38bdc0e8c`（本轮 `Get-FileHash` 实测，与 `status.json.artifacts` 一致；T7 `env/ENV-CHECK.md` §1 同值） | 课程快照中该 SHA **0 命中**；无上游登记、无 lock 文件条目 | **缺证据** | 可复现（文件在交付内），但**来源绑定未建立**：无"由 b8c5a24 + 5.050 + 该 config 重编可得到同 SHA"的收据 |
| 8 | `libvortex-rtlsim.so` | 107,528 B，`83114d4ca894d95510bda45b1da3d872923f0fde534cc3f6c5eadf0b293a11cf`（实测=artifacts）；T7 LD_DEBUG 证明被加载 | 同上，快照 0 命中 | **缺证据** | 同上；build.log 路径仍是 `C:\Users\Camellia\…`，说明产物**产自另一台机器/路径**，本地源码树未参与该次构建 |
| 9 | pocl（libpocl） | `libpocl.so.2.14.0`，SHA `c9cbeaf7c92ab72757315d94d70f3217fc471439ff856e3b664167c6eea59814`；`pocl.pc` `Version: 7.0`；来源 `pocl.tar.bz2` sha `07182b08…` | 课程快照：同 SHA `c9cbeaf7…` 2 处、归档 sha `07182b08…`；SPEC.json `pocl-vortex commit 3d02254…` | **已匹配**（归档 SHA 级） | 二进制身份成立；source-commit 为间接（预编译归档 d0e3fed1，非本地从 3d02254 构建） |
| 10 | chipStar | `CHIPSTAR_VERSION "1.1.00"`（`chipstar/include/chipStarConfig.hh:30`）、HIP 7.2；归档 sha `77f35070…` | 课程快照：`chipstar.tar.bz2` 13,212,921 B、sha `77f35070…`（4 处）；SPEC.json `chipstar-vortex commit 3929f05…` | **已匹配**（归档 SHA 级） | 同上；版本号 1.1.00 课程侧未单列 |
| 11 | LLVM / clang | `clang version 20.1.8 (https://github.com/vortexgpgpu/llvm.git 4c836512a60c0b965bb298104e084cd0f07ca962)`（本轮实测） | 课程快照同 commit（3 处）、同版本 20.1.8；SPEC.json `llvm-vortex 4c836512…` | **已匹配** | 可复现 |
| 12 | RISC-V 工具链 | `riscv32-unknown-elf-gcc (g2ee5e430018-dirty) 12.2.0`（预编译包）；系统另有 `riscv64-unknown-elf-gcc 13.2.0` 未被本链路使用 | 课程快照记录 `riscv32-unknown-elf/12.2.0` 归档与逐文件 MATCH | **已匹配** | 12.2.0 侧一致；环境里同时存在 13.2.0 属干扰项，须在说明中固定"用 12.2.0" |
| 13 | OpenCL loader（ocl-icd） | `ocl-icd-libopencl1 2.3.2-1build1`，deb sha `6d98029b…`，解出 `libOpenCL.so.1.0.0` sha `4f604bad…`；**未安装**，用 `OCL_ICD_VENDORS` 指本轮 icd（T7 `status.json.env_resolution`、`env/ENV-CHECK.md` §2） | 课程快照明列 `ocl-icd-libopencl1 2.3.2-1build1 … 38,530 B … 6d98029b…` | **已匹配**（包身份）；**使用方式存在差异** | 不算版本偏离；但"只下载解包 + 重定向 ICD"未写进交付脚本/说明 → 异机复现必须重做（T7 `next_steps` 已列为待办） |
| 14 | Nano 模型 checkpoint | `ptq.npz` 15,483 B，`809472c0b65cab930dbf05254f23bf6dd4a13f3b6b6ee76f08e4c086a9446b74`（3 份副本实测同值，如 `6-源码引用/原始参考包/sources/build/student-mini/native-nano/876398ea…/ptq.npz`） | `8-本轮实验/Nano冻结问题双端验收-20261108/completion.json` 12 条记录 `checkpoint_sha256` 全为 809472c0… | **已匹配** | 模型身份可核 |
| 15 | 12 题 image SHA | 逐题 `NN/image/image.bin` 本轮全部重算：**12/12 与 completion.json `image_sha256` 一致**（q0=`8f27d85e…`） | completion.json 各题 `image_sha256` | **已匹配** | 输入冻结成立；T7 q0 的单题绑定可扩展到 12 题 |
| 16 | 81 步口径 | completion.json：`records=12`、`sum(target_steps)=81`、`total_compared_steps=81`（本轮重算相等） | 同文件自述 81；T8 PLAN.md 成功判据"合计 81 步" | **已匹配** | 口径自洽；但"81 步"是**生成步数**，不等于性能样本数 |
| 17 | rubric 对 RTLSIM 的要求 + `formal_eligible` | rubric 原句：`GPU 计分数据来自 RTLSIM，不用 SimX 墙钟、主机 CPU 速度或本机 GPU 替代。`；`rtlsim-optimization/status.json`：`formal_eligible: false`，`reason: "development RTL simulator; tool version differs from course lock; mapped physical/protocol qualification not yet established"` | 同 rubric；另有 `正确性、合同、物理或来源绑定失败的候选，其算子与 Nano 收益不计分。` | **存在差异**（理由第 1 条不成立，第 2 条成立） | 后端选型**符合** rubric（确为 RTLSIM）；但"资格"未建立 → 可用于开发验证，不能直接当计分证据 |

### 1.1 判读要点

- **"5.050 vs 5.040"不是偏离，是分工**：课程快照工具卡原文"CPU/加速器 5.040…；GPU 专用 5.050…不混用"，SPEC.json 里 5.040 的 `required_for` 写的是 `promotion-regression`。本地 `locked-verilator-5.040/status.json` 的 `version: Verilator 5.040 2025-08-30`、二进制 `491c95e1…/2b21379f…` 与提交记录一致，说明两套工具都在位、没有互相污染。
- `status.json` 的 `reason` 若原样提交给教师，会**自我否定一个本来合规的选择**；建议改述为"工具版本合规（5.050=GPU 口径），但产物来源绑定与物理/协议资格未建立"。
- `build.log` 的 37 行里没有任何 `Verilator 5.050` 字样，也没有 `--version` 记录；5.050 这个值在 `status.json` 里属**自述**。补证成本很低：重跑一次 `make … VERILATOR_PATH=<固定路径>` 并落 `verilator --version`+二进制 SHA 即可。
- 全部 12 题 image、checkpoint、Verilator/chipStar/pocl 归档、ocl-icd 包、Vortex commit 都能在本机复算并命中课程侧登记；**唯一没有外部锚点的是两个 RTLSIM 共享库**。

## 2 表二 · 交付缺件（交接文档 §7.4 四项）

| # | 缺件 | 本机现在有什么（路径 + SHA + 大小） | 应从哪里获取 | 预期 SHA | 影响哪个校验入口 |
|---:|---|---|---|---|---|
| 1 | `device_compat.o` | **存在**：`8-本轮实验/GPU同硬件全1000-20261108/replay-source-and-binary/device_compat.o`，1,176 B，`4a063537f0364b313d41353444d0bce5dbd63bb18e6940cd29f0da92d1afdee1`（本轮实测；全工作区共 23 个同名文件，仅此路径在封存清单内） | 本机完整交付副本 → 只读拷入克隆；或由 `sources/integration/vortex/device_compat.cc` 用 riscv32 12.2.0 重编（须与原编译参数一致才可能同 SHA） | `4a063537…`（`8-本轮实验/GPU同硬件全1000-20261108/evidence-sha256.json` 期望值，T3 `T3-supp-restore.log` 已比对一致） | `audit_delivery.py` → `report_evidence.verify_manifest()`；封存清单 1027 条中缺此 1 条即 `sealed evidence changed`（T3 `T3-audit.log`） |
| 2 | `6_final.spef.gz` | **存在**：`6-源码引用/原始参考包/physical/gpu/vortex_physical_top_q0/6_final.spef.gz`，73,728,085 B，`7980ad95721eee973e53aced54e6eec2cf7e626e0637e49040446b9fe629506f`（本轮实测，与 MANIFEST 一致） | 本机参考包副本；**不能**从 28b520b 取（>50 MiB 被上传规则剔除）；重新生成需 OpenROAD 提取，成本极高且未必同 SHA | `7980ad95…`（`6-源码引用/原始参考包/MANIFEST.sha256`） | `python reproduce.py verify-reference`（子进程 `verify_release.py`：同时报 `manifest mismatch` 与 `evidence file missing`）→ 影响"可复现性"证据链 |
| 3 | `sources/tools/gatesim/gatesim.cpp` | **存在**：`6-源码引用/原始参考包/sources/tools/gatesim/gatesim.cpp`，23,381 B，`40875f50d818024f22535672c8ec7f2e07d9ad37e5341f7efb09283b7d950b27`（本轮实测，与 MANIFEST 一致） | 本机参考包副本（目录级排除，需显式放行该子目录） | `40875f50…`（同 MANIFEST.sha256） | 同上 `verify-reference`（`manifest mismatch: sources/tools/gatesim/gatesim.cpp`） |
| 4 | `RouteB-复现验收冻结快照-20261114.zip` | **不存在**：`Test-Path` 工作区根 4 个候选位置全 MISSING；全工作区 `*.zip` 大于 100 MB 的文件 **0 个**（T3 亦在 C:/D: 深度≤3 扫描无结果） | 只能取 11-14 冻结归档原件（同一台机器外的留存介质），或按收据重新打包——重打包**不等于原件**，不能替代 `archive_sha256` 校验 | 924,387,948 B；SHA 仅见前缀 `4ac61d5a…`（`docs/routeb/Ubuntu26-交接.md:103` 记为"复现验收冻结快照"身份），**全长未记录** | **提交态** `audit_delivery.py`：`report_evidence.load_frozen_delivery()`（28b520b 版第 68 行 `archive = root /"RouteB-复现验收冻结快照-20261114.zip"`）；本机工作副本无此函数 → 本机 rc=0 不含该门 |
| 5 | （关联缺件，未在 §7.4 列出）`7-审计与验收/GPU全量复跑与冻结封包-20261114/`（`status.json`/`replay-seal.json`/`…-receipt.json`） | **不存在**（`Test-Path` MISSING）；同组的 `ZIP洁净目录GPU全量-20261114/` 存在，`ZIP洁净目录CPU全12题-20261114/`、`GPU洁净安装与平台输入迁移-v2-20261114/` 也 MISSING | 固定提交 28b520b 内有，本机缺失；应由提交态同步回来 | 以 28b520b 内文件为准，未逐个记 SHA | 提交态 `load_frozen_delivery()` 的入口判据（`status==REPLAY_AND_FROZEN_ZIP_VERIFIED`）与三条 `checks` 绑定 |

### 2.1 本机搜索说明（不是只看文档）

- 命令：`Get-ChildItem -Recurse -File -Filter '<name>'`（工作区全树）＋逐文件 `Get-FileHash -Algorithm SHA256`；结果见 `EVIDENCE.txt`。
- `6_final.spef.gz` 共 62 个（CPU 24 个 rom-bank、GPU q0–q3、student-mini 副本、历史目录），只有 `physical/gpu/vortex_physical_top_q0/` 那个是清单要求项；`student-mini-v1-cpu-gpu` 内有同名同大小副本可作二次校验。
- 结论：§7.4 的"干净克隆缺件"**不等于"本机缺件"**——第 1–3 项本机都有且哈希正确，缺的是"公开快照收录"。文档表述"干净克隆缺件"是准确的；若被读成"本机也没有"则不准确。

### 2.2 三条校验入口的现状

| 入口 | 在提交态（28b520b） | 在本机工作副本 |
|---|---|---|
| `python audit_delivery.py` | 缺 `device_compat.o` → rc=1；补 .o 后缺 ZIP → rc=1（T3 实测） | rc=0，`SELECTED_SEALED_EVIDENCE_PASS_WITH_OPEN_GATES`；但本机 `report_evidence.py` 17,511 B 无 `load_frozen_delivery`（提交版 19,858 B 有），`audit_delivery.py` 2,879 B vs 提交 2,938 B（md5 亦不同） |
| `python reproduce.py verify-reference` | 缺 spef + gatesim.cpp → rc=1（3 条 problems）；补两件后 rc=0、files 2571→2572 | rc=0（因两件都在本机） |
| 干净克隆可复现性 | **不可复现**（缺 4 件中至少 2 件必卡） | 不适用；本机 rc=0 是在"缺 ZIP 门 + 缺 3 个冻结目录"的本地状态上取得的，**不能代表提交态可复现** |

## 3 结论

### 3.1 定性：开发验证，不是可提交的计分证据

本轮（T7 q0 + T8 计划中的 12 题）在 RTLSIM 上的运行，**当前只能算开发验证（development validation）**。理由按证据强弱排列：

1. **仿真器自身声明不具备正式资格**：`9-GPU复现/rtlsim-optimization/status.json` 字段 `formal_eligible: false`，`reason` 明写 `"development RTL simulator; … mapped physical/protocol qualification not yet established"`；T7 `status.json` 在 `simulator_qualification.implication` 里也自认 `"development-time calibration only, not a scoring-grade RTLSIM per rubric"`，且顶层 `formal_score_eligible: false`。
2. **rubric 的门不止"用 RTLSIM"这一条**：原文 `GPU 计分数据来自 RTLSIM，不用 SimX 墙钟、主机 CPU 速度或本机 GPU 替代。`（后端要求，本轮**满足**）；但同段还有 `正确性、合同、物理或来源绑定失败的候选，其算子与 Nano 收益不计分。`（本轮**未满足**：原物理来源 32/50、两种 SRAM LVS 未过、布线后 setup −10.62 ns、功耗未完成）。
3. **来源绑定缺证**：两个 RTLSIM 共享库的 SHA 在课程/参考清单中 0 命中（§1 第 7–8 行）；构建路径 `/tmp/routeb-verilator` 已消失，`build.log` 指向 `C:\Users\Camellia\…`。即便版本正确，也还缺"这份 .so 就是 b8c5a24+5.050+该 config 的产物"的闭环。
4. **12 题尚未完成**：审计时 `7-审计与验收/T8-20261120/` 只有 `PLAN.md`（无 A/C 运行目录），q0 之外的 11 题没有本轮 RTLSIM 记录；且 `completion.json` 的 81 步是**生成步数**，不含 TTFT/decode/会话周期拆分（T7 `measurements.ttft/per_token/session` 全为 `null`）。
5. **性能口径无对照**：GPU 侧没有优化变体，也没有同锁定硬件 baseline/优化前后 TTFT、decode、session 周期（交接文档 §5 第 4 条、`status.json.next_steps` 第 1 条）。

### 3.2 只要补齐哪些事，就变成计分证据

| # | 要补的事 | 具体判据 | 现状 |
|---:|---|---|---|
| 1 | 12 题 RTLSIM 正确性收口 | 12/12 `exit=0`；每题 token 序列与 completion.json 逐项相同；合计 81 步；每题日志含 `PERF: instrs=…, cycles=…`；表内可点回原始日志 | q0 已过（6,689,926 cycles / 672,329 instrs），其余 11 题待 C 包 |
| 2 | 修正 `formal_eligible` 的理由表述 | 第 1 条改为"版本合规（5.050=GPU 口径）"，只保留第 2 条（物理/协议资格） | `status.json.reason` 现文与课程快照冲突（§1 第 1 行） |
| 3 | 给 RTLSIM 产物建"构建收据" | 记录：verilator `--version` + `verilator/verilator_bin` SHA（`fb2cc573…/40a25f22…`）、vortex commit b8c5a24、完整 config 宏、build.log、产物 SHA；或直接重编一次并落盘 | 现仅有自述 + 旧机路径的 build.log |
| 4 | 复现入口去魔改 | 把 `/tmp/routeb-verilator` 改成固定路径；`clang`/`ld.lld` 别名与 `OCL_ICD_VENDORS`/`pocl.icd` 重定位写进 `normalize_checkout.py` 或安装说明 | T7 靠交付外 symlink 与 shim 才跑通（`ENV-CHECK.md` §3） |
| 5 | 关物理/协议门 | 原物理 18 项匹配、两种 SRAM LVS、20×64 DRC 收尾、布线后 STA、逐 seed 功耗 | 全 HOLD（audit 六个开放门） |
| 6 | 性能对照 | 同锁定硬件 baseline vs 优化的 TTFT / 每 token / 整会话周期（P1/P2/P3 主指标） | 无 GPU 优化变体，Nano 交互收益 2 分无数据 |
| 7 | 干净克隆可复现 | 4 件缺件入包或显式声明排除并改校验；提交态 `audit_delivery.py` rc=0；ZIP/CRC/逐文件 SHA | 现状见 §2.2 |

## 4 边界与未验证

- 只读核对：未跑仿真、未改任何既有文件、未安装任何系统包；WSL 内仅执行 `--version`/`sha256sum`/`git rev-parse`/`sed`/`grep`。
- `/tmp/routeb-verilator` 已不存在，故"生成器=5.050"是**脚本推断**（`run_gpu_adapter_tb.py:5` 建 symlink + 第 2 行 SHA 一致），非直接证据。
- 冻结 ZIP 的完整 SHA 未记录（只有 `4ac61d5a…` 前缀）；若后续找回原件，须重新核定全长 SHA。
- **快照文件的证据等级**：`docs/routeb/课程要求快照.html` 是单文件混合页，同时含 rubric 原句与项目自述的工具/归档表（页面标题为 DeepSeek‑V3.2 推理到 SoC｜完整交互学习地图）。本报告引用 rubric 与工具卡文字作"课程要求"；引用其中 SHA 行时只作"与课程侧登记一致"的旁证，**不视为独立第三方背书**。若严格只认 rubric 文本，则 §1 第 1–2、9–13 行的判定应降级为"与本机冻结归档自洽，缺独立外部锚点"。
- 本机与固定提交 28b520b 的审计代码不同（md5/尺寸均不同），本报告不对"哪一版应作为提交基线"下判断，只陈述两者行为差异（§2.2）。
