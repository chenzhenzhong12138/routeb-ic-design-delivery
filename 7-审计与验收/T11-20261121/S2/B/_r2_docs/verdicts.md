# S2-T-B · round 2 · 三条历史结论的受控重测（verdicts）

    task_id: S2-T-B   round: 2   status: frozen   runtime: dsh / impl-b
    work_root: D:/RouteB-work/T11-20261121-S2（全部构建与运行在交付树外）
    T = 46,252 B（结构性可行的最小等大目标，见 §2）；3 个新控制 G1/G2/G3 + 5 个变体；precision_paired = 0.0066 pp（S2/A）

## 0. 口径（预注册，plan §4.3，一字未改）

    pp(x) = 100*(x - 7,184,546)/7,184,546
    Delta_gain(u,c) = pp(control_c) - pp(unit_c)   # 正 = 该算术单元更快
    m = median_c Delta_gain ; spread = max - min ; sigma_th = max(spread, 0.0066)
    全上下文同号 且 |m| >= sigma_th 且 sign(m)==sign(delta_hist) -> 仍成立；反向 -> 不成立；其余 -> 无法判定

符号约定：pairs.csv 的 pp_delta_in_pair = pp(该行) - pp(control)（沿用 S2/A 写法，负 = 变体更快）；
本文 Delta_gain = -pp_delta_in_pair。

## 1. 逐单元判定

### stride

| 上下文 | control | pp(control) | unit | pp(unit) | Delta_gain (pp) | 来源 |
|---|---|---|---|---|---|---|
| C1 | C1 | +1.5254 | A1 | -0.2041 | **+1.7295** | S2/A（T=46,140，符号全等） |
| C2 | C2 | +1.4987 | A2 | -0.2348 | **+1.7335** | S2/A（T=46,140，符号全等） |
| C3 | C3 | +0.9197 | A3 | -0.8148 | **+1.7345** | S2/A（T=46,140，符号全等） |
| C4 | C4 | +0.8722 | A4 | -0.8639 | **+1.7361** | S2/A（T=46,140，符号全等） |
| C5 | C5 | +2.9964 | A5 | +1.2647 | **+1.7317** | S2/A（T=46,140，符号全等） |

    m = +1.7335 pp    spread = 0.0066 pp    sigma_th = max(0.0066, 0.0066) = 0.0066 pp
    |m| / sigma_th = 262.7 倍 ; 同号 = 5/5 ; sign(m) == sign(delta_hist=+2.470)

**判定：仍成立**（严格三选一）。量级一致性（单列，不参与判定）：量级改变，|m - delta_hist| = 0.7365 pp > sigma_th = 0.0066 pp。

为什么不是另外两个：
- 不是「不成立」：5/5 上下文同号，|m| = 1.7335 pp 是 sigma_th 的 262.7 倍，方向与历史值同号。
- 不是「无法判定」：同号与 |m| >= sigma_th 两项都成立；符号翻转 0 例，|m| = 1.7335 > 0.0066。

### rne15

| 上下文 | control | pp(control) | unit | pp(unit) | Delta_gain (pp) | dInstr |
|---|---|---|---|---|---|---|
| C1 | G1 | +2.8405 | W1R | +0.0478 | **+2.7927** | -105732 |
| C2 | G2 | +2.8153 | W2R | +0.0214 | **+2.7939** | -105732 |

    m = +2.7933 pp    spread = 0.0012 pp    sigma_th = max(0.0012, 0.0066) = 0.0066 pp
    |m| / sigma_th = 423.2 倍 ; 同号 = 2/2 ; sign(m) == sign(delta_hist=+1.189)

**判定：仍成立**（严格三选一）。量级一致性（单列，不参与判定）：量级改变，|m - delta_hist| = 1.6043 pp > sigma_th = 0.0066 pp。

为什么不是另外两个：
- 不是「不成立」：2/2 上下文同号，|m| = 2.7933 pp 是 sigma_th 的 423.2 倍，方向与历史值同号。
- 不是「无法判定」：同号与 |m| >= sigma_th 两项都成立；符号翻转 0 例，|m| = 2.7933 > 0.0066。

### combo

| 上下文 | control | pp(control) | unit | pp(unit) | Delta_gain (pp) | dInstr |
|---|---|---|---|---|---|---|
| C1 | G1 | +2.8405 | W1K | -1.6821 | **+4.5226** | -227747 |
| C2 | G2 | +2.8153 | W2K | -1.7089 | **+4.5242** | -227747 |
| C3 | G3 | +1.9970 | W3K | -2.5265 | **+4.5235** | -227747 |

    m = +4.5235 pp    spread = 0.0016 pp    sigma_th = max(0.0016, 0.0066) = 0.0066 pp
    |m| / sigma_th = 685.4 倍 ; 同号 = 3/3 ; sign(m) == sign(delta_hist=+5.826)

