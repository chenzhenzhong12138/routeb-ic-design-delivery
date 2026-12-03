
---

# 附录 · round 1 复测（只判修复项）

    manifest: round=1  frozen_at=2026-11-24T23:47:16+08:00  diff_lines=12
    复测时刻: 2026-11-24T23:53+08:00  只判 T3/T4 五处修复；T1/T2 不重算（round 0 已 PASS，且本轮未触碰性能数）
    结果: **FAIL（1 处遗留，1 行可改）**

## R1 五处修复逐项核（全部为真）

| # | 声明 | 实测 | 判 |
|---:|---|---|---|
| 1 | evidence-binding §4 七条→六条、引 audit-after L21–L26、说明 L10 已闭、L63「七条」→「六条」 | L43 标题"6 条…L21–L26"；L45–L50 六条各带行号；L52–L54 说明（含 `gpu_baseline_1000_sealed=true` 故不列入）；L64"§4 六条字面量未闭" | **对** |
| 2 | csv promotion missing_items 改引 audit-after 六条 | 该格 = "open_gates 未闭：S0 冻结产物 audit-after.json L21–L26 逐字六条（其中 GPU Nano 对照属 GPU 侧…）" | **对** |
| 3 | reconciliation L46–L52 六条并注行号、L59「第 5 条」→「第 4 条」 | L46 引 L21–L26；L47–L52 逐条带 L21…L26；L59"其中第 4 条是 GPU 侧门" | **对** |
| 4 | operator_gain 方案 a | csv：`0/3` + `status=已有证据`；reconciliation L30"按 0 档计（无可核加权板）且无可用来源"、L32"状态：已有证据" | **对**（"0/3+本轮未审"冲突已消除） |
| 5 | nano_gain `1–2/2`→`0–2/2` | csv band=`0–2/2`；band_condition 三读法（P3→2 / P2→1 / 旧 P1 0.792%→0）全保留；reconciliation 3×2 表未删 | **对**（区间含 0 端，自洽） |

- S0 基线未变：`S0/audit-after.json` SHA 仍 `a502c0ac…7b52`，L20–L26 仍是六条，**「完整1000条候选板尚未独立封存」已不在未闭门清单**（evidence-binding L54 明确记为"已闭"）。
- SHA 抽核（5/5 与文件一致）：score-evidence `963a69e1…`、reconciliation `ff2de4fa…`、evidence-binding `2e176736…`、`comparisons.md` `8e70c250…`（未改）、`00-inputs.md` `c7b68fd0…`（未改）。
  → 实际只有 3 个 SHA 变，"5 个新 SHA"表述不严（2 个未动），但 manifest 登记值与文件**全部相符**。
- 红线未被顺手改动：mean 10.5537 / median 10.7142 / min 9.0134(q08) / regressions [] 原样（comparisons L32，SHA 未变）；`9.1012`、`7,184,546`、q06 `−5.92%` 全部仍在"不得相加/只作旁注/是变快"的否定句里；`clause_verbatim` 5/5 仍是 rubric.json 原文子串。

## R1 遗留（未在五项声明内）

- `A/00-inputs.md` **L31**：`…A5 未闭门清单：逐条抄 open_gates 原文 **7 条**，不重跑、不改判` —— 与已改对的 §4（6 条）**互相矛盾**，是本轮 T3 事实错误的最后一处残留。
  该文件 SHA 仍是 round 0 的 `c7b68fd0…`（本轮未触碰）。
- `tasks/A-scoring/candidate/notes.md` **L7**：`…open_gates 字面量 **7 条**` —— 同一处残留的第二例（该文件不在 manifest 的 5 文件 source_sha256 内，但它是 candidate 的 notes，随包冻结）。
- 已确认干净：score-evidence.csv、scoring-reconciliation.md、comparisons.md、evidence-binding.md 中不再有"7 条/七条"。

## R1 判定

**FAIL**，原因只有这两处"7 条"残留；五项声明修复我逐项核过，均为真改而非文字声明。
修法（两格，不重跑任何东西）：
1. `A/00-inputs.md` L31 的 `7 条` → `6 条（S0/audit-after.json L21–L26）`；
2. `tasks/A-scoring/candidate/notes.md` L7 的 `open_gates 字面量 7 条` → `6 条`。
