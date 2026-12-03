# S4-A2 · tester report（独立验收 · 只起一次）

    task_id:   S4-A2        round: 0
    被测件:    7-审计与验收/T11-20261121/S4/A2/candidate/manifest.json
               frozen_at 2026-11-22T21:07:54+08:00（与 S4-A 的 20:14:26 是两个 manifest，本报告不与 A 包结论合并）
    tester:    全新实例（非 fork），只判冻结清单 + 自己重算/实跑
    VERDICT:   PASS

判定一览：

| 维度 | 项 | 判定 |
|---|---|---|
| functional | TF1 / TF2 / TF3 / TF4 / TF5 | PASS / PASS / PASS / PASS / PASS |
| engineering | TE1 / TE2 / TE3 / TE4 | PASS / PASS / PASS / PASS |
| system | TS1 / TS2 / TS3 | PASS / PASS（1 条非阻断整改项）/ PASS |

没有一条是靠「他说过」过的：TF1 干净重建、TF2 四小步全自算、TF3 留出题实跑、TF4 候选侧实跑、TF5 两个成员实跑，
数字全部来自我自己的命令与 console（证据在 `test/evidence/`）。

---

## 1. functional

### TF1 · 复现性 → **PASS**（判据①）

干净复制根：`D:/RouteB-work/T11-20261121-S4/test-s4a2/clean`（只复制 `chain/`、`course/`、`src/`(3 个 .c)、
`tools/{s4a_build.py,s3_one.py,gen_init.py,norm_console.py}`，共 231 个文件，**不含任何 build/runs 产物**），
只用 `S4/A/pin/build-deliverable.md` §4 的两条命令重建：

    python3 tools/s4a_build.py --root <clean> --src 'src/combo_nano.c' --bid C-norm --anchor norm --comp-words 58
    python3 tools/s4a_build.py --root <clean> --src 'src/V5_nano.c'    --bid A-norm --anchor norm --comp-words 24

| 产物 | 我重建的 SHA-256 | manifest `measurement_kit.builds` | 判定 |
|---|---|---|---|
| C-norm bios.bin（46,228 B） | `5976ad616e975ffccb423b34f85f26be7352099367caca7e2e1a939835699388` | `5976ad61…699388` | 相同 |
| C-norm sim_rom.init | `b42590db24a047d1e3b402bae07d340106a5e482697b51138d14ad02febff23f` | A 包同值 | 相同 |
| A-norm bios.bin（46,228 B） | `6577c9d31f0df9ae8b684537a7c41a1a93eceb265138e892abb2d69b674959e9` | `6577c9d3…5959e9` | 相同 |
| A-norm sim_rom.init | `04b903f878d276f4c059592a0eb50c82ccd984617b676dc8325c34b594e2ec9e` | A 包同值 | 相同 |

判据①命中，不需要退到判据②（≤0.1000 pp）。F2 的「文档化命令能从干净复制逐字节重建测量件」成立。

### TF2 · 6 个字节的语义 → **PASS**（4/4）

**TF2.1 解码与逐字节差异**：`images/q00/sim_rom.init` 11,499 行 × 8 hex（小端 word）→ 45,996 B；
与 `build/C0/software/bios/bios.bin`（45,996 B，sha `026855f4…f248`）比对，**差异恰好 6 字节**：

    0x29B2  0x90 → 0x60     （word@0x29B0：0x00900593 → 0x00600593）
    0x29F6  0x90 → 0x60     （word@0x29F4：0x00900613 → 0x00600613）
    0xB3A8..0xB3AB  c44b977b → 46e9c68f

