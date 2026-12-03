# T8 · 任务包 B / D 独立验收（BD-ACCEPTANCE）

- 验收对象：`7-审计与验收/T8-20261120/B/`（[AUDIT.md](B/AUDIT.md)、[EVIDENCE.txt](B/EVIDENCE.txt)）与 `D/`（[D-METHOD.md](D/D-METHOD.md)、`q0-timings.json`、`q3-timings.json`）
- 验收日期：2026-11-20 21:49–22:12（+08:00）｜验收员角色：只读/分析，非实现者
- 本机：WSL Ubuntu-24.04（`D:\` = `/mnt/d/`），工作区 `D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付`
- **本轮只新建本文件**；未修改任何既有文件；未启动任何 `native_nano` / 仿真 / `audit_delivery.py` / `reproduce.py` 进程（后者会写运行目录）。所有复算用 `sha256sum`、`git`、`--version`、`grep/sed` 与临时 Python 脚本（脚本写在 `%TEMP%`，不在交付树内）。
- 复算数据源：`A/runs/A-q0|A-q3/result.json`、`C/runs/*/result.json`、`8-本轮实验/Nano冻结问题双端验收-20261108/completion.json`、`9-GPU复现/rtlsim-optimization/`、`docs/routeb/课程要求快照.html`、`/home/czz/work/ic-routeb`（28b520b 克隆）。

---

## 0. 结论

| 包 | 结论 | 一句话 |
|---|---|---|
| **B** | **ACCEPT_WITH_NOTES** | 6 条断言全部复核通过、结论方向正确且保守；但有一处**事实性错误**（build.log 里其实有 `Verilator 5.050`）、一处**口径夸大**（把项目自建页称作"课程要求"）、以及 §3 已过时（C 包已跑完 12/12）。 |
| **D** | **ACCEPT_WITH_NOTES** | 四条断言全部复核通过，两条拟合被**逐位复现**（系数与残差完全一致）；但有 4 处数值/表述偏差，且**漏报**了 `result.json` 仍把伪影当 `ttft_wall_s` 外发这一实际风险。 |

两个包的**主结论我均同意**（B：开发验证、不可计分；D：TTFT/逐 token 不可得、下一轮在 kernel 内按步取 cycle），差异只在论证与数字的严谨度，见 §2.3、§4.3。

---

## 1. B 包 · 逐条断言复核

复核方法：逐项独立执行命令，不引用 B 自己的数字（除对照外）。"原文"均指我本次从文件读到的字节。

### 1.1 断言 1 — GPU RTLSIM 要求 Verilator 5.050（非 5.040），故 status.json 理由不成立

**判定：PASS（带口径注记）**

| 复核项 | 我实测/读到的原文 | 结论 |
|---|---|---|
| 本机 GPU Verilator 版本 | `9-GPU复现/tools/verilator/bin/verilator --version` → `Verilator 5.050 2026-07-01 rev v5.050` | 一致 |
| 启动器 / 二进制 SHA | `fb2cc573b1055cf096c90e1efc9966fe56bdb4b265c83590cf2a49f7a0defcdf`、`40a25f2221a514b53ccf4f1ca459f3b9f3060cb0bafd1d8b8f41016664c90586` | 与快照逐字符相同（快照中各 2 处命中） |
| 快照是否区分 A/B | 原文：`CPU/加速器 5.040（已核对 commit 51cdf52…）；GPU 专用 5.050。见下方按用途实测表，不混用`；`A 不要求 Vortex，B 使用独立 Verilator 5.050` | 成立 |
| 快照工具表行 | `GPU RTLSIM / source export` · `Verilator 5.050 2026-07-01 rev v5.050` · `verilator fb2cc573…` · `verilator_bin 40a25f22…` | 成立 |
| SPEC 侧 5.040 的用途 | `{"name":"verilator","commit":"51cdf52d…","version":"v5.040","required_for":"promotion-regression"}` | 成立：5.040 是 CPU/晋升回归口径 |
| status.json 原文 | `"formal_eligible": false, "reason": "development RTL simulator; tool version differs from course lock; mapped physical/protocol qualification not yet established"` | 第 1 条与上述口径冲突 |

**注记（B 未说明的部分）**：该 HTML 是**项目自建的汇总页**（34,616,240 字符，标题 `DeepSeek‑V3.2 推理到 SoC｜完整交互学习地图`），全文 `"课程要求"` **0 次命中**；rubric 原句（`GPU 计分数据来自 RTLSIM…`、`正确性、合同、物理或来源绑定失败的候选…`）与工具卡都嵌在项目导出的 JSON 里，工作区无 rubric 的 docx 独立副本。因此严格说：`GPU=5.050` 是**项目记录的课程口径**，不是第三方独立文件；且该页自己写着 `源码 commit / 精确下载归档尚未闭合；不可仅凭版本名替换`。B 在 §4 已披露这点，但 §0/§1 的标题句没有带上限定语。

### 1.2 断言 2 — Vortex commit = b8c5a243…

**判定：PASS**。`git -C 9-GPU复现/vortex rev-parse HEAD` = `b8c5a24336026d9d029a67197160eee6b017f262`，提交时间 `2026-09-30 02:22:25 -0700`；`VERSION` 为 `VORTEX_VERSION=3.0`、`TOOLCHAIN_REV=v3.0.1`；快照中该 commit 6 处命中，SPEC.json `vortex.commit` 同值。

### 1.3 断言 3 — pocl / chipStar / llvm / riscv32 / ocl-icd 与快照/SPEC 一致

**判定：PASS（一处措辞需收敛）**

| 项 | 我实测 | 快照/SPEC |
|---|---|---|
| pocl 归档 | `07182b08f49f678de40f30d9969e8a8bfda6ad9ba9a639a9f8c4a9ac4dc19061`（4,259,368 B） | 快照同值；SPEC 只有 commit `3d02254…` |
| chipStar 归档 | `77f35070a3982ef1ce584d8283ffd3cb38c155572a02863f7e636759e8e6d05d`（13,212,921 B） | 快照同值（4 处）；SPEC commit `3929f05…` |
| llvm | `clang version 20.1.8 (…/vortexgpgpu/llvm.git 4c836512a60c0b965bb298104e084cd0f07ca962)` | 快照 3 处同 commit |
| riscv32 | `riscv32-unknown-elf-gcc (g2ee5e430018-dirty) 12.2.0` | 快照 12.2.0 |
| ocl-icd | deb `6d98029b06335bc23166834719ac5e697bcb4a136b40eebc263dfe481e05839b` | 快照同值（2 处） |
| libpocl | `c9cbeaf7c92ab72757315d94d70f3217fc471439ff856e3b664167c6eea59814` | 快照 2 处同值 |

**措辞问题**：SPEC.json **不含任何归档 SHA**（只有 commit/版本/用途），所以"与课程快照/SPEC 一致"实际是"归档 SHA 与快照一致、commit 与 SPEC 一致"，不能读成"SPEC 也记了这些 SHA"。

### 1.4 断言 4 — 两个 RTLSIM 库快照 0 命中、构建器路径已不存在

**判定：PASS**

- `librtlsim.so` 2,138,824 B `81028debeff2b9cd2ec1158701f868c27b681cb682b65fc3e997fee38bdc0e8c`；`libvortex-rtlsim.so` 107,528 B `83114d4ca894d95510bda45b1da3d872923f0fde534cc3f6c5eadf0b293a11cf`；两串在 34.6 M 字符快照中 `count=0`（实测，非引用自带数字）。
- `ls -ld /tmp/routeb-verilator` → `No such file or directory`。
- 补充：`build.log:4` 的命令行与 `build.log:6` 起的 `-I/tmp/routeb-verilator/share/verilator/include` **直接**记录了该路径，因此"构建走 5.050"不是只能靠 `run_gpu_adapter_tb.py:5` 的 symlink 推断——这一点 B 说得比证据更弱（见 §1.7 第 3 条）。

### 1.5 断言 5 — 四个"干净克隆缺件"里 3 个本机存在且 SHA 合清单

**判定：PASS**

| 缺件 | 实测大小 | 实测 SHA-256 | 期望来源 |
|---|---:|---|---|
| `device_compat.o` | 1,176 | `4a063537f0364b313d41353444d0bce5dbd63bb18e6940cd29f0da92d1afdee1` | `8-本轮实验/GPU同硬件全1000-20261108/evidence-sha256.json:1005` 同值 |
| `6_final.spef.gz` | 73,728,085 | `7980ad95721eee973e53aced54e6eec2cf7e626e0637e49040446b9fe629506f` | `6-源码引用/原始参考包/MANIFEST.sha256:473` 同值 |
| `gatesim.cpp` | 23,381 | `40875f50d818024f22535672c8ec7f2e07d9ad37e5341f7efb09283b7d950b27` | 同 MANIFEST:3373 同值 |
| 冻结 ZIP | 不存在 | — | 工作区 `find -name '*.zip' -size +100M` 返回 **0 行**（全树，不限根目录） |

924,387,948 B 与 `4ac61d5a…` 前缀只能追溯到 `docs/routeb/Ubuntu26-交接.md`（"复现验收冻结快照 `4ac61d5a…`"），本机无实体可核，B 的表述（"全长未记录"）准确。

### 1.6 断言 6 — 本机 report_evidence.py 无 load_frozen_delivery，提交版有

**判定：PASS（并补强了机制）**

| 项 | 本机工作副本 | 28b520b 克隆（`/home/czz/work/ic-routeb`） |
|---|---|---|
| `7-审计与验收/report_evidence.py` | 17,511 B，md5 `74b86b2f2f8070cb6f8af9ce124b7f25`，`grep -c frozen` = **0** | 19,858 B，md5 `0ec4a5c7492f16ac8080b75f4b66899e`；`def load_frozen_delivery` 在 **59 行**，`archive = root / "RouteB-复现验收冻结快照-20261114.zip"` 在 **68 行** |
| `audit_delivery.py` | 2,879 B，md5 `030cfce1…` | 2,938 B，md5 `cef8e66f…` |
| 调用链 | 无 | `report_evidence.py:125`、`verify_report_outputs.py:56` 调用；缺 ZIP 时 `read_snapshot(receipt)` 直接抛 `FileNotFoundError` |

独立佐证：`7-审计与验收/复现入口-20261120/T3-supp-restore.log` 记录补回 `.o` 后重跑提交态审计 → `FileNotFoundError: …/RouteB-复现验收冻结快照-20261114.zip`、`AUDIT_RC_AFTER_RESTORE=1`。**该门在提交态确实生效**，本机 rc=0 不含此门，B 的核心论断成立。

### 1.7 B 的错误 / 夸大 / 缺证据

1. **【事实性错误·需改】build.log 里其实有 `Verilator 5.050`。** AUDIT §1.1 写"build.log 的 37 行里没有任何 `Verilator 5.050` 字样，也没有 `--version` 记录；5.050 这个值在 status.json 里属自述"。实测 `sed -n '32p'` 为：

   `- V e r i l a t i o n   R e p o r t: Verilator 5.050 2026-07-01 rev v5.050`

   （`grep -c "5.050"` = 1，`grep -c Verilator` = 3；文件 mtime `2026-11-19 14:14:13`，与 `librtlsim.so` 同秒）。因此**版本号并不是"只有 status.json 自述"**：build.log 自带 Verilator 打印的版本横幅，能佐证"这次构建用的就是 5.050"。真正缺的是"哪一份二进制"（log 无 `verilator --version` 输出、无二进制 SHA），所以 B 的行 3 结论（缺二进制绑定）仍成立，但**理由要改写**。连带 `§3.2 第 3 条`"现仅有自述 + 旧机路径的 build.log"也应改为"build.log 有版本横幅与编译宏，缺二进制 SHA 与主机身份"。
2. **【夸大·需收敛】"课程快照要求 5.050"**：该页是项目自建页，正文无"课程要求"字样，rubric 与工具卡都在项目 JSON 内；"5.050 为 GPU 口径"是项目自述的锁定，缺独立外部锚点。B 在 §4 已自我限定，但 §0/§1 的断言句应带同一限定，否则读者会以为有第三方文件背书。
3. **【说得比证据弱】"生成器=5.050 只是脚本推断"**：build.log 第 4/6 行直接写了 `/tmp/routeb-verilator/bin/verilator` 与 `-I/tmp/routeb-verilator/share/verilator/include`，第 32 行给出 5.050 横幅。这已是"该次构建的命令行级证据"，只是不能证明 `/tmp/routeb-verilator` 指向的就是今天 `tools/verilator`（symlink 已消失）。
4. **【过时】§3.1(4) 与 §3.2(1)**：B 审计时 `T8-20261120/` 只有 `PLAN.md`，故写"其余 11 题待 C 包"。现在 C 已 12/12、81 步、总周期 132,644,823（我逐条相加核对：`FINAL-TABLE` 12 行求和 = 132,644,823，墙钟合计 968.277 s）。该条不影响 B 的计分结论，但作为"当前状态描述"已失效。
5. **【漏了最强锚点】** 冻结产物 `completion.json` 自身写着 `"gpu_backend": "Vortex SimX"`、`"gpu_performance_eligible": false`、`"physical_signoff": false`、`status: FROZEN_NANO_DUAL_TARGET_12_PASS`。这是**课程冻结物**里的明文否定，比 status.json 的自述和 rubric 解读都硬；B 通篇未引用。
6. **【可追溯性】** EVIDENCE.txt E7 只写"clone(local WSL)"，未给路径（实际在 `/home/czz/work/ic-routeb`，HEAD `28b520b37230624a37346721e19bd11ae398d977`）；下一位复核者无法定位。
7. **【越界发现，供另立条目】** 本机 5.040 的 `verilator_bin` = `2b21379f…`（17,892,800 B），而快照 CPU/加速器行记的是 `verilator_bin … 8b14fd2d01a0a45735938fdd0e361e6511063d77a68bf6009d9625256e17dbb7`（同为 17.06 MiB）。两者 launcher `491c95e1…` 相同、`verilator_bin` 不同。B 用"两套工具都在位、没有互相污染"带过，但**本机 5.040 与快照记录的 5.040 二进制并不逐字节相同**（本机 status.json 记的是自己的 `2b21379f`）。这不影响 GPU 结论，但若日后以"课程锁定 5.040"宣称 CPU 结果，需要先解释这条差异。

### 1.8 B 的计分资格结论：我同意结论，不完全同意权重

**同意**：T8（q0 + 12 题）属于**开发验证（development validation）**，不是可提交的计分性能证据。理由按证据强度重排：

1. **冻结产物已明文否定**：`completion.json` 中 `gpu_backend="Vortex SimX"`（性能基线是 SimX 记录）、`gpu_performance_eligible=false`、`physical_signoff=false`。
2. **rubric 需要"优化前/后对照"**：P1/P2/P3 主指标按"提升不足 2% 得 0、2%–10% 得 1、≥10% 得 2"计；本轮只有 baseline（12 题同一二进制），**没有任何优化变体**，收益项结构上无法得分。
3. **物理/协议门 HOLD**：rubric 明写"正确性、合同、物理或来源绑定失败的候选，其算子与 Nano 收益不计分"；`status.json` 的 `formal_eligible=false` 亦为自认。
4. **RTLSIM 产物无外部身份**（B 的主张）：两个 `.so` 在教学材料中 0 命中，且构建发生在 `C:\Users\Camellia\…` 另一台机的 `/tmp/routeb-verilator` 上，事后无法把"这份 .so"钉到 `b8c5a24 + 5.050 + 该 config`。

**不完全同意的地方**：

- B 把第 4 条当**首要理由**（§0 第 2 点、§3.1 第 3 条）。但"某页里 0 命中"是**缺席证据**，且那页是项目自建页；它不能证明 `.so` 不是由该 commit/该 Verilator 编出，只能证明"没有登记"。**决定性的是 1–3 条**，第 4 条应降级为"补充风险/待补收据"。
- B 的"本轮不可计分"**范围应缩小**：不可计的是 **GPU Nano 性能收益与正式晋升**；12/12 逐字节复现（token/hidden/logits）与"用 RTLSIM 而非 SimX 墙钟"本身仍可支撑**正确性/合规/理解**类得分。B 的 §3.1 标题"不是可提交的计分证据"容易被读成"本轮全部无效"，建议改为"本轮不构成 GPU 性能收益证据"。
- 我不同意"补齐构建收据就能变成计分证据"（B §3.2 的口径暗示这一点）：**即使 `.so` 来源完全绑定，没有"基线 vs 优化"的同题同二进制对照，收益仍是 0 分**。B 的 §3.2 第 6 条确实列了性能对照，但 §3.1 的排序会让人误以为"绑定"是主要瓶颈。

---

## 2. D 包 · 逐条断言复核

### 2.1 断言 1 — TTFT / 逐 token 不可得，因为生成是一次 kernel launch

**判定：PASS**

源码 `8-本轮实验/Nano冻结问题GPU目标-20261108/00/kernel-source-and-binary/native_nano.cu`（630 行）实测：

- `:610` `native_nano_kernel<<<1,1>>>(exp,silu,device_input,device_result,device_status);`
- `:611` `native_check(cudaGetLastError(),"launch");native_check(cudaDeviceSynchronize(),"synchronize");`
- `:613-616` 整块回读 result/status；`:617` 打印 `STUDENT_NATIVE_GPU`；`:618-624` `for(step…) printf("STUDENT_NATIVE_TOKEN …")`。
- kernel 内部 `:585` 调 `mini_native_generate`；该函数 `:380` 定义、`:398` `for(step=0;step<12;++step)`、`:399` `unsigned rows = step ? 1 : prompt_count`（第 0 步吃整段 prompt，之后每步 1 行）。

结论成立：host 在任何 token 出现前无法观测；"首 token 时刻"在 host 侧等于整段结束。D 引用的"610–624 行"与此一致（严格说是 610–624，跨 launch/sync/memcpy/print）。

### 2.2 断言 2 — timings.json 的 t 是 read(4096) 采集伪影，不能当到达时刻

**判定：PASS（但 D 漏掉了一个仍在传播的风险）**

- 机制核实：`A/run_question.py:89` `chunk = p.stdout.read(4096)`——Python 缓冲读取会**攒满 4 KiB 或 EOF**才返回，随后一次性按行打时间戳。
- 实测 q0：42 行中 **38 行**落在 `50.8931–50.8932`（跨度 0.1 ms），token 行 `50.8932, 50.8932, 50.8932, 50.9694`；q3：48 行中 **44 行**落在 `74.8944–74.8945`，token 行 6 个 74.8945 + 1 个 75.0291。与 A-ACCEPTANCE N1 一致。
- D 声明"本文件不把 timings 当证据"，并用源码作主证据，正确。

**漏报**：同一伪影已被写进**每题 `result.json`**：`ttft_wall_s=50.893`、`token_wall_s=[50.893,50.893,50.893,50.969]`（q0，12 题同构）。即"TTFT ≈ 整段墙钟 99.8%"，是一个技术上荒谬但会被下游直接读取的字段。D 只说 `timings.json` 不可用，未点出 `result.json` 这两个字段同样无效、且更适合被误用（结构化、有名字）。这是本次验收最值得补的一条。

### 2.3 断言 3 — 两条拟合（wall、cycles）

**判定：PASS（逐位复现，含 3 点残差示例）**

我用 `A/runs/*/result.json` + `C/runs/*/result.json` 的 `cycles`/`wall_s`（12 点）独立做最小二乘；prompt 长度不在 T8 任何元数据里，我从 `6-源码引用/原始参考包/sources/build/student-mini/selected-native-image/<dir>/student_mini_native_image.h:105` 按 `image.bin` 的 SHA 映射得到：`[6,6,4,7,7,7,11,10,9,10,10,7]`。

**复算结果与 D 完全一致**：

```
cycles = -2,313,749 + 700,267×prompt + 1,167,712×steps     （最大相对残差 3.96%，均值 1.41%）
wall   = 6.781 + cycles / 149,560                          （最大相对残差 4.22%，均值 1.48%）
```

**wall 残差（可只算 3 个点）**：q06 130.287 s / 预测 130.375 s（**−0.07%**）；q09 80.201 / 76.815（**+4.22%**，全表最差）；q03 75.070 / 77.374（**−3.07%**）。12 点全表（预测用 `6.78 + cycles/149,560`）：

| 题 | cycles | wall s | wall 预测 | 相对差 | cycles 预测 | 相对差 |
|---|---:|---:|---:|---:|---:|---:|
| q00 | 6,689,926 | 51.006 | 51.512 | −0.99% | 6,558,704 | 1.96% |
| q01 | 6,678,083 | 52.547 | 51.433 | +2.12% | 6,558,704 | 1.79% |
| q02 | 5,370,739 | 43.028 | 42.692 | +0.78% | 5,158,169 | **3.96%** |
| q03 | 10,558,041 | 75.070 | 77.375 | −3.07% | 10,762,107 | 1.93% |
| q04 | 10,550,332 | 76.719 | 77.324 | −0.79% | 10,762,107 | 2.01% |
| q05 | 10,554,498 | 76.065 | 77.352 | −1.69% | 10,762,107 | 1.97% |
| q06 | 18,484,680 | 130.287 | 130.375 | −0.07% | 18,234,025 | 1.36% |
| q07 | 17,609,044 | 123.590 | 124.520 | −0.75% | 17,533,757 | 0.43% |
| q08 | 16,792,560 | 120.589 | 119.061 | +1.27% | 16,833,490 | 0.24% |
| q09 | 10,474,240 | 80.201 | 76.815 | **+4.22%** | 10,527,485 | 0.51% |
| q10 | 10,494,628 | 77.295 | 76.951 | +0.44% | 10,527,485 | 0.31% |
| q11 | 8,388,052 | 61.880 | 62.866 | −1.59% | 8,426,683 | 0.46% |

数量级与结论站得住：斜率 1/149,560 即 **≈15 万模拟周期/秒**、固定开销 **≈6.8 s**；残差 ≤4.3%，对"排预算"够用。**但**：

- 解释变量未入档：`prompt_tokens` 在 12 份 `meta.txt`/`result.json`/`completion.json` 里**都没有**，只能从镜像头文件反推。D 给了公式却没给取值来源，别人无法照抄复算（本次验收就卡在这里）。
- `steps`/`prompt` 相关系数 0.634，`-2,313,749` 这个负截距属于拟合产物，**不能按物理量解读**（别读成"每次启动省 2.3 M 周期"）。
- `wall` 的 4.22% 是**跨题残差**，不是重复性；D §2 表把它写成"墙钟 … ±4% 内可复现"，把两件事混了（真正可说的重复性是 q0 的 T7/T8 两次 51.5 vs 51.006 s，约 1%）。

### 2.4 断言 4 — q0/q3 的 cycles/steps 差约 10%

**判定：PASS（算术正确，推理被混淆）**

`6,689,926 / 4 = 1,672,482`；`10,558,041 / 7 = 1,508,292`；相对差 **10.89%**。

但"两题每步平均差 10% ⇒ prefill 步比 decode 步贵"这一步推理**混杂了两个变量**：q0（prompt 6 / 4 步）与 q3（prompt 7 / 7 步）的 prompt 与步数都不同，平均值差异同时含"步数效应"与"prompt 效应"。真正干净的证据是源码 `:399` `rows = step ? 1 : prompt_count`：第 0 步处理整段 prompt，其余步只处理 1 行，**步与步在结构上就不等价**。结论（不能用每步平均当 TTFT）成立，甚至更强——按拟合外推第 0 步约 0.70 M×prompt ≈ 4.2 M，是平均值 1.67 M 的 2.5 倍；但该外推依赖负截距模型，不宜写进结论。

### 2.5 D 的其他数字问题（不影响主结论，需修）

1. **"同 prompt 长度不同内容仍有 0.1–4% 差异"——错。** 控制 (prompt, steps) 后：q3/4/5 均 (7,7) 为 10,558,041 / 10,550,332 / 10,554,498，极差 **0.073%**；q0/q1 均 (6,4) 差 **0.177%**；q9/q10 均 (10,5) 差 **0.195%**。0.1–4% 把"回归残差"当成"内容敏感度"，高估约 20 倍。正确说法：**同 (prompt,steps) 内容差异 0.07–0.20%**；1–4% 来自 prompt 长度不同的预测误差。
2. **缓存编译时间数字不准。** 实测 `clProgramBuild took`（命中）：2.59 / 2.79 / 2.91 / 2.94 / 3.25 / 3.40 / 3.59 s；`Kernel compilation took`（未命中）：2.97 / 3.07 / 3.26 / 3.29 / 3.86 s。D 写"命中约 2.8–3.6、未命中约 3.5、差别很小"——方向恰好相反（q0 命中 3.59 s 比 q3 未命中 2.97 s 更慢），"未命中 3.5"无出处。**结论（缓存对总墙钟影响落在残差内）成立**，但应以"按命中/未命中分组残差：命中 +0.25%、未命中 −0.37%，无系统方向"来表述，而不是编造两个区间。
3. **加速比公式写反。** §5 第 5 条"加速比 = 优化后 cycles / 基线 cycles"，那是"耗时比"（<1 表示变快）；加速比应为 **基线/优化后**，而 rubric 的"提升 %"是 **1 − 优化后/基线**。三套口径混在一句里，下一轮做 P1/P2/P3 分档（2%/10%）时容易算错。
4. **目录里的两份 timings 没有出处说明。** `D/q0-timings.json`、`D/q3-timings.json` 与 `A/runs/A-q0|A-q3/timings.json` **逐字节相同**（sha `c8046d0f…`、`a779150c…`），D-METHOD 全文未提这两个文件。既然 D 判定该数据不能当证据，随包发出却不加"仅作伪影示例"的标注，容易被下一位读者当成证据。
5. **"退而求其次拆 kernel 是 SimX 口径，不能计分"——不准确。** 拆成 prefill + 每 token 一个 decode kernel，若仍在 `VORTEX_DRIVER=rtlsim` 下跑，周期**仍然是 RTLSIM 周期**；真正的问题是它**换了一个程序**（kernel 数、launch 开销、代码布局都变），既破坏与冻结二进制的逐位可比性，也把每次 launch 的开销摊进每个 token。应表述为"口径不同、需重新对齐输出并重跑全部 12 题"，而不是"SimX 口径"。

### 2.6 D 的"下一轮唯一可行方向"：我同意，但需加约束

**同意**：在**不改算法结构、仍用冻结二进制**的前提下，kernel 内按步读 cycle 是唯一能拿到 per-step 时刻的路径。可行性已被源码证实：

- `9-GPU复现/vortex/sw/kernel/include/vx_intrinsics.h:227` `vx_rdcycle()`（RV32 走 `VX_CSR_MCYCLE_H`/`VX_CSR_MCYCLE` 的高低位重读循环），`:252` `vx_rdcycle_sync()` 还会先 `vx_wsync` 冲刷流水——正是按步取时刻需要的东西。
- pp. `:585` 的调用点与 `:398` 的步循环都在同一个 device 函数里，插入读计数器不需要改 host 结构。

**必须加的约束（D 未写）**：

1. **测量与计分分离**：插桩后的 kernel 是**另一个二进制**，其 `PERF: cycles` 会因计数器读取与代码布局略变。只能用插桩版做**拆分**，整段指标仍取未插桩版，并要求两次 `PERF: cycles` 差异 <1%、token/hidden/logits 逐字节一致，否则拆分不可信。
2. **落盘 prompt_count**：本轮 `prompt_tokens` 无处可查（见 §2.3），下一轮应把它写进 `result.json`/`meta.txt`，否则 TTFT 无法按 prompt 长度归一。
3. **TTFT 定义**：第 0 步 = 整段 prompt prefill + 首 token 解码，所以"第 0 步末 cycle"是"含 prefill 的首 token 时刻"，与通常的 decode-only 首 token 不同；报告里要写死定义，别与 SimX 的 `ttft_cycles` 直接比。
4. **"唯一"要带前提**：如果允许改程序，还有"prefill-only 变体"与"拆 kernel"两条路，只是都要重跑 12 题并重对齐输出。D 的"唯一"应限定为"不改程序结构"。
5. **方向解决的是测量，不是资格**：即便拿到 TTFT/解码，只要没有"同题同二进制的优化变体"，rubric 的 P1/P2/P3 仍是 0 分。下一轮真正卡计分的是**优化变体 + 来源绑定**，不是计时；建议在 D 的收尾句里点明，避免读者以为"加了计数器就能计分"。

---

## 3. 交叉一致性检查（B 与 D 相互引用处）

| 检查点 | 结果 |
|---|---|
| B 引用的 `PERF: cycles` 与 D/A/C 数据 | 一致：q0 6,689,926、q3 10,558,041，与 `result.json`/`FINAL-TABLE` 同值；T7 `status.json` 亦为 6,689,926（逐位可重复成立） |
| D 引用的 `A/runs/A-q0/timings.json` token 行 | 实测 50.893/50.893/50.893/50.969，与 D 的"4 条落在 50.9 s 附近"一致 |
| B 的 §3.1(4) 与 C 包现状 | **冲突（过时）**：C 已 12/12、81 步；`FINAL-TABLE` 合计 132,644,823 cycles / 968.3 s，我求和复核一致 |
| FINAL-REPORT 对 B 的状态 | 写"独立验收 见 B/AUDIT.md §结论"（即当时**未**独立验收）；本文件即该角色，结论为 ACCEPT_WITH_NOTES |
| 两包对"计分"的表述 | B 说"开发验证、不可计分"，D 不提资格；`completion.json` 的 `gpu_performance_eligible=false` 支持 B，且说明 D 的方法论再完善也不改变资格 |

---

## 4. 我发现但未展开/无法核实的部分

1. **快照的第三方性**：`课程要求快照.html` 是项目自建汇总页，rubric 无独立 docx（`SPEC.json` `include_docx_rubric: false`，工作区 `find -maxdepth 3 -name '*.docx'` 为空）。因此"课程要求 5.050"只能算**项目记录**；要作为硬约束，需要课程原始文件。
2. **924 MB ZIP**：本机无实体，大小与 `4ac61d5a…` 前缀只能取自交接文档，无法复核；`archive_sha256` 全长确实未记录。
3. **提交态 rc=1 的直接复现**：我只读了 T3 日志与 28b520b 源码，**没有**运行 `audit_delivery.py`（会写 `report.json` 等文件，超出只读边界）。结论依赖 T3 的原始输出，未二次执行。
4. **B §2 表 1 的"全工作区 23 个同名 device_compat.o"**：未逐个统计（全树遍历成本高且对结论无影响）；已核的是清单内那一个的 SHA。
5. **"不可计分"的边界**：本报告只判断"GPU 性能收益不成立"，不判断教师最终给分（正确性/理解/报告分仍可能计），也不判断 CPU 侧历史结果。

---

## 5. 建议的修改清单（按优先级）

**B（AUDIT.md）**

1. 删/改 §1.1 的"build.log 无 Verilator 5.050"，改为"build.log 第 32 行有 5.050 版本横幅，但无二进制 SHA 与主机身份"；同步改 §3.2 第 3 条。
2. §0/§1 的"课程快照要求 5.050"→"项目记录的课程口径（GPU=5.050，CPU/加速器=5.040，不混用）"，并保留 §4 的限定。
3. §3.1 把 `completion.json` 的 `gpu_performance_eligible=false` / `gpu_backend="Vortex SimX"` 提到第 1 条，把"两个 .so 0 命中"降为补充风险。
4. 把"本轮不可计分"限定为"GPU Nano 性能收益/晋升"，明确正确性分不受影响。
5. 更新 §3.1(4)、§3.2(1) 的 C 包状态（12/12、81 步、132,644,823 cycles）。
6. EVIDENCE.txt E7 补克隆绝对路径与 HEAD。

**D（D-METHOD.md）**

1. 增一条：`result.json` 的 `ttft_wall_s`/`token_wall_s` 同样来自 4 KiB 读伪影，**不得引用**，建议下一轮删字段或改名 `log_arrival_s`。
2. §3 的缓存时间改为实测区间（命中 2.59–3.59 s、未命中 2.97–3.86 s，无系统方向），或直接用残差分组表述。
3. §4 的"0.1–4%"改为"同 (prompt,steps) 内容差异 ≤0.2%"，把 1–4% 归因到 prompt 长度与拟合残差。
4. §5.5 加速比公式改为"加速比 = 基线/优化后；提升% = 1 − 优化后/基线"。
5. §6 第 4 条改"拆 kernel 仍是 RTLSIM，但换了程序、破坏逐位可比"；并补"插桩版只用于拆分、整段取未插桩版、需交叉校验"。
6. 给 `D/q0-timings.json`、`D/q3-timings.json` 加一句"逐字节复制自 A，仅作伪影示例，不作证据"，或移除。
7. §2 表"墙钟 ±4% 内可复现"改为"跨题残差 ≤4.2%；同题重复性仅 q0 有 T7/T8 两点（≈1%）"。

---

## 6. 复现入口（只读，可重跑）

```bash
cd "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
# 版本与哈希
9-GPU复现/tools/verilator/bin/verilator --version
sha256sum 9-GPU复现/tools/verilator/bin/verilator{,_bin}
git -C 9-GPU复现/vortex rev-parse HEAD
sha256sum 9-GPU复现/downloads/pocl/ubuntu/focal/pocl.tar.bz2 \
          9-GPU复现/downloads/chipstar/ubuntu/focal/chipstar.tar.bz2 \
          "7-审计与验收/T7-20261120/env/ocl-icd-libopencl1_2.3.2-1build1_amd64.deb"
# 缺件
sha256sum "8-本轮实验/GPU同硬件全1000-20261108/replay-source-and-binary/device_compat.o" \
          "6-源码引用/原始参考包/physical/gpu/vortex_physical_top_q0/6_final.spef.gz" \
          "6-源码引用/原始参考包/sources/tools/gatesim/gatesim.cpp"
# 提交态脚本差异
diff <(md5sum 7-审计与验收/report_evidence.py) <(md5sum /home/czz/work/ic-routeb/7-审计与验收/report_evidence.py)
grep -c "load_frozen_delivery" 7-审计与验收/report_evidence.py   # 0
# 拟合复算（12 点，OLS；prompt 长度来自 selected-native-image 头文件）
# 见本文件 §2.3 全表；关键值：1/149,560、6.781、-2,313,749、700,267、1,167,712
```

---

## 7. 一句话

**B 值得收：六条断言都成立、方向保守；但"build.log 里没有 5.050"是硬错误，且它不是靠"快照 0 命中"而是靠冻结产物自认才最站得住。D 值得收：两条拟合与"测不到 TTFT"的结论都正确且可复现；但要补上"result.json 也在散播伪影""同一 (prompt,steps) 内容差 ≤0.2%""加速比公式写反"这三处，并把"下一轮方向"限定为"不改程序的前提下唯一"。**
