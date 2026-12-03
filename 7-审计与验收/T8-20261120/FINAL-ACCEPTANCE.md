# T8 · 最终独立验收报告（FINAL ACCEPTANCE）

- 验收员：T8 最终独立验收员（**非实现者**，未参与 A/B/C/D 任何一包）
- 时间：2026-11-20 21:42–21:57 (+08:00)
- 工作区：`D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付`（WSL Ubuntu-24.04 / 内核 6.18.58.1 / 用户 czz）
- 性质：**只读核对 + 一次现场 GPU 抽查**。本轮新建文件仅本文件与 `~/t8/out/FINAL-spotcheck/` 下的抽查产物；**未改动交付、未改动 T8 既有证据、未改动 T6/T7**。
- 本报告钉住的冻结快照：见 §1（若与此后文件不符，以 §1 的 SHA 为准）。

---

## 0. 总结论

**ACCEPT_WITH_NOTES**

一句话：12 道冻结题在 RTLSIM 上的 token、步数、合计周期与冻结期望**逐项吻合**（81 步 / 132,644,823 cycles / 13,302,241 instrs），现场抽查 q8 的 cycles 与 C 记录**逐位相同**（16,792,560）且与冻结 SimX 记录**明确不同**（16,813,588），后端确为 RTLSIM；但该整轮证据的性质仍是**开发验证**（`formal_eligible=false`、来源绑定与物理/协议门未闭合），**不可计分**，另有 7 条不影响数据本身的文档/流程缺陷（§4；其中 N6、N7 建议提交前修掉）。

> 判据说明：第一段 F1–F4、第二段 S1–S3 共 7 项全部 **PASS**；§4 的 7 条缺陷均落在「汇总文档的引用与措辞」层，不改变数据与后端判定。

| 段 | 项 | 结果 |
|---|---|---:|
| 一 | F1 12 条期望 vs run.log（抽 5 条含 q6/q9，实际全量 12 条） | **PASS** |
| 一 | F2 cycles 汇总重算 + bin/img SHA 与目录一致 | **PASS** |
| 一 | F3 B/AUDIT 结论被 FINAL-TABLE 正确引用（开发验证 vs 计分证据） | **PASS**（有漏引，见 §2.3） |
| 一 | F4 T6/T7 完整、未被本轮改动 | **PASS** |
| 二 | S1 现场跑 q8，exit=0、token 逐项相同 | **PASS** |
| 二 | S2 与 C/runs 同题 result.json 对比：token 逐项同、cycles 完全相同 | **PASS** |
| 二 | S3 lddebug 证明 `librtlsim.so`/`libvortex-rtlsim.so` 被装载、无 simx | **PASS** |

---

## 1. 被验收的冻结快照（SHA 钉住）

| 文件 | 字节 | SHA256 |
|---|---:|---|
| `FINAL-TABLE.md` | 4359 | `5b2616e749c051dcd1569630d5915af336f57cbfcf4c0d5448ef07de951e6917` |
| `B/AUDIT.md` | 20408 | `f3fdcd2bcca61d0f9194fb5a4c7bf75f70369cbe5dd5ea690e2047845f3a4cb8` |
| `A/run_question.py` = `C/run_question.py`（同一份字节） | 9235 | `5fc759588eaa12c27032a852871ca3d43ee96d053cbb9462905be67029c69e0d` |
| `C/runs/C-q08/result.json` | 811 | `efcb86796bbe9e75e29672cd4ff13c7c0c06390e64865ea5957a4509e83eb698` |
| `C/runs/C-q08/run.log` | 18483 | `49b0b3c4d72254788a05e480f124c5dc9c290414fe8224431968d11d6cc5b730` |
| `C/runs/C-q08/meta.txt` | 1868 | `c1bb17d727b58bcaaaa7484922272448fab43c9d7354f0d3724bf2526b344f9e` |
| `C/runs/C-q6/{result.json,run.log,meta.txt}` | — | `c770ae9a…041965` / `1ae75085…d711c9` / `03ced025…54242f` |
| `C/runs/C-q09/{result.json,run.log,meta.txt}` | — | `73f7fd2d…0e4c08` / `5e21cd53…0b22bdb` / `cde26a3f…65b91e2` |
| `9-GPU复现/rtlsim-optimization/librtlsim.so` | 2,138,824 | `81028debeff2b9cd2ec1158701f868c27b681cb682b65fc3e997fee38bdc0e8c` |
| `9-GPU复现/rtlsim-optimization/libvortex-rtlsim.so` | 107,528 | `83114d4ca894d95510bda45b1da3d872923f0fde534cc3f6c5eadf0b293a11cf` |
| `FINAL-REPORT.md`（父报告，非本次验收对象，仅交叉核对） | 5671 | 21:44 版；内容缺陷见 N6/N7 |
| `复盘.md`（同上） | 3822 | 21:43 版；其 16.4 min 见 N1 |
| 抽查产物清单 `~/t8/out/FINAL-spotcheck/SHA256SUMS.txt` | 21 条 | `c2b5a65aecc1aa924742d470e0219f0173f2d45cafa3acbf9b99c56afcf3897d` |