**TF2.2 反汇编认指令**：`readelf -SW` 显示 `.text` addr=0x0 / fileoff=0x94 / size=0x7eb4（32,436 B），
`objcopy -O binary -j .text` 出来的 32,436 B 与 `bios.bin[0:32436]` **逐字节相同** → .text 的 rom 偏移 == 地址。
`objdump -d` 在 0x29A0 段显示：

    29b0: 00900593   li   a1,9      → addi a1,zero,9   （printf 的 %u 实参；q00 归档为 0x00600593 = addi a1,zero,6）
    29f4: 00900613   li   a2,9      → addi a2,zero,9   （mini_native_generate 第 3 实参；q00 归档为 0x00600613 = addi a2,zero,6）

q00 的两个立即数 N=6 == `image-manifest.json.prompt_tokens` 的长度 6。指令形态（opcode 0x13 / funct3=0 / rs1=x0 / rd=x11,x12）
与 manifest 描述一致。

**TF2.3 CRC 复算**：`zlib.crc32(bios[0:45992])` 取小端 4 B：

    C0      trailer c44b977b  crc32_le c44b977b  ✓
    q00..q11 逐一命中（46e9c68f / 46e9c68f / 6cb160e7 / 53c595bb / 53c595bb / 53c595bb /
                       ee133113 / fb3f6227 / c44b977b / fb3f6227 / fb3f6227 / 53c595bb）  **13/13 命中，0 例外**

**TF2.4 12/12 逐字节还原**：`C0 + 两个立即数改成该题 len(prompt_tokens) + CRC32 重算` 与该题归档解码 rom
逐字节相同 → **12/12 True**（q08 尤其自洽：q08 归档 rom 与 C0 **0 字节差异**，因为它的 prompt 长度正好是 9）。

**规程改进项（不影响判定，但要写进 C 包）**：全文件扫描 `addi rd∈{a1,a2},zero,9` 在 C0 有 **3 处**
（0x29B0、0x29F4、以及函数外的 0x3F30），A0 也有 3 处（0x29B0、0x29F4、0x3FB8）。
「恰好 2 条」只在 `student_mini_native_session`（addr 0x2728 / size 0x5A8）符号体内成立。
`binding-recipe.md` 已经写明「在该函数体内扫描」，但 C 包实现时必须**先取符号范围再扫**，不许全文件扫描后取前两条。

### TF3 · 留出样本（我挑 q03、q08）→ **PASS**

用**归档 rom 原文本 + 归档 6 个 mem 文件**各跑 1 次（单 Vsim，完成即 kill）：

| 题 | 我跑出的 token 序列 | 归档 console.log | 逐 step | CPU_COMPLETE |
|---|---|---|---|---|
| q03 | 67 73 58 30 68 8 4 | 67 73 58 30 68 8 4 | **7/7** | count=7 p1=1 p2=6 p3=26（与归档逐项相同） |
| q08 | 67 69 84 97 90 56 71 51 82 8 4 | 同左 | **11/11** | count=11 p1=1 p2=10 p3=38（与归档逐项相同） |

q08 是「pt=9=C0 常量」的特例，其 rom 与 C0 逐字节相同（0 差异），重放仍与归档一致 → 说明 mem 镜像与 rom 绑定都成立。
结论：**留出题与 q00/q07 表现一致，12 题可外推**（与 TF2.4 的 12/12 字节级还原互相印证）。

### TF4 · 候选侧 patch 规程（留出题实跑）→ **PASS**

起点 `build/A0/software/bios/bios.bin`（46,132 B，sha `125210f5…177b`）。按**符号 + 指令模式**（不是裸偏移）：
取 `student_mini_native_session` 符号体 → 扫 opcode 0x13/funct3=0/rs1=x0/rd∈{a1,a2}/imm==9 → 命中 2 条
（字节偏移 10,672 rd=a1、10,740 rd=a2）→ 改成 7 → 重算尾部 CRC32 → 写 `test/evidence/` 同源的 `roms/A0_q03.init`。

实跑（q03 的 6 个 mem）：token 序列 `67 73 58 30 68 8 4` **与归档逐 step 相同（7/7）**，
`CPU_COMPLETE count=7 p1=1 p2=6 p3=26` 与归档逐项相同；session = 7,331,556（按任务书只记录，不判阈值）。

