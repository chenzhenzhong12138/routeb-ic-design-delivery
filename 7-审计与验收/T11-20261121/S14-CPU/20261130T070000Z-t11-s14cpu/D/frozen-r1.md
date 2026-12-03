# D/frozen-r1.md · s14c1 round1 修复冻结（探针 v3）

> 冻结时间 2026-11-30 round1。**本包仍不冻结候选、不登记收益、不给晋升结论。**
> 本文件是新 SHA 与修复对照；数值与口径以 D/attribution2.md（round1 修订）与 C/coverage.csv（含 derived 列）为准。

## 1 tester 五条失败项 → 处理

| # | tester 指出的问题 | 处理 | 证据 |
|---|---|---|---|
| 1 | seg95/seg96 是减法余额（probe.diff 35/36 行），却被当量测段 | v3 把步内三块胶水改成**真量测**槽 16/17/18/19（cache 峰值扫描、index_cache 峰值扫描、value 转换、final_hidden 写出），各给 mcycle 括弧 | src/probe/probe3.diff；C/coverage.csv 中 seg=16..19 |
| 2 | CSV 的 seg=99（5,190）在探针源里不存在 | **删除该行**；session−GENSPAN−冲洗 改在报告里单列 derived_tail（标 derived），不进段表 | C/coverage.csv 已无 seg=99；attribution2.md §1 |
| 3 | 「≤2% 两题都满足」不成立（q06 实测 2.039%） | 改正：写明 v2 的 q06 seg95 = 2.039% > 2%，round0 结论是错的；v3 降到 1.391% | attribution2.md §1 |
| 4 | pr_n[97] 从未置 1，冲洗段不进 dump | v3 里 pr_n[97]=1，dump 出现 SEG slot=97 derived=0 行（原文见 console.log） | C/probe/PROBE3/*/console.log |
| 5 | S3（面积/时序/功耗/能耗）整节缺失 | 新增 §8 S3 表：硬件身份未变、instructions/ibus/dbus 实测差、面积/时序/功耗/能耗全部写「未测」 | attribution2.md §8 |

## 2 新 sha256（round1 冻结值）

| 文件 | sha256 | bytes | 说明 |
|---|---|---|---|
| src/probe/student_mini_native_nano.probe3.c | 5a22ceb07ee6e7467d9b41e66d7b51c16a0f3f4ec98cf605168972621ce4b2e9 | 22639 | probe v3 源 |
| src/probe/probe3.diff | 43f082d6dfc02b933b142444f5d2f10aac268be275b9cf2a4aac0b821d853681 | 16662 | v3 相对父版源的 diff（275 行，+112/-8） |
| C/coverage.csv | 06f3ce296240090f5ae7bcca39beb93357f8f40293c1457adc76960bd4e63cca | 4981 | 逐段表（含 derived 列；无 seg=99） |
| D/attribution2.md | 704b190afe17c0c34ca060ec5793aec6d96270c1175531eff5bbf373840cbca6 | 16971 | 主报告（round1 修订） |
| D/notes.md | fd9f4e736a4d47aa9006224f09a9d54dad4d8468173626cb9cbca12316ab244d | 6725 | 插桩不改算术逐点说明（含 §6 round1 追加） |
| bin/PROBE3/bios.elf | 4e853d904623b4d6bdf0481f179b21ab7a1deb8f5d4f873c978eb4ab19ec3258 | 392692 | PROBE3 链接产物 |
| bin/PROBE3/bios.bin | 91166a91bc746e4e03ee8a2eba975d1814983440c24b79b67d87558f2cc0011a | 49108 | PROBE3 ROM 镜像 |

## 3 重跑与单实例记录

| 项 | q02 | q06 |
|---|---|---|
| 成员 | PROBE3（探针 v3） | PROBE3（探针 v3） |
| digest | 324c7cb8d628421f31f6c4598013b6684e4be400ffb39fa9c23f6dcd9899f7b0（= 锚点） | 88953f841b504d473bc17f6ce5648ef3d265a7e1e2c0abb02ad46230399428c0（= 锚点） |
| session cycles | 3,198,133 | 8,661,482 |
| instructions | 1,707,936 | 4,736,180 |
| ibus / dbus | 974,112 / 527,770 | 2,697,504 / 1,389,351 |
| pgrep 前/后 | 0 / 0 | 0 / 0 |
| 运行目录（W，非证据） | W/c1/runs/PROBE3/runs/PROBE3/q02 | 同左 q06 |

**PARENT 未重跑**（按派发要求）；其 round0 读数与 S13 封存锚点逐项一致，直接引用 C/probe/PARENT/。
单次 CAP 180 s；两题墙钟各约 20 s / 45 s；运行前后 pgrep -x -c Vsim 均为 0（原文见 C/probe/PROBE3/*/pgrep_*.txt）。

## 4 量测覆盖度（round1 结论）

| 题 | session | 量测段合计 | 覆盖度 | derived_step(95) | derived_frame(96) | derived_tail |
|---|---:|---:|---:|---:|---:|---:|
| q02 | 3,198,133 | 3,144,464 | **98.322%** | 41,510 (1.298%) | 765 (0.024%) | 11,394 (0.356%) |
| q06 | 8,661,482 | 8,527,621 | **98.455%** | 120,456 (1.391%) | 2,011 (0.023%) | 11,394 (0.132%) |

两题都过 98%，但**不是 100%，也不写「残差 0」**：差额在 derived_step/derived_frame/derived_tail 三处，逐项列在 attribution2.md §1。

## 5 未改动 / 不变项

- 未改 .sv/.v/.cu；未跑 synth/place/route/STA；未重跑 PARENT；未动 s14c2 的任何目录（C14、B14、candidate、src/candidate14、src/pad*、src/abl_h1、src/round0_h1h2 全部只读未碰）。
- 重资产（Vsim、sim.v、modules、sim_mem*.init、console.raw、构建树、.o）全部留在 W/c1；E 内本包只增小件（本轮新增 C/probe/PROBE3/* 与 src/probe/probe3.{c,diff}）。
- round0 的 C/probe/PARENT、C/probe/PROBE2、src/probe/probe2.c、probe.diff 原样保留，未删未改。
