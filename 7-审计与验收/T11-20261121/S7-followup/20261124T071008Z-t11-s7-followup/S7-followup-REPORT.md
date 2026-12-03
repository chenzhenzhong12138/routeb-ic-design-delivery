# T11-S7-followup 报告 · 四个版本第一次真正跑起来，但只有一格能被归因

    run_id:   20261124T071008Z-t11-s7-followup
    起止:     2026-11-24T15:10:08 → 16:58+08:00（约 108 min / 硬上限 6 h）
    结论:     A=READY，B=NO_GO(measurement)，C=NOT_RUN；
              唯一可归因的数是「V5 相对 combo」：q02 2.5050 pp、q06 7.4791 pp（本轮受控口径）；
              「叠加 vs V5」「Q0 vs V5」在旧 NOP 配对法下不可测（函数落位次序互换），
              而不是「没有收益」。交付件仍是 V5，S4/S6 数字与证据零改动。

## 0. 一句话

上一轮 S7 卡在环境，一次构建都没跑成；这一轮打通了（WSL + riscv64-unknown-elf-gcc 可用、四个入口缺陷全修），
四版全部编译、四份 q02 全部逐位一致，还复现出与 S4 逐字节相同的钉住件。
但一进受控比较就撞上老问题：Q0/M0 让编译器把 matmul 与 mini_native_scalar_expert 的落位次序互换，
nop 只能单调后移 ⇒ 三个关键对照全部 REORDER_INFEASIBLE。能测的只有已经知道的那个（V5 vs combo）。
所以本轮的回答是：没有证据支持换掉 V5，并且这次的「没有证据」是可复核的测量事实，不是没干活。

## 1. 六个问题逐条回答

| 问 | 本轮答案 | 证据 |
|---|---|---|
| 环境与执行入口是否真正打通 | **是**。WSL Ubuntu-24.04 可启动、riscv64-unknown-elf-gcc 13.2.0 可调用、构建根可写；S7 的 Wsl/E_ACCESSDENIED 本轮**未复现** | A/preflight.md（命令+输出+退出码原文） |
| 四版是否编译成功、算得一致 | **是**。四份裸建成功、编译进去的源 SHA 与声明源逐字节一致；q02 四次 digest 全部 == 归档 324c7cb8…，输出非空（hidden 64 / logits 1024） | A/builds.csv、A/smoke.csv、A/verify/report-r1.md |
| 哪版更快、数字支持到什么范围 | **只有一格**：V5 相对 combo = q02 2.5050 pp / q06 7.4791 pp（mean 4.9921 pp）。叠加、Q0 两个方向测不出；指令数上量化复用确实 −13% | B/per-question.csv、B/pin.csv、B/alt-control.md |
| 是否完成第二布局与 12 题 | 第二布局只做成一格（V5-vs-combo 的 T2，drift 0.312 pp < D 0.58）；**12 题 NOT_RUN**（无候选入围） | B/drift.md、B/results.json |
| 推荐保留哪版 | **保留 V5**。理由：没有候选通过入围判据，且原因是测量条件（不可比），不是性能更差 | B/results.json verdict |
| 未完成项、耗时、停止原因 | 用 108 min / 360；C=NOT_RUN；停因：三个候选对照的功能落位次序互换，旧 NOP 方法无解 | 本文件 §5、§7 |

## 2. 四个对照逐条（request §四.2 要求的四问）

    X0（pp 分母，全轮唯一）= 7,184,546
    p(q) = 100×(S_ctrl−S_cand)/X0          r(q) = 100×(S_ctrl−S_cand)/S_ctrl(q)

| 对 | 问题 | 状态 | 受控收益 | 指令数（替代控制，仅方向性） |
|---|---|---|---|---|
| **P1** | Q0 相对 C0 | REORDER_INFEASIBLE | **NOT_MEASURED** | −13.18 %(q02) / −11.38 %(q06) |
| **P2** | **V5 相对 C0** | **PIN_FUNC_ALIGNED** | **+2.5050 / +7.4791 pp**（mean **4.9921 pp**） | −3.55 / −3.07 % |
| **P3** | **M0 相对 V5** | REORDER_INFEASIBLE | **NOT_MEASURED** | −13.67 / −11.75 % |
| **P4** | Q0 相对 V5 | REORDER_INFEASIBLE | **NOT_MEASURED** | −9.99 / −8.57 % |

