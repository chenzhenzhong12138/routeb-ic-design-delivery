# 范围扫描原始结果（Windows Get-ChildItem，UTC 比对）

cut = 2026-11-27T00:00:00Z（本轮开工前时点）

- workroot 全树 `.sv`/`.v`：**2121 个，LastWriteTimeUtc > cut 的 0 个**；最大 mtime 2026-11-24T07:25:27Z
  → 0 个 RTL 改动（mtime 法；清单法：manifest.touched_files 仅 4 条，无 .sv/.v）
- M0-certification 全树：79 个文件，> cut 的 0 个；最大 mtime 2026-11-24T16:36:34Z
- S7-artifact12 全树：394 个文件，> cut 的 0 个；最大 mtime 2026-11-24T10:43:46Z
- HTML/HTM 全树：21 个，> cut 的 **0 个**
- `验收结论.json`：全树 8 个，全部在 `8-本轮实验/` 下，mtime 均为 2026-11-19 → 本 run 未新建、未改动
- `T11-20261121/INDEX.md`：mtime 2026-11-27T18:56:35Z（早于 manifest frozen_at 2026-11-28T00:24:55Z）→ 未改
- 构建工作区 `D:/RouteB-work/T11-S13-CPU-20261128T0800Z` 属 profile `5 白名单，允许构建。
- 结论：E2 三条（0 个 .sv/.v、改动只在 .c、M0-candidate/** 与 S7-artifact12/** 未动）均成立。