> 两个 `.so` 的 SHA 与 `FINAL-TABLE.md`「文件 SHA」表**逐字节一致**（本报告独立重算，非引用）。

---

## 2. 第一段 · 冻结清单与整轮一致性（只读，未跑仿真）

### 2.1 F1 — 期望值 vs 实测 run.log：**PASS**

期望值**独立**取自 `8-本轮实验/Nano冻结问题双端验收-20261108/completion.json` 的 `records[]`（`tokens`/`target_steps`），未使用 `result.json` 的自述字段做期望。

抽 5 条（含要求的 q6、q9）逐行核对 `run.log` 原文：

| 题 | run.log | 步序列 | token 序列 | 期望 steps | 判定 |
|---|---|---|---:|---:|---|
| q0 | `A/runs/A-q0/run.log` | 0,1,2,3 | 23,52,109,4 | 4 | 逐项相同 |
| q3 | `A/runs/A-q3/run.log` | 0–6 | 67,73,58,30,68,8,4 | 7 | 逐项相同 |
| **q6** | `C/runs/C-q6/run.log` | 0–10 | 67,69,84,97,90,56,71,51,82,8,4 | 11 | 逐项相同 |
| q8 | `C/runs/C-q08/run.log` | 0–10 | 67,69,84,97,90,56,71,51,82,8,4 | 11 | 逐项相同 |
| **q9** | `C/runs/C-q09/run.log` | 0,1,2,3,4 | 92,16,15,8,4 | 5 | 逐项相同 |

为排除抽样偶然，**对全部 12 题都做了同一比对**：12/12 `run.log` 的 `step=/token=` 序列与 `completion.json` 逐项相同，步数 4/4/4/7/7/7/11/11/11/5/5/5，合计 **81**。同时 `FINAL-TABLE.md` 12 行的「期望 tokens / 实测 tokens / 步数 / 目标周期 / 指令数 / 墙钟」六列与各题 `result.json` **0 行不一致**（墙钟容差 2 ms）。

### 2.2 F2 — cycles 汇总重算 + SHA 一致性：**PASS**

- 独立重算：`6,689,926 + 6,678,083 + 5,370,739 + 10,558,041 + 10,550,332 + 10,554,498 + 18,484,680 + 17,609,044 + 16,792,560 + 10,474,240 + 10,494,628 + 8,388,052` = **132,644,823** ✅（与 `FINAL-TABLE.md`/`C-REPORT.md` 一致）
- 指令数合计 **13,302,241** ✅、步数合计 **81** ✅、`completion.json` 自述 `total_compared_steps=81` ✅
- SHA 三方一致（12/12，全部 True，0 行例外）：`meta.txt 的 bin_sha256 == 磁盘 native_nano`、`meta.txt 的 img_sha256 == 磁盘 image.bin`、`img_sha256 == completion.json 的 image_sha256`、`result.json 的 bin/img SHA == meta.txt`。范围覆盖 `A/runs/A-q0`、`A/runs/A-q3` 与 `C/runs/C-q01…C-q11`、`C/runs/C-q6` 共 **12 个 run 目录**。
- 12 份 `run.log` **每份都含** `PERF: instrs=…, cycles=…`，12/12 `exit=0`、`timed_out=false`。