**判定：仍成立**（严格三选一）。量级一致性（单列，不参与判定）：量级改变，|m - delta_hist| = 1.3025 pp > sigma_th = 0.0066 pp。

为什么不是另外两个：
- 不是「不成立」：3/3 上下文同号，|m| = 4.5235 pp 是 sigma_th 的 685.4 倍，方向与历史值同号。
- 不是「无法判定」：同号与 |m| >= sigma_th 两项都成立；符号翻转 0 例，|m| = 4.5235 > 0.0066。

## 2. pin_common-v1：5/5 通过（本轮的核心修补）

| 对 | control | rom_bytes | 公共符号 | 地址全等 | 排除集（只在一边出现） |
|---|---|---|---|---|---|
| W1R vs G1 | C1 | 46252 / 46252 | 144 | **144/144** | rne_div(0x2e84, control) / rne15(0x2e84, variant) |
| W2R vs G2 | C2 | 46252 / 46252 | 144 | **144/144** | rne_div(0x2e84, control) / rne15(0x2e84, variant) |
| W1K vs G1 | C1 | 46252 / 46252 | 144 | **144/144** | rne_div(0x2e84, control) / rne15(0x2e84, variant) |
| W2K vs G2 | C2 | 46252 / 46252 | 144 | **144/144** | rne_div(0x2e84, control) / rne15(0x2e84, variant) |
| W3K vs G3 | C3 | 46252 / 46252 | 144 | **144/144** | rne_div(0x2e84, control) / rne15(0x2e84, variant) |

排除集 = {rne_div, rne15} ⊆ 允许集；quantize / matmul / norm / rope / attention / expert 的地址在两边**逐个相等**。
（r1 的失败项 quantize 位移 -112/-136 B 已消失。）

### 2.1 T = 46,252 是怎么来的（分配方程，实测校验）

    bare 相对基线的地址差（nm 实测，Q1/Q2 vs Q0）：
      rne15  : {quantize, expert, attention.part.0} = -160 ; {attention 及其后} = -52
      combo  : 同前，再加 {norm 及其后} = -28（stride 的 +24 落在 matmul 内）
    对齐方程（p = variant 侧填充，c = control 侧填充）：
      quantize:  0x2ef8 + p1 = 0x2f98 + c1  ->  p1 - c1 = 160
      matmul  :  0x377c + p1 + p2 = 0x37b0 + c1 + c2  ->  p2 - c2 = 52 - 160 = -108
    即 control 必须比 variant 多 108 B 落在 quantize 之后、attention 之前 —— 恰好是 attention.part.0 增长的那 108 B。
    尺寸闭合：variant = 45,972 + (160 + K + m)，control = 46,020 + (108 + K + c_m) + 4，
    取 K = 96（上下文填充）与 c_m = p_m 后两侧相等，等式给出 T = 46,248 + 4 = **46,252**。
    那 4 B 是尾段（非 .text）固有的：variant 的 _etext-文件大小差比 control 多 4 B；
    写进函数尾会被 16 B 对齐吸收（实测 +12 而非 +4），故用 4 B 的 .rodata 常量 s2_constpad[4] 补齐，不动任何 .text 符号。
    T=46,252 首次即命中（8/8 build），**没有触发 +4 递增重试**。

### 2.2 填充放在哪（执行偏移必须可忽略）

r1 把 160 B 放在 rne15 体内；rne15 每次 session 被调用约 566 次，40 个 nop x 566 = 22,640 条，
会把变体拖慢约 0.57-0.95 pp（Δ 被低估）。r2 改为把 160 B 放在 **session 包装函数 attention 的首行**
（student_mini_native_session.c，地址 0x2d88，是 quantize 之前最后一个符号，只在每 token 调用 5 次）：
    变体执行填充 = 40 nop x 5 = 200 条；控制执行填充 = 27 nop x 5 = 135 条；matmul 两侧同为 120 B（30 x 26 = 780）。
    残余执行偏移 = 65 条指令 ≈ 0.002 pp < sigma_th = 0.0066 pp -> 不改变判定，已在 manifest 留痕。

## 3. 与 r1 的关系（r1 产物在 _r1_hotregion/）

r1 的 m 值（rne15 +1.3089 / combo +3.0487）建立在「热区钉住、quantize 位移 -112/-136 B」的错对上，且变体多执行 22,640 条 nop；
r2 的 m 值（+2.7933 / +4.5235）建立在 144/144 全等的对上，执行偏移 < 0.002 pp。**以 r2 为准**，r1 仅作考古。
stride 不受影响：A 的 46,140 对本来就是全符号相等（排除集为空），m = +1.7335 / spread 0.0066 原样保留。

