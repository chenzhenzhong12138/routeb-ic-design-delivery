# S8-B · r1 证据（evidence-r1.md）

    task_id: S8-B   role: implementer   round: 1   run: 20261125T114711Z-t11-s8
    本文件只做一件事：把 r1 五步用到的命令原文、输出原文、一句结论落盘，供第三人逐条复算。
    未跑仿真、未编译、未改源码、未写回旧目录；对旧 workroot 只做只读哈希（未拷贝、未改）。

## 1. baseline 的 Vsim 本体（核销 G-5）

命令（只读哈希；Windows 侧 Node 标准库，等价于 Get-FileHash -Algorithm SHA256）：

    const h = p => crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex");
    p = "8-本轮实验\nano-fixedrom-baseline-1794284177187099883\soc\gateware\obj_dir\Vsim"
    h(p) ; fs.statSync(p).size

输出原文：

    D:\...\8-本轮实验\nano-fixedrom-baseline-1794284177187099883\soc\gateware\obj_dir\Vsim | aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf | 11848488

目录事实：该路径位于 baseline 包内（soc/gateware/obj_dir/），是 r1 允许范围内的只读访问。

结论：**baseline 的 Vsim 本体在包内，SHA256 = aab301bb…f224cf，11,848,488 B，与归档 preflight/Vsim 同 SHA**。r0 写「Vsim 二进制不在包内(仅 status.json 声明)」是事实错误——当时只读了同包 status.json 的 simulator_sha256 字段，没有进 obj_dir 列目录。G-5 因此核销（v0 误判），见 gap.md §3/§6。

## 2. C0 / V5 源码实算（核销 G-2）

命令（同上方法，只读；路径来自 profile §4，r1 任务书 §1 明确放行）：

    h("D:\RouteB-work\T11-S7-followup-20261124T071008Z-t11-s7-followup\src\combo_nano.c")
    h("D:\RouteB-work\T11-S7-followup-20261124T071008Z-t11-s7-followup\src\V5_nano.c")

输出原文：

    ...\src\combo_nano.c | b3ccf5cb4f48245a32cb0a37995ad2cfce868f5c0408cb9c0fc2764f6658225b | 11195
    ...\src\V5_nano.c    | 1f8ade4eadbb6009c466a695760062801c0de76627d696b760fcc12423883512 | 11721

结论：两条与 profile.md §4 表逐字一致（b3ccf5cb… / 11,195 B；1f8ade4e… / 11,721 B）。**不是身份不符**，是 r0 没算；G-2 核销，identity.csv 两行改为实算值，三条链源码自复算 = 3/3。

## 3. S1 的 12 题三指标重算（重分类 G-3）

数据源：8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703/<NN>/console.log（12 份，只读）；
绑定证据：S1/T-D/raw/parent12.json 的 cases[i].runs0.console_sha256；
对比对象：S1/T-D/parent-12.csv 的 ttft_cycles / per_token_decode_x100 / session_cycles 三列。

解析规则（与 profile.md §5 同义，不自创）：
- session = 行 STUDENT_NATIVE_CPU status=0 count=N cycles=0:<abs> 的绝对累计；
- TTFT = 行 STUDENT_NATIVE_TOKEN step=0 elapsed_cycles=0:<x>；
- decode = 相邻 step 的 elapsed_cycles 差值的算术平均（区间数 = 步数 − 1）。

