# S2-T-C · L1（钉布局）与 L2（消 __divsf3）可行性

    task_id: S2-T-C   round: 1   status: FROZEN
    work_root: D:\RouteB-work\T11-20261121-S2（4 个 build 全在树外；交付树只放结果与 console）

## 1 L1 钉布局：三问三答

### ① pin_can_equalize = yes（能否造出等大且 symvec 相等的对）

引用 S2/A 的 5/5（不重造），并用 S2/A/pairs.csv 复算：5 对 rom_bytes 全 = 46,140 B，symvec_sha256 逐对相等（复算 eq_pairs = 5/5），两侧 sim_rom_init_sha256 两两不同（算术差异确实落地）。
代价（A 已证）：填充必须写进被调用函数体首行（__asm__ .rept），独立 used/noinline 填充函数会被 -Os 排到 .text 末尾。

### ② pin_reproducible = yes（同源同参重编两次，bios.bin 是否相同）

build B2（与 V0 同源、同参、独立目录重编）：bios.bin = a785f1420368fbb5ba5932d17654975dd83fc5a1dbd9b1e8b01d8f71e823a59c，与 V0 封存值 a785f142…e823a59c 逐位相同（46,020 B）；sim_rom.init = 495d1ebdc636a907d198147ce83072ba0a7e57c52eeaef2639b38bac0abfc9c1 亦逐位相同。
结论：给定源码与参数，构建比特级可复现——钉住一个具体布局没问题。

### ③ pin_knobs = no（除 in-body padding 外，-falign-functions=64 这类旋钮是否真的改变布局）

build B3 = V0 源码 + CFLAGS += -falign-functions=64：bios.bin = a785f1420368fbb5ba5932d17654975dd83fc5a1dbd9b1e8b01d8f71e823a59c，sim_rom.init = 495d1ebdc636a907d198147ce83072ba0a7e57c52eeaef2639b38bac0abfc9c1——与 V0 逐位相同（NOOP）。
旗标确实生效：make -n -B 里有 18 条编译命令带 -falign-functions=64，所以不是没传进去，而是布局本来就满足 64 B 对齐。复核了 S1 V16 的 NOOP 判定。

### 合判：pin_feasible = no

    规则：pin_feasible = yes 当且仅当 ① ② ③ 都成立，且不需要改 RTL 或 litex 生成器
    代入：① yes（A 5/5 + 复算 5/5）  ② yes（B2 与 V0 逐位相同）  ③ no（B3 = V0，NOOP）
          → ③ 不成立 → pin_feasible = no
    另一条单独满足：4 个 build 只改 .c 与 make 变量，未触碰 .sv/.v 与 litex 生成器。

已知代价（供 planner 引用）：即使 ① 成立（等大 + symvec 相等），A 的 F2 = 2.1242pp（> 0.5pp）——等大对能消掉配对差里的布局项（spread 0.0066pp），但消不掉绝对水位在 5 个位置间的 2.12pp 跨距。
即：钉住布局能钉住一个具体 build，钉不住任意位置同一水位。

## 2 L2 逐位可除：bit_exact_div_free = yes

诊断 build D1（不是候选，标 DIAG）：把 x[i]/s 改成 x[i]*(1.0f/s)（倒数预算一次），其余逐字不动。

| 项 | 值 |
|---|---|
| bios.bin | b0e0e29bb2c016ae4b0eccdbdb97ec26f1150e459f7cae063f094b238e350a24 (46044 B) |
| sim_rom.init | 0fe5230927ca1f87917f682b4b73ff75766eb9b3cb62d621ff5ea58fbf6e62a4 |
| digest | 1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8 |
| 与 V0 逐位一致 | 是（== 1b815094…c868e7d8） |
| quantize 内 __divsf3 点位 | 2 条（peak/127.0f 与 1.0f/s；逐元素除法消失） |
| session_cycles | 6,853,740（-4.6044 pp vs V0） |

判定：digest 没变 → bit_exact_div_free = yes（除法可用“预算一次倒数”替代而保持逐位一致）。
口径：这是 1 个 build 的经验事实，不是对输入空间的证明；它证明的是“本模型本用例的 3208 个逐元素除法可被 x*(1/s) 逐位替代”。
D1 的 −4.60pp 含布局漂移（ROM 46,044 vs 46,020；A 包 σ_layout 量级 ±5.75pp），只作上限估算参考，不作为收益。

## 3 与 SC2/SC3 的关系（两句话，不许混）

* SC2 已淘汰 L2 作为杠杆：div_share = 14.0461% < 20% → L2_ELIMINATED_SC2。即使 bit_exact_div_free = yes，可削减份额也只有约 14%。
* SC3 未淘汰 L1：r² = 0.9693 ≥ 0.50；但 pin_feasible = no（③ NOOP）意味着 L1 的执行路径必须换，不能靠调对齐旋钮钉住水位。

## 4 证据索引

| 用途 | 路径 |
|---|---|
| 插桩 build 原始 console | S2/C/runs/P2/console.log、S2/C/runs/P1/console.log |
| 无除 build 原始 console | S2/C/runs/D1/console.log |
| 归一化摘要（=V0） | S2/C/gates/{P1,P2,D1}/console.norm、digest.txt |
| 单实例证据 | S2/C/runs/{P1,P2,D1}/pgrep.txt（前 0 / 后 0） |
| 数值总表 | S2/C/results.json、S2/C/ibus-points.csv |
