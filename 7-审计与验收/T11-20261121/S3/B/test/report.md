# S3-B · tester 验收报告（round 0，全新实例，只起这一次）

    task_id   : S3-B
    role      : tester（独立复算；未读任何 notes.md，未跑任何新仿真）
    round     : 0（首次，无上一轮可继承）
    run       : 2026-11-22T094256Z-t11-s3
    判据来源  : relay-runs/2026-11-22T094256Z-t11-s3/profile.md §6/§9、plan.md §3/§11（只认这两处）
    冻结清单  : S3/B/candidate/manifest.json（status=frozen，touched_files=[]，candidate V5）
    被测身份  : T=46,228 B，k=3（matmul/norm/rope），C=Q2-combo/裸 45,996 B，A=V5/裸 46,132 B
    work_root : D:\RouteB-work\T11-20261121-S3（全部构建/运行在交付树外）
    本包写入  : 仅 S3/B/test/**（report.md + evidence/5 个文件，合计 24,318 B）；未改任何候选、未写收尾产物

**与上一轮的差异**：无。round 0，manifest 首次冻结（frozen_at 不在 manifest 内，但 status=frozen 且
`work_root`/`verification` 字段齐全；A/r1 的草案 manifest 与此件不是同一份，我已按 B 件测）。

---

## 0. 结论先行

| 项 | 结论 |
|---|---|
| **测量有效性** | **valid**（等大、pin_common、bit-exact、k=3、σ_th 达成、known_offset 已扣，六项全过；见 §1） |
| **阈值判定** | **F1 PASS / F2 FAIL / F3 FAIL / F4 PASS / F5 PASS**；F1_12Q = NOT_APPLICABLE |
| **工程** | E1–E6 全 PASS |
| **系统** | S1 PASS / S2 PASS（记口径债）/ S3 PASS（证据由我补）/ S4 NOT_APPLICABLE（产物未到） |
| **overall** | **FAIL**（WORKFLOW §5：任一 functional FAIL → 整体不得 PASS） |
| **FAIL 的性质** | **能力天花板，不是实现缺陷**；route_review = true，机械依据见 §7 |
| **§9 落点** | Δ_cum = 9.1187 ∈ [9.0, 10.0) → **SC4**（「卡在档线下方，交 S4」）；SC1/SC2b 不适用；SC2 的「Δ<10.000」括号与此重叠，**SC4 更具体、优先** |

---

## 1. 结论一：测量有效性 = valid（判据逐条，全部我自己算）

| 判据 | 我的数 | 结论 |
|---|---|---|
| 等大 | 6 个 bios.bin 全 **46,228 B**；6 个 sim_rom.init 全 104,013 B（×4/9 = 46,228）；6 个 sha 互不相同 | 过 |
| 裸建先于 T（E6） | C0 **45,996** / A0 **46,132** → T = 46,132+96 = 46,228（%4=0，调整 0 次）；comp 232/96 均 ≥0 且 %4==0 | 过 |
| pin_common | 我自己跑 `riscv64-unknown-elf-nm`：229/229 符号名全在两侧、**地址与尺寸真实差异 0 处**（4 条表面差异是同名 local/global 配对的假象，nm 原始行逐字相同）；9 个热区符号全在、全一致；排除集空 | 过 |
| bit-exact | 我自己按 bit-exact-v1 规则重算 6/6 = `1b815094…c868e7d8`；TOKEN 5 / hidden 80 / logits 1280 / `count=5 p1=1 p2=4 p3=26` | 过 |
| k≥3 | 3 个上下文各 1 对，共 6 build | 过 |
| σ_th | median Δ = **4.6581**，spread = **0.0016** → σ_th = max(0.0066, 0.0016) = **0.0066**；Δ ≥ 2σ_th = 0.0132 | 过 |
| known_offset 扣除 | 保守 4,524 cyc = **0.0630 pp** 已从 Δ 扣掉（严格 2,652 cyc/0.0369 pp 另存）；adjusted = **4.5952** | 过 |

补充可信度证据：三个上下文的 Δ 只差 0.0016 pp（0.03%），而同一批代码**非配对**口径只有 1.5395 pp —— 说明 v4 配对确实把布局噪声压住了。

---

## 2. 结论二：阈值判定（F1–F5，每条给我自己算的数）

### F1 · bit-exact —— **PASS**
- 6/6 build 摘要 = `1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8`（我自己重算，不是抄 console.norm.digest）。
- TOKEN 行 5 / hidden 元素 80 / logits 元素 1280 / `CPU_COMPLETE count=5 p1=1 p2=4 p3=26`，6/6 相同；宽度告警 0 条。
- token 序列 6/6 都是 92,16,15,8,4。
- ⚠ **ISSUE-1（记录在案，不改变 F1）**：`runs/*/console.log` 的每条 STUDENT_NATIVE_ 行以 CR(0x0D) 起始；冻结的
  `tools/norm_console.py` 只 `rstrip('\r')`（去尾不去头）。**原样**喂冻结脚本会得到 `sha256("\n")=01ba4719…`（一行都没识别到），
  记录的 `1b815094…` 只有在先去掉行首 CR 后才能复现。内容逐位一致成立，但「用冻结脚本原样复现」不成立。
  → 报告/S4 必须写明「归一化前 `tr -d '\r'`」或把 console 存成无 CR 形态。脚本本身与 S2 逐字节相同（未改规则）。

### F1_12Q · 12 题 —— **NOT_APPLICABLE**（复核成立）
12 题目录 `…-1794286018612642703\00..11` 每目录只有 case-status/console/image-manifest/rom-policy/rtl-reuse/runner.log；
递归找 `*.init`/`sim_mem*` = **0 个**（我自己扫的）→ 无镜像字节，造不出等大配对 build。
本入口也确实只跑单一冻结 session（6/6 build 同一 digest）。→ 按 profile §6.1 判 N/A，不是降阈值。

### F2 · P3 周期降幅 r ≥ 36.0% —— **FAIL**
| 上下文 | op3(C) | op3(A) | r |
|---|---:|---:|---:|
| matmul | 1,251,789 | 917,295 | 26.7213% |
| norm | 1,251,775 | 917,252 | 26.7239% |
| rope | 1,251,763 | 917,284 | 26.7206% |
median **r = 0.267213 = 26.72%**，spread 0.0033 pp。**26.72% < 36.0% → FAIL**。同时按 §2.2 阶梯，36% 也不够 F3（F3 需 r ≥ 38.254%）。

### F3 · session 降幅 ≥ 10.7000 pp —— **FAIL**
pp(x) = 100(x−7,184,546)/7,184,546（唯一分母），Δ_gain = pp(C) − pp(A)：

| 上下文 | session(C) | pp(C) | session(A) | pp(A) | Δ_gain |
|---|---:|---:|---:|---:|---:|
| matmul | 7,260,890 | +1.0626 | 6,926,184 | −3.5961 | **+4.6587** |
| norm | 7,258,594 | +1.0307 | 6,923,929 | −3.6275 | **+4.6581** |
| rope | 7,199,064 | +0.2021 | 6,864,470 | −4.4551 | **+4.6571** |

median **+4.6581**，spread 0.0016，σ_th 0.0066，扣 known_offset 0.0630 → **adjusted +4.5952**，
累计受控 = 4.5235 + 4.5952 = **+9.1187 pp**。

- 按任务书定义（累计口径）：**9.1187 < 10.7000 → FAIL**，差 1.58 pp（远大于 2σ_th = 0.0132，不是测量误差）。
- 按 profile §6 的字面（Δ_gain = pp(C)−pp(A) 本对）：**4.6581 < 10.7000 → 同样 FAIL**。**两种读法都 FAIL**，结论不受口径影响。
- 落点：**SC4**（9.0 ≤ 9.1187 < 10.0）——「卡在档线下方，交 S4 决策，不得自行宣布达标」。SC1(<20%) 不适用；SC2b(33.919–38.254%) 是 r 带、也不适用。

### F4 · 单点回退 ≤5%（10 格 × 3 上下文 = 30 格）—— **PASS**
逐格 (A−C)/C 我自己从 5 个 TOKEN 的 elapsed 算：**全部为负（候选更快）**，最大格
**(A−C)/C = −2.9161% @ norm/step4/interval**，远未触及 +5.0%。30 格与 `regression.csv` **逐行 0 处不一致**（含 c/a 计数）。
（实现者报「最大 −2.92%」，复算一致；q0/q3/q9 的 6 例按 §6.1 = N/A。）

### F5 · Δinstruction / Δibus / Δdbus —— **PASS**
三列逐 build 齐全（pairs.csv 的 instructions / ibus_bytes / dbus_bytes，我逐 build 与 console 核对 0 处不一致）：

| 上下文 | Δinstr | Δibus | Δdbus | Δop3 | Δop3/Δinstr |
|---|---:|---:|---:|---:|---:|
| matmul | −139,571 | −207,168 | −83,816 | −334,494 | 2.397 |
| norm | −139,571 | −207,168 | −83,816 | −334,523 | 2.397 |
| rope | −139,571 | −207,168 | −83,816 | −334,479 | 2.396 |

known_offset 推导可复算：C 侧补偿 232 B = 58 words，落在 26 次 P3 必经的 expert 首行 → 58×26 = **1,508 条**，×3 cyc = **4,524**，
= **0.0630 pp**（严格差分 232−96 = 136 B = 34 words → 34×26 = 884 条 = 2,652 cyc = 0.0369 pp）。
**用的是更保守的 1,508 条 / 0.0630 pp**（扣得更多），与 profile §4「known_offset_cycles = 3×Δinstr」一致；strict 版另存 results.json，未参与 adjusted。
注：3 cyc/instr 在这对上是高估（实测 2.40 cyc/instr），所以扣得比真实需要更多 —— 方向是保守的，不改判定。

---

## 3. 三处口径风险的判读（planner 指定必答）

### 3.1 「受控增量 / 累计受控 / 裸交付绝对」不许混用 —— 我的判定
四个可算的数（全部我自己算）：

| 名字 | 数值 | 含义 | 能否进结论 |
|---|---:|---|---|
| 受控增量（raw） | **+4.6581 pp** | 同一 T、同一上下文、pin_common 通过的配对 Δ | 可用，是**唯一的干净增量** |
| 受控增量（adjusted） | **+4.5952 pp** | 上面扣 0.0630 known_offset | 可用，推荐作为「V5 相对 combo 的受控贡献」 |
| 累计受控 | **+9.1187 pp** | 4.5235（S2 冻结受控值）+ 4.5952；两个受控增量相加 | 可用，但**含「可加性假设」**（两个 4.5x 不是同一 T 上直接测的） |
| 裸交付绝对 | **7.2762%**（裸 V5 6,661,785 vs X0）/ **1.5395%**（vs 父版 6,765,949） | 实际交付二进制的绝对降幅 | 可用，**必须带 ±2.12 pp 布局抽签限定** |
| padded 绝对（results.json 的 `cumulative_absolute_pp`） | **3.6275 pp** | 6,923,929 那个**加了填充的 A build** 的 pp | **不可当作交付数**，只是水位 |

- **会不会被误读**：**会，中高风险**。`results.json` 把 `cumulative_chained_pp: 9.1187` 与 `cumulative_absolute_pp: 3.6275` 并列，
  后者名字里的 "cumulative_absolute" 极易被读成「V5 的累计绝对收益 = 3.63 pp」，而它既不是受控增量、也不是交付二进制的绝对降幅（7.28%），
  而是「padded A build 相对 X0 的 pp」，纯落位产物。字段 note 写了 "not a controlled number"，但字段名与 9.1187 并列本身就是误读入口。
  建议：**改名 `padded_A_water_level_pp` 并移出 delta_gain 块**（本轮我不改包，只记录）。
- **可进报告的准确措辞（一句，可直接抄）**：

> **本包量到的是受控增量：V5 相对同 T 同上下文的 combo 为 +4.60 pp（raw 4.6581，扣 known_offset 0.0630 后 4.5952）；接上 S2 的受控分量得累计受控 9.12 pp（4.5235+4.5952，两个受控增量相加，非同一 T 直测）；而实际交付二进制（裸 V5 6,661,785）相对 X0 7,184,546 的绝对降幅是 7.28%、相对其父版 combo 6,765,949 是 1.54%——三者不可互换，裸交付的绝对值含 −1.84 pp 的布局抽签（受控 9.1187 − 绝对 7.2762），量级与 S2-HANDOFF 记载的 ±2.12 pp 同阶。**

（-1.84 pp 与 ±2.12 pp 是我自己算的：9.1187 − 7.2762 = 1.8425。）

### 3.2 known_offset 的保守口径与严格差分
- 两套都给了：保守 **1,508 条 / 4,524 cyc / 0.0630 pp**；严格 **884 条 / 2,652 cyc / 0.0369 pp**（results.json `known_offset.strict_differential`）。
- **adjusted 用的是更保守的 0.0630**（扣得更多），符合「只许用更保守的那个扣」。
- 报告必须写明用了哪一个：**"adjusted = median − 0.0630（保守：C 侧 58 words×26 calls 全记，含两侧同有的 K=96 B 的 24 words；严格差分只 34 words）"**。
  若换成严格口径，adjusted 会变成 **4.6212**（更高，更有利）—— 本包没这么取，方向正确。

### 3.3 绝对值不许混用（上面已覆盖）+ 一条同源风险
X0 = 7,184,546 本身就是 **S2 的 padded V0（rom 46,020）**，不是裸基线；所以所有「绝对 pp」都活在 padded 世界里，
只有**同 T 配对差**是干净的。任何把 7.28% 与 9.12% 相加/平均的写法都是错的。

---

## 4. engineering（E1–E6，逐条证据行）

| id | 我的证据 | 判定 |
|---|---|---|
| **E1** | 交付树 `.sv/.v` **2,102** 个，newest mtime 2026-11-19T18:05（run 起点 11-22T17:42 之前），run 后被写过 **0** 个；work_root 44 份日志搜 synth/openroad/nextpnr/yosys/place_/route_ → **0 命中** | **PASS** |
| **E2** | S1（252 文件）/S2（255 文件）run 后写入 **0**；抽 3 个 8-本轮实验 目录（baseline 39 文件 / combo 37 / 12题 74）run 后写入 **0**；既有 `验收结论.json` 8 份全 11-19/11-20，新增 **0**；既有 `*.html` 21 份 newest 11-20，run 后变更 **0** | **PASS** |
| **E3** | S3/ 共 50 文件 **145,987 B（0.139 MiB）**；其中 `delivery_bytes_excl_test` = 44 文件 **107,887 B（0.103 MiB）**、`delivery_bytes_total` = 50 文件 145,987 B —— 两栏都 ≤20 MiB；`*.o`=0 `*.elf`=0 `Vsim`=0 `*.init`=0，无 `S3/work/`；bios.elf/*.o/Vsim/sim_rom.init 全在 `D:\RouteB-work\…-S3` | **PASS** |
| **E4** | 13 条受保护路径逐条算 SHA+mtime：**13/13 mtime 全在 run 起点之前**（列表见 evidence/03），配合 E2 的递归零写入 | **PASS** |
| **E5** | 6 次运行 pgrep 前/后 = **0/0 ×6**；收尾 `pgrep -c Vsim` = 0 | **PASS** |
| **E6** | 裸建表（C 45,996 / A 46,132）先于 T 算式；T = max+96 = 46,228，%4=0，**调整 0 次**；comp 232/96 均 ≥0 且 %4==0（我直接读 bios.bin 字节数，不采信自报） | **PASS** |

E4 的限制要写清：planner 没有给 before-SHA 清单，所以「SHA 前后全等」只能以 **run 后零写入 + 现算 SHA 存档** 等价证明。

---

## 5. system（S1–S4）

- **S1 PASS**：三指标齐全且主指标 session —— TTFT **3,948,902 → 3,716,603**（matmul；norm 3,947,412→3,715,052；rope 3,911,216→3,678,993）；
  per_token_decode **827,940.25 → 802,338.50**（norm 827,738.75→802,162.50；rope 821,905.25→796,312.50）；session 6 列全给且在表里加粗。
  三指标在三个上下文**同向下降**（TTFT −5.88~−5.94%，decode −3.09~−3.11%，session −4.61~−4.65%），不是单点侥幸；`metrics.csv` 与我复算 **0 处不一致**。
- **S2 PASS（记口径债）**：机制表 4 行（gate/up 双列合并、down 双列、标量外提、silu+requant），每行给「预期省 / 实测分摊 / 差额 / 判定」；
  差额超 10% 的两行（gate/up −10.8%、down −48.9%）都写了原因，并用**交付口径**总量 −139,571 条对静态模型 −152,360 条复算 → **−8.4%（≤10%）** 收口；
  §4 另外做了 cycles 对账（Δop3 −334,494 / Δinstr −139,571 = 2.40 cyc/条，说明 3 cyc/instr 不能用）。
  **口径债**：三行的「预期/实测」是**指令数**不是 cycles（profile S2 原文要 cycles）；且探针三行合计 −5,885 条/次 vs 交付口径 −5,368 条/次，
  逐行分摊覆盖不了交付总量（silu 段 helper 零改动却 −2,517 条/次 = 探针自身抬高）。总量对账成立，故判 PASS，但逐行 cycles 分摊该在 S4 报告里降级表述。
- **S3 PASS（证据由我补）**：四项齐全 —— Δarea=Δpower=Δ时序=0（纯软件）+ Δinstr −139,571 / Δibus −207,168 / Δdbus −83,816 / Δdma 0。
  **但包内没有 `.sv/.v` SHA 清单**（只给了 Vsim 的 sha），S3 要求「附 .sv/.v SHA 未变证据」——这条由我独立补：2,102 个 `.sv/.v`，run 后写入 0（evidence/03）。
  另记 ISSUE-2：side-effects.md §2 把 `Δop3 = −334,494` 写在 C 中位数 1,251,775 / A 中位数 917,284 同一行，两中位数之差是 −334,491，−334,494 是 matmul 的配对差（norm −334,523 / rope −334,479）；0.006% 量级，不改判定。
- **S4 NOT_APPLICABLE**：`S3-HANDOFF.md` 是 planner §7 收尾产物，本轮尚不存在，无法判「三段各 ≥1 条带证据路径」。
  素材已具备：已确认（等大 46,228/6 sha、pin_common 229/229、6/6 bit-exact、pgrep 0/0）／给 S4 的输入（受控增量 4.60、累计受控 9.12、裸绝对 7.28±2.12、V5 源 sha 1f8ade4e…）／仍未解（12 题镜像字节、helper 段 59.08% 无可削减空间、pp/r 实测 17.43 vs 模型 16.146 的偏差来源）。

---

## 6. S3-A 遗留声明的独立复核（A 没有 tester，本轮补）

| 声明 | 我的复核 | 结论 |
|---|---|---|
| combo 身份 = 45,996 B / op3 1,160,018 / session 6,765,949 / instr 3,760,500 | 归档 `…-final-stride_rne15…/console-000.log` 逐字：session **6,765,949**、instr **3,760,500**、op3 **1,160,018**、p1/p2/p3 = 1/4/26 ✓；裸建 C0 的 bios.bin = **45,996 B**，sha 前 16 位 = `026855f44d763dc6` = control.json 的 bios_sha256 ✓ | 成立 |
| 与 `S2/B/pairs.csv` 的 combo 行比对 | **比对不了**：S2 pairs 无 op3 列，也没有 session=6,765,949 的行；`W1K`（profile §5 称 combo 控制组）是 padded 重建（rom 46,252 / session 7,063,696 / instr 3,763,316） | ISSUE-3（文档错指，数值本身成立） |
| S2 的 4.5235 | 从 S2 pairs 三对复算：4.5226 / 4.5242 / 4.5235 → median **4.5235** ✓ | 成立 |
| V5 源 sha = 1f8ade4e…3512 | work_root 的 `build/A0` 与 `build/V5` 两处 nano.c 均为 11,721 B / `1f8ade4e…3512` ✓；控制组源 11,195 B / `b3ccf5cb…8225b` ✓ | 成立 |
| instr-budget 三段 3,503 / 13,764 / 6,030 | **无法独立复算**（A/r1 未留 C3P/V5P 原始 console）；只能用机制表 C3P 列 ÷26 得到 3,503.0 / 13,764.8 / 6,030.3 自洽 | 记为「实现者自报 + 内部自洽」，不进交付数 |

---

## 7. route_review = true 的机械依据（一句可核 + 一条限定）

**机械依据（可算式）**：`ceiling.total_pp = 4.5235 + 16.1460 × 0.377 = 10.6105 < 10.7000`（16.1460 = 100×1,160,018/7,184,546，
0.377 = gateup 14.07% + down 23.63% 的 op3 周期占比）。即**机制 100% 兑现也到不了 margin** → 不再是「再修一轮」。

**限定（必须一起写，否则这句会被反打）**：10.6105 依赖 profile §2.2 冻结的 **16.1460 pp/单位 r**；而本包实测 pp/r = **17.4323**
（4.6581 / 0.267213，比模型高 **+7.97%**）。用实测换算，ceiling 会是 `4.5235 + 17.4323 × 0.377 = 11.10 pp > 10.70`。
所以：
1. **F3 = FAIL 的主要依据必须是实测** `9.1187 < 10.7000`（gap 1.58 pp ≫ 2σ_th 0.0132），而不是 ceiling；
2. 「结构性不可达」这句在当前证据下**只在冻结线性模型内成立**；建议 S4 的措辞写成「实测 9.12 pp（兑现 76.5% of 6.087 pp 模型上限），
   即使按模型 100% 兑现也只有 10.61 pp；实测 pp/r 比模型高 8%，故 ceiling 一句须标『模型内』」；
3. 附带：plan §11.3 把 37.7% 标成「(指令口径) gateup 15.03+down 25.88」——那两个数相加是 **40.91%**，不是 37.7%；
   37.7% 实际来自 r0 的**周期**口径 14.07+23.63。用 40.91% 会得 11.13 pp。这是 §11.3 的标注错误（数值 0.377 选对了，标签错了）。

**另**：F2 26.72% 按 §9 落在 **SC2 带**（20%≤r<33.919%），SC2 原文「不得收工」。planner 选择停下（plan §11.2）的正当性
**不来自 SC2**，而来自 ceiling + helper 段两次实测为负；这属于「明确判定做不到并停下」的 brief §5 出口，**应由 S4/main 追认**，
tester 不替 planner 追认，只记录此处存在一条 band 冲突（SC2 的 Δ<10 括号与 SC4 的 9–10 重叠，SC4 更具体）。

---

## 8. 我发现的问题清单（不改包，只登记）

1. **ISSUE-1（高，流程）** 归一化输入含行首 CR：冻结脚本原样跑 = `01ba4719…`，记录值需去 CR 才能复现（6/6 我复现了）。内容逐位一致 → F1 不受影响。
2. **ISSUE-2（低，记账）** side-effects.md §2 的 Δop3 −334,494 与同行的 C/A 中位数不自洽（应为 −334,491；或分列三上下文 −334,494/−334,523/−334,479）。
3. **ISSUE-3（中，文档）** profile §5「W1K 是 S2 的 combo 控制组」错指：W1K 是 padded 重建（session 7,063,696），combo 身份 6,765,949 只在归档 console 里。
   S2 pairs 无 op3 列，故任务书要求的「与 S2 pairs 的 combo 行比 op3」机械上做不到。
4. **ISSUE-4（高，结论措辞）** ceiling 10.6105 是模型内数，实测 pp/r 高 8%；route_review 的主依据要用实测 9.1187，ceiling 只作「模型内上限」。§11.3 的 37.7% 标签错（40.91 vs 37.70）。
5. **ISSUE-5（中，口径）** 机制表逐行是**指令数**不是 cycles，且探针三行合计 −5,885/次覆盖不了交付 −5,368/次（silu 段被探针抬高 2,517）；建议 S4 报告把逐行分摊降级为「探针口径」，只用总量对账（−8.4%）。
6. **ISSUE-6（低，命名）** `results.json.cumulative_absolute_pp` 名字会被误读成交付绝对值（实际 7.2762）；建议改名 `padded_A_water_level_pp` 并移出 delta_gain 块。

---

## 9. 我写了什么

`S3/B/test/report.md`（本文）+ `S3/B/test/evidence/`：
`01-recompute.txt`（全部自算表 + 30 格回退 + pairs/regression/metrics 逐字段交叉核对，0 处不一致）、
`02-bit-exact.txt`（6/6 摘要重算 + ISSUE-1）、`03-tree-checks.txt`（E1–E6 原始输出，含 13 条受保护路径）、
`04-pin-common.txt`（我自己的 nm 复核）、`05-legacy-check.txt`（combo 身份 / 4.5235 / V5 sha / 12 题 N/A）。
未改候选、未写 `S3-REPORT/HANDOFF`、未碰 `8-本轮实验`/`S1`/`S2`、未跑任何仿真。

---

## 10. 交回元数据

```json
{"schema_version":1,"role":"tester","task_id":"S3-B","batch_id":null,"round":0,
 "status":"FAIL","runtime":"dsh","runtime_id":"test-s3b",
 "dimension":"integrated",
 "dimensions":{"functional":"FAIL","engineering":"PASS","system":"PASS"},
 "route_review":true,
 "artifact_paths":["B/test/report.md","B/test/evidence/"],
 "next_dispatch_path":"7-审计与验收/relay-runs/2026-11-22T094256Z-t11-s3/dispatch.json",
 "problem":null,
 "metrics":{"measurement_valid":true,"delta_gain_median_pp":4.6581,"delta_gain_adjusted_pp":4.5952,"spread_pp":0.0016,
   "r_op3":0.267213,"cumulative_pp":9.1187,"bare_v5_vs_X0_pp":7.2762,"f2":"FAIL","f3":"FAIL","f4":"PASS","f5":"PASS"},
 "usage":{"tool_calls":29,"elapsed_seconds":1680}}

VERDICT: FAIL
```