输出原文（12 行，逐题；完整机器可读版 = B/s1-recompute-12.csv）：

    00 sess=4629536/4629536 dS=0 ttft=2538186/2538186 dT=0 dec=697040.666667/697040.670000 dD=-0.003333 bind=OK steps=4
    01 sess=4617386/4617386 dS=0 ttft=2527558/2527558 dT=0 dec=696533.333333/696533.330000 dD=0.003333 bind=OK steps=4
    02 sess=3729137/3729137 dS=0 ttft=1774218/1774218 dT=0 dec=651563.666667/651563.670000 dD=-0.003333 bind=OK steps=4
    03 sess=7419025/7419025 dS=0 ttft=2921362/2921362 dT=0 dec=749572.500000/749572.500000 dD=0.000000 bind=OK steps=7
    04 sess=7416832/7416832 dS=0 ttft=2917543/2917543 dT=0 dec=749843.500000/749843.500000 dD=0.000000 bind=OK steps=7
    05 sess=7416390/7416390 dS=0 ttft=2918017/2918017 dT=0 dec=749690.833333/749690.830000 dD=0.003333 bind=OK steps=7
    06 sess=13215771/13215771 dS=0 ttft=4446863/4446863 dT=0 dec=876868.000000/876868.000000 dD=0.000000 bind=OK steps=11
    07 sess=12610685/12610685 dS=0 ttft=4058377/4058377 dT=0 dec=855208.000000/855208.000000 dD=0.000000 bind=OK steps=11
    08 sess=11996095/11996095 dS=0 ttft=3673790/3673790 dT=0 dec=832207.700000/832207.700000 dD=0.000000 bind=OK steps=11
    09 sess=7238747/7238747 dS=0 ttft=4064743/4064743 dT=0 dec=793444.000000/793444.000000 dD=0.000000 bind=OK steps=5
    10 sess=7224214/7224214 dS=0 ttft=4053533/4053533 dT=0 dec=792613.250000/792613.250000 dD=0.000000 bind=OK steps=5
    11 sess=5821936/5821936 dS=0 ttft=2916162/2916162 dT=0 dec=726386.500000/726386.500000 dD=0.000000 bind=OK steps=5
    all-zero rows: 12 /12

结论：**session 12/12 差 0、TTFT 12/12 差 0、decode 12/12 差 ≤ 0.003334**（per_token_decode_x100 整数取整所致，远小于 derive-metrics.md 的 0.005 容差）；12 份 console.log 的 SHA256 与 raw/parent12.json 每例 console_sha256 12/12 相同。
→ G-3 从「记录缺失」重分类为「v0 范围未进，现证据表明可复用、无需新跑」；C0 十二题的计时口径与 profile.md §5 同义，可复用判定不变（12/12）。

「差 ≤0.003334」的量化：0.003334 × 12 题中最大者 = 0.003333（q00/q02 为 −0.003333，q01/q05 为 +0.003333），全部 < 0.005。

## 4. 每条结论的证据落点（对 B-S1 的整改）

| 结论 | 证据（文件 + 字段/行 + 数值） |
|---|---|
| 三条链源码 SHA 3/3 实算且与冻结值一致 | identity.csv 第 2 列/第 3 列；本节 §1 §2 输出原文；比对基准 profile.md §4 |
| baseline 只有 1 题记录（0/12） | baseline status.json：status=TRANSCRIPTS_COLLECTED、runs 长度=1、question=一加一等于几、ttft_cycles=3,859,315 |
| baseline Vsim 在包内 | 本节 §1：obj_dir/Vsim 11,848,488 B / aab301bb… |
| C0 12 题记录 12/12 且可复用 | reuse-audit.csv（5 列逐题「是」）+ s1-recompute-12.csv（12 行差 0） |
| C0 12 题计时口径同 profile §5 | s1-recompute-12.csv 的 diff_session/diff_ttft/diff_decode 三列 + 本节 §3 解析规则 |
| V5/A0 12 题记录 12/12 | S7-artifact12/20261124T095634Z-t11-s7-artifact12/A/runs/A0/q00..q11（12 个目录，本包 r0 已点数） |
| 课程主指标未确认 | rubric.json:166（只写「优化前确定主指标」，无指定字段）；contract-check.md §1 |
| 聚合口径不同 | rubric.json:192（几何平均）vs profile.md §5（6 题等权算术平均） |
| 5% 回退门 | rubric.json:195 |
| 3d45d0a4 非课程指定基线 | rubric.json 全文无 SHA 字段；S0/PARENT-CHAIN.md §0（项目内部口径） |

## 5. 边界

- 本节所有哈希与重算都是只读操作；未启动 Vsim/native_nano，未编译，未生成 ROM，未写回任何旧目录。
- 未进入 r1 任务书 §1 未列出的目录；对旧 workroot 的两个 .c 只读、只哈希，未拷贝、未改。
- 12 题重算用的是 8-本轮实验/…-1794286018612642703/<NN>/console.log（封存原件），不是派生文本；与 S1/T-D/console-lines/*.txt 属同一轮，但本包以原件为准。
