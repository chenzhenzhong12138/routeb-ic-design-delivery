# T8 · GPU Nano 12 题 WSL 复现与测量准备 —— 总报告

- 日期：2026-11-20 21:15–22:0x（+08:00）
- 接手：T7（q0 单条 PASS / ACCEPT_WITH_NOTES）
- 范围：12 道冻结题在 WSL Ubuntu-24.04 上的 **RTLSIM 复现** + **测量方法固定**；不含优化变体
- **结论：12/12 通过（81/81 生成步），功能验证 PASS；正式计分资格仍为 NO（开发验证）**

---

## 1. 一页总表

见 [FINAL-TABLE.md](FINAL-TABLE.md)（12 行，逐行可点回 `run.log`）。关键数字：

| 指标 | 值 |
|---|---|
| 通过题数 | **12 / 12** |
| 生成步 | **81**（= 冻结口径） |
| token 与冻结期望 | **12/12 逐项相同** |
| hidden/logits | **12/12 逐字节相同**（81 行、1,296 hidden、20,736 logits） |
| 退出码 | 12 题全 0，0 次超时 |
| 总目标周期 | **132,644,823** |
| 总指令数 | 13,302,241 |
| 墙钟合计 | 968.3 s ≈ 16.1 min（单题 43.0–130.3 s） |
| 后端 | `VORTEX_DRIVER=rtlsim`（现场 LD_DEBUG 抽查见 `FINAL-ACCEPTANCE.md`） |
| 计分资格 | **否**（`formal_eligible=false`，来源未绑定、物理/协议门 HOLD） |

## 2. 四个包

| 包 | 状态 | 产出 | 独立验收 |
|---|---|---|---|
| A：可重复入口 + q0/q3 | **PASS** | `A/run_question.py`、`A/runs/A-q0|A-q3`、[A-REPORT.md](A/A-REPORT.md) | [A-ACCEPTANCE.md](A/A-ACCEPTANCE.md)（ACCEPT_WITH_NOTES） |
| B：版本与缺件核对 | **完成** | [B/AUDIT.md](B/AUDIT.md)、`B/EVIDENCE.txt` | [BD-ACCEPTANCE.md](BD-ACCEPTANCE.md)（ACCEPT_WITH_NOTES） |
| C：12 题回归 | **PASS** | `C/runs/*`、[C-TABLE.md](C/C-TABLE.md)、[C-REPORT.md](C/C-REPORT.md) | [C/C-ACCEPTANCE.md](C/C-ACCEPTANCE.md)（ACCEPT_WITH_NOTES） |
| D：测量方法 | **完成** | [D/D-METHOD.md](D/D-METHOD.md)、`D/q0-timings.json`、`D/q3-timings.json` | [BD-ACCEPTANCE.md](BD-ACCEPTANCE.md)（ACCEPT_WITH_NOTES） |
| 最终验收 | **ACCEPT_WITH_NOTES** | 现场抽查 q8（cycles 逐位相同） | [FINAL-ACCEPTANCE.md](FINAL-ACCEPTANCE.md) |

## 3. 实际运行命令

```bash
# 环境（T7 留下，无需重装）
#   ~/t7-q0/deps/ocl-icd   ocl-icd 2.3.2-1build1 解包（loader）
#   ~/t7-q0/icd/pocl.icd   指向交付 libpocl
#   ~/t7-q0/shim/llvm      clang -> clang-20、ld.lld -> lld

# A：q0、q3
python3 ~/t8/run_question.py --qidx 00 --out ~/t8/out/A-q0 --timeout 1800
python3 ~/t8/run_question.py --qidx 03 --out ~/t8/out/A-q3 --timeout 1800

# C：先 q6 探规模，再批量其余 9 题
/usr/bin/time -v python3 ~/t8/run_question.py --qidx 06 --out ~/t8/out/C-q6 --timeout 1800
bash ~/t8/run-Cbatch.sh

# C：hidden/logits 逐字节对账
cd "7-审计与验收/T8-20261120/C" && python3 compare-lines.py   # 12 题 hidden/logits 逐字节对账
```

## 4. 原始日志与 SHA

