# S8-B · 独立测试报告（test/S8-B/report.md）

    task_id: S8-B   role: tester（独立，未看实现者推理过程）   round: 0   run: 20261125T114711Z-t11-s8
    判据: profile.md §3 §7 §8 §10 + tasks/S8-B/test.md
    只读包：未跑仿真/构建，未改任何 .c/.cu/.sv/.v，只写 test/S8-B/

## 1. 一句话结论

**FAIL。** 12 项判据中 10 项通过，**B-F4 与 B-S1 各有 1 处不实**：B/gap.md 的 G-5「baseline 的 Vsim 二进制本体缺、包内只有 status.json 声明」被目录清单直接推翻——baseline 包内 `soc/gateware/obj_dir/Vsim` 就是 Vsim 本体（11,848,488 B，SHA256 = aab301bb…f224cf，我实算）。缺陷局部、可一次修复；三条链身份、12/12 题复用的主体结论不受影响。

## 2. 三条链水位（全部为本包实算，不采信实现者 csv）

| 链 | 源码（实算路径） | SHA256 / 字节 | bios.bin SHA256 / 字节（实算） | Vsim | 12 题逐题记录 |
|---|---|---|---|---|---|
| baseline 3d45d0a4 | 8-本轮实验/nano-fixedrom-baseline-1794284177187099883/student_mini_native_nano.c | 3d45d0a4587ebcc0489f97835dd874781648d9c4561bbe0e044ad8e197cbd1e6 / 10,684 | a785f1420368fbb5ba5932d17654975dd83fc5a1dbd9b1e8b01d8f71e823a59c / 46,020 | aab301bb…f224cf（**包内 obj_dir/Vsim 实算 MATCH**，非"仅声明"） | **0/12**：递归清单无 qNN 目录，仅 console-000.log（1 次运行）+ status.json(runs=1) |
| C0/combo b3ccf5cb | D:\RouteB-work\T11-S7-followup-20261124T071008Z-t11-s7-followup\src\combo_nano.c | b3ccf5cb4f48245a32cb0a37995ad2cfce868f5c0408cb9c0fc2764f6658225b / 11,195 | 026855f44d763dc68b8db1af2666a915f9da50cdc6d4427844bad39a1909f248 / 45,996（build\C0） | aab301bb…（S1 逐例 parent12.json 自带 simulator_sha256） | 12/12（S1/T-D/parent-12.csv，2026-11-21 FROZEN） |
| V5/A0 1f8ade4e | 同上/src/V5_nano.c | 1f8ade4eadbb6009c466a695760062801c0de76627d696b760fcc12423883512 / 11,721 | 125210f59af14f930acec3062b48bfde68f949963d0f8c5d964564ef5cab177b / 46,132（build\A0） | aab301bb…（S7-artifact12 preflight 实算 MATCH） | 12/12（S7-artifact12 A/runs/A0/q00..q11） |

**与 B/identity.csv 的差异**（值不改判定，记录等级要改）：
- identity.csv 里 C0/V5 的 source_bytes 写作 `NA(未读源文件)`——我按任务书要求进 §2 外旧 workroot 实读，得 **11,195 / 11,721 B**，SHA 与 profile §4 逐字一致；identity.csv 的「未复算」标记可以撤销（但实现者当时的范围限制成立，见 §6）。
- baseline 的 Vsim 出处写作「仅 status.json 声明」——**错**，包内就有二进制，见 §1。

## 3. 12 题复用抽核（自选 6 题：q00/q02/q03/q06/q08/q10）

