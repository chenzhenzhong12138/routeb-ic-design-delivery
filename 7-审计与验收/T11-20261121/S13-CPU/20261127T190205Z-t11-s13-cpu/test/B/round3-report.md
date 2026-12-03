# S13-B 修复轮 3 窄核（同一 tester，round=3，本轮最后一次）· 只核 F1/F2

```
范围 : F1（resume.md 候选 SHA 必须 = manifest = 实测）｜F2（emit_row 移到 digest 断言之后、唯一、失败路径不变）
未动 : F1/F2 之外一切不重测；D1–D6、E1–E3、U1/U2/U3/U5/U7 沿用 round1/round2 结论
环境 : 仍未跑脚本（无 bash / WSL 被拒，round2 §E1-C 同一结论）；本轮全部为静态核 + 我自己现算的哈希
```

## 0 结论

| 项 | 结论 | 判据落点 |
|---|---|---|
| F1 候选 SHA | **闭合** | 我现算 = `8054299…1d7a`，与 manifest 两处字段逐字相同；resume.md 只剩这一个真实值，旧缩写 0 次 |
| F2 emit_row 行序 | **闭合** | 断言块 121–142 → `emit_row` 145 → `done` 146；调用唯一；两条失败路径（缺锚点 130 / digest 不符 139）仍是 `exit 1` 且 stderr 原文未改 |
| 结构回退 | 无 | 149 行、开关解析/锚点表/单实例/ROM/不覆盖/失败即退全在，行号与 notes §5 的 `grep -n` 完全吻合 |

**verdict = PASS（F1、F2 均闭合）。**

## F1 · 候选源 SHA（我自己算，不采信任何数字）

```
我对 src/candidate/M0_candidate.c 做 sha256 ：8054299774836b01e247a03e80a81ce82c21436d35414147cfc6890444ad1d7a
字节数 / 换行数                                ：16141 B / 318
manifest.candidate_source.sha256               ：8054299…1d7a   == 我算  ✔
manifest.source_sha256.candidate               ：8054299…1d7a   == 我算  ✔
manifest 登记的 bytes / lines                  ：16141 / 318     == 实测  ✔
父版一侧（未被本轮触碰）                        ：c20ddd35…84c0（两处字段一致）
```

**resume.md 侧**：全文只出现一个 64 位十六进制串，就是上面的 `8054299…1d7a`（第 12 行）；
`ebf44070` 出现 **0** 次；省略号缩写 `…` 出现 **0** 次（不再有"缩写 + 尾号"的写法，无法再被误读）。
另有 1 个 8 位串 `20261121` 是 run 路径里的日期目录，不是哈希。
第 13 行的补丁行数口径也仍在（`4 hunks / 91 行`，与我 round2 实测的 91 行一致）。

## F2 · 断言在 emit_row 之前（行序 + 唯一性 + 失败路径）

当前 `tools/run_s13.sh`：149 行 / 7533 B / sha256 `9ca134e2…cc43d`。关键行号（我自己 grep，与 notes §5 一致）：

```
102  for q in ...; do
120    [ -f "$OUT/runs/.../run.json" ] || die ...      # 先确认产物存在
121    # digest 锚点断言
122    exp=$(anchor_of "$key")
123    if [ -z "$exp" ]; then
125      if [ "$ALLOW_MISSING" = "1" ]; then
126        echo "...[WARN] ANCHOR_MISSING..." >&2          # 仅降级为 WARN
127      else
128        echo "...[FATAL] ANCHOR_MISSING..." >&2
130        exit 1                                        # 缺锚点非零退出
132    else
133      got=$(python3 -c '...["digest"]' ...)
134      if [ "$got" != "$exp" ]; then
135        echo "...[FATAL] digest 不符..." >&2
139        exit 1                                        # digest 不符非零退出
141      echo "[run_s13] digest OK ..."
144    # 断言通过后才落 CSV 行
145    emit_row "$key" "$OUT/runs/$BID/$key/run.json"    # 唯一调用点，在断言之后
146  done
```

- **唯一性**：`emit_row "` 全文命中只有 145 这一处（另 72 行是函数定义 `emit_row(){`）。round2 的 :121 调用已不存在。
- **失败路径未被削弱**：缺锚点默认 `exit 1`（130）、带 `--allow-missing-anchor` 只 `WARN`（126）、
  digest 不符 `exit 1`（139）并打期望/实际/判据三行；三处 stderr 文案与 round2 逐字相同。
  唯一的行为变化是"断言失败时不再先写 CSV 行"——这正是 F2 要求的。
- **结构未回退**：`set -euo pipefail`(12)、`declare -A ANCHORS` 12 条锚点(37–50)、开关解析(14–23)、
  `single_instance` 前后检查(64/106/114/118)、不覆盖已有输出(58)、逐题 ROM 重生(109–111)、失败即退(31/111/117)、
  收尾两行 echo(148–149) 全在；行数仍 149，与 round2 相同（只挪动位置，未增删逻辑）。
- notes.md 新增 §5（329–344 行）贴出 `grep -n` 原样输出，行号与脚本实测**逐行吻合**（22/121/122/126/128/131/140/142/145/146）。

## 3 未做 / 不可验（不得当 PASS 的部位）

- 脚本仍未真正执行：本机无 bash（`bash --version` 退出码 1，System32`bash.exe` 是 WSL 启动器），
  `wsl.exe -e` 返回 0xFFFFFFFF（round2 §E1-C 实测）。因此"断言失败真的会 exit 1"仍是**静态**结论，
  与本轮 F1/F2 的判据（行序、唯一性、失败路径存在）相符，但不构成运行时验证。
- F1/F2 之外不再判：WSL 恢复后第一条命令应为 `bash -n tools/run_s13.sh`，再用假包根跑一次"有锚点但对不上"与
  "无锚点"两种用例各一次，届时才能把 round2 的 E1 与 round3 的 F2 从静态升级为实测。

## 4 三轮累计状态（供收口引用）

| 轮 | 项目 | 结论 |
|---|---|---|
| 0 | U1–U7 | U1/U2/U3/U4/U5/U7 PASS，U6 FAIL（缺 digest 断言、decode 非逐字） |
| 1 | D1–D6 | 全闭合；U6 复判 PASS |
| 2 | E1–E3 | 全闭合（12/12 锚点逐字、行数口径、round 头）；E1 执行实证 BLOCKED(env) |
| 3 | F1–F2 | 全闭合（SHA 三方一致、断言先于 emit_row） |
| 全程 | F1/F2/F3（功能）、S1–S3（系统）实测面、δ_layout、E6 | **BLOCKED(env)** —— 未编译、未仿真，不登记任何收益 |