> P3 与 P4 就是本轮真正要回答的两问；它们不是「没有收益」，是「测不出」（profile §5 / request §四.3 明令区分）。

## 3. P2 的原始表（唯一可归因的一格）

    T1 = 46,228 B（--anchor norm --comp-words C0p=58 / A0p=24，差分 34 words = 136 B）
    134 个公共 .text 符号：addr 差 0、size 差 0、次序相同（tester 独立重算通过）

| 题 | C0p cycles | A0p cycles | Δcycles | p(q) pp | r(q) % | instr | ibus | dbus |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| q02 | 3,980,419 | 3,800,443 | 179,976 | **2.5050** | 4.5215 | −3.57 % | −7.00 % | −8.37 % |
| q06 | 14,235,128 | 13,697,787 | 537,341 | **7.4791** | 3.7748 | −3.09 % | −5.27 % | −7.24 % |

- 回退门（5%）：两题 r(q) 均 > −5%，三个计数器全部为负 ⇒ **P2 通过**。
- **与 S4 逐值相同**：这四个数就是 S4 归档 S4/C/runs/q02|q06/{C,A} 的值。
  原因也已查清：**S4 归档的是钉住件，不是裸建**。本轮 C0p/A0p 的 bios 与 S4 的
  5976ad61… / 6577c9d3… **逐字节相同**（tester 还独立重建 C0p 得同一 SHA，三方相同）⇒
  本轮工具链与配方 == S4，P2 可与 S4 同口径对话。
- ⚠️ 口径纪律：S4 的 **4.5952 pp** 是 12 题取低值，本轮的 **4.9921 pp** 是 2 题均值，**两者不是同一个数，不得相加**。

## 4. 为什么三个对测不出（机械证据，不是推测）

| 成员 | 落位次序（关键片段） |
|---|---|
| C0 / A0 | expert 0x30d8 → quantize 0x2ef8 … → **matmul 0x377c / 0x3804** |
| Q0 / M0 | → **matmul 0x34b0** → **expert 0x35c8** → matmul_q.constprop.0 0x3c6c / 0x3cf4 |

matmul 与 mini_native_scalar_expert 的**相对次序互换**，位移向量含负值（matmul −716/−852 B、norm −1348/−1484 B、rope −2308/−2444 B）。
nop 只能把符号单调后移 ⇒ **任何 T 都补不平**。这是 S6 已证结论的第二次独立出现（S6 是 attention 与 expert 互换）。

## 5. 指令流替代控制（只做一次，判据事前冻结）

指标 = Δinstructions%（布局无关，只由代码路径决定），**不换算 session 收益、不给 pp、不作优劣依据**。

| 对 | q02 Δinstr | q06 Δinstr | 机制对账 |
|---|---:|---:|---|
| P1 (C0→Q0) | −13.182 % | −11.384 % | matmul 调用 9→3、matmul_q.constprop.0 0→6、quantize 静态站点 6→7 |
| P2 (C0→A0) | −3.550 % | −3.074 % | expert +136 B 的分块/指针递推 |
| P3 (A0→M0) | −13.667 % | −11.745 % | 上面两者叠加 |
| P4 (A0→Q0) | −9.987 % | −8.574 % | 同上（反向对照） |

**可加性检验**：instr(M0)/instr(C0) ≈ [instr(Q0)/instr(C0)]×[instr(A0)/instr(C0)]
残差 = **−0.5588 %（q02）/ −0.4073 %（q06）**，容差 1 % ⇒ **通过**。
⇒ 两条改动在**指令量**上确实是正交叠加的；但在**周期**上受取指限制（S1: σ_core 5.75 pp），不可推断。

## 6. 第二布局与漂移