| q | ROM 可定位 + image_sha256（manifest 实读） | prompt_tokens（manifest / 记录） | question_sha256 vs parent-12 | Vsim | 计时口径 | 判定 |
|---|---|---|---|---|---|---|
| 00 | 12q/00/image-manifest.json；8f27d85e…8606c0 | 6/6 | 一致 d2033138… | aab301bb | session=4,629,536=console 绝对累计；TTFT=2,538,186=step0；decode=697,040.67=3 个相邻差均值（尾 228） | 可复用 |
| 02 | 12q/02；916941cb…4fda | 4/4 | 一致 c2defd… | aab301bb | 定义同（本轮未重读该题 console） | 可复用 |
| 03 | 12q/03；4db43392…dd78 | 7/7 | 一致 5339b9… | aab301bb | 同上 | 可复用 |
| 06 | 12q/06；94d74347…6d96 | 11/11 | 一致 b27511… | aab301bb | session=13,215,771=console；TTFT=4,446,863=step0；decode=876,868.00=10 个差均值（尾 228） | 可复用 |
| 08 | 12q/08；69ec3370…aba2 | 9/9 | 一致 39f946… | aab301bb | 定义同 | 可复用 |
| 10 | 12q/10；273538f1…657f | 10/10 | 一致 2eff4b… | aab301bb | 定义同 | 可复用 |

**与实现者判定不一致：1 处（G-5，不是复用表）**；12 题的「可复用」判定与实现者一致，0 处反转。
两处口径提示（不翻判定）：① reuse-audit 的 `rom_sha` 列放的是 manifest 的 image_sha256，不是 ROM 文件 SHA（q00/C 的 sim_rom.init 实算 0adec370…，两者本就不同，任务书允许"已有 SHA256"）；② Vsim 绑定比 B/写的更强：S1 的 `T-D/raw/parent12.json` 每例自带 `simulator_sha256`=aab301bb，不只是同轮 status.json。

## 4. 我判的「真正缺口」

1. **G-1（真缺口，从未跑过）**：baseline 在 12 题上的三指标 0/12。这是唯一需要启动 Vsim 的缺口；时长依据引 S8-A 四题实测 wall（17.7/26.1/39.1/22.0 s）→ 12 题 3.5–8 min 的估算可接受。
2. **G-4（真缺口，口径不符）**：课程按逐 case/seed 比值几何平均（rubric.json:192），本项目 §5 是 6 题等权算术平均。不可互换、不可补算成"课程收益"。
3. **G-6（待确认）**：主指标 P1/P2/P3 无课程确认记录；rubric.json 只有「优化前确定」与「三个指标仍需报告」（166 行），确无指定字段。可留待确认。
4. **G-2（记录级，可撤销）**：C0/V5 源码 SHA/字节在包内只有引用值。我用原件补算成功（11,195 / 11,721），本项不再阻断任何结论，只需把数字补进 identity.csv。
5. **G-3（应降级，不是"记录缺失"）**：S1 的 console 通道就在 `S1/T-D/console-lines/00..11.txt`（树内、可读），我 2 分钟内复算完 q00/q06 的两题三指标。它属于"本包范围未进"，不属于"跑过但没留"；实现者把它归入记录缺失，分类偏宽。
6. **G-5（应删除，不是缺口）**：Vsim 本体在 baseline 包内（obj_dir/Vsim，aab301bb，11,848,488 B）。所谓"从 S7-artifact12/preflight/Vsim 拷贝"只是把同一 SHA 的另一个副本搬来，不补任何缺口。

## 5. 逐条判定

