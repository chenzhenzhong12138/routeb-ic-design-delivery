# B 包独立验收报告 · M0 最小候选包（tester，全新上下文）

- 被测对象：`B\M0-candidate\`，manifest `frozen_at=2026-11-25T00:26:00+08:00`，51 条声明
- 验收人：tester-b-candidate（未读实现者复现日志的结论，仅按 README 字面执行）
- 时间：2026-11-25T00:12–00:2x +08:00；run_id `20261124T143319Z-t11-m0-certify`
- 我的运行目录：`D:\RouteB-work\T11-M0-certification-20261124T143319Z-t11-m0-certify\tester-q09\`（建前 `PRECHECK_RUN_EXISTS=NO`）

## 1. 结论

**候选包验收 PASS（B-F1…B-F8 清单范围）。**

只覆盖本包冻结清单；**不代表正式 PROMOTE、不代表全项目通过、不替换正式版本**。
另有 3 处需在交给第三方复现者前修正的文档缺陷（见 §9），均为一处一行、不影响任何 SHA。

## 2. B-F1 · 从 README 字面走一遍（不需猜、不需回退旧构建树）

| README 步骤 | 我实际敲的命令 | 结果 | 是否需回退旧目录 |
|---|---|---|---|
| 建 RUN | `mkdir -p $RUN/rom/A0 $RUN/rom/M0` | 建前不存在（YES→已记录 NO） | 否 |
| 第 1 步 校验身份 | `sha256sum bin/Vsim bin/{M0,A0,C0}/bios.bin source/*.c` | 7/7 命中期望值（见 §3） | 否 |
| 第 2 步 重生 ROM | `python3 tools/rom12.py --root $PKG --bid {A0,M0} --questions 09 --out $RUN/rom/{A0,M0}` | A0 `3b7c3f86…2215f` / M0 `002ade0c…26750`，均 `selfcheck_imm/crc=true` | 否 |
| 第 3 步 串行跑 | `python3 tools/run1.py --root $PKG --bid {A0,M0} --q 09 --out $RUN/runs/<bid>/q09 --rom $RUN/rom/<bid>/q09.init --cap 180` | 两次均 `complete=true`、`timeout=false` | 否 |
| 第 4 步 对判据 | 读 `runs/<bid>/q09/{run.json,console.norm.digest}` | 全部命中（见 §7） | 否 |

**真实读取路径**（无静默回退）：
- `strace` 在 WSL 内不可用（`STRACE=no`），改用代码路径 + 运行目录实证：
  - `run1.py` L36–L52：从 `<root>/bin/*`（跳过 A0/M0/C0 子目录）与 `<root>/images/<q>/*` 复制到运行目录，L58 以 `cwd=R` 执行 `./Vsim`；`Vsim` 的全部输入因此只来自运行目录副本。
  - `rom12.py` 只用 `<root>/bin/<bid>/bios.{bin,elf}` + 归档题面 `DEFAULT_ARCH/<qq>/image-manifest.json`（env §3 声明的唯一硬编码）。
- 包内 `.py/.sh` 全文检索 `T11-S7`：**0 命中**（`T11-S7` 只出现在 `repro/log.md` 与 `results/results.json` 的 `reuse.source_dir` 溯源自述里，且都是既有 S7-followup 复用运行的出处，不是入口默认值）。
- 结论：无 `D:\RouteB-work\T11-S7-*` 依赖。

## 3. B-F2 / B-F3 · 源码与二进制身份（我自己 sha256sum）

| 文件 | 期望 | 实测 | match |
|---|---|---|---|
| `source/M0_combined_nano.c` | `c20ddd35…84c0` | `c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0` | ✅ |
| `source/A0_V5_nano.c` | `1f8ade4e…3512` | `1f8ade4eadbb6009c466a695760062801c0de76627d696b760fcc12423883512` | ✅ |
| `source/C0_baseline_combo_nano.c` | `b3ccf5cb…8225b` | `b3ccf5cb4f48245a32cb0a37995ad2cfce868f5c0408cb9c0fc2764f6658225b` | ✅ |
| `bin/M0/bios.bin` | `5aa7a54d…` | `5aa7a54dcdb66845…7d26432` | ✅ |
| `bin/A0/bios.bin` | `125210f5…` | `125210f59af14f93…cab177b` | ✅ |
| `bin/C0/bios.bin` | `026855f4…` | `026855f44d763dc6…909f248` | ✅ |
| `bin/Vsim` | `aab301bb…f224cf` / 11,848,488 B | `aab301bb8baa5654…39f224cf` / `11848488` | ✅ |

补丁可应用性（`patch -p1`，按 `docs/limits-and-rollback.md` §4 的用法）：
- `M0_vs_A0.patch`：`--dry-run` rc=0；实应用后产物 SHA = `c20ddd35…`（与 M0 逐字节相同）✅
- `M0_vs_C0.patch`：`--dry-run` rc=0；实应用后产物同样等于 M0 ✅

## 4. B-F4 · 12 题逐值（我自己重算）

- 包内 `results/per-question.csv` 与 S7 原件 `A\per-question.csv` 逐字段比对：**0 差异（24 列 × 12 行）**。
- 我用 `ctrl_session/cand_session` 独立重算 `r(q)=100*(A0-M0)/A0`：与包内 `r_pct` 最大绝对差 **0.0037**（两位小数舍入级）；`delta_session` 12/12 与差值一致。
- 我算的聚合：mean **10.5537%**、median **10.7142%**、min **9.0134%**（q08）、回退清单 **空**，与 `results.json` 逐位相同。
- 逐题 r(q)%：`11.65 11.60 11.10 10.29 10.33 10.31 9.06 9.03 9.01 11.51 11.49 11.26`；`out_identical` 12/12 True；session 回退最大值 `-9.01%`（全为改善，无 >5% 回退）。

## 5. B-F5 · 体积与禁含

- 递归展开：**52 个文件 / 18,877,748 B = 18.00 MiB**（≤1.2 GiB）✅
- 禁含扫描（路径 + 文件名）：`*.o` / `*.d` / `__pycache__` / `8-本轮实验` 目录 / iso 镜像 / gcc 安装树 / sysroot / wsl` → **0 命中**；`session.v4.jsonl` / `验收结论.json` → **0 命中** ✅
- `bin/sim.v`（622,609 B）为归档仿真配置的**原样只读复制**，已进 manifest 并有 SHA；未新增/修改任何 `.sv/.v`。

## 6. B-F6 · 限制 / 未完成 / V5 回退

`docs/limits-and-rollback.md` 齐全：L1–L7 限制（含 **L4 不分离算法与布局**、L3 仿真、L2 固定 12 题、L5 面积时序由身份推出）；U1–U7 未完成项（功耗/能耗未测 ≠0、1000 条算子板、物理门、C2 覆盖 2/12、布局消融、重建路径）；§3 V5 回退给出 2 条可执行命令 + 4 条身份自检 + 源码级 `patch -p1 -R`。
其中 §3 的 A0 路径我在 B-F7 里**实际执行通过**（不是纸面检查）→ PASS。

## 7. B-F7 · 我自己重跑的 q09（唯一 Vsim，串行）

| 项 | A0 | M0 | 期望 | 判 |
|---|---|---|---|---|
| PID | 24455 | 24476 | 各一进程 | — |
| `pgrep -x -c Vsim` 前/中/后 | 0 / 0 / 0 | 0 / 0 / 0 | 全程 ≤1 | ✅ |
| digest | `c66bd521…4318e` | `c66bd521…4318e` | `c66bd521…4318e` | ✅ 同 |
| session cycles | **7,126,919** | **6,306,442** | 7,126,919 / 6,306,442 | ✅ |
| steps / tokens | 5 / `92 16 15 8 4` | 5 / `92 16 15 8 4` | 5 / 同 | ✅ |
| hidden / logits | 80 / 1,280 | 80 / 1,280 | 80 / 1,280 | ✅ |
| status / COMPLETE | 0 / `count=5 p1=1 p2=4 p3=28` | 0 / 同 | 0 | ✅ |
| 指令 / ibus / dbus | 3,868,594 / 2,660,544 / 937,114 | 3,309,447 / 2,574,464 / 846,114 | — | 记录 |
| 墙钟 | 21.7 s | 20.7 s | — | 均无 timeout |

证据：`D:\RouteB-work\...\tester-q09\{step1_sha.txt,step2_rom_A0.txt,step2_rom_M0.txt,step3_run_A0.txt,step3_run_M0.txt,runs/}`。

## 8. B-F8 · manifest 覆盖与证据索引

- 我逐个重算 manifest 的 51 条：**missing 0 / badsha 0 / bytes 不符 0**；磁盘多出的唯一文件是 `manifest.json` 自身（`excluded_self`，合理）。故 missing/badsha/extra = **0/0/0**。
- `results/evidence-index.md`：**24 条**（≥13）；我逐条核 `cycles`、`digest` 前缀、`norm.digest_SHA256` 前缀对 `S7-artifact12\A\runs\<A0|M0>\<q>\` 原件 → **24/24 命中，0 条不符**；抽查 q00/A0、q09/M0、q11/A0 三条实际文件可达且 SHA 一致。

## 9. 边界与待修（**不写正式晋升**）

边界：本 PASS 仅覆盖 `B\M0-candidate` 的冻结清单；结论仅"仿真层 · 固定模型 · 12 题"；功耗/能耗未测（≠0）；物理门未闭；**候选包验收 PASS ≠ 正式 PROMOTE**。

需交回实现者修正的文档缺陷（均一处一行、不动任何 SHA）：
1. **P1** `README.md` §3 / `env/requirements.md` §1 声称"不需要 riscv 工具链、稳态复现路径一个都不用"，但 20 分钟路径第 2 步 `tools/rom12.py` 实际调用 `riscv64-unknown-elf-nm` 读 `bios.elf` 的符号表（本机 `/usr/bin/riscv64-unknown-elf-nm`）。无该工具链的全新 Ubuntu 会在第 2 步硬失败。
2. **P1** 允许硬编码的 `DEFAULT_ARCH`（归档 12 题题面）只在 `env/requirements.md` §3 与 `repro/log.md` 声明，**README 无此声明**；且 env §3 写"README §5 已声明"与事实不符 → 三处声明只满足 2/3。
3. **P2** `manifest.json` 的 `frozen_at=2026-11-25T00:26:00+08:00` 是**前填报值**：文件实际 mtime 为 `00:07:38`，且该时刻晚于本轮 B 包冻结上限 00:20（我 00:14 复算时尚未到达）。建议改为真实冻结时刻；不影响 SHA 覆盖结论。
