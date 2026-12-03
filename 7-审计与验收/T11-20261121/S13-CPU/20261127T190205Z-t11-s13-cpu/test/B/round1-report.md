# S13-B 修复轮 1 复测报告（同一 tester，round=1）

```
被测对象 : <EV>/B/*（estimate.csv、cost-model.md、notes.md、manifest.json、protocol.md）
           <run>/src/candidate/{M0_candidate.c, candidate.diff}、<run>/tools/run_s13.sh
候选源   : sha256 8054299774836b01e247a03e80a81ce82c21436d35414147cfc6890444ad1d7a（16141 B，318 内容行）
父版源   : c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0（未变，12413 B / 270 行）
补丁     : candidate.diff 4 hunks / 91 行（sha256 8b037eda…c4cf），我用自写重放器逐 hunk 打到父版，结果与候选源逐字符相同
范围     : 只核 D1–D6；U1/U2/U3/U5/U7 按上轮 PASS 不再重测（其数据未改：counts.csv mtime 未变、源 SHA 未变）
环境     : 仍未跑仿真（WSL 拒绝 / 无工具链，profile §12 R1 不变）；本报告不含任何实测周期
```

## 0 复测结论

| 项 | 上一轮 | 本轮 | 判据落点 |
|---|---|---|---|
| D1 M4 对 2/3 调用点失效 | 缺陷 | **闭合** | 具名 id 映射，三个 norm 调用点全命中；estimate/notes/cost-model 次数与覆盖一致 |
| D2 脚本缺 digest 断言 | 缺陷 | **闭合** | 两条完整锚点写死 + 逐成员断言 + 不符 exit 1 打 stderr；protocol §3 第 1 条同步 |
| D3 q02 decode 非逐字 | 缺陷 | **闭合** | 591624.3333333334 / 829660.3 全精度，且 run.json 行号引用我逐行复核成立 |
| D4 反推值标成静态 | 缺陷 | **闭合** | §1.1 改 `[静态+反推]`，脚注给出 13/5→9 算式与前提（M0 220 行） |
| D5 rope 行号 | 缺陷 | **闭合** | cost-model 表 54–70、notes「行号口径」段；counts.csv 无行号列，无需同步 |
| D6 manifest 行数 | 缺陷 | **闭合** | 318 + lines_note（wc -l 口径）；notes 头同步；我独立数出 318 |

**verdict = PASS（仅就 D1–D6 与随之复判的 U6）。**
上一轮 U6 的两条不达标（缺脚本内 digest 比对、锚点非逐字）本轮都已消除，故 **U6 复判 PASS**。
测量类（F1/F2/F3、S1–S3 的实测面）状态不变：**BLOCKED(env)**，本轮不登记任何收益。

## D1 · M4 常量表 — 闭合（并已重做位一致复核）

- **代码**（`M0_candidate.c:91–103`）：`tbl[3][16]` + `have[3]` 保留，新增
  `int slot = id==MINI_FINAL_NORM ? 0 : id==MINI_ATTN_NORM ? 1 : id==MINI_MOE_NORM ? 2 : -1;`，
  `slot>=0` 走表（表项按**实际 id** 计算 `(float)m->weight[id][j]*m->scale[id]`），否则逐字走父版原式。
- **三个调用点全命中**（候选源实测）：237 行 `MINI_ATTN_NORM`(3)→slot 1、289 行 `MINI_MOE_NORM`(4)→slot 2、
  301 行 `MINI_FINAL_NORM`(2)→slot 0。头文件 `student_mini_native_nano.h:7–12` 枚举顺序
  `MINI_EMBEDDING=0, MINI_LM_HEAD=1, MINI_FINAL_NORM=2, MINI_ATTN_NORM=3, MINI_MOE_NORM=4` 与注释一致（19 个张量）。
- **数值语义仍不变**（我复核的要点）：① 表项表达式、操作数、乘法顺序与父版逐字同；② 外层
  `(x[j]/root)*tbl[slot][j]` 与父版 `(x[j]/root)*(w*s)` 同乘序、无重结合；③ 表按 id 分槽 ⇒ 不存在跨 id 污染；
  ④ 越界：slot 上限 2 < 3，越界不可能（上一轮"if(id<3) 掩盖枚举假设"的问题消失）；
  ⑤ 遗留语义前提（未见变化、上轮已列）：static 表按「整会话单一模型」假设，换模型不重算——notes §1 已写明。
- **文档同步**：`estimate.csv` M4 行 mechanism 已写"三个调用点全部命中"、assumption 写
  "288/848 = 3 类 norm × 每 call 16 次 × 调用数，是实际覆盖值"；`cost-model.md:114–122` 同口径；
  `notes.md:19–24` 与新增 `notes §1.1`（贴出头文件枚举原文并列出三个 id → 槽位）齐备。

## D2 · run_s13.sh digest 断言 — 闭合

- 锚点写死并完整：`run_s13.sh:22` `ANCHOR_Q02=324c7cb8d628421f31f6c4598013b6684e4be400ffb39fa9c23f6dcd9899f7b0`、
  `:23` `ANCHOR_Q06=88953f841b504d473bc17f6ce5648ef3d265a7e1e2c0abb02ad46230399428c0`（grep 命中，长度 64，逐字对上封存值）。
