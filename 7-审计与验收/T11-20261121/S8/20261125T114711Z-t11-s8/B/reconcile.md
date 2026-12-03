# S8-B · 基线对账（reconcile.md）｜r1 修订版

    task_id: S8-B   role: implementer   round: 1   run: 20261125T114711Z-t11-s8
    性质: 只读对账。未启动 Vsim / native_nano，未编译，未改任何 .c/.cu/.sv/.v，未写验收结论，未锁 rubric 档位。
    本包不出 PASS/FAIL；r1 相对 r0 的改动与理由见 gap.md §6。

## 0. 一句话

三条链的记录水位完全不同：**原始 baseline 3d45d0a4 只有 1 题记录（0/12）**；**C0/combo b3ccf5cb 有 12/12 逐题记录**（S1，2026-11-21 冻结，本包 r1 已用原始 console 逐题重算，差 0）；**V5/A0 1f8ade4e 有 12/12 逐题记录**（S7-artifact12，2026-11-24）。
因此「相对课程基线快多少」当前唯一缺的实测件是 **baseline 自己在 12 题上的三指标记录**，不是 C0，也不是 V5。

## 1. 三条链身份与记录水位（数值见 identity.csv；本轮三件源码 SHA 全部本包实算）

| 链 | 源码 SHA256 / 字节 | bios.bin SHA256 / 字节 | Vsim | 12 题逐题记录 | 封存在哪 |
|---|---|---|---|---|---|
| baseline 3d45d0a4 | 3d45d0a4…cbd1e6 / 10,684（实算） | a785f142…a59c / 46,020（实算） | **aab301bb…f224cf，11,848,488 B：包内 soc/gateware/obj_dir/Vsim（r1 实算）** | **0/12** | 8-本轮实验/nano-fixedrom-baseline-1794284177187099883/status.json |
| C0/combo b3ccf5cb | b3ccf5cb…6658225b / 11,195（r1 实算） | 026855f4…1909f248 / 45,996（引用 profile §4，本包未自算） | aab301bb…f224cf（S1/T-D/raw/parent12.json 每例 simulator_sha256，12/12） | 12/12 | S1/T-D/parent-12.csv（FROZEN 2026-11-21） |
| V5/A0 1f8ade4e | 1f8ade4e…883512 / 11,721（r1 实算） | 125210f5…ab177b / 46,132（引用 S7-artifact12 A/identity.md，本包未自算） | aab301bb…f224cf（S7-artifact12/preflight，该轮 A/identity.md 实测 MATCH） | 12/12 | S7-artifact12/20261124T095634Z/A/runs/A0/q00..q11 |

共同固定件：Vsim aab301bb…、checkpoint 809472c0…、ROM 物理上限 131,072 B（profile.md §4）。

## 2. 本包自算的 SHA（命令与输出原文见 B/evidence-r1.md §1 §2）

| 件 | 本包实算 SHA256 | 字节 | 与冻结值 |
|---|---|---:|---|
| baseline 源码 student_mini_native_nano.c | 3d45d0a4587ebcc0489f97835dd874781648d9c4561bbe0e044ad8e197cbd1e6 | 10,684 | MATCH（PARENT-CHAIN §5 / status.json.baseline_sha256） |
| baseline bios.bin | a785f1420368fbb5ba5932d17654975dd83fc5a1dbd9b1e8b01d8f71e823a59c | 46,020 | MATCH（status.json.bios_sha256 / bios_size_bytes=46020） |
| baseline soc/gateware/obj_dir/Vsim | aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf | 11,848,488 | MATCH（profile §4 归档 Vsim；r0 曾误记为「包内无本体」，r1 已核销） |
| baseline soc/gateware/sim_rom.init | 495d1ebdc636a907d198147ce83072ba0a7e57c52eeaef2639b38bac0abfc9c1 | 103,545 | 无冻结期望值，仅登记 |
| C0 源码 combo_nano.c | b3ccf5cb4f48245a32cb0a37995ad2cfce868f5c0408cb9c0fc2764f6658225b | 11,195 | MATCH（profile §4） |
| V5 源码 V5_nano.c | 1f8ade4eadbb6009c466a695760062801c0de76627d696b760fcc12423883512 | 11,721 | MATCH（profile §4） |
| 12 份 image-manifest.json | 见 term-manifest-12.csv | 3,791 等 | 与包内 evidence-sha256.json 的 12 条逐一相同 |

## 3. 证据水位（逐链，带出处）

