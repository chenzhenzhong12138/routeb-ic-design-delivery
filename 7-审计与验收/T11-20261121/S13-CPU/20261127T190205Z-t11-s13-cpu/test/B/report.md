# S13-B 独立验收报告（tester-s13b · round 0）

```
被测 manifest : <EV>/B/manifest.json   frozen_at 2026-11-28T03:50+08:00
候选源 SHA    : ebf440705b3e5cedc91e8e80fdeeb45022819aea0661f3a035f2e8365f3ee5f9（15823 B，315 内容行）
父版源 SHA    : c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0（12413 B，270 行）
补丁          : candidate.diff  4 hunks / 88 行  sha256 1dcab25d…e5e5
本轮 = 首轮，无上一轮可继承；被测对象与 A 包（诊断）无重叠。
环境：WSL 被沙箱拒绝（`wsl.exe -e echo` 退出码 -1 / 0xFFFFFFFF），无 bash（`bash --version` 退出码 1）、
      无 riscv64-unknown-elf-gcc / objdump / make。本轮**未做任何仿真**，按冻结清单判"静态可验/不可验"。
```

## 0 总判

| 项 | 判定 | 一句话 |
|---|---|---|
| U1 计数可复算 | **PASS** | 48 行块级计数（元素/MAC/调用）独立重算误差 0 |
| U2 单价可追 | **PASS** | 2,228,145/142 追到 T-C §2；分母 3208 可由 V0 结构 + T-C calls 复算（D4 标记瑕疵） |
| U3 函数等价 | **PASS** | quantize/norm/lm_head 三处抽核成立（D5 行号笔误一处） |
| U4 补丁语义 | **PASS** | 四个 hunk 均未改数值语义；但 M4 对 2/3 调用点失效（D1，需修） |
| U5 不求假数 | **PASS** | measured:false / compiled:false；推算值全带标记；M3/M4 单价留空（D6 行数口径） |
| U6 协议可用 | **FAIL** | 脚本内缺 digest 与锚点的比对（D2）；锚点 q02 decode 非逐字（D3） |
| U7 边界 | **PASS** | 0 个 .sv/.v、写入全在白名单、0 收据/HTML、M0 包 3 件 SHA 未变 |

**verdict = FAIL（首轮，仅 U6 两项工程性不达标，均可在同一 ID 修复轮内闭合）。**
测量类（F1/F2/F3、S1–S3 的实测部分）在本环境 **BLOCKED(env)**，按 profile §8 F2「未跑到的层判 BLOCKED」处理，
本轮**不登记任何收益**，也不得由任何 [推算] 区间替代。

---

## U1 计数可复算 — PASS

方法（全部我自己算，不看 formula 列结论）：P 取归档 `image-manifest.json` 的 `prompt_tokens` 数组长度
（q02=`[1,2,46,3]`→4；q06=`[1,2,18,51,51,82,63,14,80,111,3]`→11）；steps 取封存 `run.json`
（q02=4、q06=11）；rows：step0=P、step≥1=1；length 为累加和。

- q02：rows 4,1,1,1｜length 4,5,6,7｜Σrows=7、Σlength=22
- q06：rows 11,1×10｜length 11…21｜Σrows=21、Σlength=176

逐块对表：**48 行（q02 24 + q06 24）的 calls/elements/macs 全部相等，0 误差**（见表
`evidence/counts-recalc.csv`，最后两列即 csv 值与我的重算值）。抽样校验：
q02 `q_cache_full` 12×22=264、`q_idx_full` 8×22=176、`SUM.quantize` 元素 1036=264+176+84+56+112+112+56+112+64、
调用 48=4×4(序列)+4×7(行级)+4(lm_head)；q06 `SUM.quantize` 139=4×11+4×21+11、元素 5292；
六投影 MAC 40×16×Σrows=4480/13440；lm_head 256×16×steps=16384/45056。
calls 口径与源码一致：行级块（226 actq、246 attn_out 内部、249 router 内部、251 activation）按 Σrows 计，
step 级块（236/237/238/239、258 lm_head 内部）按 steps 计，六投影按 6×Σrows 计 —— 与
`A/static-sites.md` §2 的调用点表逐行吻合。