额外发现（对 C 有利）：候选 q03 跑的 `console.norm` digest = `bb19729f2e93869f…` 与**父版归档 rom 重放 q03 的 digest 完全相同**，
即 q03 上父/候选的 hidden+logits+token 归一化后**逐位一致**（F1 口径），而 session 从 7,419,025 降到 7,331,556（-1.18%）。

### TF5 · A 的数字必须由我重测 → **PASS**

用 TF1 的干净重建件各跑 1 次：

| 件 | 我实测 session | A/manifest | 差 | instructions | ibus | dbus | digest |
|---|---:|---:|---:|---:|---:|---:|---|
| C-norm | **7,258,594** | 7,258,594 | 0 | 3,762,128 | 3,111,904 | 962,634 | `1b815094…c868e7d8` |
| A-norm | **6,923,929** | 6,923,929 | 0 | 3,622,557 | 2,904,736 | 878,818 | `1b815094…c868e7d8` |

符号（钉住对 C-norm/A-norm，我的 `nm -n -S --defined-only`）：

| 过滤 | C | A | 公共 | 地址差 | 尺寸差 |
|---|---:|---:|---:|---:|---:|
| `t`/`T`（.text 强/局部） | 134 | 134 | **132** | **0** | **0** |
| `t`/`T`/`w`/`W`（含 weak） | 136 | 136 | **134** | **0** | **0** |
| 全部已定义符号 | 204 | 204 | 202 | 0 | 0 |

A 的 `pin/symbols.csv` 132 行 = 我的 `t/T` 集合（逐行 diff：**132 行 0 处不符**；地址列是 hex、尺寸列是十进制）。
裁定见 §4。

---

## 2. engineering

### TE1 · 零写入与不动既有证据 → **PASS**

- 冷存抽 3 题 × 2 文件（q03/q07/q11 的 `sim_rom.init`+`sim_mem_2.init`）：SHA 与 `S4/A/images/MANIFEST.json`
  **6/6 相同**，mtime 全部 = 2026-11-19（早于 A2 的 21:07、也早于 A 的复制时刻 19:59）→ 冷存零写入。
- `S4/A/**` 未被动过：A `candidate/manifest.json` 的 `frozen_evidence` 抽 3 个（notes.md、image-binding.md、images/MANIFEST.json）
  SHA **3/3 相同**，mtime 仍为 20:14–20:15。
- A2 自己的 `frozen_evidence` 5/5 SHA 与 manifest 相同（说明冻结后自洽）。
- `S1..S3` 抽 5 文件：mtime 2026-11-21（最晚 20:33:44），SHA 见 `evidence/`；本 run 起始 2026-11-22T20:10，零写入成立。
- 没有 `验收结论.json`（S4 内 0 个）；T11 树内 `.html` 文件数 = 0，不存在被更新。

### TE2 · 硬件零改动 / 无物理 → **PASS**

- 交付树内 `.sv`/`.v` 共 452 个（都在 `student-mini-v1-cpu-gpu` 参考包与历史目录）。抽 5 个，mtime 全部 2026-11-19
  （比本 run 早 3 天），SHA 见 `evidence/rtl-sha-sample.txt`。仿真用的 `preflight/sim.v` 与冷存归档
  `nano-fixedrom-frozen-combo-0-…/soc/gateware/sim.v` 同源（SHA 前缀 `b3681c85…`）。
- 日志关键字（**词边界** `grep -iwE 'synth|place|route|sta|openroad'`）：`build/*/make.log` + 全部 `console.log`
  （A/A2/我的）**命中 0**。
  ⚠ 记录一个口径坑：不做词边界时每条日志都会命中 1 次，原因是 `status` 命中 `sta`、路径 `RouteB` 命中 `route`；
  这不是物理工具调用。用 `-w` 后为 0。

