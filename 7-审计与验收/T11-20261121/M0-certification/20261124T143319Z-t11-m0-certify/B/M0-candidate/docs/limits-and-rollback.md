# 限制、未完成项、V5 回退

## 1. 限制（这些不是"待办"，是结论的适用范围）

| # | 限制 | 后果 |
|---|---|---|
| L1 | **固定模型**：Nano 固定 ROM 的 12 道冻结题，权重与题面固定 | 结论不外推到别的模型/题集；换题必须重跑 |
| L2 | **只有 12 题**（q00–q11） | 不是全量评测；统计量只有等权均值/中位数/最差题 |
| L3 | **仿真一轮**：Vsim 行为级、1 MHz 时钟模型 | 周期数可比，墙钟/吞吐不可比；不代表板测 |
| L4 | **不分离算法与布局**：收益同时来自指令条数减少与静态站点布局（NOP 填充位置） | "纯算法归因"不成立；要分离必须另做布局消融，本轮**未做** |
| L5 | 面积/时序 Δ=0 是**由硬件身份证推出**（零 RTL 改动，`.sv/.v` 改动数 0），不是重新综合实测 | 不得写成"实测零代价" |
| L6 | 单实例：同一时刻只允许一个 Vsim | 并发会互相污染计数器；`run1.py` 检测到已有 Vsim 直接 exit 2 |
| L7 | 包内只带 **q09** 的运行期内存映像（`images/q09/`） | 复现其他 11 题需要另外准备该题的 `sim_mem_*.init`（`sim_mem_2.init` 逐题不同） |

## 2. 未完成项（本轮**没有**做，写清楚以免被读成"已完成"）

| # | 未完成项 | 补齐条件 |
|---|---|---|
| U1 | **功耗/能耗未测**（≠0，≠"无代价"） | 需要板测或功耗模型；本轮无此条件 |
| U2 | **1000 条算子性能板未封存** | 属算子路径，不是整件 Nano；本轮明确不补（不得据此加分） |
| U3 | **物理门未闭**（无 synth/place/route/STA，按 ROUTE 不做） | 需另立硬件身份，代价最大，本轮禁止 |
| U4 | **C2 覆盖 2/12** | 为其余 10 题各产一次 C0 运行并绑定身份 |
| U5 | **布局消融未做**（见 L4） | 另做 NOP 站点消融，本轮未做 |
| U6 | **重新构建路径未打包**（`tools/build4.py` 需完整源树） | 需要 chain/course/src 全树；本包刻意不含 |
| U7 | 其余 11 题的 `sim_mem` 映像未随包 | 从该题归档 preflight 取，记 SHA |

## 3. V5 回退（怎么退回 A0）

回退**不需要重编译**，因为包里同时带了 A0 的 bios 与源码：

```bash
PKG=<包根绝对路径>
RUN=<新的空运行目录>
mkdir -p "$RUN/rom/A0"
cd "$PKG"
python3 tools/rom12.py --root "$PKG" --bid A0 --questions 09 --out "$RUN/rom/A0"
python3 tools/run1.py  --root "$PKG" --bid A0 --q 09 --out "$RUN/runs/A0/q09" \
        --rom "$RUN/rom/A0/q09.init" --cap 180
```

即：把 `--bid M0` 换成 `--bid A0`。身份自检（回退成功的样子）：

| 判据 | 回退到 A0 后应为 |
|---|---|
| `bin/A0/bios.bin` SHA256 | `125210f5…177b`（46,132 B） |
| q09 ROM `init_sha256` | `3b7c3f86…2215f` |
| q09 digest | `c66bd521…318e`（与 M0 相同，输出不变） |
| q09 session | `7,126,919` 周期（回到父版水平） |

**源码级回退**：`source/A0_V5_nano.c` 就是 V5 全文；
`source/M0_vs_A0.patch` 是 V5→M0 的逐行差异，反向应用即回到 V5（`patch -p1 -R`，见 §4），
这条差异登记闭合了"V5→M0 父链 diff 未登记"。

## 4. 补丁怎么用（单向与反向）

```bash
cd "$PKG"
mkdir -p /tmp/diffchk && cp source/A0_V5_nano.c /tmp/diffchk/M0_combined_nano.c
cd /tmp/diffchk
patch -p1 < "$PKG/source/M0_vs_A0.patch"     # A0 → M0，应与 source/M0_combined_nano.c 逐字节相同
patch -p1 -R < "$PKG/source/M0_vs_A0.patch"  # 反向：M0 → A0
```

`M0_vs_C0.patch` 用法相同（以 `C0_baseline_combo_nano.c` 为左件）。两份补丁都已在打包时实测可 `patch -p1` 应用。

## 5. 一句话边界

本包能证明的是"**在固定模型、12 题、仿真层上，M0 可被独立复现且与 V5 逐位一致**"；
不能证明"正式晋升"，也不能证明"功耗为零"。
