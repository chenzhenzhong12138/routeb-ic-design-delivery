# S7-artifact12 · freeze-12q（本轮冻结副本，供 tester 只读）

run_id: 20261124T095634Z-t11-s7-artifact12
来源: relay-runs/20261124T095634Z-t11-s7-artifact12/profile.md §3/§5/§6/§7 **逐字复制**，未改一个字符。
冻结时刻: 2026-11-24T18:16+08:00（新数据产生之前）。

> 本轮比较的是**两件固定可执行件的整体运行表现**（A0=V5 裸建件 vs M0=V5+量化复用叠加版裸建件）。
> 不分离算法改动与代码布局贡献，代码布局属于该可执行件的整体特征；
> 允许报告整体周期变化，但**不得把整体变化全部归因于某一项算法**。
> 旧 run 结论原样保留：P1/P3/P4 = NOT_MEASURED(REORDER_INFEASIBLE)，S7-followup-B = NO_GO(measurement)。
> 禁止把旧 4.5235 / 9.1012 等累计 pp 与本轮数字相加。

## 3. 两个成员（身份写死；SHA 取自上一轮已封存记录，planner 本轮未重算）

| 成员 | 定义 | 源码 | 源码 SHA256 | bios.bin 字节 | bios.bin SHA256 |
|---|---|---|---|---:|---|
| **A0** | 现有 V5（裸建，anchor=bare，comp_words=0） | `src/V5_nano.c` | `1f8ade4eadbb6009c466a695760062801c0de76627d696b760fcc12423883512` | 46,132 | `125210f59af14f930acec3062b48bfde68f949963d0f8c5d964564ef5cab177b` |
| **M0** | V5＋量化复用叠加版（裸建，anchor=bare，comp_words=0） | `src/combined_nano.c` | `c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0` | 46,332 | `5aa7a54dcdb66845f60668ebbcc54218fb7d1c0fd7ce344b8f4472fca7d26432` |

共同固定件：

| 件 | 值 |
|---|---|
| 归档 Vsim（`preflight/Vsim`） | `aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf`（= 12 题归档 status.json 的 `simulator_sha256`） |
| checkpoint | `809472c0b65cab930dbf05254f23bf6dd4a13f3b6b6ee76f08e4c086a9446b74` |
| 12 题输入归档 | `8-本轮实验\CPU-Nano固定ROM-组合冻结12题-1794286018612642703`（status=`FROZEN_COMBO_FIXEDROM_12_PASS`，`candidate_source_sha256`=`b3ccf5cb…8225b`= C0/combo_nano.c，**与 A0/M0 源码不同，只是同一套冻结题面**） |
| ROM 物理上限 | 131,072 B（A0 46,132 / M0 46,332 均在内） |
| 工具链 | WSL Ubuntu-24.04 + `riscv64-unknown-elf-gcc` 13.2.0（本 run **不重新编译**，只复用既有 bios） |

**成员身份的机械校验（每题每次都要过）**：被跑的 ROM = `build/<bid>/rom/<q>.init`，其 SHA256 与 `A/bind12.csv` 该行一致；
bios.bin 的 SHA256 与上表一致；Vsim SHA256 与上表一致。三项任一不符 → 该次运行作废（voided），不计入聚合。

## 4. 本轮实验问题（**与本 run 之前所有轮不同，必须逐字写进每份报告**）

- 比较对象是**两件固定可执行件的整体运行表现**：A0 = 现有 V5 裸建件；M0 = V5＋量化复用叠加版裸建件。
- **不要求**分离"算法改动"与"代码布局"各自贡献。代码布局属于该可执行件的整体特征。
- 允许报告整体周期变化，但**不得**把全部变化归因于任何一项算法或任何单一改写。
- 旧 run 的结论原样保留：P1/P3/P4 = NOT_MEASURED(REORDER_INFEASIBLE)，S7-followup-B = NO_GO(measurement)。
  本轮**不是**推翻它们，而是在新定义（整件整体）下补做 12 题对照。

## 5. 12 题清单（冻结；不按结果挑题、不换版本、不改口径）

