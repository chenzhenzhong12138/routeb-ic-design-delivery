# S2-T-A · tester 独立验收报告（round 0 · 本 task 唯一一次）

    task_id: S2-T-A    round: 0（dispatch）    被测 manifest: S2/A/candidate/manifest.json
    manifest.round: 1   manifest.frozen_at: 2026-11-22T01:45:22.533679+08:00   status: frozen
    测试者: tester-a（全新上下文，未读实现者对话/推导过程）   未运行 Vsim，未改候选，未改阈值
    输入（原样读取）：manifest.json、pairs.csv、controlled-method.md、candidate/notes.md、runs/、
                     S1/T-B/tools/norm_console.py（原版，SHA 873dba0f…）、profile.md、plan.md

> **manifest 与 dispatch 的轮次口径**：dispatch 写 round 0，manifest/方法报告写 round 1。
> 结合 `_r0_voided/README.md`（r0 因缺 sim_mem*/sim_sram.init + 填充被排到 .text 末尾而作废）可知：
> 被测包是 r0 作废后的**第一次实测轮**，实现者内部编号 r1。数据层面无重复冻结痕迹，**不据此判 FAIL**，仅登记（见 §3 D3）。

---

## ① 判据逐条判定（14 条）

| id | 判定 | 实测值 / 证据 |
|---|---|---|
| **F1** | **PASS** | 11/11 build 用**原版** `norm_console.py` 重新归一化 → digest 全部 = `1b815094…c868e7d8`；TOKEN=5、hidden 16×5=80、logits 256×5=1280、无宽度异常；`CPU_COMPLETE count=5 p1=1 p2=4 p3=26` 11/11 命中。自算归一化产物与 `gates/<bid>/console.norm` **逐字节相同**（SHA 相等），`gates/<bid>/digest.txt` 内容 = 我的 digest。证据：`test/evidence/recompute.txt`、`test/evidence/norm/<bid>.console.norm*` |
| **F2** | **PASS** | 自算 pp(C)=1.5254/1.4987/0.9197/0.8722/2.9964；**F2 = max pairwise = 2.124143 → 2.1242**（C5 vs C4，与报告一致，差 6e-5 为四舍五入次序）；2.1242 **> 0.5** → L0 不成立；`CONTROL = L1_fallback` 标签在 manifest(`precision.control_method`) 与方法报告出现 3 次，**标签与不等式一致**；k=5 ≥ 5。证据：`test/evidence/recompute.txt` |
| **F2b** | **PASS** | 自算 5 个 Δ_pair = −1.7295 / −1.7335 / −1.7345 / **−1.73617** / −1.7317；**spread = 0.006681 → 0.0067**（报告 0.0066，差 1e-4，见 §3 D1）；k=5 ≥ 5；`precision_paired=0.0066` 与 `precision_unpaired=1.062071→1.0621` 两者用途在方法报告 §③、manifest `does_not_claim` 第 4 条写清。证据：同上 |
| **F3** | **PASS** | CSV 5/5 对 `rom_bytes` 相等且 = 46,140（V0 = 46,020）；**实测磁盘** `build/<bid>/software/bios/bios.bin`：V0 46,020，C1..C5/A1..A5 全 46,140（10/10，非抽样）。证据：`test/evidence/elfsym.txt` |
| **F4** | **PASS**（带口径注记） | CSV `symvec_sha256` 5/5 对相等。**自算**：自写 ELF 解析（无 riscv nm 可用）取 `bios.elf` 的 `.text` 符号 `name:addr` 向量 —— 5/5 对 **150 个具名符号地址逐一相同、名称集合相同（0 处不等）**；唯一差异是 RISC-V **映射符号 `$d/$x`** 的位置（C/A 各差 2 条，如 pair1 C `$d:0x37f4`/`$x:0x386c` vs A `$d:0x37f8`/`$x:0x3858`），属字面量池边界标记、非函数/数据符号。故「0 处不等」成立的前提是**排除映射符号**；报告未写这条口径（见 §3 D2）。我无法复现其 digest 的规范化（对 V0 也不匹配，说明是规范化不同，不是数据不同）。证据：`test/evidence/elfsym.txt`、`symdiff.txt` |
| **F5** | **PASS** | 封存 `8-本轮实验/nano-fixedrom-baseline-1794284177187099883/soc/software/bios/bios.bin` = **46,020 B / a785f142…e823a59c**；V0 重建 bios.bin 同尺寸同 SHA；V0 console 自算 `session=7,184,546`、digest = 锚点；封存 `status.json` `metrics_mean.session_cycles = 7184546` 三方一致。证据：`test/evidence/elfsym.txt`、`final_checks.txt` |
| **E1** | **PASS** | 11 个运行目录 `runs/<bid>/sim.v` SHA **全部 = b3681c85…290d14**，与 S0 `variant-matrix.json` 中 baseline run 的 `simv_sha256` 及封存树 `…1794284177187099883/soc/gateware/sim.v` 三方相等；构建树内 `.v/.sv` = 0 个（未拷 RTL）；11 份 console 对 `openroad/yosys/nextpnr/place/route/sta` **零命中**。注意：variant-matrix 只登记 sim.v 一个 RTL 文件，第二个 RTL 文件无 S0 基线可比，改用「sealed 树运行窗口内 0 写入」佐证（见 E3）。证据：`test/evidence/eng1.txt`、`eng3.txt` |
| **E2** | **PASS** | 自算 `S2/` 递归：**总 658,070 B = 0.6276 MiB**（含我本轮 `test/` 441,168 B）；**扣除 test/ 后 216,902 B = 0.2069 MiB**（manifest `footprint_bytes.delivery_S2` = 209,830，差 7,072 B，见 §3 D2）；`S2/work/` 不存在、`obj_dir` 0 个、`.o` 0 个；远低于 20 MiB。证据：`test/evidence/eng2.txt` |
| **E3** | **PASS** | `8-本轮实验`（7,185 文件）与 `student-mini-v1-cpu-gpu`（4,123 文件）中 mtime ≥ 2026-11-22T00:00 的 **0 个**；抽 5 个封存文件 SHA 与 S0 `verify-result.json` `cpu_rows[].expected` 比对 **5/5 match**；`验收结论.json` 全树 **0 个**；7 个 `*.html` mtime 全为 2026-11-19（早于 freeze，未改）。证据：`test/evidence/eng2.txt`、`eng3.txt` |
| **E4** | **PASS**（间接证据，登记 D4） | 运行脚本 `r1_run.sh / r1_run2.sh / run_one.sh / r1_preflight.sh` 均含 `PRE/POST pgrep -x -c Vsim` 插桩；11 份 console mtime **严格单调递增**（01:24:33→01:42:32，间隔 ~88 s，C4 前 280 s 空档），无任何重叠迹象；但 **pgrep 数值未落盘**（work_root 下 `pre_pgrep=` 带数字的日志 0 条）→ 严格意义上「前检后检留证」未满足，见 §3 D4 |
| **E5** | **PASS**（退化证据，登记 D5） | 交付目录 **不是 git 仓库**（`git status` → `fatal: not a git repository`），故用写入窗口替代：`WORKFLOW.md` mtime 2026-11-21T20:20:59、`relay/**` 6 个文件最新 mtime 2026-11-22T00:18:02，**均早于 run 起点 2026-11-22T00:18:58**，运行窗口内 0 次写入。证据：`test/evidence/final_checks.txt` |
| **S1** | **PASS** | 方法报告 §① 五步齐全：裸建（δ=+24 B）→ 定 T=46,140（K=96 B）→ δ 补偿进基线侧 matmul（6 words）→ 上下文 K 位置表（C1 matmul120 / C2 norm96+matmul24 / C3 rope96+matmul24 / C4 generate88+matmul24 / C5 expert96+matmul24）→ 三项验证 (a)(b)(c)。任务书原文「补偿写 A 侧」与 T 矛盾已在文中留痕并说明理由。 |
| **S2** | **PASS**（带 §3 D1 注记） | 失败与偏差全列：r0 配方作废（含缺 `sim_mem*/sim_sram.init` 与 `-Os` 排到 .text 末尾两条根因、C1≡C3 逐位相同的证据）、K=192 未执行及理由、C4 96→88 B（1 次调整）、补偿侧与任务书矛盾、stride 非指令中性。**未在报告内**单列 D1（pairs.csv 缺 ttft/decode），该偏差已由 planner R4 接受。 |
| **S3** | **PASS** | 方法报告 §⑥「本包不产生任何收益，只给精度…」；manifest `does_not_claim` 4 条（不产生收益 / 不等价 S3 候选 / symvec 只在同 T 同上下文成立 / 配对精度≠绝对水位精度）；全包无「收益」「提升」类主张。 |

