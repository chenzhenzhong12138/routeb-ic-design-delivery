# S8-B · 真正的基线缺口（gap.md）｜r1 修订版

    task_id: S8-B   role: implementer   round: 1   run: 20261125T114711Z-t11-s8
    本文件在 r0 版基础上按实测核销 G-5、重分类 G-3、核销 G-2；修正记录见 §6。
    只读包：未启动 Vsim / native_nano，未编译，未改任何源码。

## 1. 要回答「相对课程基线快多少」，最少还缺哪几件

需要同时具备：① baseline 在 12 题上的三指标记录；② C0 在同样 12 题上的三指标记录；③ 两边同一聚合口径。

②**已有且已复算**：S1/T-D/parent-12.csv 12 行 + 12q/<NN>/console.log 逐题重算，差 0（见 s1-recompute-12.csv）。
①**缺**：baseline 只有 1 题（status.json.runs=1，question=一加一等于几）。
③**不同**：课程按逐 case/seed 比值取几何平均（rubric.json:192），本项目 profile §5 是 6 题等权算术平均。

## 2. 仍然成立的缺口（按「补一件要多久」升序）

| 编号 | 类别 | 缺什么 | 在哪补 | 最小动作 | 估算时长（依据） | 证据（文件 + 字段/数值） |
|---|---|---|---|---|---|---|
| G-4 | 口径不符（跑了但聚合不同） | 课程口径的收益聚合：逐 case/seed 比值按冻结权重取**几何平均**；本项目是 6 题等权算术平均 | 纯算术，不需新数据 | 用已有逐题比值按几何平均重算一列，不与算术平均混写 | ≈2 min（12 个比值一次幂运算） | rubric.json:192 原文「逐 case/seed 比值按冻结权重取几何平均」；本项目口径 profile.md §5「6 题等权平均 + 中位数 + 最差题」 |
| G-1 | **从未跑过** | baseline 在 12 题上的三指标记录（0/12） | 新 build_root（profile.md §1）+ 12 题 ROM；Vsim 用包内 obj_dir/Vsim（aab301bb…） | 用 baseline 的 bios.bin/bios.elf 跑 rom12.py 生成 12 题 ROM，再 run1.py 逐题跑 Vsim（anchor=bare），逐题记 session/TTFT/decode | 单题 17.7–39.1 s（S8-A B/../A/verdict.md §6 实测四题 wall 17.7/26.1/39.1/22.0 s）→ 12 题串行 ≈ 3.5–8 min + 12 次 ROM 生成 | baseline status.json：status=TRANSCRIPTS_COLLECTED、runs 长度=1、question=一加一等于几；包内递归无 qNN 目录、无逐题 console（tester §2 同结论） |
| G-6 | **待确认**（无工程解） | 课程是否认可某一个主指标（P1/P2/P3 三选一） | 不在工程侧 | 需课程/教师确认记录 | 不可由本包估时 | rubric.json:166 只写「优化前确定主指标：P1…P2…P3…」，全文无指定字段；合同快照目录无确认件（见 contract-check.md §0） |

## 3. 已核销 / 已重分类（不是删除，逐条留痕）

| 编号 | v0 原判 | r1 实测 | 现判 | 证据（路径 + 本包实算值） |
|---|---|---|---|---|
| G-5 | 「baseline 的 Vsim 二进制本体不在包内，只有 status.json 声明」，补法是「从 S7-artifact12/preflight 拷一份」 | baseline 包内就有本体：8-本轮实验/nano-fixedrom-baseline-1794284177187099883/soc/gateware/obj_dir/Vsim，**11,848,488 B，SHA256 = aab301bb…f224cf**，与归档 preflight 同 SHA | **已核销（v0 误判，不是缺口）**。v0 判错原因：只读了同包 status.json 的 simulator_sha256 声明字段，没进 soc/gateware/obj_dir 列目录，把「没查」当成「缺件」；所谓「拷一份」只是把同一 SHA 的另一个副本搬过来，不补任何东西 | 本包 r1 实算：Get-FileHash obj_dir/Vsim → aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf，Length=11848488（命令与输出见 B/evidence-r1.md §1） |
| G-3 | 「S1 的 12 题原始 console 通道」归为**记录缺失**（理由：旧范围只允许进 parent-12.csv） | console 通道在树内可读：S1/T-D/console-lines/00..11.txt 与原始 12q/<NN>/console.log 都可读；本包 r1 用 12q/<NN>/console.log 逐题重算 12 题 session/TTFT/decode | **已重分类：不是记录缺失，是 v0 范围未进；现已可复用（无需新跑）**。逐题差：session 12/12 差 0；TTFT 12/12 差 0；decode 12/12 差 ≤ 0.003334（per_token_decode_x100 取整所致，容差 0.005）；console.log 的 SHA 与 S1/T-D/raw/parent12.json 每例 runs0.console_sha256 12/12 相同 | B/s1-recompute-12.csv（12 行，diff 列全 0 或 ≤0.003334）；bind 列 = 12q/<NN>/console.log 的 SHA256，逐题等于 raw/parent12.json 的 console_sha256 |
| G-2 | 「C0/V5 源码 SHA 只留引用值，本包自复算 1/3」 | r1 只读进入旧 workroot src/：combo_nano.c = **b3ccf5cb…6658225b / 11,195 B**，V5_nano.c = **1f8ade4e…883512 / 11,721 B**，与 profile §4 逐字一致 | **已核销（记录级缺口，已补算；不是身份不符）**。identity.csv 两行改为实算值；三条链源码 SHA 自复算 3/3 | 本包 r1 实算：Get-FileHash + Length（命令与输出见 B/evidence-r1.md §2）；比对基准 profile.md §4 表 |