- 12 份 `run.log`：`A/runs/A-q0|A-q3/`、`C/runs/C-q01…C-q11/`、`C/runs/C-q6/`（每份含 `meta.txt`、`result.json`、`timings.json`、`ramulator.stats.log`）
- 冻结资产（本轮未改）：`librtlsim.so` 81028deb…、`libvortex-rtlsim.so` 83114d4c…、`libpocl` c9cbeaf7…、交付 `pocl.icd` dcf1af22…
- 每题二进制/镜像 SHA 见 `meta.txt`，并与 `completion.json` 的 `image_sha256` 一致
- 本目录 `MANIFEST.sha256` 覆盖全部轮次文件（除自身与 `*ACCEPTANCE.md`）
- 抽查产物：`FINAL-spotcheck/`（q8 的 meta/run.log/result.json + `lddebug.654` + `SHA256SUMS.txt`；完整 15 份 lddebug 留在 `~/t8/out/FINAL-spotcheck/`）
- T6 目录没有 `MANIFEST.sha256`，其完整性只能由「文件在位 + mtime 早于本轮」支撑（最终验收 N5）

## 5. 功能验证 vs 计分资格

- **功能**：12/12 题 token、hidden、logits 与已验收的 SimX 记录逐字节相同 → 可以写「在 RTLSIM 上复现了 12 题」。
- **计分**：**不能**。`B/AUDIT.md` 的结论是开发验证：RTLSIM 两个库在课程快照中 0 命中、构建器路径不可追溯、物理/协议门全 HOLD；rubric 明确「来源绑定失败则收益不计分」。且本轮没有优化前后对照，TTFT/解码拆分也不可得（见 D）。

## 5.1 验收记录与更正

| 验收 | 结论 | 被验收方已改 / 仍挂账 |
|---|---|---|
| A | ACCEPT_WITH_NOTES | 已改 A-REPORT §4（timings 是采集伪影，TTFT 依据改为源码）；N3/N4 表述已更正；N2（超时无 SIGKILL）挂账 |
| B | ACCEPT_WITH_NOTES | 挂账：`build.log` 其实含 `Verilator 5.050`（B 说"没有"是错的）；"课程要求"实为项目自建汇总页，需带限定语；§3 写在 C 跑完前，已过时 |
| C | ACCEPT_WITH_NOTES | 已改：缓存 7/5（原 6/6）、每步周期上界 2,098,926（q10）、墙钟 16.14 min、SHA 表路径 |
| D | ACCEPT_WITH_NOTES | 已补：`result.json` 的 `ttft_wall_s/token_wall_s` 是伪影、下游必须忽略 |
| 最终 | ACCEPT_WITH_NOTES | 已改：FINAL-TABLE 12 条日志链接（原 12/12 broken）、复盘 16.4→16.1 min；MANIFEST 于收尾生成 |

## 6. 四问四答（给不看细节的人）

**跑通了几题？** 12 题全跑通，一共生成 81 个 token 步，没有一题报错或超时。

**每道题怎么知道答对了？** 三个层次：① 生成的 token 和冻结答案一模一样；② 每个 token 的 16 个 hidden 和 256 个 logits（十六进制）与上一次已验收的 SimX 记录逐字节相同；③ 每题的原始日志里都有设备报告的周期数与指令数，能对回具体某一次运行。

**现在能测出什么？** 能测整段回答的目标周期和指令数（同题同二进制可逐位重复），能算每步平均周期，能排测试预算（约 15 万周期/秒、固定开销约 6.8 s）。**不能**测「第一个 token 多久出来」和「每两个 token 之间多久」——因为程序是一次 kernel 跑完全部生成，host 端在结束前看不到任何中间结果。

**下一轮最值得做什么？** 在 kernel 里按步读周期计数器（改 `mini_native_generate`，把每步 cycle 写进结果结构），这样才能给出 TTFT 和解码速度；同时把「RTLSIM 来源绑定」补成可提交的证据（构建收据 + 去 shim 魔改），否则跑得再对也不能计分。

## 7. 卡住的地方与恢复入口

| 项 | 状态 | 恢复入口 |
|---|---|---|
| 12 题回归 | 完成，无需恢复 | — |
| TTFT / 逐 token | **卡在冻结二进制**（单 kernel，无法在不改程序的情况下取中间时刻） | 下一轮改 kernel 加 per-step 计数器后重跑；本轮入口 `C/run_question.py` 可直接复用 |
| 计分资格 | **卡在来源绑定**（RTLSIM 库无课程快照命中、构建路径 `/tmp/routeb-verilator` 已不存在） | 按 `B/AUDIT.md` 表一的三项「缺证据」补构建收据；或用课程锁定 Verilator 重建 librtlsim |
| 干净克隆可复现 | 本机缺 924 MB 冻结 ZIP；`report_evidence.py` 与提交 28b520b 版本不同 | 取回冻结 ZIP 或按 28b520b 版脚本对齐后再跑 `audit_delivery.py` |

> 所有新结果都在 `7-审计与验收/T8-20261120/`，T6/T7 原记录未动。
