# A/00-inputs.md · 本轮实际读过的输入（唯一读凭证）

生成时刻: 2026-11-24T23:15:46+08:00
说明: 下表只列本包**真正打开读过**的文件；SHA256 为本轮实测（PowerShell `Get-FileHash -Algorithm SHA256`），
用于证明读的是哪一版；本轮未重算、未改写任何旧证据内容。路径相对 workroot。

| # | 文件（相对 workroot） | SHA256 | 读它回答了什么 |
|---:|---|---|---|
| 1 | relay/IMPLEMENTER-CARD.md | 53084cc590b45b1d623052c5df242c2731f3c37913236bbba69d449d4c89a585 | 本角色的读写边界、冻结与 manifest 要求 |
| 2 | 7-审计与验收/relay-runs/20261124T143319Z-t11-m0-certify/tasks/A-scoring/implement.md | 7019de7ec8bef6b13f79ec670e0aedee0fa3d13754aa70ebd8a278a130b145e0 | A1–A5 五步、写入白名单、A-F1…A-F6 自检、禁止项 |
| 3 | 7-审计与验收/relay-runs/20261124T143319Z-t11-m0-certify/profile.md | 39d9670c9fd280e8537f4de7de8e9cf6a2dd5a45aea657775031a970df38ca48 | 冻结边界、rubric_refs 起点档位、身份冻结值、stop_conditions |
| 4 | 7-审计与验收/relay-runs/20261124T143319Z-t11-m0-certify/scoring-map-template.md | 61df1cc2fc3f1e2c9ef40f1791d2144d68b580e9aedf85828125dedf55d2fb48 | 13 列定义、五项逐项陷阱、三态写法 |
| 5 | 7-审计与验收/relay-runs/20261124T143319Z-t11-m0-certify/comparisons.md | 537649e61bc02527e4c035ea33553869a027f99382bd06f3ac715dcc2626bc7e | C1/C2 定义与分母规则、X0 只作旁注、三条红线 |
| 6 | 7-审计与验收/老师网页合同快照/rubric.json | 9df3c357c76848455be52969fc70da470227b62dd74bd4ed0c101cd28b007d25 | optimization 五项原文 evidence 逐字、档位阈值、rules 9 条 |
| 7 | 7-审计与验收/老师网页合同快照/spec.json | e94ec8dc06df6a190e1d70be786ac4ea1439aa960470e276191b7819d83a8884 | 平台/算子/seed/数值合同/打包上限（1 GiB 压缩、3 GiB 展开） |
| 8 | 7-审计与验收/T11-20261121/S0/PARENT-CHAIN.md | c9626c70232f45b3fa23a800e13c31c4a0ea03b7c5178ff19da6f6e92e2ee65d | 父链 SHA 表、G1–G9 门槛、G9=HOLD 及其 6 项门未闭的叙述 |
| 9 | 7-审计与验收/T11-20261121/S0/SOURCE-BINDING.json | 5231ea0847bda7a08a0f653c9ac18faa2bb360342c2aebd4dd0d0ec74644d6b7 | 来源绑定台账：第 143 行绑 Vsim `aab301bb…`、第 154 行绑 checkpoint `809472c0…`；**不含** M0 源码/bios SHA（S0 期产物） |
| 10 | 7-审计与验收/T11-20261121/S7-artifact12/20261124T095634Z-t11-s7-artifact12/freeze-12q.md | 5f8bfdea89d09be37abfbf275bb478d2a7963001f4ff44bc15b4d1f7f07816e8 | 12 题清单与冻结 digest（§5）、取数前冻结的指标与主指标（§6：主指标=整会话 r(q)）、J1–J5 判退 |
| 11 | ……/S7-artifact12/…/A/identity.md | c8b3a3bf8ac65f9cd576e2d6e342021da6a4b06720adb55678402145d0425585 | Vsim/A0 bios/M0 bios 实测 SHA 与冻结值 MATCH |
| 12 | ……/S7-artifact12/…/A/bind12.csv | fc147ea3c892dfe53b63510698127bdf790c48217bc1646a112744aabaddf232 | 24 份逐题 ROM 的 crc32/imm/init_sha256/bios 绑定 |
| 13 | ……/S7-artifact12/…/A/per-question.csv | cfcad28fce53e00ac19914084e8f43990fc8825ac2ec5e6c6c0fa104c0b7c02e | 12 题逐题 session/TTFT/decode/Δinstr/Δibus/Δdbus/out_identical/gate_j |
| 14 | ……/S7-artifact12/…/A/results.json | 36197a74a27bc6635d3ee06efda8842eaee2a3914659ae328d35cde915705708 | 聚合 mean/median/min/regressions、公式与分母定义、X0 旁注禁令 |
| 15 | ……/S7-artifact12/…/A/candidate/manifest.json | 27cb5a26319d538a131b6b38277103160a1950fe02b2e4aaf1de3e4486c8ad5d | 上一轮候选包冻结字段（本轮只读引用） |
| 16 | ……/S7-artifact12/…/B/verify/report.md | 3df73f390dd431d1e33f81ad3a17706512aa1d869ac0e63a325183ddbb2f3d12 | tester 独立复核结论（只读引用，未据此加档） |
| 17 | ……/S7-followup/20261124T071008Z-t11-s7-followup/B/mechanism.md | 85cf341641f06c74ce0afb37969f9722b70db071ca911519fda843d2a8142d4c | 静态站点计数（matmul 9→3 等），支撑 attribution 的"机制与计数相符" |
| 18 | ……/S7-followup/…/B/alt-control.md | b8509ddba7a1e85f05c367faf6e8598d380fd8741c5f8a5e33ad6e559ddfa927 | Δinstr 与可加性残差（≤1%）对照，支撑 attribution 的对照证据边界 |
| 19 | ……/S7-followup/…/B/bare.csv | 27f04997ed9a1689988a1e6ff539e3863a2d07250d132545d2e24bcb0fff0163 | C0/C0 旁支/Q0/A0/M0 的裸建 session 绝对水位；C2 的 q02/q06 基线来源 |
| 20 | ……/S7-followup/…/A/builds.csv | 5483ff904ace4c3e411a3395a16d150afbf37e7086455346a580d2a8365329e3 | 四版 bios SHA 与构建记录 |
| 21 | 7-审计与验收/T11-20261121/S7-artifact12/…/A/runs/{A0,M0}/q{00,06,09}/run.json | 各 ~1.2–2.0 KB（逐文件，见 A/comparisons.md 抽查表） | C1 抽查：用原始 run.json 的 cpu.cycles 重算 r(q) |
| 22 | D:\\RouteB-work\\T11-S7-followup-20261124T071008Z-t11-s7-followup\\tools\\rom12.py（运行环境侧只读） | 369d4bcf6c265144acdb02184a45459837b0e34225c4bcfae213c072c7d041e6 | A4 条件②：ROM 重生工具是否在位（只核文件存在与 SHA，未执行） |
| 23 | audit_delivery.py（workroot 根，只读引用） | 未重算（只 grep `open_gates` 字符串，不执行为脚本） | A5 未闭门清单：逐条抄 open_gates 原文 6 条（S0/audit-after.json L21–L26），不重跑、不改判 |
| 24 | D:\\RouteB-work\\T11-S7-followup-…\\build\\C0\\software\\bios\\bios.bin（只读） | 026855f44d763dc68b8db1af2666a915f9da50cdc6d4427844bad39a1909f248（45,996 B） | A4 条件①：C0 bios 在位且 SHA 与冻结值一致 |

## 未读声明（避免"读过"被夸大）

- 未打开 `8-本轮实验` 任何目录（禁全盘扫描）；12 题题面只通过 `freeze-12q.md §5` 的冻结副本引用。
- 未打开 tester 既往报告以外的历史实验正文；未跑 `git log`。
- `audit_delivery.py` **未执行**（会重跑审计）；只用 `Select-String` 抄 `open_gates` 字面量。
- 1000 条算子板的原始产物**本轮未定位**：在 `S7-followup` 目录内 grep `1.073982` / `0.792` 无命中，
  故 A2 中该组数值只作为"模板记载值"引用并标 `本轮未审`，不当证据升档。
