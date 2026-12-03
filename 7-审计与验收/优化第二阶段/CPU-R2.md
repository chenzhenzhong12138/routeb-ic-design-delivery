# CPU-R2.md · CPU 优化链（S14 r1 → S17 R2）

## 1 父版是谁

S14 冻结候选 r1（目录名 `candidate14`），即 12 题全测时的 base 臂。这是**回顾既有收益时的基线**；**下一刀的对照物是 S17 R2 本身**：

- 源码 `7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/work/basis/src/candidate14/student_mini_native_nano.c`，16,177 B，`21697dbdba50cd0fcb0c69608d391c9d5c470b28c19a8aa0b7ca8f0ac54f9b65`
- 产物 `bios.bin`，47,028 B，`fc684ab95a19bb6da880885e97be89217aed800d39639d2b559f8f35d14b4c5c`
- 12 题 58,911,088 周期 / 34,586,342 指令

## 2 改了什么

单 hunk，只动 `mini_native_generate` 的 argmax：由软浮点比较 `logits[j]>logits[best]` 改成 bf16 位型的整数单调键 `key` 比较。位一致论证的四个要点：

- **同序**：`logits[j]` 是 bf16 可表示数，取高 16 位得 `u` 后，`κ(u)=(u&0x8000)?(0xFFFF^u):(u|0x8000)` 与 float 值序严格同序（正数段保序上移，负数段按尾数取反落回低半区）。
- **相等同键**：相等 float ⇒ 相等 `u` ⇒ 相等 `key`。
- **首次命中**：比较换成 `key>bestkey` 并保留最早下标，与父版「严格大于才换」的首次命中规则一致。
- **-0.0 不可达**：`logits` 全部是 `(float)acc*s`，`acc` 为整数、`s` 为正，零积只能是 +0；也无 NaN（有限×有限，且 |acc·s| ≤ 258,064×2^16）。

`patch-draft.diff` 的 hunk 正文（逐行）：

```diff
--- a/src/candidate14/student_mini_native_nano.c
+++ b/src/candidate14/student_mini_native_nano.c
@@ -302,13 +302,22 @@ int mini_native_generate(const mini_native_model *m, const uint32_t *prompt,
         matmul(m,MINI_LM_HEAD,final,16,256,1,logits);
         unsigned best=0;
         for(unsigned j=0;j<16;++j) result->final_hidden[step][j]=course_bf16_rne_bits(final[j]);
+        /* R2 · argmax 用整数键而不是软浮点比较（父版 262–263 行）。位一致依据：
+           logits[j] 是 bf16 可表示数（M3 已证），取高 16 位 u 后，κ(u)=(u&0x8000)?(0xFFFF^u):(u|0x8000)
+           与 float 值序严格同序（正数段保序上移、负数段按尾数取反落回低半区），故 key 的严格大于与
+           logits[j]>logits[best] 逐对同真同假；相等 float ⇒ 相等 key ⇒ 同一条首次命中规则（保留最早下标）。
+           -0.0 不可达：logits 全部是 (float)acc*s，acc 为整数、s=quantize(...)*m->scale[id] > 0（第 217 行已验证
+           scale≥2^-16），零积只能是 +0。无 NaN：有限×有限且 |acc*s| ≤ 258,064×2^16。 */
+        unsigned bestkey=0;
         for(unsigned j=0;j<256;++j) {
             /* M3 · 去掉 logits 的第二次 bf16（父版 262 行）。位一致依据：logits[j] 由 matmul 第 82 行 rounded 写出，
                rounded 等于 bf 套 course_bf16_rne_bits，已把值取整为 bf16 可表示数（低 16 位尾数为 0）；对已可表示的
                尾数再做一次 RNE 是恒等，故直接取该 float 的高 16 位与 course_bf16_rne_bits 逐值相同，argmax 比较对象不变。 */
             uint32_t ub; memcpy(&ub,&logits[j],sizeof ub);
-            result->logits[step][j]=(uint16_t)(ub>>16);
-            if(logits[j]>logits[best]) best=j;
+            unsigned u=(unsigned)(ub>>16);
+            result->logits[step][j]=(uint16_t)u;
+            unsigned key=(u&0x8000u) ? (0xFFFFu^u) : (u|0x8000u);
+            if(!j || key>bestkey) { bestkey=key; best=j; }
         }
         result->tokens[result->count++]=best;
         if(backend && backend->step_complete) backend->step_complete(user,step,best);
```

## 3 怎么构建

构建根 `D:\RouteB-work\T11-S17-CPU-20261130T172000Z`（交付树外），脚本 `7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/work/impl/build_arm17.sh` 逐臂重编，`make` 单进程：

```bash
bash 7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/work/impl/build_arm17.sh r2 7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/work/patched/src/candidate14/student_mini_native_nano.c
```

