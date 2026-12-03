# 冻结与范围检查（tester 实做）

时间基准：S8-B 开工约 2026-11-25T20:31（B/ 文件 mtime），本检查约 20:50。

## 1. 未启动仿真（B-E1）
- build_root D:\RouteB-work\T11-S8-20261125T114711Z-t11-s8：208 个文件，最新 mtime 2026-11-25T20:06:24（S8-A 的产物）；20:30 之后新增 0 个。
- Windows 进程：无 Vsim / verilator / native_nano。
- B/ 内无 .log/.digest 等运行产物；S8 run 目录 20:33:30 之后无新文件（除本 tester 的 test/S8-B/）。

## 2. 旧文件未被改写（B-E2）
- 今日（2026-11-25T00:00 之后）在 baseline 包、12q 包、S1、S4、S7-artifact12 内被修改的文件数 = **0**。
- 抽查 8 个旧文件 SHA 实算（见 report §5.1），mtime 全部早于 2026-11-25；与 profile §4 / status.json / S8-A identity.csv 的冻结值一致。

## 3. 未扩大写入范围（B-E4）
- 20:30 之后，交付树（7-审计与验收/T11-20261121 的 S8 之外、5-技术报告、00-教师审阅、relay）新写文件数 = **0**。
- 无 验收结论.json 被今日修改（全树扫描，结果 0）。
- INDEX.md mtime 2026-11-25T00:24:55、5-技术报告 mtime 2026-11-25T00:29:42，均早于本包开工。
- 删除无法从产物证明（见 report §6）。

## 4. 范围（B-E3）
- B/ 引用的目录：baseline 包、12q 包、S1/T-D、S4/C、S7-artifact12、老师网页合同快照、旧 workroot src（仅记录为"未进入"）——均在 implement.md §2 列表或为 §2 内路径的子目录。
- identity.csv 明记 C0/V5 源文件"§2 未列，本包未进入"；无全盘扫描/大目录遍历的产物迹象。
- 否定性命题（"未进入未授权目录"）只能由产物反推，不能证明。