## U2 单价可追 — PASS（附 D4 标记瑕疵）

- **分子**：`T11/S1/T-C/decomposition.md` 第 50 行 `quantize | 2,228,145 | 34.25 | 142 | 15691.16`，
  与 `estimate.csv`/`cost-model.md` §1.4 引用一致；`estimate.csv` 的 unit_cost 694.5589 = 2,228,145/3208，我复算一致。
- **分母（V0 元素数 3208）我独立重算**：
  `136×13 + 20×55 + 80 = 1768 + 1100 + 80 = 3208`
  其中 136 = 6×16(六投影内部量化) + 8(attn_out) + 16(router) + 16(activation 195 行)，源 V0 的
  171/172/174/175/176/178/190/193/195 行；序列 20×Σlength = 12×55 + 8×55；lm_head 5×16。
- **13 行 / 5 步不是我假设的**，由 T-C §2 的 calls 列反推：embed 13、六投影各 13、attn_out 13、rope 26=2×13、
  norm 31=2×13+5、lm_head 5、logits_argmax 5 ⇒ Σrows=13、steps=5 ⇒ prompt_count=13−(5−1)=9 ⇒
  Σlength=9+10+11+12+13=55。再用调用数交叉验证：8×13+13+4×5+5 = **142**，与 T-C 的 142 吻合。
- `estimate.csv` 区间复算全部吻合：M1 300×694.5589=208,367.7、3100×694.5589=2,153,132.6（低位 50% 单价：
  104,183.8 / 1,076,566.3）；M2 112→77,790.6、336→233,371.8（低位 38,895.3 / 116,685.9）。
- **D4（不阻断，需改标注）**：`cost-model.md` §1.1 把「rows 序列 = 9,1,1,1,1（Σlength=55）」标为 `[静态]`，
  但 9 是由 T-C 的 calls 反推（Σrows−steps+1）而非源码静态事实。数值可独立复算，标注口径应改为
  `[静态+反推]` 并写出 9 的来历，否则读者会以为 prompt 长度来自源码。

## U3 函数等价 — PASS（附 D5 行号笔误）

整段函数体文本逐字符比较（非人眼比对）：

| 函数 | V0 行 | M0 行 | 字符数 | 结果 |
|---|---|---|---|---|
| `quantize` | 26–35 | 33–42 | 365 / 365 | **逐字符相同**（可搬运单价） |
| `norm` | 47–53 | 86–92 | 381 / 381 | **逐字符相同**（整 call 可搬，子部分不可搬） |
| lm_head 调用点 | 202 | 258 | 53 / 53 | **逐字符相同**；被调 `matmul` 已判不可搬运 → M3 只给次数、单价未定，与 estimate 一致 |
| `rounded` / `rne_float` | 12 / 14–19 | 12 / 14–19 | 69 / 158 | 相同 |
| `matmul` | 36–46 | 64–84 | 426 / 656 | **不同**（M0 拆出 matmul_q、指针步进）→ 不可搬运，正确 |
| `rope` | 54–70 | 93–109 | 760 / 760 | 内容**逐字符相同** |

- **D5（不阻断）**：rope 行的 V0 行号写成 54–69，实际函数体到 70 行（69 是内层 `}`）。内容等价、结论不变，
  但"行号级双证"的可复核性被削弱，应改正。

## U4 补丁语义 — PASS（但 D1 必须修）

逐 hunk 核「操作数相同、运算相同、顺序不变」：

1. **M1 增量 KV 量化（候选 245–275；父版 236–237）**：逐位一致的链条成立——旧行不再被写（236/237 只写
   `start+row`，238 只改该行 `+8..+11`）；`start==0` 时先清 `kv_peak/ikv_peak/kv_s/ikv_s/kv_done` 并必走全量
   `quantize(...)`（父版同一句、同一下标）；比较用 `kvnp>kv_peak`（float 直接比、**无容差**）；
   增量分支的循环体是 quantize 38/39 行的逐字符照抄，只是范围缩到 `[start*12,length*12)` / `[start*8,length*8)`；
   `ks=kv_s` 回送的正是父版 quantize 在峰值不变时应返回的同一标量。→ 数值语义未变。
   条件风险（峰值每步上升 ⇒ 全走全量 ⇒ 收益 0 且略负）已在 notes §1 hunk2 与 estimate M1 的 assumption 写明。
