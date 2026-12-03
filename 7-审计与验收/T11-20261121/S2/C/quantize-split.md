# S2-T-C · quantize 分块解剖（Q1/Q2/Q3 + __divsf3 归因）

    task_id: S2-T-C   round: 1   status: FROZEN   role: implementer（fresh）
    work_root: D:\RouteB-work\T11-20261121-S2（全部构建/运行在交付树外）
    primary build P2: bios.bin 34c009bdf0bd3c2c2fdb0ea168052997a731c6de3cfd614b17ebf3e215130a5f (47000 B)
    sim_rom.init fbe55f755fbd85bf7b1d3407ab2e741a150995f5c30b640ac3a724cd0ebebae7
    bit-exact digest 1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8  == V0 1b815094…c868e7d8

## 1 分块表（build P2，142 次调用，实测 mcycle）

| block | 覆盖 | cycles | calls | 占 Q0 % | 占 Σ 子块 % |
|---|---|---|---|---|---|
| q_peak | nano.c:27-28 求 peak 的 for（含 abs/比较） | 272,884 | 142 | 9.0070 | 9.0552 |
| q_scale | nano.c:29 s = peak ? clamp(peak/127.0f) : 1.0f（含对常量的浮点除法） | 48,577 | 142 | 1.6034 | 1.6119 |
| q_elem | nano.c:30-33 逐元素 q=rne_float(x[i]/s); out[i]=clamp8(q) | 2,692,100 | 142 | 88.8577 | 89.3329 |
| Q0 q_total | 整个 quantize() 入口/出口（裸 mcycle 对，不参与深度守卫） | 3,029,674 | 142 | 100.0000 | — |

单次 21,336 cycles/次（= 3,029,674 / 142）。
S1-T-C passB 同名块 2,228,145 cycles / 142 次 / 15,691.16 每次（ROM 48,644 B）：不同 build，只对照，不相加、不混算。

## 2 闭合算式（数字代入）

    Σ(Q1,Q2,Q3)    = 272,884 + 48,577 + 2,692,100 = 3,013,561
    closure_before = Σ / Q0 = 3,013,561 / 3,029,674 = 0.994682
    c_read         = bench256 / 512 = 3,757 / 512 = 7.337891 cycles/read
    probe_cost     = c_read × 2 × events = 7.337891 × 2 × 852 = 12,504 cycles (0.4127% of Q0)
    closure_after  = (Σ − probe_cost) / Q0 = (3,013,561 − 12,504) / 3,029,674 = 0.990555
    unattributed   = Q0 − Σ − probe_cost = 16,113 − 12,504 = 3,609 = 0.1191% of Q0

判定：closure_before 与 closure_after 均 ∈ [0.98, 1.00]；unattributed/Q0 = 0.1191% ≤ 0.5%。**F4 达标。**
未扣探针的 raw gap = 16,113 = 0.5318%（仅作对照；其中 77.6% 是探针自己的 rdcycle 对）。

探针：3 个互不相交的块（单深度守卫），S2PROBE 行里 ov=0 → overlap=0；输出前缀 S2PROBE，不以 STUDENT_NATIVE_ 开头。
n 分布计数器只计数不测时：n16=109 n8=17 other=16 calls=142 Σn=3208。

## 3 __divsf3 归因（三条证据）

### 3.1 静态（objdump -d bios.elf，quantize 地址区间内）

quantize 共 213 条指令，区间内命中 jal …<__divsf3> **2 条**：

| # | 地址 | 指令 | 对应源码 |
|---|---|---|---|
| 1 | 0x3094 | 3094: 698030ef jal 672c <__divsf3> | peak/127.0f（Q2） |
| 2 | 0x3254 | 3254: 4d8030ef jal 672c <__divsf3> | x[i]/s（Q3，逐元素） |

对照：V0（未插桩）quantize 内 2 条（0x3000, 0x30e4）；P1（同插桩源码的另一 build）2 条（0x3084, 0x3244）。条数由源码决定，地址随布局漂移。

### 3.2 微基准（volatile 除法循环 4096 次，除数非常量，扣同结构加法控制组）

    div4096 = 1,048,730 cycles   add4096 = 528,416 cycles
    cycles_per_div = (div4096 − add4096)/4096 = (1,048,730 − 528,416)/4096 = 127.0298

### 3.3 动态计数

    dynamic_count    = Σ_calls (1 + n_i) = calls + Σn = 142 + 3208 = 3350   (div_per_call = 23.5915)
    div_cycles_total = cycles_per_div × dynamic_count = 127.0298 × 3350 = 425,550
    div_share        = div_cycles_total / Q0 = 425,550 / 3,029,674 = 0.140461 = 14.0461%

**SC2 判定句：div_share = 14.0461% < 20% → 写 L2_ELIMINATED_SC2（放弃 L2 作为可用杠杆）。**

### 3.4 三数自洽（不得自相矛盾）

    Q2 = 48,577，其中除法 142 × 127.0298 = 18,038 (37.13%)，余 30,539 为 clamp/分支/常量装载
    Q3 = 2,692,100，其中除法 3208 × 127.0298 = 407,512 (15.14%)，余 2,284,588 为 rne_float + clamp8 + 循环 (712.2 cycles/元素)
    Q0 = 3,029,674 ≥ div_cycles + Q1 + (Q2 非除) + (Q3 非除) = 3,013,561  ✔

## 4 复现性对照（同插桩源码的第二个 build）

| build | bios.bin | sim_rom.init | Q0 | Σ 子块 | Σ/Q0 |
|---|---|---|---|---|---|
| P2 (primary) | 34c009bdf0bd3c2c… | fbe55f755fbd85bf… | 3,029,674 | 3,013,561 | 0.994682 |
| P1 (replicate) | 3f501c6b3a9ecd4b… | 802e83f5a4313a51… | 2,957,567 | 2,942,048 | 0.994753 |

两 build 块内占比同序、闭合同达标；绝对量差 -2.37% 来自布局漂移（ROM 47,000 vs 46,968 B），与 A 包 σ_layout 同量级。只报本 build 的比值，不跨 build 相加。

## 5 声明

* 本包不产生收益、不出候选、不写收据；改动只在 work_root 的副本上。
* 三个 build（P1/P2/D1）digest 全部 == V0 1b815094…c868e7d8，CPU_COMPLETE count=5 全部出现，readmem 缺失 0。
* pgrep -c Vsim 每次运行前 0 / 后 0（见 runs/<bid>/pgrep.txt）。
