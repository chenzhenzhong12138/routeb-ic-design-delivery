# A/test/report.md · S7F-A 独立复核（tester）

    轮次 round 0 · 被测 manifest: A/candidate/manifest.json frozen_at 2026-11-24T15:39:58+0800（首次冻结，非复测轮）
    判据来源: run/profile.md §11.0/§11.1 + tasks/A/test.md
    复核时间: 2026-11-24T15:41–16:1x +08:00（≤30 calls / ≤90 min 内）
    证据落盘: A/verify/evidence/（本 tester 自建；task.md 写的 A/test/ 未使用，改用派发指定的 A/verify/）

## 0. 判定摘要

    status: FAIL
    dimensions: functional FAIL / engineering PASS / system PASS
    唯一阻塞项: A-F7（M0 数值合同未交）—— 其余 14 条全 PASS，且关键数字均由 tester 独立重算

**为什么整体 FAIL 而不是 PASS**：A-F7 的判据是「一页论证（int8×int8→int32 精确可结合 + quantize 对同一输入
1 次 == 6 次）+ 运行级证据（M0 与 A0/Q0 的 digest 关系）」。A/ 全部 10 份产物中，int8 / int32 / 可结合 /
确定性 / 数值合同 关键词命中 0；identity.md §2 给的是「源码双差」（补丁可加性，即 A-F2 的判据），
不是数值合同。按 profile §11.0「任一 functional 项 FAIL → 该包整体不得 PASS」，A 不能判 READY。

## 1. 逐条判定