### 2.3 F3 — B/AUDIT 的结论是否被 FINAL-TABLE 正确引用：**PASS（带漏引）**

| AUDIT 结论 | 出处 | FINAL-TABLE 是否引用 | 判定 |
|---|---|---|---|
| `formal_eligible=false`，整轮属开发验证 | AUDIT §3.1-1、§1 行 17 | 判据行「正式计分资格 ❌ 见 `B/AUDIT.md`：`formal_eligible=false`」 | **正确引用**，两处一致 |
| 来源绑定未建立（两个 `.so` 无外部锚点） | AUDIT §1 行 7–8、§3.1-3 | 同上，写明「来源未绑定」 | **正确引用** |
| 物理/协议门 HOLD（原物理 32/50、SRAM LVS、−10.62 ns、功耗） | AUDIT §3.1-2、§3.2-5 | 同上，写明「物理/协议门 HOLD」 | **正确引用** |
| Verilator 5.050 = GPU 口径**合规**，`status.json` 的「版本偏离」理由**不成立** | AUDIT §0-1、§1 行 1–3、§1.1 | **完全未引用** | **漏引**（不矛盾，但把最有价值的一条纠偏结论丢了；建议在 FINAL-TABLE「判据」下补一行指向 AUDIT §1 行 1–3） |
| 「12 题尚未完成（审计时只有 PLAN.md）」 | AUDIT §3.1-4 | 未引用 | **时点性陈述**，已被本轮补齐；两处**不矛盾**，但 AUDIT 正文未回填，单独提交会显得滞后（备注 N3） |

**没有任何一处出现"FINAL-TABLE 把开发验证写成计分证据"或反向的情况** —— 两个文件在"能否计分"上口径一致且都指向 `false`。

### 2.4 F4 — T6/T7 完整且未被本轮改动：**PASS**

- `cd 7-审计与验收/T7-20261120 && grep -v '^#' MANIFEST.sha256 | sha256sum -c --quiet` → **rc=0，69/69 全部 OK**（无一行 FAILED）。
- T7 目录 72 个文件（含 4 个 `runs/q0-*`，其中 `q0-20261120T1802/` 保留 28 个 `lddebug.<pid>`），最新 mtime **18:15:30**；T6 目录 6 个文件，最新 mtime **16:19:04** —— 均早于 T8 开跑（21:20）。
- 反向扫描：`7-审计与验收/` 下 **T8 目录之外、21:19 之后被修改的文件 = 0 个**，本轮没有侧漏改动。
- **注意**：T6 目录**没有** `MANIFEST.sha256`（只有 6 个文件），其"完整性"只能由"文件在位 + mtime 早于本轮"支撑，无哈希自证（备注 N5）。

---

## 3. 第二段 · 现场抽查（真跑了一次 GPU RTLSIM）

### 3.1 S1 — 抽取与执行：**PASS**

- **题号：q8「现在冷不冷？」**（非 q0，11 步，weather 域）
- 跑前检查：`ps -eo comm | grep -c native_nano` → **0**，`nvidia-smi` 利用率 **0%**；抽查期间没有并行跑别的题，全程**只有一个** `native_nano`（由 lddebug 反证：15 个 lddebug 里仅 pid 654 装载了 rtlsim 库）。
- 命令（与 C 包同一入口 `~/t8/run_question.py`，即 `C/run_question.py` 的同字节副本 `5fc75958…c69e0d`）：

```bash
mkdir -p ~/t8/out/FINAL-spotcheck
cd ~/t8 && LD_DEBUG=libs LD_DEBUG_OUTPUT=~/t8/out/FINAL-spotcheck/lddebug \
  python3 run_question.py --qidx 08 --out ~/t8/out/FINAL-spotcheck/q08 --timeout 1800
```

- 起止：**21:46:45 → 21:48:45 (+08:00)**，墙钟 **119.194 s**（脚本内 `wall_ms=119194`；`result.json.wall_s=119.124`；C 记录 120.589 s）
- 结果：`exit=0`、`timed_out=false`、`tokens=[67,69,84,97,90,56,71,51,82,8,4]`、`steps=11`、**`cycles=16,792,560`**、`instrs=1,681,833`、`ipc=0.100`

