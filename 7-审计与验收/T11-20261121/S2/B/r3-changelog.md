# S2-T-B · round 3 · r3-changelog（逐条对应 tester 的 F8 / S2 / D3–D5）

    task_id: S2-T-B   round: 3   status: frozen   runtime: dsh / impl-b
    本轮性质：**文档修正轮**。未重跑、未重编、未改任何 console / digest / 测量值。
    依据：S2/B/test/report.md 的 F8 FAIL、S2 FAIL、D3 / D4 / D5 / D8；plan §17。

## 0. 一句话结论

tester 的两处 FAIL 都是「数字对、解释与措辞错」：**m / spread / sigma_th / UB / 分解一个未改**。
本轮把 r1→r2 的偏移账改成实测账（48 B / 12 nop / 6,792 条），把 4.5235 改称「代码改写贡献（含约 0.4700 pp 取指）」，
并补齐符号计数口径、rne15 位移与映射符号的排除清单。

## 1. tester F8（r1→r2 执行偏移账把 48 B 写成 160 B，量级高估约 3.3 倍）

| 项 | r2 冻结件（错） | r3 更正（对） | 依据 |
|---|---|---|---|
| r1 放在 rne15 体内的填充 | 160 B / 40 nop | **48 B / 12 nop** | _r1_hotregion/candidate/manifest.json delta_bytes 72 = 24 + 48；r1 notes 表「rne15 体内 48」 |
| 被执行条数 | 22,640 | **6,792**（12 x 566） | 570 条？不：566 次 x 12 |
| 与指令账的吻合 | 差 15,868 条 | 差 **-6,772** 条（r1 -98,960 vs r2 -105,732），吻合到 20 条 | tester A5/F8、pairs.csv 的 delta_instr |
| 折算量级 | 0.57-0.95 pp | **0.09 / 0.17 / 0.21 pp**（1.0 / 1.85 / 2.2 CPI） | 6,792 x CPI / 7,184,546 |
| 1.4844 pp 跳变的主因 | 「填充被执行」 | **r1 的对照未钉住：quantize 位移 -112 B（rne15）/ -136 B（combo）** | r1 verdicts §2 的 hist 与 tester F6/A7 |

改法（两处，各一段）：
- verdicts.md：§2.2 重写为「r2 的补偿放在哪」（只讲 r2 的放置与 0.0027 pp 残余偏移）；
  新增 **§3「r1 → r2 差异的真因」**，明确写「r1 的 Delta 被未钉住的 quantize 位移污染，不是被执行的填充拉低」。
- algebra.md §5、candidate/notes.md：同一结论，删掉旧说法。
禁用词自检（r3-evidence/grep-checks.txt）：22,640 = 0、0.57/0.95 = 0、40 nop = 0；
verdicts §3（r1→r2 段）内 22,640 / 40 nop / 160 B / 0.57 / 0.95 合计 = 0。

## 2. tester S2（4.5235 被称「算术」，未 declare 取指分量）

| 项 | r2 冻结件 | r3 更正 |
|---|---|---|
| 4.5235 的名称 | 「算术贡献 / 算术部分」 | 「**代码改写贡献（少执行指令 + 少取指字节）**」 |
| 取指分量 | 未 declare（ibus/取指/56,960 零命中） | **对内 Delta_ibus = -56,960 B**（control 2,900,448 / variant 2,843,488）x 8.2506 pp/MB = **-0.4700 pp**，占 10.4% |
| 其余分量 | 未拆 | 少执行指令 **227,747** 条 -> 约 **4.0535 pp**（4.5235 - 0.4700） |
| UB 标签 | 「算术贡献的上界」 | 「**代码改写贡献的上界**（含约 0.4700 pp 取指分量）」 |
| 分解句 | 5.827 = 1.3035 + 4.5235（算术，<= 4.5308） | 5.827 = 1.3035（布局/尺寸） + 4.5235（**代码改写，含约 0.4700 pp 取指**，<= 4.5308） |

数值未动：UB 仍为 **4.5308**；4.5235 / 1.3035 / 1.7335 / 2.7933 全部原样（见 §5 的机器证明）。
落点：verdicts.md 新增 §0.1；algebra.md §1、§4、§5 与 H1；candidate/notes.md 新增「4.5235 的名字」一节。
自检：全包「4.5235（算术」= 0；verdicts/algebra/notes 三处均含 56,960 与 0.4700。

## 3. tester D3（「144 个公共符号」不可复现）

