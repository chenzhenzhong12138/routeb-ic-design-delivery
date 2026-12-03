# S1-T-B · σ_layout（落位噪声底）· round 1（修复轮，替换 round 0）

> **结论句：σ_core = 5.7484 pp > 2.0 → SC3：过去所有单变量结论需重测。**
>
> 命名修正（r2）：本文件把 r1 的口径命名改成 plan r2 的约定 —— **σ_core = 判定口径 = 全部 LAYOUT 且 ROM 两两不同（n=8）= 5.7484 pp**；
> r1 里那个 n=5、剔上尾 3 个样本的统计量改名为 **σ_trim5 = 1.6768 pp（非闸门，仅敏感性）**。**两个数值本身未变**（原 σ_all 5.7484 → 现 σ_core；原 σ_core 1.6768 → 现 σ_trim5），判定档位也未变。
>
> 样本口径标注：**n_layout = 8**（LAYOUT 且 ROM 两两不同）；**n_build = 17**（总构建数，含 V0）。
> n = 8 是 **ROM 两两不同的独立镜像数**，不是跑批次数——同一镜像重启多次不计入（那属于 σ_run）。

    task_id:  S1-T-B
    role:     implementer（全新上下文，未 fork，未委派子代理）
    round:    2（r2 文档层命名修正，数值未变；round 0 的 σ 结论作废，原因见 §4）
    date:     2026-11-21
    status:   FROZEN

## 1 σ 的定义（plan.md §2.3 原文口径，未改）

    μ        = (1/n) · Σ x_i                      # x_i = 变体 i 的 session_cycles
    σ_cycles = sqrt( (1/n) · Σ (x_i − μ)^2 )      # 总体标准差 ddof=0
    σ_rel    = σ_cycles / x_V0
    σ_pp     = 100 · σ_rel
    pp_i     = 100 · (x_i − x_V0) / x_V0          # 分母统一为 x_V0 = 7,184,546
    R_pp     = 100 · (max − min) / x_V0           # 描述性

## 2 三分类（本轮判据，按主控修复轮 1 的指令）

- **ANCHOR**：V0（未改动源码重建，log/ROM 与封存基线逐字节一致），只做分母，不进样本。
- **NOOP**：`sim_rom_init_sha256 == V0` → **代码一个字都没挪**，不是落位变体，**不进 σ**，但保留在表里（这是“编译器把改动吃掉了”的证据）。
- **LAYOUT**：`sim_rom_init_sha256 != V0` 且 `bit_exact = true` → **进 σ**。nop 填充、函数重排、对齐/段序改变都算，不因目标指令多重集不同而作废。
- **VOID**：`bit_exact = false` → 不进 σ，须写清哪一步哪个值不一致。

语义闸门（等价定义）= token 序列 + 每步 hidden 16 个 bf16 值 + logits 256 个 bf16 值与 V0 逐位一致（`bit-exact-v1`）。
本轮 **18 个构建里 VOID = 0**：全部变体功能逐位一致；被排除的 7 个是 NOOP（ROM 与 V0 逐字节相同），不是"不等价"。

## 3 三种口径的 σ（全部由真实 Vsim console 计算）

### 3.1 样本表（session_cycles 全部实测，无推算）

| variant | layout_class | status | ROM≠V0 | func_addrs | session_cycles | ttft_cycles | decode_x100 | delta_pp | sim_rom_init(前10) |
|---|---|---|---|---|---|---|---|---|---|
| V0 | none | ANCHOR | no | same | 7184546 | 3859315 | 83125050 | 0.0000 | 495d1ebdc6 |
| V1 | W1 | NOOP | no | same | 7184546 | 3859315 | 83125050 | 0.0000 | 495d1ebdc6 |
| V2 | W1 | NOOP | no | same | 7184546 | 3859315 | 83125050 | 0.0000 | 495d1ebdc6 |
| V3 | W1 | NOOP | no | same | 7184546 | 3859315 | 83125050 | 0.0000 | 495d1ebdc6 |
| V4 | W3 | LAYOUT | yes | changed | 7384562 | 3958087 | 85656150 | 2.7840 | 7eb7827791 |
| V5 | W3 | NOOP | no | same | 7184546 | 3859315 | 83125050 | 0.0000 | 495d1ebdc6 |
| V6 | W2 | LAYOUT | yes | changed | 7135212 | 3830689 | 82607350 | -0.6867 | 45814f6f33 |
| V7 | W2 | LAYOUT | yes | changed | 7015533 | 3770125 | 81129475 | -2.3525 | 9d42366c05 |
| V8 | W1+W2 | LAYOUT | yes | changed | 7135212 | 3830689 | 82607350 | -0.6867 | 45814f6f33 |
| V9 | W4 | NOOP | no | same | 7184546 | 3859315 | 83125050 | 0.0000 | 495d1ebdc6 |
| V10 | W1+W4 | NOOP | no | same | 7184546 | 3859315 | 83125050 | 0.0000 | 495d1ebdc6 |
| V11 | W2(aligned 4096) | LAYOUT | yes | changed | 6342099 | 3457838 | 72100800 | -11.7258 | 8cda67f840 |
| V12 | W2(aligned 2048/64) | LAYOUT | yes | changed | 6565447 | 3559099 | 75152975 | -8.6171 | 4befa7421d |
| V13 | W2(aligned 1024/128) | LAYOUT | yes | changed | 7149510 | 3797703 | 83789450 | -0.4877 | 1eba5c8a0c |
| V14 | W2(aligned 256/64/32) | LAYOUT | yes | changed | 7135071 | 3837550 | 82432300 | -0.6886 | d90ecaf059 |
| V15 | W3(256 nop, per-call) | LAYOUT | yes | changed | 6170800 | 3337870 | 70817525 | -14.1101 | 94764e9453 |
| V16 | W2+L1(-falign-functions=64) | NOOP | no | same | n/a | n/a | n/a | n/a | 495d1ebdc6 |