### 3.2 S2 — 与 C/runs 同题对比：**PASS（cycles 完全相同）**

| 项 | 现场抽查 | `C/runs/C-q08/result.json` | 判定 |
|---|---|---|---|
| tokens | 67,69,84,97,90,56,71,51,82,8,4 | 同 | **逐项相同** |
| steps | 11 | 11 | 相同 |
| **cycles** | **16,792,560** | **16,792,560** | **完全相同（逐位）** |
| instrs | 1,681,833 | 1,681,833 | 相同 |
| exit / timed_out | 0 / false | 0 / false | 相同 |
| bin_sha256 | `19d49436…bf6718` | 同 | 相同 |
| img_sha256 | `69ec3370…67aba2` | 同 | 相同 |
| chipStar 缓存 | **命中** | **未命中** | 不同（见 N4） |
| 墙钟 | 119.124 s | 120.589 s | −1.2%（缓存命中） |

- 11 行 `STUDENT_NATIVE_TOKEN`（每行 16 hidden + 256 logits 的十六进制，行宽 1410 B）：**现场 == C-q08 == 冻结 `08/gpu-console.log`，三者逐字节相同**。这也顺带复核了全量口径：12 题 81 行、16 hidden/行、256 logits/行 → **1,296 hidden / 20,736 logits**，与 `FINAL-TABLE.md` 判据行数字一致。
- **确定性**：同一二进制、同一镜像、**不同缓存状态**、不同执行者、不同时刻两次运行，cycles 与 instrs **逐位相同** → C 包"C 记录"不是一次性巧合。

**后端确实是 RTLSIM、不是 SimX 复读**（决定性对照，独立于环境变量）：

| 题 | 冻结 SimX `PERF: cycles` | 本轮 RTLSIM `cycles` | 差 |
|---|---:|---:|---:|
| q8（现场+记录） | 16,813,588 | **16,792,560** | −21,028（−0.1251%） |
| q0 | 6,688,203 | 6,689,926 | +1,723（+0.0258%） |
| 12 题整体 | — | — | **12/12 全部不同**，偏差 0.0112%(q2)–0.1251%(q8)，instrs 12/12 相同 |

即：指令序列完全一致（同一程序、同一输入），**周期模型不同**（SimX 功能级 vs RTLSIM 周期级）。若为 SimX 复读，cycles 必然等于 16,813,588。

### 3.3 S3 — lddebug 装载器轨迹：**PASS**

- 目录内 15 个 `lddebug.<pid>`（pid 653 为 python 自身；654 为 `native_nano`；669–674、686–692 为 chipStar 编译期子进程，仅装载 2–22 个库，**均无 rtlsim**）。
- `lddebug.654` 原文（行号即文件行号）：

```
1109:  654:  calling init: /mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/rtlsim-optimization/librtlsim.so
1112:  654:  calling init: /mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/rtlsim-optimization/libvortex-rtlsim.so
 103:  654:  calling init: /mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/chipstar/lib/libCHIP.so
```

- **pid 654 即 `native_nano` 的闭环证明**：同一次运行的 `run.log` 每一行都带 `CHIP info [TID 654]`（如 `CHIP_PLATFORM=0`、`Loaded from cache, kernel compilation took 3.15395 seconds`、`PERF: instrs=…`），TID 与 lddebug pid 同一。
- **无 SimX**：对 15 个 lddebug 全文 `grep -i simx` → **命中 0 次**；被装载的是 `librtlsim.so`(81028deb…) 与 `libvortex-rtlsim.so`(83114d4c…)，与 §1 的 SHA 同一文件。
- 另：现场 `run.log` 出现 `[VXDRV] Warning: CP has not retired a command in 10s`（C-q08 记录里同样出现），属 RTLSIM 单次长 kernel 的正常告警（`VORTEX_CP_POLL_TIMEOUT_S=1800` 未触发中止），非失败。

### 3.4 S4 — 抽查产物留存（路径 + SHA）

全部在 `~/t8/out/FINAL-spotcheck/`（WSL 内），清单见 `SHA256SUMS.txt`（21 条，`c2b5a65a…cf3897d`）：

