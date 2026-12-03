# T11 · S0 · 父链（PARENT-CHAIN）

> 一条链只回答三个问题：**父是谁（SHA）→ 差了什么（diff）→ 过了哪些门（门槛）**。全部数字取自已封存收据，本轮不新增运行。

## 0. 链条总览

```
课程参考包 student-mini-v1 (6-源码引用/原始参考包)
   └─ baseline  3d45d0a4…  Vsim aab301bb…  ROM 128 KiB  ptq.npz 809472c0…
        ├─ stride   4fdb8b32…  (8 行)      ─ final-stride 1b604eaf… (15 行)
        ├─ rne15    4118bad1…  (11 行)
        ├─ stride_rne15  b3ccf5cb…  (26 行)   ← 当前最优，T11 主线父版
        │     └─ frozen-combo-0…11（12 次独立重启，源码 SHA 与父版相同）
        └─ matmul4  ab4b25a2…  (36 行)   ─ 已拒绝（TTFT 退化 1.723%）
```

## 1. 父 → 子（逐条可核）

| 关系 | 父 SHA-256 | 子 SHA-256 | 改动 | 判决 |
|---|---|---|---|---|
| baseline → stride_rne15（T11 主线） | `3d45d0a4…bd1e6` | `b3ccf5cb…8225b` | 26 行 / 1 文件 | 候选保留，未晋升（HOLD） |
| baseline → final-rne15 | `3d45d0a4…` | `4118bad1…` | 11 行 / 1 文件 | 单独效应，作消融项 |
| baseline → stride（终版） | `3d45d0a4…` | `1b604eaf…` | 15 行 / 1 文件 | 单独效应，作消融项 |
| baseline → matmul4 | `3d45d0a4…` | `ab4b25a2…` | 36 行 / 1 文件 | **拒绝**：TTFT 退化 1.723% |
| stride_rne15 → frozen-combo-0…11 | `b3ccf5cb…` | `b3ccf5cb…`（同） | 0 行 | 12 次独立重启，用于正确性冻结 |

同一条链上的不变量（全候选一致，可当硬约束）：

| 不变量 | 值 |
|---|---|
| 仿真器 | `Vsim` = `aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf`（11,848,488 B，18/18 目录相同） |
| 工具 | Verilator 5.040 2025-08-30 rev UNKNOWN.REV，launcher `491c95e1…` |
| ROM | 131,072 B |
| 模型 | `ptq.npz` = `809472c0b65cab930dbf05254f23bf6dd4a13f3b6b6ee76f08e4c086a9446b74`（15,483 B） |
| 浮点口径 | `-ffp-contract=off -fno-fast-math` |

## 2. diff：baseline → stride_rne15（3 个 hunk，+22 / −4）

唯一改动文件：`student_mini_native_nano.c`（214 行 → 232 行）。

```diff
--- baseline/student_mini_native_nano.c
+++ stride_rne15/student_mini_native_nano.c
@@ -23,6 +23,13 @@
     if(r*2u>(uint64_t)d || (r*2u==(uint64_t)d && (q&1u))) ++q;
     return n<0 ? -(int64_t)q : (int64_t)q;
 }
+static int64_t rne15(int64_t n) {
+    /* B2: n/32768 RNE via shift+mask, bit-exact with rne_div(n,32768). */
+    uint64_t a=n<0 ? (uint64_t)(-(n+1))+1u : (uint64_t)n;
+    uint64_t q=a>>15, r=a&0x7fffu;
+    if(r>0x4000u || (r==0x4000u && (q&1u))) ++q;
+    return n<0 ? -(int64_t)q : (int64_t)q;
+}
 static float quantize(const float *x, unsigned n, int8_t *out) {
@@ -37,13 +44,24 @@
     float s=quantize(x,in,a)*m->scale[id];
+    const int8_t *w=m->weight[id];
+    unsigned stride=transpose ? 1 : out;
     for(unsigned j=0;j<out;++j) {
         int32_t acc=0;
-        for(unsigned k=0;k<in;++k)
-            acc+=(int32_t)a[k]*m->weight[id][transpose ? j*in+k : k*out+j];
+        if(in) {
+            const int8_t *p=w+(transpose ? j*in : j);
+            unsigned k=0;
+            for(;;) {
+                acc+=(int32_t)a[k]*(*p);
+                ++k;
+                if(k==in) break;
+                p+=stride;
+            }
+        }
         y[j]=rounded((float)acc*s);
@@ -103,8 +121,8 @@
-                denominator=(int32_t)rne_div((int64_t)denominator*old,32768)+added;
-                for(unsigned j=0;j<8;++j) numerator[j]=rne_div(numerator[j]*old,32768)+(int32_t)keys[token*12+j]*added;
+                denominator=(int32_t)rne15((int64_t)denominator*old)+added;
+                for(unsigned j=0;j<8;++j) numerator[j]=rne15(numerator[j]*old)+(int32_t)keys[token*12+j]*added;
```