脚本内固定路径与动作（逐字）：`W=/mnt/d/RouteB-work/T11-S17-CPU-20261130T172000Z`；`cd "$W/build/M0/software/bios"`；`cp -f "$SRC" "$W/build/M0/course/software/student_mini_native_nano.c"`；`make > "$W/logs/make-$ARM.log" 2>&1`；成功后 `cp -f bios.elf bios.bin "$W/arms/$ARM/"`，并打印 `riscv64-unknown-elf-size -A bios.elf` 的 `.text/.rodata/.data/.bss` 与 `sha256sum`。

副作用：`.text` 33,472 → 33,504 B（+32）；`.rodata/.data/.bss` 不变。

## 4 测了哪些输入

12 题（q00–q11），36 腿：base / r2 / padmimic 各 1 次。仿真器 Vsim，无插桩计数。每题 ROM 由构建根 `D:\RouteB-work\T11-S17-CPU-20261130T172000Z\pkg\tools\rom12.py` 从 `bios.bin` 与归档题面 `8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703/02/image-manifest.json`（q00–q11 各一份）生成 `.init`（含 CRC32 重算）；该归档目录若被移动，先恢复路径再复现。原始表 `7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/evidence/runs-s17-13/per-question.csv`（36 行），逐腿记录在 `7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/evidence/runs-s17-13/q00/r2/run.json`（q00…q11 各有 base/r2/padmimic 三份）。

本轮新增复现入口（绝对路径，默认 dry-run）：`python3 -B /mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/relay-runs/20261201T092942Z-s2-anchor-fix/tasks/s2-fix/work/cpu_repro.py --q 02 --execute --slot --out /mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/relay-runs/20261201T092942Z-s2-anchor-fix/tasks/s2-fix/work/runs/02/r2`；`--prepare` 负责建 `work/cpu-w/` 镜像并生成逐题 `.init`，清单元数据在 `/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/relay-runs/20261201T092942Z-s2-anchor-fix/tasks/s2-fix/repro/cpu-entry.json`。

B 列口径：`padmimic` 是等长填充臂，`B_cyc = padmimic_cycles − base_cycles`，即「仅多 32 B 取指」的布局代价，用来把指令收益和落位收益分开。

## 5 原始值与差值

| 题 | base | r2 | Δ = base−r2 | B（padmimic−base） | Δ−B |
|---|---:|---:|---:|---:|---:|
| q00 | 3,083,065 | 3,068,805 | 14,260 | 1,170 | 13,090 |
| q01 | 3,075,649 | 3,061,246 | 14,403 | 1,306 | 13,097 |
| q02 | 2,578,455 | 2,571,599 | 6,856 | 980 | 5,876 |
| q03 | 4,899,481 | 4,872,881 | 26,600 | 1,762 | 24,838 |
| q04 | 4,738,850 | 4,719,317 | 19,533 | 1,492 | 18,041 |
| q05 | 4,823,764 | 4,800,367 | 23,397 | 1,945 | 21,452 |
| q06 | 7,652,885 | 7,616,090 | 36,795 | 2,634 | 34,161 |
| q07 | 7,371,795 | 7,340,680 | 31,115 | 2,873 | 28,242 |
| q08 | 7,101,510 | 7,074,186 | 27,324 | 2,648 | 24,676 |
| q09 | 4,791,089 | 4,749,973 | 41,116 | 1,904 | 39,212 |
| q10 | 4,787,570 | 4,746,390 | 41,180 | 1,574 | 39,606 |
| q11 | 4,006,975 | 3,978,867 | 28,108 | 1,671 | 26,437 |
| **合计** | **58,911,088** | **58,600,401** | **310,687** | **21,959** | **288,728** |

指令：34,586,342 → 34,210,778（Δ 375,564）。12/12 题 Δ>B。参考换算（不用于登记）：Δ 0.527%、Σ(Δ−B) 0.490%。

## 6 正确性与回退

- 36/36 腿 digest 与 `console.norm` 相同，且等于 S14 锚点；tokenlines 逐字节相同。
- decode 6 题变差（q00/q01/q02/q04/q07/q08），最大 +0.1754%（q02：438,491.67 → 439,261），未超 5% 回退护栏。
- 其余 6 题 decode 变好或持平。

## 7 判定与边界

- tester PASS：functional 12/12、engineering E1 BLOCKED、system PASS（`7-审计与验收/relay-runs/20261201T0045Z-t11-s17-gpu-pad2/tasks/s17-cpu/test/report-12.md`）。
- 机制判定「部分成立（带内不精确）」：`padmimic` 只能给等长带，不能逐位复刻落位；Δ−B 是扣掉等长带后的差值，只作带内差值，不作增益下限。
- 不外推：只覆盖 12 题，不把结论扩到未测范围。

## 8 已知口径错误

S17 回执里的 `mechanism.cycles_per_insn`（q02 0.37 / q06 0.72 / q09 0.74）与 `Δcycles/Δinstrs` 复算不符（q09 = 41,116 / 23,184 = 1.773），**不得引用**；需要每指令周期时按 Δcycles/Δinstrs 自行复算。