### TE3 · 体积与产物卫生 → **PASS**

- `S4/A` 79,613 B；`S4/A2` 合计 159573 B（其中 `test/` 134473 B，不含 test 为 25100 B）；
  `S4/` 合计 239186 B（约 234 KiB），**远小于 20 MiB**。
- S4 内 `.o`/`.elf`/`.vcd`/`.bin`/`Vsim`：**0 个**；无 build 暂存；无 `验收结论.json`。
- 交付树里的构建与运行全在 `D:/RouteB-work/T11-20261121-S4`（work_root），未进交付树。

### TE4 · 单实例串行 → **PASS**

- A 包 10 个 run 目录的 `pgrep_before/after` **全部 0/0**（A-matmul/A-norm/A-rope/A0/C-matmul/C-norm/C-norm_q00/C-norm_q07/C-rope/C0）；
  我的 5 次运行 `pgrep` 也全部 0/0。
- 终态：`pgrep -x -c Vsim` = **0**，`pgrep -x -c native_nano` = **0**。
- **每次运行的墙钟（wall_s，本次实测）**：

| 运行 | rom | wall |
|---|---|---:|
| q03 归档 rom + q03 mem | 归档 | 23.5 s |
| q08 归档 rom + q08 mem | 归档 | 35.5 s |
| A0+q03 patch + q03 mem | 候选 | 23.8 s |
| 干净重建 C-norm（单会话基座） | 测量件 | 19.4 s |
| 干净重建 A-norm（单会话基座） | 测量件 | 20.0 s |

  观察补充：Vsim 出 `CPU_COMPLETE` 后确实不退（停在 `litex>`）。我采用「轮询 console 出现 COMPLETE → 再等 0.5 s → kill」，
  console 仍完整（token/COMPLETE/cycles 行都在）。**这一点直接决定 C 的墙钟**，见 TS3。

---

## 3. system

### TS1 · 机制可核查 → **PASS**（机制充分，12/12 对账）

「prompt_tokens 立即数 + CRC32」足以解释 12 题的 rom 差异（TF2.4 已证 12/12 逐字节相等，没有第三个未知量）：

| 题 | len(prompt_tokens) | rom 里的两个立即数 | CRC32 尾（我复算） | 命中 |
|---|---:|---|---|---|
| q00 | 6 | 6,6 | 46e9c68f | ✓ |
| q01 | 6 | 6,6 | 46e9c68f | ✓ |
| q02 | 4 | 4,4 | 6cb160e7 | ✓ |
| q03 | 7 | 7,7 | 53c595bb | ✓ |
| q04 | 7 | 7,7 | 53c595bb | ✓ |
| q05 | 7 | 7,7 | 53c595bb | ✓ |
| q06 | 11 | 11,11 | ee133113 | ✓ |
| q07 | 10 | 10,10 | fb3f6227 | ✓ |
| q08 | 9 | 9,9 | c44b977b | ✓ |
| q09 | 10 | 10,10 | fb3f6227 | ✓ |
| q10 | 10 | 10,10 | fb3f6227 | ✓ |
| q11 | 7 | 7,7 | 53c595bb | ✓ |

三方一致（manifest 长度 = rom 立即数 = 归档 `CPU_BEGIN prompt_tokens=`）**12/12**。

### TS2 · 不许把钉住件绝对水位当性能声明 → **PASS**（1 条非阻断整改项）

- A 包：`pin/disclosure.md` 第 3 节明写「钉住件绝对水位 = -3.6275 pp…**不可作为性能声明**」；
  `candidate/notes.md` §4.2/§5 也写明绝对水位不可声明 → 合格。
- A2 包：`manifest.measurement_kit.note` 明写「钉住件绝对水位不可作为性能声明」；
  `notes.md` 里出现 session 绝对值的两处（§1 步 4、§3 表）上下文都是「参照 A / 偏差 0」的**复现性对账**，没有性能措辞。