| 文件 | 字节 | SHA256 |
|---|---:|---|
| `q08/meta.txt` | 1868 | `762834838ff7d1ea2c78c7b43543848f889492b9e8392185ad1933dec7e12c59` |
| `q08/run.log` | 18384 | `3e23c423c65f477aecc2906776a3c77855babab7ef1d4c746b729344e1aa4ff6` |
| `q08/result.json` | 811 | `1ce80ef3b3e6beed15d27c9676841a8eb7cc5fbdd51a0d71b1fc12e214525b6b` |
| `q08/timings.json` | 19857 | `15a85fe526498dd03dc4f9284d7bd4db4b0cef70541559e4792c018958c6013f` |
| `q08/ramulator.stats.log` | 2029 | `bab4fbae417ef4a07585e61f84f6179b8c74699336514a00ff9c782791baed51` |
| `lddebug.654`（native_nano） | 207786 | `55286e7bd91ade180c36bff7b6750abe2a88ab77f6a1a4452d519b2422cb9000` |
| `lddebug.653 / 669 / 670 / 671 / 672 / 673 / 674` | 3767…251037 | 见 `SHA256SUMS.txt` |
| `lddebug.686…692` | 9182…57402 | 见 `SHA256SUMS.txt` |
| `python-lddebug-stderr.txt` | 0 | `e3b0c442…b855`（python 自身无 libs 级 stderr，正常） |

---

## 4. 备注（N1–N7，均不改判；N6/N7 建议提交前修掉）

- **N1｜冻结物在验收窗口内仍在变动**：我 **21:43 首读** `FINAL-TABLE.md` 时为 4350 B，合计行写「墙钟合计**约 16.4 min**」——与 12 行墙钟求和 **968.277 s = 16.14 min** 不符；**21:44:15** 该文件被改写为 4359 B「**968.3 s ≈ 16.1 min**」（现 SHA `5b2616e7…`）。数值已自愈，但说明"冻结表"在验收开始后仍被编辑；**验收口径以 §1 的 SHA 为准**，后续应"先冻结哈希、再开始验收"。
- **N2｜前瞻性引用**：`FINAL-TABLE.md` 判据行把「最终验收现场 LD_DEBUG 抽查」列为 RTLSIM 的**已有证据**，而该句在抽查发生前就已存在于文件中。本次验收已把它兑现（§3.3），但写法属"先写结论后补证据"；建议改为"见 FINAL-ACCEPTANCE.md §3.3"。
- **N3｜AUDIT 时点性陈述未回填**：`B/AUDIT.md` §3.1-4「12 题尚未完成」与 §3.2 行 1「其余 11 题待 C 包」在审计当时正确，现已过时；`FINAL-TABLE.md` 未引用该条，故**两处不矛盾**，但单独提交 AUDIT 会显得滞后。
- **N4｜缓存不影响 cycles 现在有直接对照**：q8 抽查 **命中** 缓存（C 记录 **未命中**），cycles 仍 16,792,560 逐位相同；`C-REPORT.md` §4 此前只有 q0 的"两次都 6,689,926"作为同题两跑对照，本条可把该论断从 1 题扩到 2 题。另：命中时 chipStar 仍执行 `clProgramBuild`（3.15 s）后从缓存装载，故"命中"省的是模块编译而非构建调用。
- **N5｜T6 无哈希清单**：`7-审计与验收/T6-20261120/` 无 `MANIFEST.sha256`，只有 6 个 `P0-*` 文件；本轮只核到"在位 + mtime（16:18–16:19）早于 T8 + 全树无侧漏改动"，无逐文件哈希自证。
- **N6｜FINAL-TABLE 的 12 条「原始日志」链接全部指错**：按 Markdown 相对路径解析（相对 `FINAL-TABLE.md` 所在目录），12/12 目标不存在——因为路径是按 **`C/` 的位置**写的（`runs/C-q01/run.log`、`../A/runs/A-q0/run.log`），而该文件在 **T8 根目录**。实测 `links=12, broken=12`；对照 `C/C-TABLE.md` 同样 12 条链接 **0 条 broken**（它本来就在 `C/` 下）。修法：`../A/…`→`A/…`，`runs/C-…`→`C/runs/C-…`。**这是呈现缺陷**：数据已在 §2.1/§2.2 独立复核通过；C 包「表内逐行可点回原始日志」的判据在 `C-TABLE.md` 成立、在 `FINAL-TABLE.md` 不成立。
- **N7｜FINAL-REPORT.md 引用了两个不存在的东西**（截至 21:53 快照）：§4 称「本目录 `MANIFEST.sha256` 覆盖全部轮次文件（除自身与验收文件）」——**T8 根目录下没有 `MANIFEST.sha256`**（全树 `find` 0 命中）；§2 表格引用 `C/C-ACCEPTANCE.md`——**该文件不存在**（只有 `A/A-ACCEPTANCE.md`）。二选一：冻结前生成 T8 的 `MANIFEST.sha256` 并补 `C-ACCEPTANCE.md`，或改写这两句。若按原文提交，评审按图索骥会扑空，属可信度损失（不影响 A–D 的原始证据）。