三处改动对应三个机制（不是一次混改）：① 新增 `rne15()`（`/32768` 的 RNE 用移位+掩码替代 64 位软件除法）；② `matmul` 内层改为**指针递推 + stride**（消除 `k*out+j` 乘法寻址）；③ 两处固定的 `rne_div(...,32768)` 调用点换成 `rne15()`。`rne15` 只在 `n/32768` 这一固定分母处替换，动态 `rne_div` 保留（`dynamic_rne_preserved: true`）。

## 3. 门槛清单

| # | 门槛 | 阈值 | 实测 | 证据 | 判定 |
|---|---|---|---|---|---|
| G1 | 12 题逐位一致 | 0 差异 | 12 题 / 81 步；hidden 1,296 值、logits 20,736 值全一致；`all_inputs_match_frozen_images=true` | `8-本轮实验/CPU-Nano组合最终确认-20261110/验收结论.json` | PASS |
| G2 | 三指标同时报告 | 必须全报 | TTFT 3,859,315→3,681,514（−4.607%）；decode 831,250.50→771,051.75（−7.242%）；session 7,184,546→6,765,949（−5.826%） | 同上 `metrics` / `cycle_reduction_percent` | PASS |
| G3 | 主指标（TTFT）≥2% | ≥2% | −4.607% | 同上 `primary_threshold_reached=true` | PASS |
| G4 | 单题回退 ≤5% | ≤5% | 12/12 冻结题通过；**逐题计时回退未单列**（冻结 12 题只验正确性） | 同上 `frozen_questions_passed` | 未测 → S4 补 |
| G5 | 来源绑定 | 工具+源码+产物三环 | GPU：版本/SHA/commit/diff=0/产物 SHA 全齐；CPU：版本+SHA 双证，无 git 改用内容寻址 | `SOURCE-BINDING.json` | PASS（CPU 为内容寻址） |
| G6 | 硬件未改 | 只碰 .c/.cu | CPU 只改 1 个 `.c`；GPU 只改 `.cu`；`.sv/.v` 0 次手工编辑；18/18 `Vsim` 同 SHA | `HARDWARE-UNCHANGED.md` | PASS |
| G7 | 离线审计 | 返回码 0 | `audit_delivery.py` → 0，`SELECTED_SEALED_EVIDENCE_PASS_WITH_OPEN_GATES` | 清场前后各一次，见 `CLEANUP-REPORT.md` | PASS |
| G8 | 指令/流量副作用 | 必须报 Δ | 候选：instructions 3,760,500、ibus 2,377,696 B、dbus 973,514 B、dma 0 B；**父版无同口径计数** | 候选 `status.json.runs[0].target_logical_counters` | 仅单侧 → S4 补 |
| G9 | 正式晋升 | 全门闭合 | `formal_promote=false`，`physical_ppa=HOLD` | 同上 + `audit_delivery.py.open_gates`（6 项） | **HOLD** |

## 4. 裁决与理由

- **裁决：HOLD（不晋升）。** 与收据 `formal_promote=false` 一致，不做人工上调。
- 不晋升的硬原因不是性能，而是**门没闭合**：完整 1000 条候选板、原物理来源 18 项匹配、映射后整机等价/布局布线/提取后时序、功耗与能耗、最终 ZIP/CRC 与干净环境复现 —— 这 6 项在 `audit_delivery.py` 的 `open_gates` 里逐条列明。
- 因此 T11 的定位是**继续在 CPU 软件层做收益**（P3 weight-stationary），不是冲晋升。G4/G8 两项缺口在 S4 一次性补齐。

## 5. 复核命令

```powershell
# 父/子 SHA
Get-FileHash -Algorithm SHA256 '8-本轮实验\nano-fixedrom-baseline-1794284177187099883\student_mini_native_nano.c'
Get-FileHash -Algorithm SHA256 '8-本轮实验\nano-fixedrom-final-stride_rne15-1794285560216420872\student_mini_native_nano.c'
# diff（应为 3 个 hunk、+22/−4）
python 7-审计与验收\T11-20261121\S0\tools\diff_candidate.py
# 门槛原始收据
python audit_delivery.py
```