**硬规则核对**：functional 无 FAIL；未把 BLOCKED 写成 PASS（E4 给的是「间接证据 + 明确登记」而非「看起来对」）；本报告只对应 `frozen_at=2026-11-22T01:45:22` 这一个 manifest，未拼接任何旧轮 PASS。

---

## ② 自算项（命令 + 输出摘要；原始输出在 `test/evidence/*.txt`）

1) **归一化与逐位一致**（用原版脚本，未改动；脚本本身 SHA = `873dba0fa71c8dc6…`）

```
$env:PYTHONIOENCODING='utf-8'; python test/evidence/recompute.py <workroot>
  -> python S1/T-B/tools/norm_console.py runs/<bid>/console.log test/evidence/norm/<bid>.console.norm
[A1] digest=1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8 n_steps=5 n_hidden=80 n_logits=1280 anomaly=none
[C3] digest=1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8 n_steps=5 n_hidden=80 n_logits=1280 anomaly=none
(V0/C1/A1/C2/A2/C3/A3/C4/A4/C5/A5 全部 ok=True；gates/<bid>/console.norm 与我的产物 SHA 相等)
```

2) **F2 / Δ_pair / spread / precision**（从 console 原始 `cycles=0:<n>` 自解析，不信 CSV 结论列）

```
pp(x)=100*(x-7184546)/7184546
c=1 C=7294137 pp=1.5254  A=7169881 pp=-0.2041  D=-1.7295
c=2 C=7292221 pp=1.4987  A=7167680 pp=-0.2348  D=-1.7335
c=3 C=7250624 pp=0.9197  A=7126008 pp=-0.8148  D=-1.7345
c=4 C=7247213 pp=0.8722  A=7122477 pp=-0.8639  D=-1.7362   <- CSV 写 -1.7361
c=5 C=7399823 pp=2.9964  A=7275409 pp=1.2647  D=-1.7317
F2 = |2.9964-0.8722| = 2.124143 -> 2.1242   ;  k=5
spread = max-min = 0.006681 -> 0.0067        ;  precision_unpaired = F2/2 = 1.062071 -> 1.0621
```

