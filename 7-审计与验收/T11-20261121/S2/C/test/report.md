# S2-T-C · 独立验收报告（tester，全新实例，只起一次）

    task_id: S2-T-C   round: 1   role: tester（fresh，禁 fork）
    manifest: S2/C/candidate/manifest.json  created_at 2026-11-21T18:17:08.590Z  status=frozen  round=1
    dispatch.round = 1   →  E6 同值（本 task 首轮，无上一轮可继承）
    workroot: D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付
    未运行 Vsim、未重编、未改任何被测文件；只写 S2/C/test/**

本轮测的就是上面这一份 manifest，不是别的：它的 5 个 build（P1/P2/B2/B3/D1）+ 3 份 md + results.json + ibus-points.csv。
下面每一行的数都是我**自己算的**；凡是我无法自算的（objdump 点位、bios.bin 字节），我写明"报告级证据"。

## 0 一句话结论

程序侧全部数值（digest、Q0/子块、闭合、div_share、OLS、体积、SHA）**独立复算通过**；
三处被 planner 点名的数值不一致已裁定：X1 = compact 返回错、md 对；X2 = md 的"少执行条数"写错 156 条（实质结论不变）；X3 = 第二变量"不可识别"而非"无变异"。
另发现 2 处**报告未登记**的口径问题（D6 探针开销 ×2、D7 两处近似措辞），均不改变任何判决数。

## 1 三清单逐条判定

### functional

| id | 判定 | 实测值 / 证据（自算路径） |
|---|---|---|
| **F1** | **PASS** | 用 `runs/{P1,P2,D1}/console.log` 原文按 `norm_console.py` 规则**自己重跑归一化**：三个 build 的 body SHA-256 均 = `1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8`（= V0），且与 `gates/<bid>/console.norm` **逐字节相同**；TOKEN=5 / hidden=80 / logits=1280 / `CPU_COMPLETE count=5 p1=1 p2=4 p3=26` 齐；`$readmem … not found` **0** 次。证据 `evidence/A6-digest-recompute.txt` |
| **F4** | **PASS** | Q1/Q2/Q3 取自 P2 的 `S2PROBE` 行自求和：272,884+48,577+2,692,100 = **3,013,561**；closure_before = 3,013,561/3,029,674 = **0.994682** ∈[0.98,1.00]。closure_after 两读法：包内 **0.990555**、严格 **0.992618**，都 ∈[0.98,1.00]。unattributed：包内 3,609.2 = 0.1191%；**严格读法 9,861.1 = 0.3255%**，仍 ≤0.5%（见 D6）|
| **F5** | **PASS** | 三腿自洽：静态 2 点（报告 §3.1，bios.elf 不在交付树 → 报告级证据）；微基准自算 cpd=(1,048,730−528,416)/4096=**127.0298**；dynamic=142+3,208=**3,350**；div_cycles=**425,549.8**；div_share=**14.0461%**。div_cycles(425,550) ≤ Q2+Q3(2,740,677)；div+其余分块=3,013,561 ≤ Q0=3,029,674，未出现 div_cycles 大于 q_elem+q_scale。证据 `evidence/A3-divshare.txt` |
| **F6** | **PASS** | 26 点自回归：b=**0.592765**（报 0.5928）、a=**5,642,276.80**、r²=**0.9692869**（报 0.969287，Δ=1.1e-7 ≪1e-4）、pp/MB=**8.2506**、最大残差 A/A3 −102,147.7 逐点对上；n=27 稳健性 0.5932/0.969058 亦复现。证据 `evidence/A4-A5-ols.txt` |
| **F7** | **PASS** | 两句都在：`quantize-split.md` §3.3「div_share = 14.0461% < 20% → 写 L2_ELIMINATED_SC2」；`ibus-fit.md` §2「r² = 0.9693 ≥ 0.50 → 不写 L1_ELIMINATED_SC3；L1 保留为可测杠杆」 |

### engineering

| id | 判定 | 实测值 / 证据 |
|---|---|---|
| **E1** | **PASS** | 2 个 `.sv` 的 SHA 我自己重算，与 `sha-before.txt`/`sha-after.txt` 三方相同；交付树内无 synth/place/route/STA 产物；`S2/` 内无 `*.o/*.elf/*.init`。证据 `evidence/E1-E5-sha.txt` |
| **E2** | **PASS** | `S2/` 实测 **789,110 B**（去掉我的 test/）= 0.75 MiB ≤ 20 MiB；无 `S2/work/`、无 `S2/C/work/`；manifest **两栏都在**（`delivery_bytes_excl_test`=82,113、`delivery_bytes_total`=783,137）。偏差 D2：两栏各**少计 5,973 B**（= candidate/manifest.json 4,315 + notes.md 1,658），与 plan §11-D2「不含 test/」的口径说明不符，但不触发 20 MiB 门 |
| **E3** | **PASS** | `S2/A/**` 112 个文件最新 mtime = 2026-11-21T17:57:23Z < 本包 manifest 创建 18:17:08Z → 实现期间 A 未被写；`S2/` 内 `验收结论.json` 0 个、`*.html` 0 个；2 个只读 `.c` SHA 前后一致。覆盖限制：plan §11 未记 A 的文件 SHA，故本项以 mtime 窗口 + 只读源 SHA 代替（照实说明，不冒充 SHA 比对）|
| **E4** | **PASS** | `runs/{P1,P2,D1}/pgrep.txt` 各自 pre=0 / post=0（另有 seconds=19.9–21.8、complete=True）|
| **E5** | **PASS** | `WORKFLOW.md`、`relay/IMPLEMENTER-CARD.md`、`relay/MAIN-CARD.md` 三方 SHA 相同；另核 relay/ 全部 4 个文件 mtime 均早于本 task 开始（≤2026-11-21T12:21Z），无运行期写入 |
| **E6** | **PASS** | manifest.round = 1 = dispatch.round = 1 |

### system

| id | 判定 | 实测值 / 证据 |
|---|---|---|
| **S1** | **PASS** | 三份报告都有「数字代入 + 判定句」：quantize-split §2/§3.3、ibus-fit §2、l1-l2 §1 合判/§2/§3。判定句一律带精确数（0.994682 / 0.1191% / 14.0461% / 0.9693 / 8.2506 / no）。偏差 D7：两处**非判定句**用了近似词（`ibus-fit.md:62` "≈124k cycles"、`l1-l2-feasibility.md:52` "约 14%"），已登记，不影响判定数值 |
| **S2** | **PASS** | `ibus-fit.md` §4 存在，且与 `pairs.csv` 的**结构事实**逐条对上：3 对 ibus 完全相等（2,737,856 / 2,737,856 / 2,896,832）、5 对 Δ_pair = −1.7295/−1.7335/−1.7345/−1.7361/−1.7317（spread 0.0066pp）、少执行指令 ⇒ 非取指项。唯一数值瑕疵：§4 写 122,171，pairs.csv 实测 **122,015**（差 156，见 X2）→ 登记为不一致项，不推翻 S2 |
| **S3** | **PASS** | `quantize-split.md` §5：「本包不产生收益、不出候选、不写收据」；`notes.md` 同义句；`does_not_claim` 5 条。实测也确无收据/HTML |

## 2 自算项 A1–A6（命令与输出）

全部由一个 Node 脚本直接读原文计算（不调用实现者的中间脚本、不读其结论数）；输出落 `test/evidence/`。

**A1 分块与闭合**（源：`runs/P2/console.log` 的 `S2PROBE` 行）

    raw: S2PROBE q0=3029674 q0c=142 q1=272884/142 q2=48577/142 q3=2692100/142 \
         n16=109 n8=17 noth=16 nall=142 nsum=3208 ov=0 bench256=3757 div4096=1048730 add4096=528416
    Σ = 272884+48577+2692100 = 3013561
    closure_before = 3013561/3029674 = 0.994682      (报 0.994682 ✔)
    c_read = 3757/512 = 7.337891                      (报 7.337891 ✔)
    closure_after(包内) = (3013561-12503.8)/3029674 = 0.990555   (报 0.990555 ✔)

**A2 unattributed**（分母必须是 Q0）

    raw_gap = 3029674 - 3013561 = 16113  = 0.5318% of Q0
    unattributed(包内) = 16113 - 12503.8 = 3609.2 = 0.1191%   (报 3,609.2 / 0.1191% ✔)
    unattributed(严格) = 16113 - 6251.9  = 9861.1 = 0.3255%   ← 见 D6

**A3 div_share**

    cycles_per_div = (1048730-528416)/4096 = 127.029785
    dynamic_count  = 142 + 3208 = 3350
    div_cycles     = 127.029785 × 3350 = 425549.8
    div_share      = 425549.8/3029674 = 14.0461%        (报 14.046% ✔)
    腿分解: Q2 = 142×cpd = 18038.2 ; Q3 = 3208×cpd = 407511.6 ; 合计 425549.8 ✔
    计数一致性: 109+17+16 = 142 = nall ✔ ; 109×16+17×8 = 1880 ≤ Σn=3208
      （其余 16 次调用共 1328 次除法；Σn 只能取 console 的 nsum 字段，属单一来源，如实标注）

**A4 OLS（26 点，V0 移出）**

    n=26  Σxx=5.84268e12  Σxy=3.46333e12  Σyy=2.11799e12
    b = 0.59276507  (报 0.5928，Δ −3.5e−5)
    a = 5642276.80  (results.json 同值)
    r² = 0.969286892  (报 0.969287，Δ −1.1e−7)
    最大 |残差| = A/A3 (ibus 2675392) → −102147.7   (报 −102,147.7 ✔)
    n=27 稳健性: b=0.5932, r²=0.969058   (报 0.5932 / 0.969058 ✔)

**A5 pp/MB**

    pp/MB = 0.59276507 × 1e6 / 7184546 × 100 = 8.2506   (报 8.2506 ✔)
    （若用四舍五入后的 b=0.5928 代入同样得 8.2506）

**A6 锚点**

    V0: ibus 2,556,800 / session 7,184,546 / bios a785f142…e823a59c / ROM 46,020 B（A/pairs.csv + profile §5）
    P1/P2/D1 digest 自算 = 1b815094…c868e7d8（三个都对）

## 3 不一致项 X1–X3（expected / got）

| # | 位置 | expected（自算/源） | got（原文） | 裁定 |
|---|---|---|---|---|
| **X1** | 截距 | a = **5,642,276.80** | `ibus-fit.md` §2 = 5,642,276.80（对）；`results.json` = 5,642,276.8（对）；**compact 返回 = −19,737.99（错）** | compact 返回错；交付物（md + results.json）与自算一致。用 V0 点反代：5,642,276.80 + 0.592765×2,556,800 = 7,157,858 → 残差 +26,688，正是表中 V1/V2/V3 同 ibus 行的残差 26,687.5。S2/C 内 grep 无 `19737`/-19,737 字样 → 该错值不在交付树内，属返回通道笔误 |
| **X2** | Δinstr | C1−A1 = 3,990,928 − 3,868,913 = **−122,015**（5 对全同，pairs.csv 的 `delta_instr` 列亦为 −122,015） | §4 写「少执行 **122,171** 条」 | 122,171 = 122,015 + 156，而 156 = |δ|/4 × calls(matmul) = 6×26（plan §9.2 的填充执行量）。即把"填充自身执行的 156 条"加到计数器实测值上当成实测。**实测 = 122,015**；结论（差 −1.73pp ≈ 124,293 cycles 来自少执行指令而非取指）不受影响。登记为 ibus-fit §4 的局部数值瑕疵 |
| **X3** | rom_bytes | 26 点里 16 个 S1 点 **rom 缺失**（ibus-points.csv 空列）；可核对到的 rom 至少 5 个不同值（V0 46,020；A 5 个 build 46,140；S1-T-C 参考 build 48,644；profile §5 变体 46,044/45,972/45,996） | §3 写「rom_bytes 在可识别子集内无变异（A 全为 46,140 B）…第二变量不可识别」，同行的控制拟合计 n=26、r² 与主拟合 6 位相同 | 「不可识别」这半句**正确**；「无变异」只能限定在 10 个 A 点，不能覆盖 16 个 S1 点 —— 那 16 点是**缺值**不是**不变量**。n=26 且 r² 六位相同只可能是给缺值填了常数（常数回归元不改变 b/r²，属数学恒等，不是"无变异"的证据）。该对照行明写「不参与判定」，故不动 r²=0.969287、b=0.5928 与任何 gate |

## 4 我另登记的问题（任务书未点名，供 planner 台账）

| 编号 | 内容 | 量化影响 | 是否动判决 |
|---|---|---|---|
| **D2** | manifest 两栏体积各少 5,973 B（= candidate/ 两个文件），与「excl_test = S2/C 全树字节」不一致 | 82,113→88,086；783,137→789,110（+0.76%） | 否（≪20 MiB） |
| **D6** | 探针开销按 `c_read × 2 × events` 计（events=852=3 块×2 读×142 次调用），**×2 无出处**；console 只给 `bench256`/`q0c`，`events` 本身也要靠"3 块×2 读"推。严格读法（一次读一次 c_read）下：probe=6,251.9，unattributed=**9,861.1=0.3255%**，closure_after=**0.992618** | 报告值偏乐观 6,252 cycles（0.206% of Q0） | 否：F4 的两个门槛在严格读法下仍成立（0.3255≤0.5、0.9926∈[0.98,1.00]）。**但**若完全不扣探针（0.5318%）F4 会失守，所以这条扣减是判决相关的，必须留痕 |
| **D7** | 两处近似措辞（`ibus-fit.md:62` ≈124k cycles；`l1-l2-feasibility.md:52` 约 14%），均非判定句，精确值在同页另行给出 | 无 | 否 |
| **R5** | 任务书 §2-R5 记 31 calls > 30 | — | 记 `BUDGET_WARNING`，不判 FAIL（照裁定执行） |

## 5 planner 裁定 R1–R4 的执行核对

- **R1**：P1/P2 的 Q0（3,029,674 / 2,957,567）与 S1 的 2,228,145 **只对照**：quantize-split §1/§4 与 results.json `s1_reference.note` 都写了「不同 build，只对照，不相加、不混算」；全文无两套数相加/混算的算式。
- **R2**：unattributed 分母确为**本 build 的 Q0**（0.1191% = 3,609.2/3,029,674），未用 session 当分母。
- **R3**：只核证据与措辞 —— ① 从 pairs.csv 自算：5/5 对 rom_bytes 相等（46,140）且 symvec_sha256 逐对相等、两侧 sim_rom_init 两两不同 → yes；② manifest 的 B2 bios = `a785f142…e823a59c` = profile §5 的 V0 值 → yes；③ B3 bios 与 B2 逐位相同 → NOOP → no。合判代入写清、且**没有**由 C 报告宣布 L1 淘汰（l1-l2 §3 只写"执行路径必须换"），与 R3 一致。
- **R4**：限定句在（l1-l2 §2「1 个 build 的经验事实，不是对输入空间的证明」+「不是对输入空间的证明」口径段），未升格为「除法可无损消除」。

## 6 独立性声明

- 未读实现者与 planner 的对话；未读 `candidate/notes.md` 之外的叙述性材料作为判据（notes 只用于核对"改了哪些文件"）。
- 未运行 Vsim、未重编、未调用实现者的脚本；归一化是我按 `S1/T-B/tools/norm_console.py` 的规则**重新实现**后从原始 console 复算的。
- 未修改任何被测文件；本轮只新增 `S2/C/test/{report.md,evidence/*.txt}`。

## 7 判定汇总

functional F1/F4/F5/F6/F7 全 PASS；engineering E1–E6 全 PASS；system S1/S2/S3 全 PASS。
无 functional FAIL。X1–X3 均为局部数值/措辞瑕疵（其中 X1 还不在交付树内），不改变 div_share / r² / 斜率 / 截距 / 闭合五个判决数。

VERDICT: PASS