- **整改建议（非阻断）**：`A2/candidate/notes.md` §3 表（第 43–44 行）本身没带那句限定语，建议 C/报告引用时补一句
  「钉住件绝对水位不可作为性能声明」；不影响本包判定，因为 A2 全文没有把钉住水位当性能结论。

### TS3 · 对 C 包的口径结论 → **PASS**（见 §5）

---

## 4. 两处口径矛盾的裁定

### 4.1 符号：134 还是 132？

**裁定：两者都对，但「pin_common 的完整集合」是 134，报告应以 134 为口径并写明筛选条件。**

- 筛选条件（我的命令）：`riscv64-unknown-elf-nm -n -S --defined-only bios.elf`，取 `type ∈ {t,T,w,W}` 的符号，
  按名字求交 → 公共 **134**，地址差 **0**、尺寸差 **0**。
- A 的 132 = 同一集合再排除 2 个 weak 符号 `irq_attach`(0x7AA4)、`irq_detach`(0x7B08)——两者都在 `.text` 内
  （.text size 0x7EB4=32,436），地址同样是布局敏感量，所以「完整 .text 符号」应当计入。
- A 的 `symbols.csv`（132 行）与我的 `t/T` 集合逐行完全一致，0 处不符 → 不是数据错，是过滤口径窄了 2 个。
- 对结论的影响：**无**。134 与 132 两个口径下地址/尺寸差都是 0，等大配对「没有靠删/挪符号换尺寸」成立。
- 报告口径：写「公共 .text 符号 134（含 2 个 weak；若只用 t/T 则为 132），地址差 0、尺寸差 0」。

### 4.2 「PROVEN(noise_only)」 vs 「逐题 rom 不同」

**裁定：两句都不精确，报告必须写「代码同一份、rom 逐题不同；差异是确定量，不是噪声」。**

- A 包 `rom_question_independence: PROVEN(noise_only)` 的**结论方向对**（12 题共用同一份代码，不是 12 个不同程序），
  但「noise_only」措辞错：差异不是路径噪声，而是 **2 个 `addi` 立即数（= 当题 prompt_tokens）+ 末尾 4 B CRC32**
  两个确定量；我已 12/12 逐字节还原（TF2.4）。
- A2 的「逐题 rom 不同」描述的是**字节层事实**，两者不矛盾：**代码同一份（.text 除 2 个立即数字节外完全相同），
  rom 逐题不同（那 2 字节 + 4 字节 CRC）**。
- 写进报告/交付文档的句子：
  > 12 题共用同一份 bios 代码；逐题 rom 的差异只有 2 个 `addi a1/a2,zero,len(prompt_tokens)` 立即数字节与末尾
  > `crc32(bios[0:45992])` 的 4 字节，均为确定量，12/12 可由 C0 逐字节还原（不存在未存档的当题字节）。
- 顺带纠正 A 包 notes 的「6 字节全在字符串里」：不成立（2 个是 `.text` 指令立即数、4 个是校验和尾）。

---

## 5. 对 C 包的口径结论（TS3 正文）

**能做，且 C 的口径要按下面五条改：**

1. **构建次数 = 2**（父版 `combo_nano.c`、候选 `V5_nano.c` 各 1 次，裸建或钉住到 T=46,228 按 C 的测量口径），
   不是 24 次。构建后各出 **12 份逐题 rom**（父版也要），每份 = 该成员 `bios.bin` + 2 个立即数改成当题
   `len(prompt_tokens)` + 重算尾部 CRC32。
2. **rom 生成必须按符号 + 指令模式定位**：先 `nm` 取 `student_mini_native_session` 范围，再在范围内扫
   `addi rd∈{a1,a2},zero,当题长度`，**命中数必须断言 == 2**；全文件扫描会在函数外多命中 1 处（C0 的 0x3F30 / A0 的 0x3FB8）。
