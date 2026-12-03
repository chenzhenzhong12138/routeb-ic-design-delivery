# single-instance · S9G-B（round 1 补证，不重跑）

tester round 0 报 **P2：E6 单实例证据盲区**。本文件按 profile §9 变更 8 第 1 条如实登记真相，并给出脚本修正。**本轮没有重跑任何仿真**，历史 ps 快照原样保留。

## 1. 本轮「0 重叠」的实际证据 = 7 段 launch.txt 时间戳严格首尾相接

数据来自 `B/runs/*/launch.txt` 的 `start=` / `end=` 原行（同一 `flock -w 30` 会话内串行执行）：

| # | tag | start | end | 与上一段间隔 |
|---|---|---|---|---|
| 1 | attr2_q02 | 2026-11-26T04:51:58+08:00 | 2026-11-26T04:52:36+08:00 | — |
| 2 | port1_q02 | 2026-11-26T04:52:38+08:00 | 2026-11-26T04:53:16+08:00 | +2 s |
| 3 | attr2p_q02 | 2026-11-26T04:53:17+08:00 | 2026-11-26T04:53:56+08:00 | +1 s |
| 4 | noise_port_q02 | 2026-11-26T04:53:57+08:00 | 2026-11-26T04:54:37+08:00 | +1 s |
| 5 | attr2_q06 | 2026-11-26T04:54:38+08:00 | 2026-11-26T04:56:42+08:00 | +1 s |
| 6 | port1_q06 | 2026-11-26T04:56:43+08:00 | 2026-11-26T04:58:45+08:00 | +1 s |
| 7 | attr2p_q06 | 2026-11-26T04:58:46+08:00 | 2026-11-26T05:00:51+08:00 | +1 s |

结论：第 i 段的 `start` 全部 ≥ 第 i−1 段的 `end`（最小间隔 1 s，最大 2 s），**任一段的运行区间与其它段无交集**；全程跨度 2026-11-26T04:51:58+08:00 → 2026-11-26T05:00:51+08:00 = **8.88 min**。这就是本轮 E6 的 0 重叠证据。

## 2. ps 快照为空的原因：正则缺陷，不构成并发证据

`gpurun-s9b.sh:24` 原 `PATS` 只覆盖旧四件二进制名，本轮新名字（`attr2_*` / `attr2p_*` / `port1_*` / `noise_port_*`）一个都匹配不到，于是 14 次快照（7 段 × 前/后）只剩表头行。**空快照既不能证明有并发，也不能证明没有并发**，本轮一律不拿它当证据。

修正前后对照（`gpu/scripts/gpurun-s9b.sh`）：

```diff
-PATS="rtlsim|vortex|native_nano|ctrl_q0|port_q0"
+PATS="rtlsim|vortex|native_nano|ctrl_q|port_q|port1_q|attr2_q|attr2p_q|noise_port"

 snap() {
-  { echo "=== $2 $(date -Is) ==="; ps -eo pid,etimes,args | grep -Ei "$PATS" | grep -v grep || true; } >> "$1"
+  local out
+  out=$(ps -eo pid,etimes,args | grep -Ei "$PATS" | grep -v grep || true)
+  { echo "=== $2 $(date -Is) ==="
+    if [ -z "$out" ]; then echo "NONE (no matching process)"; else echo "$out"; fi
+  } >> "$1"
 }
```

两条改动：①`PATS` 覆盖本轮全部二进制名；②无匹配时显式写 `NONE (no matching process)`，让「空」与「没匹配到」在证据上可区分。

## 3. 本轮结论与残留限制

- **E6 结论不变**：0 重叠由 §1 的时间戳链证明，不依赖 ps。
- **残留限制**：本轮 ps 快照（`B/ps-before.txt` / `B/ps-after.txt`）是空表头，已按「不构成证据」处理；**未重跑**，因此无法事后补 ps 快照。下一轮的 ps 证据才有 `NONE` 行或真实进程行。
- 历史文件 `B/ps-*.txt` 未改一字（round 1 只新增本文件）。