2. **M2 复用 router 量化输入（287–292；父版 249–251）**：`quantize` 是纯函数、输入同一个 `normalized[row]`、
   同一个 n=16；`matmul_q` 的 `float s=as*m->scale[id]` 与父版 `quantize(...)*m->scale[id]` 为同一乘序（单次乘、
   无重结合）；int32 累加序与 `rounded((float)acc*s)` 逐字相同；把量化提前无数据依赖（expert 仍由 router 结果选）。→ 未变。
3. **M3 去二次 bf16（303–308；父版 262）**：`logits[j]` 由 matmul 82 行 `rounded()` 写出，位型为
   `course_bf16_rne_bits(...)<<16` ⇒ 已 bf16 可表示 ⇒ 再 RNE 为恒等 ⇒ 高 16 位即原返回值（`-0.0f` 亦一致：
   `0x80000000>>16=0x8000`）；`argmax` 比较对象仍是 `logits[j]`。→ 未变。
   任务书字面式（float 直接赋 `uint16_t`）会做数值截断，实现改为位提取是**更严格**的合规做法，不算越界。
4. **M4 norm 常量表（91–100；父版 91）—— 数值不变，但机制对 2/3 调用点失效（D1）**。
   头文件 `student_mini_native_nano.h` 第 7–12 行的枚举顺序是
   `MINI_EMBEDDING=0, MINI_LM_HEAD=1, MINI_FINAL_NORM=2, MINI_ATTN_NORM=3, MINI_MOE_NORM=4`。
   norm 的三处调用是 id=3（225 行 attn）、id=4（248 行 moe）、id=2（257 行 final）。
   候选第 94 行守卫 `if(id<3)` ⇒ **只有 final_norm 走表**，attn/moe 走 else 的父版原式。
   后果：① 位置一致（else 分支就是父版表达式），所以 U4 判 PASS；② 但 M4 的可省次数只可能是
   `16×steps = 64 / 176`，而 `estimate.csv` M4 行与 `notes.md` 写的是 **288 / 848**（q02/q06），
   即把三处调用全算成了生效；③ `tbl[3][16]` 只用 id<3 索引，恰好掩盖了"表按枚举前 3 个 id 建"的假设错误
   —— 若去掉守卫，id=3/4 会越界写。
   建议修法：把表建到 `MINI_TENSOR_COUNT` 或改用「3 个具名 norm id → 0/1/2」映射，并把 estimate/notes 的
   288/848 改成 64/176，或在文本里明确"仅 final_norm 生效、其余兜底"。

## U5 不求假数 — PASS（附 D6 口径）

- `manifest.json`：`measured:false`、`compiled:false`、`simulation_performed:false`、
  `status:"static-only-unmeasured"`，`not_performed` 六条齐；SHA/字节数与落盘实测一致（我自己算的）。
- `estimate.csv`：M3/M4 `unit_cost=未定`、四列区间**留空**，没有为了凑数给周期；M1/M2 标 `[推算]` 且 formula 列
  写明算式；`cost-model.md` §0 三种标记逐条给来源。全文未见把推算值写成"实测/测量值"的表述。
- 补丁可自证这一点是真的：我用自写的 unified-diff 重放器把 4 个 hunk 打到父版，结果与候选源
  （去末尾空行后）逐字符相同 ⇒ `round_trip_verified:true` 成立。
- **D6（不阻断）**：`manifest.json` `candidate_source.lines=316`，实际候选取 315 个内容行（15823 B、末尾有换行）；
  父版 `lines=270` 用的是内容行数，两个字段口径不一致（316 = 270+45 行改动 + 1 个末尾空 split 元素）。
  不影响 SHA 与重放结论。

## U6 协议可用 — FAIL（D2、D3）

逐行核 `tools/run_s13.sh`（91 行；`bash -n` 不可用：`bash --version` 退出码 1、`wsl -e` 退出码 -1，故人工核）：

