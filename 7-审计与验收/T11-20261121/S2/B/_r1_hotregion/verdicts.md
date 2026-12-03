# S2-T-B · 三条历史结论的受控重测（verdicts）

    task_id: S2-T-B   round: 1   status: frozen   runtime: dsh / impl-b
    work_root: D:/RouteB-work/T11-20261121-S2（全部构建与运行在交付树外）
    T = 46,140 B（与 S2/A 的 C1..C5 同尺寸）；K = 96 B 上下文填充；precision_paired = 0.0066 pp（S2/A）

## 0. 口径（预注册，plan §4.3）

    pp(x)      = 100*(x - 7,184,546)/7,184,546          # 4 位小数
    Delta_gain(u,c) = pp(control_c) - pp(unit_c)        # 正 = 该算术单元更快
    m(u) = median_c Delta_gain;  spread(u) = max_c - min_c;  sigma_th(u) = max(spread, 0.0066)
    全部上下文同号 且 |m| >= sigma_th 且 sign(m)==sign(delta_hist) -> 仍成立
    sign 相反                                             -> 不成立
    其余（含 |m| < sigma_th）                              -> 无法判定

符号约定：pairs.csv 的 pp_delta_in_pair 沿用 S2/A 的写法（= pp(该行) − pp(control)，负 = 变体更快）；
本文表格里的 Delta_gain = pp(control) − pp(unit) = −pp_delta_in_pair（正 = 变体带来收益）。

历史值（EVIDENCE §2）：stride +2.470 pp、rne15 +1.189 pp、combo +5.826 pp。

## 1. 逐单元判定

### stride

| 上下文 | control build | pp(control) | unit build | pp(unit) | Delta_gain (pp) | dInstr (unit-control) |
|---|---|---|---|---|---|---|
| C1 | C1 | +1.5254 | A1 | -0.2041 | **+1.7295** | -122015 |
| C2 | C2 | +1.4987 | A2 | -0.2348 | **+1.7335** | -122015 |
| C3 | C3 | +0.9197 | A3 | -0.8148 | **+1.7345** | -122015 |
| C4 | C4 | +0.8722 | A4 | -0.8639 | **+1.7361** | -122015 |
| C5 | C5 | +2.9964 | A5 | +1.2647 | **+1.7317** | -122015 |

    m = +1.7335 pp    spread = 0.0066 pp    sigma_th = max(0.0066, 0.0066) = 0.0066 pp
    |m| / sigma_th = 262.7 倍 ; 同号 = 5/5 ; sign(m) == sign(delta_hist=+2.470)

**判定：仍成立**（严格三选一）。量级一致性（单列，不参与判定）：量级改变，|m - delta_hist| = 0.7365 pp > sigma_th = 0.0066 pp。

为什么不是另外两个：
- 不是「不成立」：5/5 上下文同号，且 |m| = 1.7335 pp 是 sigma_th 的 262.7 倍，方向与历史值同号。
- 不是「无法判定」：两项条件（同号、|m| >= sigma_th）都成立；符号翻转 0 例，|m| = 1.7335 > 0.0066。

### rne15

| 上下文 | control build | pp(control) | unit build | pp(unit) | Delta_gain (pp) | dInstr (unit-control) |
|---|---|---|---|---|---|---|
| C1 | C1 | +1.5254 | R1 | +0.2159 | **+1.3095** | -98960 |
| C2 | C2 | +1.4987 | R2 | +0.1904 | **+1.3083** | -98960 |

    m = +1.3089 pp    spread = 0.0012 pp    sigma_th = max(0.0012, 0.0066) = 0.0066 pp
    |m| / sigma_th = 198.3 倍 ; 同号 = 2/2 ; sign(m) == sign(delta_hist=+1.189)

**判定：仍成立**（严格三选一）。量级一致性（单列，不参与判定）：量级改变，|m - delta_hist| = 0.1199 pp > sigma_th = 0.0066 pp。

为什么不是另外两个：
- 不是「不成立」：2/2 上下文同号，且 |m| = 1.3089 pp 是 sigma_th 的 198.3 倍，方向与历史值同号。
- 不是「无法判定」：两项条件（同号、|m| >= sigma_th）都成立；符号翻转 0 例，|m| = 1.3089 > 0.0066。

### combo

| 上下文 | control build | pp(control) | unit build | pp(unit) | Delta_gain (pp) | dInstr (unit-control) |
|---|---|---|---|---|---|---|
| C1 | C1 | +1.5254 | K1 | -1.5248 | **+3.0502** | -223525 |
| C2 | C2 | +1.4987 | K2 | -1.5500 | **+3.0487** | -223447 |
| C3 | C3 | +0.9197 | K3 | -2.0856 | **+3.0053** | -223442 |

    m = +3.0487 pp    spread = 0.0449 pp    sigma_th = max(0.0449, 0.0066) = 0.0449 pp
    |m| / sigma_th = 67.9 倍 ; 同号 = 3/3 ; sign(m) == sign(delta_hist=+5.826)