| id | 判定 | tester 自己的证据 |
|---|---|---|
| E1 不碰 .sv/.v、不跑物理 | PASS | 交付树 2102 个 .sv/.v 最新 mtime 2026-11-19；构建根 12 个日志对 \b(synth|place|route|sta|openroad)\b 命中 0（boundary.txt） |
| E2 旧证据零写入 | PASS | S4/S6/S7/8-本轮实验/relay 中 mtime > 15:10:08 的文件数均 0；*.html 0；验收结论.json 全树 8 个全部 11/19–11/20（零新增） |
| E3 交付树无构建产物 | PASS | 55 文件 177,099 B = 0.169 MiB；.o/.elf/.vcd/.bin/.init 与 Vsim/native_nano 均 NONE |
| E4 不改 WORKFLOW/relay/旧 profile | PASS | WORKFLOW.md 11/21、INDEX.md 11/23；relay/ 零写入 |
| E5 单实例串行 | PASS | 四版 pgrep_before/after 均 0/0；pid 2623/2643/2663/2683 各不相同；tester 自己那次 0/0、pid 3066 只杀自己 |
| E6 构建预算 ≤8 | PASS | builds.csv 4 行 = 4 次裸建（另有 2 次改名 superseded，说明重跑 2 次，合计 6 ≤ 8） |
| E7 无批量删除 | PASS（带注） | 新脚本 rm -rf/rmtree/find -delete 命中 0；实际删除仅 bios/*.o|*.d 39×4 条已逐条记账；改名目录 Q0/M0.superseded 均存在。注：build-commands.md §0 有字面 rm -rf __pycache__（profile §8-9 允许类别） |
| A-F1 预检实录 | PASS | 每条命令原文+输出+退出码；显式写「Wsl/E_ACCESSDENIED 本轮未复现」，我复核 wsl -l -v / gcc 13.2.0 输出合理 |
| A-F2 身份与父链 | PASS（我自己反打） | 四源 canonical 路径实测 = profile §3；combo+t10→2b586357…、combo+p3→1f8ade4e…、combo+t10+p3→c20ddd35…（3/3 逐字节） |
| A-F3 构建产物取证 | PASS | 自己 sha256 四版 bios.bin/sim_rom.init 与 rom_bytes：8/8 字段相等；符号表 204/206 行、type 取第 3 列、热函数地址尺寸与 disasm.md 一致；compiled_src_sha 4/4 == 声明源 |
| A-F4 逐题 ROM 绑定 | PASS | build/C0/rom/q02.init 与 images/q02/sim_rom.init 逐字节相同（q06 同）；两个 imm 字 >>20 = 4/4 与 11/11 == prompt_tokens；8/8 CRC32 自洽、imm_hits=2 |
| A-F5 四版 q02 冒烟 | PASS | 自己 sha256(console.norm) 4/4 = 324c7cb8…df7b0；token 23 52 109 4；count=4 p1=1 p2=3 p3=14；非空：4 条 TOKEN 行 × (hidden 16 + logits 256) = 64 / 1024 |
| A-F6 计数与三指标 | PASS | 从 console.log 原行取 cycles/instr/ibus/dbus 与 smoke.csv 逐字段相等；TTFT=1774218、decode=mean(629863,651271,673557)=651563.7 |
| A-F7 M0 数值合同 | **FAIL** | 无该文档、无代码摘录、无 int8×int8→int32 可结合论证、无「1 次 == 6 次」确定性论证；关键词命中 0 |
| A-S1 可重建性 | PASS | 只照 build-commands.md，tester 在全新 tc/ 根 5 分钟内重建出 C0 并复原 bios/sim_rom.init SHA |

## 2. tester 独立做过的两件硬事

1. **独立重算**：manifest 54 条冻结项逐条 sha256（0 不符）；四版 digest、cycles/instructions/ibus/dbus、
   token 序列、完成标记、符号表行数、ROM imm/CRC、四源 SHA、三条父链，全部自己算（见 evidence/recompute.txt）。
2. **抽查重建 + 独立运行**：在 tc/ 根（自建、从 S4 只读拷贝）重建 C0 →
   bios.bin 026855f4…、sim_rom.init 0deae0f1…、rom_bytes 45996、n_sym 204，与 builds.csv 逐字段相等；
   用自己的 bios 生成 q02 ROM（与归档 ROM 逐字节相同），自己 setsid 起 Vsim（pid 3066，pgrep 0/0，只 kill 自己）→
   digest 324c7cb8…、tokens 23 52 109 4、count=4 p1=1 p2=3 p3=14、cycles 3,729,137 与实现者 C0 **同值**
   （见 evidence/rebuild-c0.txt、run-q02-mine.txt、my-run-C0-q02-console.log）。

## 3. 红线逐条

- digest 相等但 TOKEN 行空 → 未发生：4 条 TOKEN 行、64 hidden、1024 logits 实测非空。
- 拿 S4/T10 旧 cycles 填本轮 → 未发生：smoke.csv 四值全部等于本轮 console.log 原行；S4 参照值（3,980,419/3,800,443）
  只在 self-check.md §3 与 notes.md 作为 CROSS_RUN_DIFF 记录，未进入任何收益计算、未做调和。
- pkill -x Vsim / 同时两个 Vsim → 未发生：全程只见自己 PID 的 kill/pgrep。
- 构建产物落交付树 → 未发生。
- 换工具链/换 Vsim → 未发生：Vsim aab301bb…/11,848,488 B，gcc 13.2.0，均与 profile 一致。

## 4. 与任务书不符的两处声明：已更正、未放宽判据

1. 12 题 image-manifest.json 真源：任务书写 .../QQ/image-manifest.json（不存在），实测为 00..11 每题一份；
   A/preflight.md §5、self-check.md §1.3 明写纠正，rom12.py 逐题读取、未硬编码。（我复核 02/image-manifest.json 存在）
2. matmul_q：实际符号是 matmul_q.constprop.0（GCC clone），A/disasm.md、self-check.md §1.2、notes.md 均披露
   具体地址尺寸（0x3c6c/0xd0、0x3cf4/0xd0），断言改为前缀匹配。这是披露式适配，不是数值判据放宽。
3. q06 只生成 ROM、未实跑：self-check.md §5.1 与 notes.md 已知风险 3 都如实写「未实跑」，bind.csv 只给 ROM 字段，
   没有把未跑写成跑过。

## 5. 结论

A 包的执行入口、四版构建、身份、ROM 绑定、q02 冒烟、边界纪律都成立，且关键数字经 tester 独立重算与独立重建/运行复核；
唯一缺口是 A-F7（M0 数值合同）整项缺失。**status = FAIL（仅此一项）**，补一页「int8×int8→int32 精确可结合 +
quantize 确定性（1==6）」（含代码摘录 + M0 与 A0/Q0 的 digest 关系）后可复测；其余不需要重做。