| U6 要件 | 结果 |
|---|---|
| `set -euo pipefail` | ✅ 第 9 行 |
| 参数/目录存在性检查 | ✅ 19–23 行 |
| 不覆盖已有输出 | ✅ 24 行 `[ -e "$OUT" ] && die`，25 行才 mkdir |
| 单实例检查 | ✅ 30–35 行 `pgrep -x -c Vsim` 非 0 即 die；72/80/84 行每题前后各一次 |
| ROM 重生 | ✅ 76–77 行 `rom12.py --root/--bid/--questions/--out`；已核 rom12.py 确实支持这四个参数 |
| 失败即退 | ✅ 17 行 `die` + `set -e`；每题 run1.py 失败即 die |
| 抽取字段可用 | ✅ 已核 run1.py 的 `--root/--bid/--q/--out/--rom/--cap` 存在；`emit_row` 取的 15 个键在封存 run.json 中全部存在 |
| **digest 比对** | ❌ **缺**（D2）：脚本只在 63 行打印、55 行写入 CSV；全文 grep `324c7cb8`/`88953f84` 均无命中，比对被推给 protocol.md §3 的人工步骤 |
| **锚点逐字一致** | ❌ 一处不符（D3）：q02 `decode` 表写 `591,624.33`，封存 run.json 为 `591624.3333333334`；其余 12 个字段逐字相同（q06 全对，含 decode 829660.3） |

修复建议（很小）：脚本末尾加一段 `grep -q "$ANCHOR_DIGEST" run.json/digest` 式断言（锚点常量在脚本里写死两行），
q02 decode 改成 `591624.3333333334`（或保留两位但同列注明"封存原值 591624.3333333334"）。

## U7 边界 — PASS

- **.sv/.v**：限定 4 个目录（student-mini-v1-cpu-gpu / 6-源码引用 / 00-教师审阅 / 5-技术报告）共 512 个
  `.sv/.v`，02:50 之后修改 **0 个**（不扫 `8-本轮实验`，遵守 AGENTS.md §7）。
- **写入白名单**：run 目录 12 个文件（md/json/diff/c/s​h）全落 `src/**`、`tools/**`、`tasks/**` 与 run 根；
  EV 只有 `A/`（3 件）与 `B/`（7 件），无 `C/`、无 .bin/.elf。均与 profile §5 一致。
- **收据/HTML**：全库仅 1 个 `验收结论.json`（`9-GPU复现\整机DMA重建\DMA验收结论.json`，非本轮）；
  02:50 后修改的 `.html` 为 **0**。
- **M0 包未改**（抽 3 件，权威值取 profile §4）：`bios.bin` 5aa7a54d…26432、`bios.elf` d467e36b…7108、
  `source/M0_combined_nano.c` c20ddd35…84c0，三者 mtime 均停在 2026-11-24，SHA 与登记值逐字一致。

## 附：本轮不可验项（不得判 PASS）

| 项 | 状态 | 原因 |
|---|---|---|
| F1/F2 逐位一致、12 题覆盖 | BLOCKED(env) | 无 WSL / 无工具链 / Vsim 是 Linux ELF64；本轮 0 题实跑 |
| F3 单题 5% 回退保护 | BLOCKED(env) | 无 session/TTFT/decode 实测值 |
| F5 构造性等价论证 | 见 U4 | 论证本身静态可核（已核），逐位实测支撑缺位 |
| S1–S3 实测指标、δ_layout、噪声 | BLOCKED(env) | 同上；文件内 [推算] 区间不得当收益登记 |
| E1 来源绑定 | 部分 | 本机 workroot 非 git 仓库（profile §12 R2 已替代）；SHA 四项已核 |
| E3 audit_delivery.py 返回码 | 未跑 | 本轮不写收据，留待收口层 |
| E6 单实例实测 | BLOCKED(env) | 无 Vsim 运行 |

## 证据

- `test/B/evidence/counts-recalc.csv`（U1 逐块重算 48 行，末三列=我的重算值与 ok 标记）
- `test/B/evidence/raw-checks.txt`（SHA 现算、补丁重放、U3 字符数、U2 单价/分母、U6 参数与锚点逐字段、U7 扫描）