3) **等大与符号向量**（`bios.bin` 实测 + 自写 ELF 解析，因为 `riscv64-unknown-elf-nm` 不在 PATH）

```
V0 46020 / C1..C5,A1..A5 = 46140 (10/10)；示例 SHA: C1=d09c59bb…  A1=cca6c12d…（两侧不同，算术确实落地）
ELF .text 具名符号：pair1..pair5 均 nC=nA=150，addr_diff=0，nameset_diff=0
唯一差异：映射符号 $d/$x 位置（pair1 C $d:0x37f4,$x:0x386c / A $d:0x37f8,$x:0x3858；pair2..5 同类各 2 条）
```

4) **锚点**

```
sealed bios.bin 46020  a785f1420368fbb5ba5932d17654975dd83fc5a1dbd9b1e8b01d8f71e823a59c
V0 rebuild     46020  a785f142…（同）
V0 console     session=7184546 digest=1b815094…c868e7d8
sealed status.json metrics_mean.session_cycles = 7184546
```

5) **工程项**

```
runs/<bid>/sim.v == b3681c85…290d14 (11/11) == variant-matrix baseline simv_sha256
S2/ = 658,070 B (0.6276 MiB)；扣 test/ = 216,902 B (0.2069 MiB)；无 work/ obj_dir/ *.o
8-本轮实验 newer-than-00:00 = 0/7185 ; student-mini-v1-cpu-gpu = 0/4123 ; 5/5 SHA sample match
验收结论.json = 0 ; html mtime 全 2026-11-19
console mtimes 单调: 01:24:33 V0 … 01:42:32 A5（~88 s/次）
```

---

## ③ 不一致项（expected / got）

| 编号 | 项 | expected（报告/清单） | got（我实测） | 影响 |
|---|---|---|---|---|
| **D1** | Δ_pair(c=4) 与 spread | −1.7361 / spread 0.0066 | **−1.73617 / 0.006681 → −1.7362 / 0.0067** | 无。成因是「先四舍五入 pp 再相减」的顺序差 1e-4 pp；两值都远小于 0.5 pp 门槛，不改变「配对精度达标」结论。建议今后由未取整的 session 直接算差。 |
| **D2** | F4「symvec 0 处不等」口径 / 体积差 | 未声明排除映射符号；delivery_S2 = 209,830 B | 具名符号 0 处不等，但 **`$d/$x` 映射符号各差 2 条**；扣 test/ 后 216,902 B（+7,072 B, 3.4%） | 无判据影响：映射符号不参与执行布局判定；216,902 ≪ 20 MiB。建议报告写明「排除 $d/$x」口径，并让 footprint 与实际文件集合对齐。 |
| **D3** | 轮次编号 | dispatch `round: 0` | manifest/方法报告 `round: 1` | 无数据影响；建议 planner 台账统一口径（r0 已作废，本轮是首个实测轮）。 |
| **D4** | E4 前检后检留证 | profile §6：每次运行前后 `pgrep -c Vsim == 0` **日志留证** | 脚本有插桩，**数值未落盘**；只有 console mtime 单调性作为间接证据 | 判 PASS 的依据是「时序不可重叠 + 单次 88 s 节拍」，属间接证据。建议下轮把 `PRE/POST pgrep` 写进 `runs/<bid>/pgrep.txt`。 |
| **D5** | E5 判定手段 | `git status --porcelain` 过滤 WORKFLOW.md/relay/** | 交付目录**不是 git 仓库**，改用 mtime 写入窗口 | 无影响：两者均早于 run 起点，运行窗口 0 写入。 |

---

## ④ 结论

functional（F1 / F2 / F2b / F3 / F4 / F5）= PASS；engineering（E1–E5）= PASS（E4/E5 证据形态已登记）；system（S1–S3）= PASS。
候选包的数据、等大、符号钉住、逐位一致、锚点、交付体积全部**由我独立重算复现**；无一处需要「相信自报」。
偏差 D1–D5 均不构成 FAIL：建议（**不要求**）下一轮修 D1/D2/D3/D4，均为表述与留痕层面，不影响 S2 结论。

VERDICT: PASS