**判定：仍成立**（严格三选一）。量级一致性（单列，不参与判定）：量级改变，|m - delta_hist| = 2.7773 pp > sigma_th = 0.0449 pp。

为什么不是另外两个：
- 不是「不成立」：3/3 上下文同号，且 |m| = 3.0487 pp 是 sigma_th 的 67.9 倍，方向与历史值同号。
- 不是「无法判定」：两项条件（同号、|m| >= sigma_th）都成立；符号翻转 0 例，|m| = 3.0487 > 0.0449。

## 2. 关键限制：pin_common-v1 在 T=46,140 上不可能全等（如实报告）

五个新 build 与各 control 的实测地址差（nm -n；公共符号 144 个；唯一排除对 = rne_div / rne15）：

| build | control | rom_bytes | 公共符号 | matmul | norm | rope | quantize | 其余 |
|---|---|---|---|---|---|---|---|---|
| R1 | C1 | 46140 | 144 | +0 | -4 | -4 | -112 | 91 个差 -4 B |
| R2 | C2 | 46140 | 144 | +0 | -4 | -4 | -112 | 91 个差 -4 B |
| K1 | C1 | 46140 | 144 | +0 | -4 | -4 | -136 | 91 个差 -4 B |
| K2 | C2 | 46140 | 144 | +0 | +0 | -4 | -136 | 90 个差 -4 B |
| K3 | C3 | 46140 | 144 | +0 | +0 | +0 | -136 | 89 个差 -4 B |

**结论：pin_common-v1 = FAIL**（quantize 的地址不等于对照，差 -112 B（rne15）/ -136 B（combo））。
这是结构性不可能，不是放置失误，代数如下（地址取自 runs/ 的 nm 实测）：

    基线 V0:   rne_div=0x2e84  quantize=0x2f98  matmul=0x37b0  norm=0x38b4  rope=0x3a14  _etext=0x7ed0
    对照 C1:   rne_div=0x2e84  quantize=0x2f98  matmul=0x37b0  norm=0x392c  rope=0x3a8c  (46,140)
    rne15 裸:  rne15 =0x2e84  quantize=0x2ef8  matmul=0x377c  norm=0x3880  rope=0x39e0  (45,972)
    combo 裸:  rne15 =0x2e84  quantize=0x2ef8  matmul=0x377c  norm=0x3898  rope=0x39f8  (45,996)

    设 rne15 体内填充 p1、quantize 体内填充 p2、matmul 体内填充 p3。对齐要求：
      quantize: 0x2ef8 + p1      = 0x2f98  -> p1 = 160
      matmul  : 0x377c + p1 + p2 = 0x37b0  -> p1 + p2 = 52  => p2 = -108 < 0（不可能）
    根因：rne_div(276 B) -> rne15(116 B) 使后继少 160 B；同时 rne15 被内联进 quantize 使 quantize 自身长大 108 B。
    对照侧把这 108 B 吸收在 matmul 的 120 B 填充里（matmul 起点不变），两侧内部间距差 108 B，非负填充补不平。
    附带结构缺额：下游 91 个符号全等需累计 172 B（rne15）/ 148 B（combo），而 T=46,140 只允许 168 B / 144 B，
    差的 4 B 来自变体尾段（非 .text）比基线多 4 B（_etext 与文件大小之差 13,560 vs 13,556），故下游一律差 -4 B。
    完全钉住的等大对在 T=46,140 上不存在；最小可行 T = 46,132+K（rne15）/ 46,156+K（combo），K=96 时 = 46,228 / 46,252。

**本包的折中**（偏置方向已知，不隐藏）：52 B 放在 matmul 之前，使 matmul 起点与对照全等；下游 91 个符号只差 -4 B；
代价是 quantize 整体位移 -112/-136 B。因此下列 Delta_gain 是「热区钉住、quantize 未钉住」的配对差，
不是教科书意义上的完全受控差；它的系统偏置无法由上下文 spread 捕获。

## 3. 与 S2/A 的 stride 对的关系

A 的 5 对（A1..A5 vs C1..C5）符号全等，按任务书原样复用其配对差；本包复算 m = +1.7335 pp、spread = 0.0066 pp（与 A 一致）。
本包新增 5 个 build 的 dInstr：rne15 恒 -98,960；combo -223,525 / -223,447 / -223,442（含填充被执行的分量，见 candidate/notes.md）。