只做 P2 一格（候选全 REORDER，短名单为空）：

    T1 = 46,228 B  →  Δ_pair(T1) = 2.5050 pp（q02）
    T2 = 46,436 B  →  Δ_pair(T2) = 2.1931 pp（q02）
    drift_pp = |2.1931 − 2.5050| = 0.3120 pp
    D = max(0.3120, 0.58) = 0.58 pp        # 0.58 未下调

跑次噪声：重跑 q02 四值逐值相同（0 cycle）。
**性质声明**：这是**方法自检**，不构成任何候选的稳健性证据，也不用于 C 的入场判断。

## 7. 边界、瑕疵与裁定（tester 已记录，均不改判）

| # | 事项 | 事实 | planner 裁定 |
|---|---|---|---|
| 1 | 第二布局未逐字写「方法自检/不得用于 C 入场」 | drift.md §5 披露了偏离并请求裁决；shortlist=null、未据此推任何候选 | **实质边界未破**，不修；本报告与 user-summary 已按正确口径写明 |
| 2 | side-effects.md「删除 0 次」与「156 个例外删除」措辞冲突 | 156 = 4 次构建 × 39 个 bios 内 .o/.d（profile §8-9 允许的例外，已逐次计数） | **表述瑕疵**，实质合规；不修 |
| 3 | E7「脚本内 rm -rf 计数 0」与文档字面 | build-commands 已去字面；脚本 0；两处仅注释含字样 | **措辞瑕疵**，不改判 |
| 4 | 一次工具 120 s 超时遗留 Vsim pid 4572 | 下一轮 pgrep_before=0、全程无 ≥2、按自己 vsim.pid 记录的 PID 做 kill -TERM（无 pkill） | **E5 incident，非违规**；不触发 SF-SC5 |
| 5 | A 报的 CROSS_RUN_DIFF（C0 裸建 3,729,137 ≠ S4 3,980,419） | 已查明：S4 归档的是**钉住件**，裸建与钉住件本就不是一个口径 | **口径混淆，非缺陷**；报告中已改口径表述 |
| 6 | 「quantize 6→1」静态复现不出 | 静态站点 6→7（语义层才是 6→1） | implementer 标「未复核、不承载数字」**处置正确** |

- 本轮零副作用：改 .sv/.v **0**、synth/place/route/STA **0**、写收据 **0**、更新 HTML **0**、
  覆盖旧证据 **0**（S4 56/56 证据 SHA 由 tester 重算全等）、交付树内构建产物 **0**（全树 0.31 MiB）。
- 硬件身份未变；**只声明功能逐位不变，不声明动态功耗/能耗变化为零**。

## 8. 结论与下一步

1. **保留 V5**，本轮不替换正式版本、不发收据。
2. 本轮的「没有证据」是**测量条件不足**：三对全部 REORDER_INFEASIBLE。**不得**写成「Q0/M0 更差」。
3. 若下一轮还想回答「叠加值不值」，需要的不是更多算力，而是**新方法**（S6 已列：随机化落位采样 / T 扫描 + 自校验对 /
   改变函数排序的实现路径），且必须先做**布局噪声底**的再测量。本轮未授权、未做。
4. 12 题（C）未跑；若将来有候选入围，S4/A2/binding-recipe.md 的 12 题规程仍可直接照抄。

## 9. 复核入口

| 内容 | 路径（相对本轮实验目录） |
|---|---|
| A 身份 / 预检 / 构建 / 符号 / ROM / 冒烟 | A/identity.md、A/preflight.md、A/builds.csv、A/symbols-*.csv、A/bind.csv、A/smoke.csv |
| A 数值合同（r1 补齐） | A/numeric-contract.md |
| A 复核 | A/verify/report.md、A/verify/report-r1.md |
| B 配对三态 | B/pin.csv、B/symdiff-*.csv、B/pair-feasibility.md |
| B 原始运行与逐题表 | B/pairs.csv、B/per-question.csv、B/results.json |
| B 漂移 / 替代控制 / 机制 | B/drift.md、B/alt-control.md、B/mechanism.md、B/side-effects.md |
| B 复核 | B/verify/report.md |
| 冻结边界 / 包与时间表 / 决策留痕 | run/profile.md、run/plan.md、run/handoff.md |