---

## 5. 仍未证明 / 不可外推（与判据同等重要）

1. **不能外推到"优化前后对照"**：本轮只跑 baseline，没有优化变体二进制，也没有同锁定硬件的 baseline/优化成对数据。12 题给的是**基线绝对值**（cycles/instrs），只能作分母，不能作加速比。（`C-REPORT.md` §5-3、`D-METHOD.md` §5）
2. **TTFT / 逐 token 间隔不可得**：生成是**一次 kernel launch**（`native_nano.cu` 一次 `<<<1,1>>>` → `cudaDeviceSynchronize()` → 整块回读 → `for` 循环打印），host 端在首个 token 出现前无可观测事件；`result.json.ttft_wall_s` 只是"整段结束时刻"。要拿 TTFT 必须在 kernel 内按步读 cycle 计数器并重编冻结二进制（`D-METHOD.md` §6），本轮做不到。
3. **不能计分**：`formal_eligible=false`（`rtlsim-optimization/status.json`），来源绑定（两个 `.so` 在课程清单 0 命中、构建路径 `/tmp/routeb-verilator` 已消失）与物理/协议门（原物理 32/50、SRAM LVS、−10.62 ns、功耗）均未闭合；且 rubric 明确"物理或来源绑定失败的候选，其算子与 Nano 收益不计分"。本轮的自证结论只到"后端合规、正确性成立"。
4. **只证了"输出等价"，没证"周期等价"**：81 行 hidden/logits 与已验收 SimX 记录逐字节相同，说明 RTLSIM 的**数值**与功能级模型一致；这不等于 RTLSIM 与 RTL 逐周期等价（仍需波形级对照）。
5. **抽查覆盖 1/12**：现场只抽了 q8（+ 记录侧全量静态复核 12/12）。抽查证明的是"该入口 + 该环境可重复出同一 cycles"，不证明其余 11 题在**新目录、新进程**下重跑也逐位一致（虽然 C 包本身已是独立的一次运行，且 q0 有 T7/T8 两次一致作旁证）。
6. **墙钟不可作性能口径**：`wall_s` 含进程启动/ICD 初始化/编译缓存/主机等待（D 的线性拟合 `wall ≈ 6.78 + cycles/149,560`，残差 4.2%），rubric 禁止用墙钟或主机速度替代目标性能。

---

## 6. 复算方式（可重放，全部只读）

1. 期望值比对 / cycles 汇总 / SHA 三方一致：遍历 `7-审计与验收/T8-20261120/**/result.json` 定位 12 个 run 目录，与 `completion.json records[]` 及 `8-本轮实验/Nano冻结问题GPU目标-20261108/<NN>/` 下的实体文件逐一比对（本报告全部数字由该脚本产出）。
2. hidden/logits 逐字节：取各 `run.log` 中 `startswith("STUDENT_NATIVE_TOKEN")` 的行，与 `8-本轮实验/Nano冻结问题双端验收-20261108/<NN>/gpu-console.log` 同名行逐行 `==`（**未**运行 `C/compare-lines.py`，因其会覆写 `C/lines-diff.json`，违反只读边界）。
3. 抽查：§3.1 的命令；产物已按 `SHA256SUMS.txt` 固定，可用 `cd ~/t8/out/FINAL-spotcheck && sha256sum -c SHA256SUMS.txt` 复核。
