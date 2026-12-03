# A/evidence-binding.md · 证据绑定（M0 身份 / 可绑 / 不可绑 / 未闭门）

生成时刻: 2026-11-24T23:23:53+08:00　|　本文件只做**绑定与引用**，不新增运行、不改判任何旧门。

## 1. M0 身份六项（逐项：值 / 来源 / 能否现场复核）

| # | 项 | 冻结值 | 字节 | 来源路径（相对 workroot 或绝对） | 能否现场复核 |
|---:|---|---|---:|---|---|
| 1 | 源码 `combined_nano.c` | `c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0` | 12,413 | `S7-artifact12\…\freeze-12q.md` §3；profile §6 | **能**：`Get-FileHash` 对源码文件即可（需在 B 包候选内定位到该文件） |
| 2 | bios `bios.bin` | `5aa7a54dcdb66845f60668ebbcc54218fb7d1c0fd7ce344b8f4472fca7d26432` | 46,332 | `S7-artifact12\…\A\identity.md`（实测 MATCH） | **能**：本轮已核 `identity.md` 记录；文件在 `D:\RouteB-work\T11-S7-artifact12-…\build\M0\software\bios\bios.bin` |
| 3 | Vsim | `aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf` | 11,848,488 | `identity.md`；`S0\SOURCE-BINDING.json` 第 143 行（`5231ea08…`） | **能**：本轮对该路径实测 SHA 一致（`…\B\verify\repro\root\preflight\Vsim`） |
| 4 | checkpoint `ptq.npz` | `809472c0b65cab930dbf05254f23bf6dd4a13f3b6b6ee76f08e4c086a9446b74` | 15,483 | `S0\SOURCE-BINDING.json` 第 154 行；`PARENT-CHAIN.md` §1 不变量 | **能**（文件级），本轮未重算，引用旧台账 |
| 5 | 24 份逐题 ROM | 逐题 `init_sha256`/`crc32`/`imm` 见 `A\bind12.csv`（`fc147ea3c892dfe53b63510698127bdf790c48217bc1646a112744aabaddf232`） | 各 ~103 KB | `S7-artifact12\…\A\bind12.csv`；实测 ROM `A\runs\<member>\<q>\sim_rom.init` 同 SHA | **能**：逐题 `sha256sum sim_rom.init` 对 `init_sha256` 列 |
| 6 | 12 题冻结 digest | q00 `b32cfaa8…` / q01 `faf7a435…` / q02 `324c7cb8…` / q03 `bb19729f…` / q04 `1c1f52e5…` / q05 `0ca6d6f0…` / q06 `88953f84…` / q07 `d9c3b34e…` / q08 `57d5ba63…` / q09 `c66bd521…` / q10 `80caa891…` / q11 `c6bc4e13…` | — | `freeze-12q.md` §5（`5f8bfdea89d09be37abfbf275bb478d2a7963001f4ff44bc15b4d1f7f07816e8`） | **能**：对 `console.norm` 取 SHA256 比对 |

- 六项**全部与冻结值一致**（A-F4 满足）。抽查：本轮独立从 `run.json` 重算 q00/q06/q09 的 r(q) 并核 digest，三题 digest 与 §5 冻结值逐位相同（见 `A/comparisons.md` 抽查表）。
- 另需注意：`SOURCE-BINDING.json` 是 S0 期台账，**不含** M0 源码/bios SHA（grep `5aa7a54d`/`c20ddd35` 无命中）；M0 身份以 `freeze-12q.md §3` + `identity.md` 为准。

## 2. 可绑定复用的旧证据（同源码、同硬件身份、未受本轮改动影响）