- **baseline 3d45d0a4**：status.json 只有 runs 长度 = 1（question=「一加一等于几」，ttft_cycles=3,859,315 / per_token_decode_cycles=831,250.5 / session_cycles=7,184,546，formal_baseline=false，status=TRANSCRIPTS_COLLECTED）。**没有任何 12 题目录，也没有逐题 console**。
- **C0/combo b3ccf5cb**：parent-12.csv 12 行，逐行带 candidate_sha256=b3ccf5cb…（记录内绑定成员身份）；另有 S4/C/runs/q00..q11（12 个 run 目录）与 8-本轮实验/CPU-Nano组合最终确认-20261110/验收结论.json（G1 12/12 逐位一致；该轮只验正确性，不是性能记录）。
- **V5/A0 1f8ade4e**：S7-artifact12 A/runs/A0/ 下 q00..q11 共 12 个目录；同轮 M0 亦 12 个（r1 未重算其数值，只点数目录）。

## 4. B2：S1 的 C0 十二题能否逐题复用

**结论：12/12 可复用**（逐题见 reuse-audit.csv；逐题重算见 s1-recompute-12.csv）。

| 件 | 通过 | 判据（本包实测 + 出处） |
|---|---|---|
| ROM | 12/12 | 12q/<NN>/image-manifest.json 可定位且含 image_sha256；与 parent-12.csv 每行 notes 的 frozen_image_sha256 前缀 12/12 一致 |
| 输入 | 12/12 | manifest 的 prompt_tokens 个数 == 记录 notes 里 cpu_begin 的 prompt_tokens:NN |
| 题面 | 12/12 | sha256(manifest.question 的 UTF-8 字节) == parent-12.csv 的 question_sha256 |
| Vsim | 12/12 | S1/T-D/raw/parent12.json 每例 runs0 自带 simulator_sha256 = aab301bb…f224cf（比 r0 引用的同轮 status.json 更直接） |
| 计时 | 12/12 | **r1 从 12q/<NN>/console.log 逐题重算**：session 差 0、TTFT 差 0、decode 差 ≤0.003334（x100 取整，<0.005 容差）；口径 = session 取 CPU 绝对累计、TTFT 取 step0、decode 取相邻差均值，与 profile §5 同义 |

两条必须写明的口径提示：

1. **Vsim 绑定强度**：parent-12.csv 本身没有 vsim 列，r1 已改引 S1/T-D/raw/parent12.json（每例自带 simulator_sha256），比 r0 引同轮 status.json 更贴近「该轮使用」。
2. **ROM 二进制本体不逐题唯一**：12q/<NN>/ 只有 image-manifest.json；S4/C/roms/qNN/{A,C}/sim_rom.init 各 104,013 B，但按 prompt 长度分组共 SHA（例 q00 与 q01 同为 0adec370…b8aca7，q07/q09/q10 同为 16951044…1d7a0c）。逐题身份由 image_sha256 承担。

## 5. 复算通道（本包做过的 5 个计算，全部可重跑）

1. 三个 baseline 文件 SHA256 + 字节；C0/V5 源码 SHA256 + 字节（evidence-r1.md §1 §2）。
2. 12 份 image-manifest.json 的 SHA256：与包内 evidence-sha256.json 的 00..11 条目逐一相同（例 00 = a4288cb7…f91ad）。
3. 题面哈希：12 条 question 文本 UTF-8 sha256 全部等于 parent-12.csv 的 question_sha256（12/12）。
4. 计时反推（派生列自洽）：12 条 mean(decode_intervals_cycles) 与 per_token_decode_x100/100 差 ≤0.003333。
5. **计时反推（回到原始 console）**：12 条 session/TTFT/decode 从 12q/<NN>/console.log 重算，差 0 / 0 / ≤0.003334（s1-recompute-12.csv）。

## 6. 判定边界

- 不构成 BLOCKED(env)：r1 扩权后的目录（S1/T-D、旧 workroot 两文件、baseline obj_dir）与 v0 范围全部可读。
- 不构成 BLOCKED(identity)：三条链源码 SHA 3/3 本包实算，全部与 profile §4 / PARENT-CHAIN / status.json 一致；baseline bios 亦实算一致。
- 不构成 BLOCKED(scope)：r1 的两处扩权由任务书 §1 明确授予，且只做只读哈希与只读重算；未进入其他目录。
- 本包数字全部是「读出来的对账」，不产生任何新周期数；不与 S8-A 的 Q0/M0 2.2717%、M0 认证轮 −10.5537%（对 V5）、C0 vs A0 4.9921 pp 相加、相除或互相替换。