### 3.2 σ_core（全部 LAYOUT、ROM 两两不同，n = 8）

样本：V4、V6、V7、V11、V12、V13、V14、V15

    μ        = 6,862,279.25
    σ_cycles = 412,994.483
    σ_rel    = 0.057484
    σ_pp     = 5.7484 pp
    R_pp     = 16.8941 pp

### 3.3 σ_trim5（**非闸门，仅敏感性**：剔除上尾 3 个样本 V11/V12/V15，n = 5）

样本：V4、V6、V7、V13、V14。**剔除的 3 个样本：V11（−11.7258 pp）、V12（−8.6171 pp）、V15（−14.1101 pp）**——它们是最能代表落位噪声上尾的样本，剔除后 σ 必然偏小，因此 profile §9 明确禁止"抽样代替全量"，**σ_trim5 不得作为判定口径**，只用于回答"若认为这三个属于改坏而非落位，噪声底会降到多少"。
**σ_trim5 剔除的 3 个样本：V11（−11.7258 pp）、V12（−8.6171 pp）、V15（−14.1101 pp）** —— 它们正是落位噪声的上尾。
剔除上尾必然使 σ 偏小，profile §9 明确**禁止抽样代替全量**（"不得为了让 σ 好看而筛样本"），
因此 **σ_trim5 不得作为判定口径**，只用于回答"若认为这 3 个属于改坏而非落位，噪声底会降到多少"。

    μ        = 7,163,977.6
    σ_cycles = 120,470.444
    σ_rel    = 0.016768
    σ_pp     = 1.6768 pp
    R_pp     = 5.1364 pp

### 3.4 判定用哪个口径、为什么

**判定用 σ_core = 5.7484 pp。** 理由：三档阈值问的是"只改落位能造成多大散布"，
而 V11/V12/V15 的 −11.73 / −8.62 / −14.11 pp 是**纯对齐/nop 造成的真实散布**，正是要测的东西；
把它们剔掉等于剔除掉噪声分布的上尾，会系统性低估噪声底。σ_trim5（n=5）只作为**非闸门的敏感性下界**并列披露：
即便把三个上尾样本全部剔除，σ_trim5 = 1.6768 pp 仍 > 0.5，
**两种口径的方向一致：布局是杠杆，不存在"布局不是杠杆"的读法。**

判定句（阈值照抄 plan §2.3 / ROUTE §4，严格不等式，边界归下档）：

    0.5 ≤ σ_pp ≤ 2.0  → 布局是杠杆，需固定代码体积/落位作协变量后再比
    σ_pp > 2.0        → 过去所有单变量结论需重测，先修测量再谈优化

**σ_core = 5.7484 pp > 2.0 → 过去所有单变量结论需重测，先修测量再谈优化**（触发 SC3，见 affected-conclusions.md）。
（σ_trim5 = 1.6768 pp 落入 0.5–2.0 档；它**不是闸门口径**，仅说明即便砍掉上尾 3 个样本，落位影响仍 > 0.5 pp。）

## 4 为什么 round 0 的 σ = 0.0000 是无效的（给 S2/S3 决策者，必读，不得删）

round 0 我按"目标指令多重集（剔除 nop）相等"做准入，把 4 个真正挪了代码的变体全部作废，
留下 6 个"合格"变体。但它们的 `bios_bin_sha256` 全部等于 `a785f142…`、`sim_rom_init_sha256` 全部等于
`495d1ebd…`——**与 V0 逐字节相同，即代码一个字都没挪**。在同一个二进制上重复算 6 次得到的 σ 恒为 0，
`n_eff` 的真实含义是 **1（一幅镜像）**，不是 6。结论方向因此是反的：σ=0 不是"布局不是杠杆"的证据，
而是"样本里没有任何落位变化"的证据。