题面源：`8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703/<NN>/image-manifest.json`（逐题一份，**禁硬编码 prompt_tokens**）；
参考输出源：同题 `console.log`（原始）、`case-status.json`、归档 `status.json` 的 `records[].tokens/steps/console_sha256`。

| q | 归档目录 | prompt_tokens | 期望步数 | 参考 token 序列 | 参考 console.log SHA256 | 冻结 digest（归一化输出指纹） |
|---|---|---:|---:|---|---|---|
| q00 | `00` | 6 | 4 | 23 52 109 4 | `06d47800043e1ba1f6d8da0a047709e60b672aba4009401edcf96ce7f8e644f3` | `b32cfaa817060a9f8135ce97cf63b9745d394ffd5f36ba5a0415ee263ba7a5b6` |
| q01 | `01` | 6 | 4 | 23 52 109 4 | `1cc027dd67e2c2acdbdf4191fb9396529a6fb24ae929fad7b7ccbcff9b97e0b3` | `faf7a43557be8fc0a4efd1240caa3f59547d6884f4c983f9804ef406501c860c` |
| q02 | `02` | 4 | 4 | 23 52 109 4 | `9a62f51a98f71f73261a2db7e2a3ad1b494675ab2604e73ca00702459354d81a` | `324c7cb8d628421f31f6c4598013b6684e4be400ffb39fa9c23f6dcd9899f7b0` |
| q03 | `03` | 7 | 7 | 67 73 58 30 68 8 4 | `2e4f8b866f41f2655dfb751fc08ae0b03896569218051cb3a5ca112108f97bb7` | `bb19729f2e93869f8f57056de133bf0478b0e035d32ca43911151c8a9a5796d5` |
| q04 | `04` | 7 | 7 | 67 73 58 30 68 8 4 | `0217e002bc346bd340e0175d375204613d1f70f6e2e25a86fcc34a00319571b8` | `1c1f52e5f0fc6bed5cc1562fc97ae4341039b2fd01bab7203ef71a58e5f061a3` |
| q05 | `05` | 7 | 7 | 67 73 58 30 68 8 4 | `5866b155efc946a6337ee7e747dd234e104c038dc554a1d7f00e4e5dd32fc4a7` | `0ca6d6f091244c4e74c83fba50d79acf2932494bd1b9aa50938f3957c70bfbac` |
| q06 | `06` | 11 | 11 | 67 69 84 97 90 56 71 51 82 8 4 | `292fa518ceb8d1b4dff3417ec76894b4f1f2fa1db5cea92a1b7e5b2ebee9ae66` | `88953f841b504d473bc17f6ce5648ef3d265a7e1e2c0abb02ad46230399428c0` |
| q07 | `07` | 10 | 11 | 67 69 84 97 90 56 71 51 82 8 4 | `6d436a0c8bd15179ed4f73a4974985ea211f2cfd48893aa1e71e223aa66a2df9` | `d9c3b34efe828ba50b4c1443bbfc638ff7220b4a92e7aa5c71120438e6023119` |
| q08 | `08` | 9 | 11 | 67 69 84 97 90 56 71 51 82 8 4 | `d4f7ad2d7716a71614808f18791f8dd3817f47b11bd61be0e4e2a3494b27aa4f` | `57d5ba63ff45789e354b95e33ac6a4f33319e4c295c2acadc828b131ece438e2` |
| q09 | `09` | 10 | 5 | 92 16 15 8 4 | `7bcda264971be139ada901f469e01327a5fce247bf54e42bec7352011518dc0f` | `c66bd521e1df022495e362c47531f645fef881abad5f54cf77b62705a014318e` |
| q10 | `10` | 10 | 5 | 92 16 15 8 4 | `a11198b063142a376b43ac5f1476d475239bffde2c73272cad7cd5ee3d37054c` | `80caa89102eb76f039b2fb15b10a6d99e0a032b2aa96a8ae97774978c9dc350c` |
| q11 | `11` | 7 | 5 | 92 16 15 8 4 | `14639768a121b44b93400ea800332969e54304380eac17be376bd1658caf9713` | `c6bc4e13ea0eb5d2c5192464bc30dfe57095f4c9aa4bd36b35d725629682b734` |

