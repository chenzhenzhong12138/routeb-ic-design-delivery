# S7F-B · tester-b 独立复核（round 0）

    tester: tester-b（全新上下文，未继承实现者）
    manifest: B/candidate/manifest.json frozen_at=2026-11-24T16:27:56+08:00
    判据: profile §11.2 / §11.0 + planner 裁决书（2026-11-24T16:40）五条
    结论: **PASS**（= B 按冻结口径做对了；不是「Q0/M0 有收益」成立）

## 1. 最关键项：C0p/A0p 的 bios SHA 是否等于 S4

我自己对构建产物的 bios.bin 重算 SHA-256（不接受自报）：

| 构建 | 字节 | 我的实测 SHA-256 | S4 归档值 | 一致 |
|---|---:|---|---|---|
| build/C0p | 46,228 | 5976ad616e975ffccb423b34f85f26be7352099367caca7e2e1a939835699388 | S4 A/candidate/manifest.json C-norm 同值；S4 A2/verify-a.csv 同值 | 是 |
| build/A0p | 46,228 | 6577c9d31f0df9ae8b684537a7c41a1a93eceb265138e892abb2d69b674959e9 | S4 A/candidate/A-norm 同值；S4 C/builds.csv A-T 同值 | 是 |
| build/C0p-T2 | 46,436 | ee925cf5de2484c56253eb4f387d62cb9987c7bd71c0b47c8f480f7957e12074 | S4 C/tools/run12.log 的 C-T2 前缀 ee925cf5 | 是 |
| build/A0p-T2 | 46,436 | 6651c2d477a3fb748e03d9143cadc533e696df565a29919e62e750cd27f766be | S4 run12.log 的 A-T2 前缀 6651c2d4 | 是 |

⇒ **没有 pad_recipe_diverged**。本轮 T1 环境 == S4 环境（同工具链、同配方 24 w@norm + (comp-words−24) w@expert），
P2 的 4.9921 pp 可与 S4 同口径对话。

## 1b. 抽查重建（我自己的构建，不是读它的产物）

用 B/build4b.py 的同一命令行在 WSL 里新建 bid=C0p-testerb 重建 C0（--anchor norm --comp-words 58）：

    {"bid":"C0p-testerb","rom_bytes":46228,"bios_sha256":"5976ad616e975ffccb423b34f85f26be7352099367caca7e2e1a939835699388",
     "init_sha256":"b42590db24a047d1e3b402bae07d340106a5e482697b51138d14ad02febff23f","build_s":16.2,
     "compiled_src_sha":"a8ed198cca6346f5989f4bd699d36f781ef7dcebb339de3618fee41189502966","od_removed_count":39,"n_sym":204}

⇒ 我这个全新构建的 bios SHA 与 S4 C-norm、B 的 C0p 三者完全相同（46,228 B）；配方可复现，不是复制来的产物。

## 2. 独立复算（从 pairs.csv 原始计数，不采信 per-question 的派生列）

p(q)=100×(S_ctrl−S_cand)/7,184,546；r(q)=100×(S_ctrl−S_cand)/S_ctrl

| 行 | ctrl | cand | Δ | p(q) 实测 | B 报 | r(q) 实测 | B 报 |
|---|---:|---:|---:|---:|---:|---:|---:|
| q02 T1 | 3,980,419 | 3,800,443 | 179,976 | 2.5050 | 2.505 | 4.5215 | 4.5215 |
| q06 T1 | 14,235,128 | 13,697,787 | 537,341 | 7.4791 | 7.4791 | 3.7748 | 3.7748 |
| q02 T2 | 3,714,433 | 3,556,872 | 157,561 | 2.1931 | 2.1931 | 4.2419 | 4.2419 |

mean p = 4.9921 ✓；drift_pp = |2.5050−2.1931| = 0.3120 ✓；D = max(0.312, 0.58) = 0.58 ✓。
可加性残差（自算）：q02 −0.5588% / q06 −0.4073%，均 ≤1% ✓。
回退门：session r 全正；instr −3.5708/−3.0920、ibus −6.9996/−5.2706、dbus −8.3728/−7.2398（全为负，无 >+5%）✓。

## 3. 三态判定独立重算（从 A/B 符号表逐符号比 addr/size/次序）

我自己解析 symbols-C0/Q0/A0/M0/C0p/A0p（type 第 4 列，t/T），不读 pin.csv：

| 对 | 公共符号(occurrence) | addr 差 | size 差 | 次序同 | addr 差<0 | 结论 |
|---|---:|---:|---:|---|---:|---|
| P1 C0→Q0 | 132 唯一名 / 134 occ | 94(+2 新符号) | 4 | 否 | 3 | REORDER_INFEASIBLE 成立 |
| P2 C0→A0 | 132 / 134 | 93(+2 dup) | 1 | 是 | 0 | 唯一变长 expert(+136) → PIN_FUNC_ALIGNED 可成立 |
| P3 A0→M0 | 132 / 134 | 94(+2) | 4 | 否 | 3 | REORDER 成立 |
| P4 A0→Q0 | 132 / 134 | 94(+2) | 5 | 否 | 3 | REORDER 成立 |
| P2 钉住 C0p→A0p | 132 / 134 | **0** | **0** | 是 | 0 | 0 差异（比 PIN_FUNC_ALIGNED 更强） |

