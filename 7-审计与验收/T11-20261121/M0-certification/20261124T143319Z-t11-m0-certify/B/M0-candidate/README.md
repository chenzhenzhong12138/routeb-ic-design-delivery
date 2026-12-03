# M0 最小独立候选包（T11 M0-certification，B 包）

第一入口。读完这一页就能判断"这是什么、能复现什么、不能声称什么"。

## 1. 这是什么

M0 是把 CPU（Nano 固定模型）的**指令条数与访存流量**压下来的软件侧候选版本，硬件零改动。
本包只做一件事：**让没有参与过本项目的人，从本页出发，在 20 分钟内独立复现出 q09 的逐位一致结果**。

包内不含算法推理过程、不含历史实验、不含 WSL 镜像与编译器安装树。所有二进制都是**只读复制**的既有产物，
逐个用 SHA256 锁定，见 `manifest.json`。

| 项 | 值 |
|---|---|
| 候选身份 | M0 = `source/M0_combined_nano.c` SHA256 `c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0` |
| 父版（对照 A0 = V5） | `source/A0_V5_nano.c` SHA256 `1f8ade4e…3512` |
| 课程基线（C0） | `source/C0_baseline_combo_nano.c` SHA256 `b3ccf5cb…8225b` |
| 仿真器 | 归档 Vsim SHA256 `aab301bb…f224cf`（11,848,488 B），8 个 `modules/*.so` |
| 规模 | 12 道冻结题（q00–q11），固定模型、固定 ROM 入口 |
| 复现结论 | q09：A0 session 7,126,919 周期 / M0 6,306,442 周期，输出 digest 两者相同 |

## 2. 30 秒看懂结论

- **12 题逐题输出与父版逐位一致**（`results/per-question.csv` 中 `out_identical` 全 True，24 份 ROM 全部通过 imm+CRC 自校验）。
- **M0 相对父版 V5（A0）**：12 题 session 等权平均改善 **10.55%**（分母 = 每题自己的 A0 session），最差题 q08 9.01%。
- **M0 相对课程基线 C0**：目前只有 2 题有身份匹配记录（q02 12.56%、q06 9.57%），其余 10 题**是缺口，不是 0**。
- 两个比较**不得相加**，分母不同、对象不同；`X0 = 7,184,546` 只作旁注，不是任何题的分母。
- 这是**仿真层、固定模型、12 题**的结论；功耗/能耗未测（≠0），物理门未闭，**未正式晋升**。

## 3. 20 分钟复现一题（q09）

**必需**：WSL Ubuntu-24.04（包内 Vsim 是 Linux ELF）、`python3` ≥ 3.10（仅标准库）、`procps`（提供 `pgrep`）、包内 `bin/Vsim`。

**按需**：riscv64-unknown-elf-gcc **13.2.0**（用其 `riscv64-unknown-elf-nm` 读 `bios.elf` 符号表定位 session 范围）——
**跑任何一步 `tools/rom12.py` 都需要它，包括本页第 2 步重生 q09 自己的 ROM**（`tools/rom12.py` 第 26 行无条件调 nm）。
若你已有别处生成好的 `<题号>.init`，可跳过 `rom12.py`，用 `tools/run1.py` 的 `--rom <路径>`（该参数定义在第 30 行）直接指过去；本包不预置任何 ROM，所以这条只是退路，不是默认路径。
重新构建 bios 另需完整源树，不在 20 分钟路径里。

把包根记为 `$PKG`，运行目录记为 `$RUN`（全新目录，建前必须不存在）：

```bash
PKG=/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/M0-certification/20261124T143319Z-t11-m0-certify/B/M0-candidate
RUN=/mnt/d/RouteB-work/T11-M0-certification-20261124T143319Z-t11-m0-certify/repro/q09
mkdir -p "$RUN/rom/A0" "$RUN/rom/M0"
```

**第 1 步 · 校验身份（约 5 秒）**

```bash
cd "$PKG" && sha256sum bin/Vsim bin/M0/bios.bin bin/A0/bios.bin bin/C0/bios.bin \
  source/M0_combined_nano.c source/A0_V5_nano.c source/C0_baseline_combo_nano.c
# 期望：aab301bb… / 5aa7a54d… / 125210f5… / 026855f4… / c20ddd35… / 1f8ade4e… / b3ccf5cb…
```

**第 2 步 · 从归档题面重生 q09 的 ROM（各约 2 秒）**

```bash
cd "$PKG"
python3 tools/rom12.py --root "$PKG" --bid A0 --questions 09 --out "$RUN/rom/A0"
python3 tools/rom12.py --root "$PKG" --bid M0 --questions 09 --out "$RUN/rom/M0"
# 期望 init_sha256：A0 3b7c3f86…2215f，M0 002ade0c…26750（与 results/bind12.csv 的 q09 行逐位相同）
```

**第 3 步 · 串行跑 A0，再跑 M0（各约 25 秒）**

```bash
cd "$PKG"
python3 tools/run1.py --root "$PKG" --bid A0 --q 09 --out "$RUN/runs/A0/q09" --rom "$RUN/rom/A0/q09.init" --cap 180
python3 tools/run1.py --root "$PKG" --bid M0 --q 09 --out "$RUN/runs/M0/q09" --rom "$RUN/rom/M0/q09.init" --cap 180
```