- "冻结 digest" = 该题 `console.norm` 的 SHA256（S4 C 包 12 题封存值，布局无关：只反映输出的 token/hidden/logits 数值）。本轮逐题**必须**等于该值。
- 每题还须逐位核对：step 数 = 期望步数、hidden 合计 = 16×步数、logits 合计 = 256×步数、
  `STUDENT_NATIVE_CPU_COMPLETE` 出现且 count 与步数一致、`status=0`、token 序列等于参考序列。
- **空 digest、空步、异常宽度一律判 FAIL**，不得当通过。

## 6. 指标、公式、聚合（取数前冻结）

| 项 | 定义（机械） |
|---|---|
| session S(m,q) | `run.json` 的 `cpu.cycles`（= console 里 `STUDENT_NATIVE_CPU status=… cycles=…` 的绝对累计）；**不是** digest、不是 wall_s |
| TTFT(m,q) | `run.json` 的 `ttft` = step0 的 `elapsed_cycles` |
| decode(m,q) | `run.json` 的 `decode` = 相邻 step `elapsed_cycles` 差的算术平均 |
| 计数器 | instructions / ibus_bytes / dbus_bytes（run.json 的 `cpu.*`，原样，禁换算），只作副作用记录 |
| 主指标 | 整会话相对改善 **r(q)** |
| **r(q) 公式** | `r(q) = 100 × [ S(A0,q) − S(M0,q) ] / S(A0,q)` —— **每题用该题自己的 V5 周期作分母**，禁止跨题共用分母、禁止拼分母 |
| p(q)（旁注，可选） | `p(q) = 100 × [ S(A0,q) − S(M0,q) ] / 7,184,546`（X0 沿用 S4 冻结值）；**只作旁注，禁止与旧 4.5235/9.1012 等 pp 相加、禁止替代 r(q) 作判据** |
| 聚合（开跑前写死） | 12 题**等权平均** mean r(q)；同时给**中位数** median r(q)、**最差题** min r(q)（含题号）、**逐题回退清单**（r(q)<0 的题） |
| 禁止的聚合 | 去掉最差题、按 token 加权、只报子集、把未跑题从平均数里静默删掉（未跑/超时/不一致必须留在表里并标 FAIL/NOT_RUN） |
| 计时噪声处理 | 每题只跑一次，**不取多次最小值**；若某次运行 voided，重跑该次并保留原 voided 记录（写 `voided.csv`），不得删除 |

## 7. 判退规则（请求 §五，逐字冻结；任一条不满足即"不满足"）

| # | 条件 | 判定 |
|---|---|---|
| J1 | 12 题输出全部逐位一致（digest == §5 冻结值，且步数/hidden/logits/token 序列/CPU_COMPLETE 全对） | 12/12 才算一致 |
| J2 | 12 题等权平均 r(q) **为正** | mean > 0 |
| J3 | **会话**回退门：任一题 `100×(S(M0,q)−S(A0,q))/S(A0,q) > 5` | 任一题 >5% → 不满足 |
| J4 | **TTFT**回退门：任一题 `100×(T(M0,q)−T(A0,q))/T(A0,q) > 5` | 任一题 >5% → 不满足 |
| J5 | **每 token 解码**回退门：任一题 `100×(D(M0,q)−D(A0,q))/D(A0,q) > 5` | 任一题 >5% → 不满足 |

- J3/J4/J5 三项**同时**适用（这是本轮相对旧 profile §4.5 的**唯一判据变化**：旧轮 TTFT/decode 只报告不设门，本轮按 request §五 设 5% 门）。
  该变化在取数前写入，不是事后加严。
- 计数器（instructions/ibus/dbus）无门槛，只记录；若某题 >+5% 必须单列提示，但不单独否决候选。
- 门是"回退"，负值（变快）不设上限；极端加速也要在报告里点明。
- 三态结论只允许写：**满足（建议 M0）** / **不满足（保留 V5，并列出具体失败题与原因）** / **证据不足（不得补 PASS）**。