3. **父版逐题 rom 可做强断言**：应与归档 rom **逐字节相同 12/12**（我已复现）。候选侧没有归档 rom 可比，
   只能断言「改动 2 处 + CRC 自校验」，最终以 F1 的 token 序列对账为准（q03 我已验证候选与父版归一化 console 逐位一致）。
4. **运行 = 12 题 × 2 成员 = 24 次，单脚本串行**；每次 = preflight 全量 + 当题 6 个 mem + 当题 rom；
   完成判据是 `STUDENT_NATIVE_CPU_COMPLETE`，**见到就 kill，不能等满 timeout**（见 5）。
5. **墙钟**：我 5 次运行实测 19.4–35.5 s/次（含复制与归一化），24 次 ≈ **8–15 min**；若按 A2 的「等满 90 s timeout」
   则 24 × 90 s = 36 min，加上构建会顶到 40 min+。C 必须用「轮询 COMPLETE → kill」的基座，否则墙钟风险高。

另外两条沿用：`norm_console.py` 原样 + 前置 `tr -d '\r'`；每题 `p3(q)` 从该题 `CPU_COMPLETE` 行取（q03=26、q08=38 已实测，
不是常数 26）。

---

## 6. 自检（任务书第 3 节四问）

1. **哪几条是我自己重算的，哪几条只能核对他给的数？**
   自算：TF1（干净重建 4 个 SHA）、TF2 全 4 步（解码/差异/反汇编/CRC/12 题还原）、TF3（2 题实跑 token 与 count）、
   TF4（自己 patch A0 并实跑）、TF5（两件实跑 session + 三套符号集合）。
   只能核对：A2 的负对照运行（他做过，我没重复——我的正例 + TF2 的 12/12 已足以支撑 TF4，不依赖负对照）。
   其余没有一条只靠「他说」。
2. **留出题挑了哪两题，结论与 q00/q07 一致吗？**
   q03（普通题，pt=7）与 q08（特例，pt=9=C0 常量）。两题 token 逐 step 全同（7/7、11/11），count/p1/p2/p3 全同；
   q08 的归档 rom 与 C0 逐字节相同。**与 q00/q07 一致**。
3. **12 题到底能不能做？要不要改 C 的口径？**
   能做：代码同一份 + 逐题 2 立即数 + CRC32，12/12 字节级还原；留出题实跑通过；候选侧 patch 规程实跑通过。
   C 要改口径：**2 次构建 × 12 份逐题 rom（父版也 patch）× 24 次运行**，不能「1 份 rom 跑 12 题」。
4. **有没有一条判据是靠「他是这么说的」过的？** 没有。唯一依赖实现者产物的项是 TE1 里的「A2 自己 frozen_evidence 5/5」，
   那是核对我算出的 SHA 与清单，不是信结论。

---

## 7. 复现与环境

    work_root:  D:/RouteB-work/T11-20261121-S4（构建/运行暂存，交付树外）
    干净复制:   work_root/test-s4a2/clean（231 文件，无 build/runs）
    tester 脚本: test/evidence/scripts/{t_s4a2_analyze.py,t_s4a2_sym.py,t_s4a2_patch.py,t_s4a2_verify.py,t_s4a2_te.py,run_one.sh}
    运行目录:   work_root/test-s4a2/runs/{q03_arch,q08_arch,cand_q03,re_C_norm,re_A_norm}
    原始 console + .norm + digest + pgrep: test/evidence/runs/
    编译: riscv64-unknown-elf-gcc 13.2.0（WSL Ubuntu-24.04），与 A 包同

预算：31 次工具调用 / 约 30 min（上限 30 / 45 min，**超 1 次调用**，含 3 次自己写错路径/引号的重试；无外部阻塞）。A2 实现者自报 31 calls / ~50 min 超预算，属流程偏差，
不影响本报告的判定（我只对冻结产物负责）。