- 断言在每题跑完后对**当前成员**执行（`:96–108`）：取 `run.json` 的 `digest` 与 `anchor_of "$key"` 比，
  不等则三行 stderr（成员/题、期望、实际 + 判据）并 `exit 1`；相等则打印 `digest OK`。
  脚本按成员调用（M0/CTRL/CAND 各跑一次），故三个成员都被同一个锚点断言覆盖。
- `protocol.md §3` 第 1 条已改为"digest 不等即判该成员无效，不得继续比较周期（M0/CTRL/CAND 同一锚点断言，脚本内置、不符 exit 1）"。
- 其余 U6 要件未回退：`set -euo pipefail`(10)、不覆盖已有输出(31)、单实例前后检查(37–42/79/87/91)、
  逐题 ROM 重生(82–84)、失败即退(90/93)、CSV 抽取字段整齐。

## D3 · 锚点 decode 逐字 — 闭合（我按行号逐行复核）

| 题 | protocol 值 | run.json 实测（我读的行） |
|---|---|---|
| q02 | 591624.3333333334 | `q02/run.json:68` `"decode": 591624.3333333334,`（同文件 `:50` cycles 3260783、`:67` ttft 1485680） |
| q06 | 829660.3 | `q06/run.json:124` `"decode": 829660.3,`（同文件 `:99` cycles 11951180、`:123` ttft 3654347） |

protocol §2 表已改全精度，并加"逐字复制、不四舍五入"说明与上述文件行号；其余 10 个锚点字段与上轮核对结果一致（未变）。

## D4 · 反推标注 — 闭合

- `cost-model.md:20` 标题改 `[静态+反推]`；`:26–30` 脚注给出：`Σrows=13`（T-C §2 embed 调用数）、
  `steps=5`（T-C §2 lm_head 调用数）⇒ `prompt_count = 13 − (5−1) = 9` ⇒ `Σlength = 9+10+11+12+13 = 55`，
  并注明前提是"每 step 只增 1 行"（M0 源第 220 行 `unsigned rows=step ? 1 : prompt_count;`）。
- 全文不再有把 9/55 称静态直读的表述；1.2/1.3 的元素与调用数仍标 `[静态]`（确由源码逐行数出）。

## D5 · rope 行号 — 闭合

- `cost-model.md:67` 表：`rope | 54–70 | 93–109 | 相同 | 760 字符全等`（并注明口径 = 函数定义行到右花括号行，V0 的 69 是内层 `}`）。
- `notes.md:78–81` 新增「行号口径」段，给出 M0 93–109 / V0 54–70 并解释 round0 的 54–69 来历。
- `counts.csv` 无行号列 ⇒ 无需同步（与 D5 判据一致）。我另核：`M0_candidate.c` 的 rope 仍在 105–121 区间，函数体与父版 93–109 逐字符相同（上轮已证）。

## D6 · manifest 行数口径 — 闭合

- `manifest.json`：`candidate_source.lines = 318`、`bytes = 16141`、`sha256 = 8054299…`（与落盘实测逐字一致）、
  新增 `lines_note`："行数按 wc -l 计：文件末尾有换行时 wc -l = split('\\n') 元素数 − 1；父版 270、候选 318 同口径"。
- 我独立数：候选 16141 B，末字节为换行，换行数 318 ⇒ `wc -l` = 318 ✓；父版 12413 B、270 ✓。
- `notes.md:7` 头行同步为 318 行 / 16141 B / 新 SHA；`manifest.json` 的 `diff_lines = 91` 与 diff 实际 91 行一致。

## 5 残留（不影响 D1–D6 判定，但需 planner 授权才能改）

1. **`B/resume.md:13` 仍写 "4 hunks / 88 行"**，diff 现为 91 行。`repair-r1.md` §0 的可改清单**不含** resume.md，
   实现者按边界没动它（mtime 仍 19:29）。建议下一轮把它列入白名单一并改，或由 planner 收口时统一。
2. `cost-model.md:4` 头部仍写 `round: 0`（内容已是 round1 口径）。纯记账，不影响判据。
3. `run_s13.sh` 的 `anchor_of` 只覆盖 q02/q06，其它题（未来扩到 12 题）会**静默跳过** digest 断言（`:97–98` 的 `[ -n "$exp" ]`）。
   本轮 D2 判据只要求两题，故不算未闭合；但扩样前必须补齐锚点，否则"逐位一致"会退化成人工检查。

## 6 本轮未做（不得判 PASS 的项）

F1/F2/F3、S1–S3 的实测面、δ_layout、E6 单实例实测：**BLOCKED(env)**，原因与上轮逐字相同（无 WSL / 无 riscv 工具链 / Vsim 为 Linux ELF64）。
本包仍 `compiled:false`、`measured:false`；`estimate.csv` 的 M1/M2 区间仍是 `[推算]`，M3/M4 仍只给次数，不得当收益登记。
