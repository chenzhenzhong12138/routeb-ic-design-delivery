# S7-A · candidate/notes

    status: BLOCKED(env)   frozen: NO
    本文件记录「做到了哪一步、卡在哪、留下了什么」，不声称任何收益、不给出任何配对结论。

## 1. 改了什么

| 文件 | 性质 | 说明 |
|---|---|---|
| A/src/combined_nano.c | **新增**（12,413 B / 270 行 / c20ddd35…284c0） | M0 = V5_nano.c + T10 的两个 hunk（新增 matmul_q；session 投影段 6 次 quantize→1 次） |
| A/src/patches/normalized-t10.patch、normalized-p3.patch | 新增 | 把两个上游 patch 的 WSL 转义头/注释行去掉，hunk 正文一字不改（可直接 patch -p1） |
| A/src/patches/dM.patch、dQ.patch | 新增 | 双差判据用的差分（V5→M0、Q0→M0） |
| A/identity.md、A/merge.md、A/src/sha256.txt、A/builds.csv、A/build-commands.md、A/self-check.md、A/artifacts.csv | 新增 | 身份与复现证据 |

**没有改动任何既有文件**：S4/S6/T10/T11 既有件、8-本轮实验、.sv/.v、WORKFLOW.md、relay/** 全部零写入。

## 2. 为什么这么做

- 三个源的 SHA 与 profile §3.1 逐字节相同（combo b3ccf5cb…、quant 2b586357…、V5 1f8ade4e…），先钉身份再谈构建。
- 两条父链必须机械复现、不许「已知」：Q0 = combo + T10 patch、A0 = combo + p3 patch，两者复现结果都逐字节相同。
- M0 只允许是「两个 delta 的正交叠加」：用 dM/dQ 反打回做机械判据，比人眼看 diff 可靠。

## 3. 预期收益（**不是本轮结论**）

M0 的预期是把 T10 的「6 次 quantize→1 次」搬到 V5 上；能省多少必须由 B 包的受控配对给，本包不测、不配对、不算 pp。

## 4. 已知风险

1. **M0 未经编译**：没有 riscv 交叉编译器，语法/宏展开/内联行为都未验证。V5 与 candidate 的投影段上下文虽逐字节命中，但编译期仍可能出现类型/命名冲突（如 matmul_q 与 V5 的局部变量同名）。
2. **未做冒烟**：因此 profile §9 S7-SC2 的另一半（M0 冒烟逐位一致）未验，本包**不能**声明 combine=OK。
3. 行尾坑：本机 git 默认开启 autocrlf，本轮所有 patch 应用都显式关掉才拿到逐字节相同；换环境复现时务必照 build-commands.md 写。
4. 本包没有产出任何 rom，B/C 包若现在就开工会缺符号表——B 的配对判据依赖 A4 的 nm 表。

## 5. 下一步（给 planner）

解封（可写 D:\RouteB-work + 可启 WSL）后按 A/build-commands.md 逐节跑完 A3–A5 即可补齐交付清单：
四组裸建（4 次）→ nm/objdump 取证 → 逐题 ROM 绑定（4 成员 × 12 题，不跑仿真）→ q02 冒烟 4 次串行。