## 4. 三种缺口的归类（v1）

- **记录缺失（跑过但没留）**：**0 条**。v0 的三条（G-2/G-5/G-3）已分别核销或重分类，理由见 §3。
- **从未跑过**：**1 条**，G-1（baseline 的 12 题）。这是唯一需要真正启动 Vsim 的缺口。
- **口径不符（跑了但分母/定义不同）**：**1 条**，G-4（几何平均 vs 等权算术平均）。另注：M0 认证轮对 V5 的 −10.5537% 属「不同比较」，不是口径缺口，不能拿来做基线。
- **待确认**：**1 条**，G-6（课程主指标），合同未指定，缺确认记录。

## 5. 已得 / 上限（不用完成度 %）

| 件 | 已得 / 上限 | 依据（文件 + 数值） |
|---|---|---|
| baseline 12 题逐题记录 | **0 / 12** | baseline status.json：runs 长度=1；包内无 qNN 目录 |
| baseline 的 Vsim 本体 | **1 / 1**（v0 误判为 0/1） | obj_dir/Vsim 11,848,488 B / aab301bb…（evidence-r1.md §1） |
| C0 12 题逐题记录 | **12 / 12** | S1/T-D/parent-12.csv 12 行 |
| C0 12 题「ROM / 输入 / 题面 / Vsim / 计时」可复用 | **12 / 12 题全过** | B/reuse-audit.csv（5 列逐题「是」）+ s1-recompute-12.csv（差 0） |
| C0 12 题原始 console 通道 | **12 / 12**（v0 记 0/12） | 12q/<NN>/console.log 的 SHA 与 raw/parent12.json 逐题相同 |
| V5/A0 12 题逐题记录 | **12 / 12** | S7-artifact12 A/runs/A0/q00..q11 |
| 三条链源码 SHA 本包自复算 | **3 / 3**（v0 为 1/3） | baseline 3d45d0a4… / C0 b3ccf5cb… / V5 1f8ade4e…，见 identity.csv |
| 12 题题面 SHA 全表落盘 | **12 / 12** | B/term-manifest-12.csv |
| 课程确认的主指标 | **0 / 1** | rubric.json:166 无指定字段 |
| baseline 与 C0 同口径可比的 12 题对照组 | **0 / 12** | 一边 0/12，一边 12/12 |

## 6. v0 → v1 修正记录

| 编号 | v0 原判（错在哪） | 实测（本包 r1 自己算） | r1 现判 | 证据路径 |
|---|---|---|---|---|
| G-5 | 把「baseline 缺 Vsim 本体」当缺口，并给了「从 preflight 拷一份」的补法 | obj_dir/Vsim 存在：11,848,488 B / aab301bb…f224cf | 已核销（v0 没进 obj_dir 看，只读了 status.json 声明） | 8-本轮实验/nano-fixedrom-baseline-1794284177187099883/soc/gateware/obj_dir/Vsim；B/evidence-r1.md §1 |
| G-3 | 把「S1 原始 console 通道」归为记录缺失 | 12q console 通道在树内，12 题重算 session/TTFT 差 0、decode 差 ≤0.003334 | 已重分类：范围未进 → 已可复用，无需新跑 | S1/T-D/raw/parent12.json + 12q/<NN>/console.log；B/s1-recompute-12.csv |
| G-2 | C0/V5 源码 SHA 只留引用值，自复算记 1/3 | combo 11,195 B / b3ccf5cb…；V5 11,721 B / 1f8ade4e… | 已核销（与 profile §4 一致，非身份不符） | 旧 workroot src/combo_nano.c、src/V5_nano.c；B/evidence-r1.md §2 |
| identity baseline 行 | note 写「Vsim 二进制不在包内(仅 status.json 声明)」 | 同上 | vsim 列改为包内路径 + SHA + 字节 | B/identity.csv 第 1 行 vsim_sha256 列 |
| gap §4/§5 | 记录缺失 3 条、自复算 1/3、baseline Vsim 0/1 | 见 §4/§5 | 记录缺失 0 条、自复算 3/3、baseline Vsim 1/1 | 本文件 §2–§5 |

## 7. 边界

- G-1 的时长是用 S8-A 本轮实测单题 wall 外推的**估算**，只用于排序，不是承诺。
- G-1 是否开跑由 planner 决定（profile §6 结论 B 才要求补测）；本包未启动任何仿真，未产生新周期数。
- 本文件所有数字要么来自已封存记录并标了文件/字段，要么是本包 r1 的实算输出（命令与输出原文见 B/evidence-r1.md）。