| id | 判定 | 依据 |
|---|---|---|
| B-F1 | PASS（值 3/3） | 三链源码/bios/Vsim 全部由我实算且与冻结值一致（§2）；C0/V5 源码字节的记录空缺已由我补算，属记录级而非身份错 |
| B-F2 | PASS | reuse-audit.csv 12 行、四件判定无空行；我抽核 6 题全过，另 6 题的 manifest SHA / prompt_tokens / question_sha / rom_sha 与表逐一相符（0 处不符） |
| B-F3 | PASS | baseline 包递归清单：无 qNN 子目录、无逐题 console，status.json runs=1、question 单题；目录清单支持 0/12 |
| B-F4 | **FAIL** | G-5 的"缺 Vsim 本体"与包内清单相反；G-3 归类偏宽（console-lines 在树内）。其余 5 项（G-1/G-2/G-4/G-6 + 三类划分）分类、最小动作、时长依据齐 |
| B-F5 | PASS | 11 条结论逐条回 rubric.json：行号精确、引文逐字相符，0 处过度延伸；"主指标待确认"判对（rubric 无该字段）；"3d45d0a4 派生"确为合同未表述 |
| B-F6 | PASS | term-manifest-12.csv 12/12：12 份 image-manifest.json 的 SHA256 与表逐字一致、prompt_tokens 与 manifest 数组长度一致（全量复算，非抽样） |
| B-E1 | PASS | build_root 最新文件 2026-11-25T20:06:24（S8-A），20:30 后 0 个新文件；无 Vsim/native_nano 进程；B/ 内无 .log |
| B-E2 | PASS | 8 个旧文件 SHA 复算不变且 mtime 全早于 2026-11-25（清单见 §5.1）；今日旧目录 0 文件被改 |
| B-E3 | PASS（可证部分） | B/ 引用的目录全部在 implement.md §2 内；identity.csv 明记 C0/V5 源目录"未进入"；未发现全扫产物。否定性命题无法由产物完全证明 |
| B-E4 | PASS（可证部分） | 20:30 后交付树除 B/ 与 test/S8-B/ 外 0 个新文件；未见删除痕迹（删除不可由产物证明） |
| B-S1 | **FAIL（1 处）** | G-5 的"包内只有 status.json 声明"无文件+行/字段来源，且与目录清单相反，第三人无法复核；其余结论均带来源 |
| B-S2 | PASS | 无新增/修改 验收结论.json；INDEX.md（00:24:55）与 5-技术报告/（00:29:42）未动；B/ 未锁档位、未把 C0 记录说成 baseline |

### 5.1 我核过的 SHA 清单

- 三条链 9 件（源码 3、bios 3、Vsim 3）：全部实算，见 §2，与 profile §4 / status.json / S7-artifact12 A/identity.md 一致。
- 旧证据 8 件（实算，mtime 均早于 2026-11-25）：
  - baseline status.json 5c4d10a0424c20980e1293240bda2fa2360fe105c27376ffe4d87f601a781f46（4,777 B, 11-19T14:13:21）
  - baseline console-000.log 6021029082a0c85789538ca069e389525932192a0bb417d82f16c23b8c5515a0（8,685 B, 11-19T14:13:20）
  - S1/T-D/parent-12.csv 2044f27aacd8b3403a8d4cd84fd324ccde925d3a28e065c65d2c99ab44bf6df8（9,837 B, 11-21T18:07:18）
  - S1/T-D/console-lines/00.txt 0d93ea23c2785033ee70325fb71929225899e7aa0dc098f723459c42356a1304（6,127 B）
  - S4/C/runs/q00/A/console.log bd6f06bfb48fb1b04150e213f2540c7c7ecc113ceb1abdeb951938034ee66fd4（7,650 B, 11-22T23:14:21）
  - S7-artifact12/…/freeze-12q.md 5f8bfdea89d09be37abfbf275bb478d2a7963001f4ff44bc15b4d1f7f07816e8（9,290 B, 11-24）
  - baseline sim_rom.init 495d1ebdc636a907d198147ce83072ba0a7e57c52eeaef2639b38bac0abfc9c1（103,545 B）
  - baseline student_mini_native_nano.c 3d45d0a4…cbd1e6（10,684 B）
- 12 份题面 manifest（全量，全部等于 term-manifest-12.csv）：00 a4288cb7…91ad、01 94e20d1f…dc3、02 8a016e9a…ee2f、03 46e0759f…25e5、04 18f87a95…7984、05 70fe9ab5…8f7c、06 88b09a86…dfc3、07 5ef46a5a…0d0d、08 278f1cc5…1c41、09 86425f6d…0820、10 d2016e05…841f、11 55aa7c7f…cca9。
- 12 题题面 question 文本 UTF-8 SHA256 与 parent-12.csv 的 question_sha256 12/12 一致（我逐题算）。