`run1.py` 每次启动前自检 `pgrep -x -c Vsim` 必须为 0，起 `setsid` 并记录 PID，结束只 kill 自己那一个进程组，前后各留一份 `pgrep_*.txt`。
**同一时刻只允许一个 Vsim**；发现已有 Vsim 在跑，脚本直接退出（exit 2），不要强跑。

**第 4 步 · 对判据（逐位）**

| 判据 | 期望值 | 出现在 |
|---|---|---|
| 归一化 digest | `c66bd521e1df022495e362c47531f645fef881abad5f54cf77b62705a014318e`（A0 与 M0 相同） | `runs/<bid>/q09/console.norm.digest` |
| session 周期 | A0 `7,126,919` / M0 `6,306,442` | `runs/<bid>/q09/run.json` 的 `cpu.cycles` |
| 步数 / token | 5 步，token `92 16 15 8 4` | `run.json` 的 `tokens` |
| hidden / logits | 80 / 1,280（5×16 / 5×256） | `run.json` 的 `n_hidden`/`n_logits` |
| status | 0，且有 `STUDENT_NATIVE_CPU_COMPLETE` | `console.log` |

**必须用绝对路径传 `--root`**：`run1.py` 内部以 `<root>/tools/norm_console.py` 调用归一化脚本，
而子进程 cwd 在运行目录；传相对路径 `.` 会让归一化那一步找不到脚本（本包已实测到这一点，见 `repro/log.md`）。

## 4. 目录导航

```text
README.md                      ← 第一入口（本文件）
manifest.json                  ← 冻结清单：包内每个文件的相对路径 + SHA256 + 字节
source/                        ← 三份源码 + 两份 unified diff
  M0_combined_nano.c           M0（候选）
  A0_V5_nano.c                 A0 = V5（父版，回退目标）
  C0_baseline_combo_nano.c     课程基线
  M0_vs_A0.patch               V5 → M0 的逐行差异（闭合"父链 diff 未登记"）
  M0_vs_C0.patch               C0 → M0 的逐行差异
bin/                           ← 只读复制的固定产物（唯一仿真器）
  Vsim                         归档 Verilator 模型（11,848,488 B）
  modules/*.so                 8 个 Vsim 运行期模块
  M0/{bios.bin,bios.elf}       M0 的 ROM 映像与符号表
  A0/{bios.bin,bios.elf}       A0/V5
  C0/{bios.bin,bios.elf}       课程基线
  sim.v sim_config.js sim_header.h sim_init.cpp   归档仿真配置（原样复制，未改）
  sim_mem*.init sim_rom.init sim_sram.init        Vsim 运行期种子（归档 preflight 原样）
tools/                         ← 四个入口脚本（只改了路径，算法逻辑未动）
  rom12.py                     逐题重生 ROM（改 imm=prompt_tokens + 重算 CRC32 + 自校验）
  run1.py                      单题串行运行 + 归一化 + 出 digest
  norm_console.py              bit-exact-v1 归一化（原样复制，未改）
  build4.py                    重新构建 bios 的参考脚本（需完整源树，不随包）
images/q09/                    ← q09 的 5 份运行期内存映像（sim_mem_2.init 逐题不同）
results/                       ← 12 题结果副本 + 证据索引
  per-question.csv             12 题 C1 逐题结果
  results.json                 聚合结果
  bind12.csv                   24 份 ROM 绑定（每题每成员 ROM SHA）
  evidence-index.md            原始证据索引（每题每成员 run.json / console / digest，可核 SHA）
docs/
  relation-to-baselines.md     与 V5、与课程基线 C0 的关系和分母规则
  limits-and-rollback.md       限制、未完成项、V5 回退步骤
env/requirements.md            外部依赖（版本 / 身份 / 准备方式）
repro/log.md                   本次从本入口复现 q09 的真实命令、时间、PID、读取路径、结果
```

## 5. 边界（写死，不随结论放大）

1. **固定模型**：Nano 固定 ROM 的 12 道冻结题，模型权重与题面由归档 data 给定，不是任意输入。
2. **12 题，不是全量集**：结论只对这 12 题成立；换题必须重跑，不得外推。
3. **仿真层**：Vsim 行为级仿真（1 MHz 时钟模型），不是板测、不是物理实现。周期数可比，墙钟不可比。
4. **不分离算法与布局**：M0 的收益同时来自指令条数减少与静态站点布局（NOP 填充位置），本包**不提供消融**，
   因此"纯算法归因"不成立；要分离必须另做布局消融，本轮未做。
5. **功耗/能耗未测**（≠0）；面积/时序 Δ=0 由硬件身份证（零 RTL 改动）推出，不是实测。
6. **未正式晋升**：候选包验收 PASS ≠ 正式 PROMOTE；本轮不产正式收据、不改成果页。
7. 包内 `tools/build4.py` 需要完整源树（chain/ course/ src/），**不随包**；只重跑不重建是本包的设计前提。
8. **唯一硬编码数据源**：`tools/rom12.py` 的 `DEFAULT_ARCH` 指向归档题面 `8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703`（只读、不在包内，可用 `--arch` 覆盖）。
   这是包内脚本唯一的硬编码绝对路径；没有它无法重生其它题目的 ROM。

## 6. V5 回退一句话

把 `--bid M0` 换成 `--bid A0`（用 `bin/A0/bios.bin` + `source/A0_V5_nano.c`）就退回 V5；两条命令、无需重编译，详见 `docs/limits-and-rollback.md` §3。
