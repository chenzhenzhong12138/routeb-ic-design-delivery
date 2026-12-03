# A/test/report-r1.md · S7F-A 复测（同一 tester-a2，round 1）

    被测 manifest: A/candidate/manifest.json frozen_at 2026-11-24T15:57:22+0800（56 条 frozen_evidence，全部重算一致）
    判据: tasks/A/test-r1.md + run/profile.md（阈值未改）
    范围: 只判 A-F7 + 账务修复 + 数值零回归
    复核时间: 2026-11-24T15:58–16:1x；零次构建、零次 Vsim（我自己也没跑）

## 0. 判定

    status: PASS
    A-F7: PASS     data_unchanged: true     A_state: READY
    functional PASS / engineering PASS / system PASS

## 1. A-F7 逐项判（numeric-contract.md，223 行）

| test-r1 判法 | tester 实测 |
|---|---|
| 代码摘录是真行、可 grep 到 matmul_q 与 6 次调用 | 逐行比对通过：M0 src/combined_nano.c 33–42（quantize）、43–61（matmul_q，第 54 行 acc+=…）、226–234（1 次 quantize + 6 次 matmul_q）；A0 V5_nano.c 43–46、205–212；Q0 quant_nano.c 210–218。行号与内容全部相符 |
| 论证 A：int8 乘积范围 / 16×16384=262,144 / 整数无舍入 ⇒ 可结合 | 数值自算：127×127=16129、(-128)×(-128)=16384、16×16384=262,144、2^31/16384=131,072，三项均正确；并明确写出「只保证同一表达式换顺序不变，不保证换算法」的边界。不是一句话糊过去 |
| 论证 B：纯函数 + 定点 rne/saturate + 6 路只读同一 actq、无写入/无别名 | 与源码逐条对上：quantize 无 static/无全局/无随机源，38 行 rne、39 行饱和；actq 为 226 行行内局部量；matmul_q 形参 const int8_t*，函数体只在 54 行读 a[k] |
| 运行级证据必须引本轮、引旧数据即 FAIL | 只引本轮四份 digest（324c7cb8…df7b0×4）与 64/1024 非空、23 52 109 4、count=4 p1=1 p2=3 p3=14；全文无 3,980,419 / 3,800,443 / 7,184,546 任何旧数字（grep 命中 0）；S4/T10 仅作为「未引其数字」的说明出现 |
| 边界句 | 有，且独立成段：「只声明功能逐位不变…不据此声明动态功耗或能耗变化为零；也不声明周期数不变」 |
| objdump 调用点表 | 自己重跑 objdump：C0 0/9/6、Q0 6/3/7、A0 0/9/6、M0 6/3/7，与 §1.5 表逐格相同；M0 的 6 条 jal→matmul_q.constprop.0 地址 4088/40a8/40dc/40f8/4118/4148 与引文完全一致 |

结论：四段齐全、无空转，A-F7 = PASS。

## 2. 数值零回归（靠重算，未重跑）

| 项 | r0 | r1 实测 | 一致 |
|---|---|---|---|
| builds.csv SHA | 5483ff90…29e3 | 5483ff90…29e3 | 是 |
| smoke.csv SHA | 44fbb718…23f3 | 44fbb718…23f3 | 是 |
| bind.csv SHA | bb4c1cf9…4f93 | bb4c1cf9…4f93 | 是 |
| 四份 console.norm.digest | 324c7cb8…df7b0 ×4 | 同值 ×4 | 是 |

- 没有偷偷重跑：build/ 最新文件 15:31:45、runs/ 最新 15:32:59、out/ 最新 15:39:55，r1 期间（15:57 之后）零新文件；
  只有 tools/r1_fix.py 与 tools/manifest_gen.py 在 15:57 更新（改账务脚本，不产生构建/运行）。
- pgrep -x -c Vsim = 0；无新 rom 文件（rom 目录最新 mtime 仍是 15:31:45）。
- manifest 自洽：56 条 frozen_evidence 逐条 sha256 + 字节数重算，0 不符；frozen_at 15:57:22 不晚于当前时间。

## 3. 五处账务

| 声称修的 | 实测 | 判 |
|---|---|---|
| self-check.md 时间戳不再是未来 | 头行改为「2026-11-24T15:55」，文件真实 mtime 15:57:03（r0 的 15:52 > 当时的 mtime 15:39，已消除）；但「由收口脚本回填本文件真实 mtime」的措辞与真实 mtime 差 2 分钟 | 是（措辞小瑕） |
| §5 列出 A-F7 的 r0 缺口 | §5 第 4 条明写「A-F7 在 r0 未写…tester 关键词命中 0…r1 已补」，认账不解释 | 是 |
| build-commands.md / self-check §4 批量删除字面清零 | build-commands.md 对 rm -rf/rmtree/find -delete/pkill 命中 0（r0 那行 rm -rf __pycache__ 已删除）；self-check §4 改写为「未使用任何批量删除命令…三个新脚本命中 0」；三新脚本（build4/rom12/run1）无任何可执行批量删除，仅 build4.py:5、run1.py:5 注释里出现 rmtree/pkill 字样 | 是 |
| 新增 A/builds-notes.md 解释 init_sha256 | 存在，明确 builds.csv=构建默认 sim_rom.init、逐题 ROM 在 bind.csv，并说明不改名的理由 | 是 |
| od-removed.csv 补记 | 新增 3 行（out/identity/{Q0,A0,M0}_from_combo*/nano.c 各 1），与 r1_fix 实际清理的 3 个自建临时文件相符。我 r0 报的「2 个」是我数错，按实测记 3 | 是（以实测 3 为准） |

## 4. 回归的红线复核

- 未改 .sv/.v、未跑物理（r1 无构建/运行，日志无新增）
- 未改 S4/S6/S7/8-本轮实验（r0 已核，r1 无写入动作）
- 交付树仍无构建产物；A/ 下所有新增文件为 .md（numeric-contract.md、builds-notes.md、verify/）
- 未 pkill、未批量删除、单实例（Vsim 计数 0）
- 未申请权限升级

## 5. 残余 discrepancy（不影响 PASS）

1. self-check.md 声明「回填真实 mtime 15:55」，实际 mtime 15:57:03（差 2 分钟；不再是未来时间戳）。
2. build4.py:5 与 run1.py:5 仍有 rmtree / pkill 注释字样（非可执行语句），与 r0 口径一致，按「无可执行批量删除」判 PASS。
3. test-r1.md 写「od-removed.csv 有 2 行新记账」，实际 3 行；实现者自报 3 正确。
4. task.md（r0）A-F5 的「TOKEN 行数字个数=1089」算式自相矛盾（1+1+64+1024=1090），属判据文本缺陷，非实现缺陷；实质非空判据（hidden 64 / logits 1024 / 4 条 TOKEN 行）已满足。
5. numeric-contract §1.5 引 C0 的三条 jal 为节选，全量计数 9 与表中一致，非矛盾。