### 5.2 计时反推（2 题，回 parent-12.csv 原始列）

| q | ttft_cycles | console step0 | Σ相邻差 | n 区间 | 差均值 | per_token_decode_x100/100 | session_cycles | console 绝对累计 | 尾 |
|---|---|---|---|---|---|---|---|---|---|
| 00 | 2,538,186 | 2,538,186 | 2,091,122 | 3 | 697,040.67 | 697,040.67 | 4,629,536 | 4,629,536 | 228 |
| 06 | 4,446,863 | 4,446,863 | 8,768,680 | 10 | 876,868.00 | 876,868.00 | 13,215,771 | 13,215,771 | 228 |

结论：session=STUDENT_NATIVE_CPU 绝对累计（含 228 尾）、TTFT=step0 累计、decode=相邻 step 差算术平均——与 profile §5 同义，**C0 十二题的计时口径可复用**。

### 5.3 合同引文核对（11 条）

| # | B/ 结论 | rubric 定位 | 判定 |
|---|---|---|---|
| 1 | 主指标 P1/P2/P3 未被课程指定 → 待确认 | 166 | 引文属实；"待确认"成立 |
| 2 | 三个指标仍需报告 | 166 | 属实（逐字） |
| 3 | 六 baseline 等权平均 | 63 | 属实（逐字子串） |
| 4 | 逐 case/seed 比值按冻结权重几何平均 | 192 | 属实（逐字） |
| 5 | 受约束指标回退 >5% 不能有效晋升 | 195 | 属实（逐字） |
| 6 | HOLD 1 / PROMOTE 2 档位 | 152 | 属实（逐字） |
| 7 | "baseline"全文仅 63、196 两处 | 63/196 | 属实（逐行计数=2） |
| 8 | rubric 无 SHA 字段 | 全文 | 属实（"sha"仅 75 行"原始证据与 SHA"） |
| 9 | token 一致性与开放表达分别检查 | 69 | 属实（逐字） |
| 10 | 真实性争议交教师复核 | 198 | 属实（逐字） |
| 11 | 3d45d0a4 系课程基线无合同依据 | 无 | 属实：rubric 无任何 SHA |

0 处过度延伸、0 处无依据断言。

## 6. 我证不了的项

1. **S8-B 开工前的旧文件 SHA 快照**本包未预置；我用"mtime 早于 2026-11-25 + SHA 与 profile/status 冻结值一致"替代，不能百分百排除"改了又改回同一内容"（概率极低但原理上不可证）。
2. **实现者读过哪些目录（B-E3）**：只能从产物反推，无法证明"没读过未授权目录"。
3. **是否发生过删除（B-E4）**：无删除痕迹，但删除不可由产物证明（回收站/覆盖均不留证据）。
4. **WSL 侧 pgrep**：我只查了 Windows 进程与 build_root 文件时间，未进 WSL 执行 pgrep（只读包不启动 WSL 会话）。
5. **S0/PARENT-CHAIN.md 的派生关系段落**未逐字复核；合同侧只证了"rubric 无 baseline SHA 字段"，内部文档的表述不在合同快照内。
6. **C0/V5 源码的复算依赖 D:\RouteB-work 原件**；该目录若变动，本报告 11,195 / 11,721 无法再复现（当前 SHA 与 profile 一致）。

## 7. 修复建议（一次即可）

1. 改 B/gap.md G-5：删除"缺 Vsim 本体"，改为"包内已有 obj_dir/Vsim（aab301bb，11,848,488 B），无需补齐"；若保留条目，须改写为"归档口径"而非"记录缺失"。
2. 改 B/identity.csv baseline 行 note：Vsim 出自包内 obj_dir/Vsim 实算，不是"仅 status.json 声明"。
3. 顺带把 C0/V5 的 source_bytes 填 11,195 / 11,721（tester 实算值，可复核）。
4. 可选：把 G-3 从"记录缺失"改为"范围未进（console-lines 在树内，5 min 可复算）"。