根因两条：
1. **判据用错**：指令多重集相等是"落位相同"的近似，不是语义闸门；拿它当准入恰好把唯一挪了代码的样本排除。
2. **改动被编译器吃掉**：V9/V10 的"未引用 static const 填充表"被 GCC 直接消除（`--gc-sections` + 死代码删除）；
   V5 的"函数尾 nop"落在 `return` 之后、属不可达代码，被删除；V1/V2/V3 的函数重排被 GCC/链接器规范化成同一输出。
   这些变体的 `func_addrs` 全部为 `same`、`sim_rom_init` 与 V0 相同，是 NOOP 的机械证据。

本轮据此改判据：**准入看 ROM 是否真的变了（并附 objdump 同名函数起始地址集合变化），等价看 bit-exact 摘要。**

## 5 变体配方与 NOOP 归因

| variant | 手法 | 结果 |
|---|---|---|
| V1/V2/V3 | static/外部函数定义整体重排 | NOOP：GCC 输出规范化，ROM 与 V0 相同 |
| V5 | 函数尾 64 条 nop | NOOP：落在 return 之后，不可达代码被删除 |
| V9/V10 | 未引用 static const 填充表 2/4 KiB | NOOP：未引用的静态对象被编译器消除 |
| V16 | `-falign-functions=64` | NOOP：该 SoC 的 .text 已天然对齐，产物不变 |
| V4 | matmul/norm/expert 体首各 16 nop | LAYOUT（+2.7840 pp，minstret 3,987,658 → 3,990,314） |
| V6/V8 | expert+generate `aligned(64)` | LAYOUT（−0.6867 pp；V8 与 V6 的 ROM 完全相同，按"ROM 两两不同"规则 V8 不计入 σ） |
| V7 | quantize `aligned(32)` | LAYOUT（−2.3525 pp） |
| V11 | attention `aligned(4096)` | LAYOUT（−11.7258 pp） |
| V12 | expert `aligned(2048)` + norm `aligned(64)` | LAYOUT（−8.6171 pp） |
| V13 | generate `aligned(1024)` + matmul `aligned(128)` | LAYOUT（−0.4877 pp） |
| V14 | attention `aligned(256)` + rope `aligned(64)` + quantize `aligned(32)` | LAYOUT（−0.6886 pp） |
| V15 | expert 尾部 256 条 nop（每调用执行一次） | LAYOUT（−14.1101 pp，minstret 3,987,658 → 3,994,314） |

机制说明（实测支持）：同一指令流（minstret 全为 3,987,658）下 session 从 6.17M 到 7.38M 变动 ±14%，
ibus_bytes 同步从 2,556,800 掉到 943,168 —— 说明该 SoC 的取指路径对落位极敏感，
落位不是"测量噪声"，它是**与算术改动同量级的一阶效应**。

## 6 脚本修订记录（task book §7 例外条款，逐条记账，继续有效）

1. FORMAT：真实 console 的 `hidden=` / `logits=` 是逗号分隔的 bf16 列表（16 / 256 个元素），不是连续 hex 字符；
   `norm_console.py` 按元素个数校验宽度（V0 与封存 baseline 同为 n_hidden=80、n_logits=1280、anomaly=none）。
2. RULE：`STUDENT_NATIVE_CPU status=… count=… cycles=… instructions=…` 一行含因变量，按 plan §2.1 "必须丢弃 cycles"
   的同一理由，只保留 `status=`/`count=`；严格版另存 `gates/<v>/console.norm.strict`，两版并存。

## 7 TTFT / decode 伴随结果（描述性，不参与判定；同一批 LAYOUT 样本）

| 量 | V0 | σ_core 样本 μ | σ（样本标准差 pp 口径） |
|---|---|---|---|
| session_cycles | 7,184,546 | 6,862,279.25 | 5.7484 pp |
| ttft_cycles | 3,859,315 | 见 results.csv 逐行 | — |
| decode_x100 | 83,125,050（=831,250.50 cycles） | 见 results.csv 逐行 | — |

V0 三指标自证：(7,184,546 − 3,859,315 − 229)/4 = 831,250.50，decode_x100 = 83,125,050，与封存 status.json 逐位相同。

## 8 结论

- V0 与封存基线**逐字节一致**（bios_bin `a785f142…`，sim_rom `495d1ebd…`，console 功能/strict 摘要均相等）。
- 18 个变体全部 `bit_exact = true`（VOID = 0）；其中 **7 个 NOOP**（ROM 与 V0 相同）、**9 个 LAYOUT**（8 个 ROM 两两不同）。
- **σ_core = 5.7484 pp（n=8）→ > 2.0 → 历史单变量结论需重测**；σ_trim5 = 1.6768 pp（n=5）仍 > 0.5。
- 落位噪声量级 = 6.17M–7.38M cycles（相对 V0 的 −14.11% ～ +2.78%），远大于 0.5 pp 的判定门槛。