- 更正为：本包脚本的 144 是 nm --defined-only 后只保留 type 属于 {T,t} 的计数，**不是公共符号总数**；
  tester 全 symtab 口径 = 唯名 **287** / 真实 **284**（GLOBAL 156、FUNC 135），**284/284 地址全等、0 处不等**。
- 两个口径的等号结论一致；r3 起以 **284/284（真实符号）** 为准。
- 落点：verdicts.md §2 表头与 5 行、§2.3「计数口径」；algebra.md H1。
## 4. tester D4（rne15 地址写成 0x2e84）

- 更正为 **0x2f24**（= 0x2e84 + 160 B 补偿），并说明为什么允许位移：rne15 是**被改名/重写的函数自身**，
  它的起点位移正是压在它首行的补偿，属于被测改写的一部分，故不进等号检验；rne_div 仍为 0x2e84（只在 control 侧）。
- 落点：verdicts.md §2 表、§2.3 排除清单表、manifest 的 builds[].pin_common_v1.excluded.addr_hex。
## 5. tester D5（「≈0.002 pp」的近似措辞）

- 改为可核的代入式：65 条 x 3 cycles = 195 cycles = 195 / 7,184,546 x 100 = **0.0027 pp** < sigma_th 0.0066 pp。
- 落点：verdicts.md §2.2、algebra.md §3。

## 6. tester D8（映射符号未申报）

- 把 3 个 RISC-V 汇编映射符号 **$x<arch> / $d / $x** 显式列入排除集，并给出理由（工具链自动产物、不可寻址、随 rne15 边界与字面池移动；
  例 $x<arch> 0x2e84(control) / 0x2f24(variant)；$d 例 G1 0x340c/0x3860 vs W1R 0x2dc4/0x3864）。
- 落点：verdicts.md §2.3、manifest 的 excluded 追加 3 条。

## 7. manifest.json 的唯一改动（机器证据未动）

- 按任务书「manifest.round 也写 3」：round 2 -> 3；新增 doc_revision 块（写明 F8/S2/D3/D4/D8 的更正与 changed_fields）。
- 排除清单注释修正：rne15 addr_hex 0x2e84 -> 0x2f24，追加 3 个映射符号，每个 build 的 pin_common_v1 增加 caliber 说明。
- **测量字段 0 处变更**：session_cycles / instructions / ibus_bytes / rom_bytes / pp_vs_V0 / delta_instr / ub_arith_pp / sd / H_dist / verdicts 全部逐字段相等。
- 字段级 diff（118 个差异，全部落在 round / doc_revision / excluded / caliber 这四类）：r3-evidence/manifest-fielddiff.txt。

## 8. 「只有文字与标签变了」的机器证明

| 证明 | 文件 | 结论 |
|---|---|---|
| 逐行 diff（verdicts / algebra / notes） | r3-evidence/diff-verdicts.md.txt 等 | 只增删文字与表格标签 |
| 4 位小数集合对比：旧有新无 = **none** | r3-evidence/frozen-numbers-check.txt | 没有任何数值被替换或删除 |
| 关键冻结值 12/12、14/14 命中 | 同上 | 冻结数值仍在原位 |
| 禁用/必备措辞 | r3-evidence/grep-checks.txt | 22,640 / 40 nop / 0.57-0.95 / 「4.5235（算术」全为 0；56,960、0.4700、284/284、0x2f24、$x<arch> 均命中 |
| manifest 字段级 diff | r3-evidence/manifest-fielddiff.txt | 测量字段 0 变更 |
| pairs.csv 未写 | r3 未打开该文件写句柄 | mtime 仍为 r2 冻结时刻 |

## 9. 冻结数值（一个未改，照抄 r2）

    stride  m = +1.7335 pp   spread = 0.0066 pp
    rne15   m = +2.7933 pp   spread = 0.0012 pp
    combo   m = +4.5235 pp   spread = 0.0016 pp
    sigma_th(u) = 0.0066 pp（三个单元同值）
    UB_arith_pp = 4.5308 pp（= max Delta_gain(combo) 4.5242 + sigma_th 0.0066）
    5.827 = 1.3035（布局/尺寸） + 4.5235（代码改写，含约 0.4700 pp 取指，<= 4.5308）
    pin_common-v1 = 5/5 通过（真实符号 284/284 全等；排除集 rne_div / rne15 / 3 个映射符号）
    三选一：stride 仍成立 / rne15 仍成立 / combo 仍成立