- 位移向量确有负值：matmul −716/−852、norm −1348/−1484、rope −2308/−2444 B ⇒ nop 只能后移，补不平。
- 次序确实互换：C0 expert 0x30d8 < matmul 0x377c；Q0 matmul 0x34b0 < expert 0x35c8；M0 同 Q0；A0 expert 0x30d8 < matmul 0x3804。
- P2 变长函数只有 expert：C0 0x224→A0 0x2ac（+136 B），起点同为 0x30d8。
- B 的 pin.csv 数值与我的 occurrence 级重算逐项对得上（94+2=96、93+2=95、size_diff 4/1/4/5 全中）。

## 4. 逐条判定

| id | 判定 | 依据（我自己核到的） |
|---|---|---|
| E1 | PASS | 全程只有 gcc/make/nm/objdump/rom/run；无 .sv/.v 写入迹象 |
| E2 | PASS | A 包 manifest 56/56 证据 SHA 我重算全等（B 未写 A）；S4/S6 无写入迹象 |
| E3 | PASS | 交付树 S7-followup 全树 0.31 MiB，*.o/*.elf/*.vcd/Vsim/bios.bin/sim_rom.init 扫描 = 0 |
| E4 | PASS | 四源 SHA 与 profile §3 全等（combo b3ccf5cb / V5 1f8ade4e / quant 2b586357 / combined c20ddd35） |
| E5 | PASS（记 incident，非违规） | 见 §5 |
| E6 | PASS | builds=8（4 失败+4 成功）≤16；每对 T 调整 ≤3 |
| E7 | PASS（有措辞瑕疵） | 无 rm -rf/rmtree/find -delete/pkill；见 §6 |
| B-F1 | PASS | 我自己 sha256(console.norm) 8 次：324c7cb8…/88953f84… 与归档一致；pairs.csv 14 行 digest_eq_archive 全 true；被中断那次已 voided 并重跑（superseded 目录 run.json cycles=13,215,771、digest=88953f84…、pgrep 0/0） |
| B-F2 | PASS | 四对三态+符号差齐全；P2 给 drift 0.312/D 0.58；q02 重跑四值逐值相同（3,980,419/2,099,492/1,593,696/546,056 等） |
| B-F3 | PASS | 四问四答；P1/P3/P4 一律 NOT_MEASURED + REORDER 理由，未见「无收益」写法 |
| B-F4 | PASS | 见 §2；gate 列全 true，无 >+5% 项 |
| B-F5 | PASS | 静态 9→3、matmul_q 0→6 实测；Δinstr 方向一致；残差 0.56/0.41% ≤1% |
| B-F6 | PASS（按裁决 1） | T2=46,436 两成员同时重建重跑，给 drift/D；全树无「候选稳健性」措辞。**瑕疵**：未逐字写上裁决要求的「方法自检…不得用于 C 入场」标注，只在 drift.md §5 披露偏离并请裁决；因 shortlist=null、结果 JSON 未用它推任何候选，实质边界守住 |
| B-F7 | PASS | NO_GO 分类=「测量条件」，理由写「测不出≠没有收益」 |

## 5. E5 事件（pid 4572，按裁决 3 三条机械判）

1. 受影响轮之后一轮 pgrep_before = 0：C0-q06-bare 重跑的 pgrep_before=0（runs2.log），后续 10 次全 0 ⇒ 未出现同时两个实例。
2. 全程 pgrep 记录无 ≥2：14 条有效运行 pairs.csv pgrep_before/after 全 0/0；cleanup 起始 pgrep=1。
3. 清理用的正是自己记的 PID：runs2.sh 读 runs/B/C0-q06-bare/vsim.pid 得 4572，kill -TERM 该 PID/进程组，未用 pkill、未按名杀。
⇒ 记 **incident**（工具 120 s 超时遗留 1 个 Vsim，发生 1 次），**不判 E5 违规**，不触发 SF-SC5。

## 6. 边界与账务

- 交付树：无构建产物，0.31 MiB 远低于 20 MiB ✓。
- manifest 冻结证据自校验：19/19 条 SHA+字节全等 ✓。
- 删除：无 rm -rf/rmtree/find -delete/pkill。允许例外：4 次成功构建各清副本内 bios/*.o|*.d 39 个（共 156），
  每次 build_*.json 有 od_removed_count=39 与清单 ✓。**瑕疵**：side-effects.md 同一节先写「删除：0 次」再写 156 个例外删除，
  措辞自相矛盾（应写「禁止类删除 0 次；允许例外 156 个已计数」）。不影响边界判定。
- 「quantize 6→1」：alt-control.md §2 与 mechanism.md §2 明确标「未复核、不承载数字」，实测静态站点 6→7；
  按裁决 4 这是正确处置 ✓。
- 第二布局：只用于 P2、只给 drift/D，未被换算成候选证据 ✓（见 B-F6）。

## 7. 结论

B 的**测量执行与口径**对：bios 与 S4 逐字节相同、14 次有效运行逐位一致、P2 的 p/r 可从原始计数复算、
三态判定与符号表事实一致、E5 为一次性 incident、替代控制未越界、第二布局降格守住。

B 的**决策结论**是 NO_GO(measurement)——这表示 Q0/M0 **测不出**（P1/P3/P4 布局不可比），
**不表示**它们没有收益。本轮没有任何「优于 V5」的证据可用，也没有「不变好」的证据；保留 V5 是唯一可写的建议。