| 证据 | 路径 / SHA | 复用条件 |
|---|---|---|
| 12 题逐题读数与聚合 | `S7-artifact12\A\per-question.csv` `cfcad28f…`；`results.json` `36197a74…` | 同 M0/A0 源码 SHA、同 bios、同 Vsim；**已由 tester 独立重算 0 差异** |
| 逐题 ROM 绑定 | `A\bind12.csv` `fc147ea3…` | 每题运行前逐题核 `sim_rom.init` |
| 三件套身份实测 | `A\identity.md` `c8b3a3bf…` | 只复用其 SHA 记录，不重跑 |
| 机制与计数对照 | `S7-followup\B\mechanism.md` `85cf3416…`；`B\alt-control.md` `b8509ddb…` | 仅用于 attribution 档位；**若其内部未声明 M0 源码 SHA，须由 B 包在候选内复核后才算强绑定**（本包未核） |
| C0 基线水位 | `S7-followup\B\bare.csv` `27f04997…` | 只复用 C0（`026855f4…`）行作 C2 分母；C0 与 M0 同 Vsim、同题面 |
| 父链门槛 G1–G9 与 open_gates | `S0\PARENT-CHAIN.md` `c9626c70…`；`audit_delivery.py`（未执行） | **只引用，不重跑、不改判** |
| 判退规则与指标定义 | `freeze-12q.md` `5f8bfdea…` | 取数前冻结，原样引用 |

## 3. 不可绑定（不得移用；违反即该结论作废）

| 项 | 为什么不能绑到 M0 |
|---|---|
| `stride_rne15`（`b3ccf5cb…`）候选在 G1–G7 上的 PASS | 那是**另一个候选**（12 题冻结题面的来源候选），源码 SHA ≠ M0；把它的 PASS 移给 M0 = 伪造晋升 |
| GPU 侧旧结论（RTLSIM、旧 HOLD） | 属 GPU 平台；本轮不碰 GPU，也不把 GPU 的 HOLD 改成 M0 的新物理/功耗任务 |
| 旧物理包 / `physical_ppa` | 硬件身份未变但门未闭（18 项未匹配、映射后等价/布局布线/提取后时序未闭环），**不可**当 M0 的物理证据 |
| 旧 `4.5235 pp` / `9.1012 pp` | 旧口径累计值，与本轮 `10.55%` **不得相加**，也不得替换本轮 r(q) |
| `X0 = 7,184,546` | 单题基线；只可作 `p(q)` 旁注，不可当分母或判据 |
| `correctness.cases` 的算子板通过 | 属算子全量性能/正确性板，本轮 **NOT_APPLICABLE**，不得据以加 operator_gain |
| tester 的 PASS（`B\verify\report.md` `3df73f39…`） | 只覆盖其冻结清单，不覆盖"全项目"，也不等于 PROMOTE |

## 4. 正式晋升未闭门清单（6 条：`S0/audit-after.json` L21–L26 逐字，未重跑、未改判）

1. `原物理来源仍18项未匹配，新硬件单独验收`（L21）
2. `映射后整机等价、布局布线及提取后时序未闭环`（L22）
3. `功耗与能耗证据未完成`（L23）
4. `GPU Nano优化前后交互性能对照未完成`（L24）
5. `最终ZIP/CRC与完整干净环境复现未完成`（L25）
6. `正式优化晋升仍HOLD`（L26）

说明：依据是 S0 冻结产物 `S0/audit-after.json`（`a502c0ac…`）第 20 行 `"open_gates": [` 至第 26 行 `]` 的**六条**，
与 `PARENT-CHAIN.md` L96「open_gates（6 项）」、L101「这 6 项…」一致；
该文件 L10 `gpu_baseline_1000_sealed=true` 说明"完整1000条候选板"这一门**已闭**，故不列入本清单。
本包只照抄冻结产物，不重跑、不改判定。
其中第 4 条属 **GPU 侧**：不得改写为 M0 的新任务，也不得因此把 M0 判为 BLOCKED。
当前状态：`formal_promotion = HOLD`、`physical_signoff = false`、`status = SELECTED_SEALED_EVIDENCE_PASS_WITH_OPEN_GATES`（旧收据原样引用）。

## 5. 结论（只写允许的三态）

- **E1 来源绑定**：verilator 版本 + bin SHA + 源码 SHA + ROM SHA **四项齐全**（本文件 §1）。
- **E2 硬件零改动**：本期 `.sv`/`.v` 编辑数 = 0；Vsim SHA 未变。
- **候选包验收 PASS ≠ 正式 PROMOTE**：本文件只支持"M0 身份可绑定、证据可复核"；
  正式晋升仍 **HOLD**（§4 六条字面量未闭）。
- 未审项（明确不写 0、不写满分）：`correctness.reproduction`、`correctness.nano` 的"回答合理性"、`report.*`、`understanding.*`、GPU 侧 10 分。
