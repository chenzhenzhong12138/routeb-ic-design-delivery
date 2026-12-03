# T3 复现链路报告 · WSL 独立工作区（固定提交 28b520b）

- 执行时间：2026-11-20 02:35–02:42（Asia/Shanghai）
- 执行环境：WSL2 Ubuntu 24.04.5 LTS（内核 6.18.58.1-microsoft-standard-WSL2，WSL 3.0.5.0），用户 czz，git 2.43.0，Python 3.12.3，磁盘可用 949G
- 工作区：`~/work/ic-routeb`（WSL 内新建，与 Windows 交付目录物理隔离）
- 代理：WSL 内继承 http_proxy/https_proxy=127.0.0.1:7890（未改任何代理/网络配置）
- 边界：未改 `/etc/wsl.conf`、未改 apt 源、未装 GPU/Verilator 等工具、未修改 Windows 交付目录内任何文件（附录 B 仅做只读复制）

## 0 结论速览

| 项 | 结果 |
|---|---|
| 3.1 HEAD 是否一致 | **一致**，HEAD = `28b520b37230624a37346721e19bd11ae398d977`，退出码 0，耗时 64.2 s |
| 克隆体积 | 克隆完成时 **4.1G**（.git 699M；追踪文件 21170 个）；纳入 .venv（268M）与运行目录后现状 4.4–4.5G |
| 3.2 venv 是否成功 | **成功**，Python 3.12.3 + pip 26.3，`requirements-tested-cpu.txt`（29 行）全部装成锁定版本，耗时 25 s，退出码 0 |
| 3.3 audit_delivery.py | **失败 rc=1**，`OFFLINE_EVIDENCE_AUDIT_FAILED`：`sealed evidence changed: replay-source-and-binary/device_compat.o` |
| 3.3 --require-final | **失败 rc=1**，同上错误（未走到“开放门”判定） |
| 3.4 reproduce.py verify-reference | **失败 rc=1**，子进程 problems 3 条（2 个缺件 + 1 个 manifest mismatch），全部指向被排除出发布快照的文件 |
| 证据路径 | `7-审计与验收/复现入口-20261120/`（5 个正式文件 + 1 个补充诊断日志） |

**一句话结论**：固定提交克隆、锁依赖安装、离线审计与参考校验的“链路”本身跑得通（脚本可执行、依赖齐全、逻辑生效），但**该提交的发布快照缺件**导致两条判定均为 rc=1：失败点全部落在 `.gitignore` / 上传排除规则剔掉的二进制与大数据文件上，**不是代码缺陷**，也不是本次克隆方式造成的（工作树追踪文件零修改）。

## 1 3.1 建立克隆（按交接文档第 4 节）

执行的命令（原文照录，交接文档 3.1）：

```
mkdir -p ~/work; cd ~/work; rm -rf ic-routeb; mkdir ic-routeb; cd ic-routeb; git init -q;
git remote add origin https://github.com/Flora0901123/ic-design-analysis-routeb.git;
git fetch --depth=1 origin 28b520b37230624a37346721e19bd11ae398d977;
git checkout -q FETCH_HEAD; git log -1 --format="%H %s"; du -sh .
```

- 退出码 **0**；耗时 **64.2 s**（Windows 侧 stopwatch 包裹整条 wsl 调用，含 fetch 下载）
- HEAD：`28b520b37230624a37346721e19bd11ae398d977`，与判据**一致**
- git log -1：`28b520b3…` / Flora0901123 <323947307+Flora0901123@users.noreply.github.com> / Thu Nov 19 15:16:11 2026 +0800 / “Import Route B source, reports and experiment evidence”
- `du -sh .` = 4.1G（克隆完成当时）；`.git` = 699M；追踪文件 21170 个
- `git status --porcelain -uno` = 0 行（工作树与提交一致，全程未被改动）

证据：`T3-clone.txt`

## 2 3.2 Python 环境

- `python3 -m venv .venv` 退出码 0（系统 Python 3.12.3）
- `.venv/bin/python -m pip install -U pip` 退出码 0 → pip 26.3
- `1-技术栈与环境/requirements-tested-cpu.txt` **存在**，按 3.2 优先使用该文件（`requirements-reproducible.txt` 也存在，但按规则不回退）
- `.venv/bin/pip install -r 1-技术栈与环境/requirements-tested-cpu.txt` 退出码 0，耗时 **25 s**
- 结果：29 个包全部为锁定版本；`pip freeze` 恰好 29 行且与 requirements 逐条一致（无额外包、无版本漂移）
- 关键版本：numpy 2.3.5、litex/litedram/liteeth/litescope 2024.12、liteiclink 2025.4、migen 0.10.0、cocotb 2.1.0、cocotb-test 0.2.6、pytest 9.0.3、meson 1.12.1、ml_dtypes 0.5.4

证据：`T3-venv.txt`

## 3 3.3 离线审计：失败 rc=1

命令与原始输出（见 `T3-audit.log`，含退出码）：

```
$ .venv/bin/python -B audit_delivery.py
{
  "status": "OFFLINE_EVIDENCE_AUDIT_FAILED",
  "error": "ValueError: sealed evidence changed: replay-source-and-binary/device_compat.o"
}
RC=1

$ .venv/bin/python -B audit_delivery.py --require-final 2>&1 | tail -5
（同上错误，AUDIT_REQUIRE_FINAL_RC=1）
```

**根因定位（已逐条核实，未改任何仓库文件）**

1. 失败点在 `7-审计与验收/report_evidence.py:41` 的 `verify_manifest()`：对 `8-本轮实验/GPU同硬件全1000-20261108/evidence-sha256.json` 的每个封存条目，要求文件存在且 SHA-256 命中，否则抛 `sealed evidence changed`。
2. 该清单共 **1027** 条，克隆中**仅缺 1 条**：`replay-source-and-binary/device_compat.o`（1176 字节，期望 sha256 `4a063537f0364b313d41353444d0bce5dbd63bb18e6940cd29f0da92d1afdee1`）。其余 1026 条全部命中。
3. 该文件缺失不是克隆丢字节，而是**发布快照按规则排除了它**：仓库 `.gitignore` 第 16 行 `*.o`（`git check-ignore -v` 已确认命中），且 `GITHUB-UPLOAD-OMISSIONS.json` 登记为 `"reason": "archive or compiler cache"`。该清单共 7253 条、累计排除 22,096,225,621 字节（约 20.6 GiB）。
4. 因此：**在干净克隆上 audit 不可能返回 rc=0**——第一个卡点就是被忽略的 `.o`。

**补充诊断（附录 B）**：把该 `.o` 从本机完整交付目录只读复制回克隆后重跑，audit 越过该条目，卡在下一个缺件：

```
FileNotFoundError: ... '/home/czz/work/ic-routeb/RouteB-复现验收冻结快照-20261114.zip'
```

即 `load_frozen_delivery()` 还要求仓库根目录的 924,387,948 字节冻结 ZIP（同样被 `.gitignore` 的 `*.zip` 排除）。**该 ZIP 在本机交付目录里也不存在**（见第 5 节），所以“补齐 .o 就能过”并不成立，缺件是成链的。

## 4 3.4 参考完整性校验：失败 rc=1

```
$ .venv/bin/python -B reproduce.py verify-reference
{"action": "verify-reference", "variant": "baseline", "status": "FAILED", "formal_baseline": false,
 "promotion": "NOT_EVALUATED",
 "error": "RuntimeError: command failed (1): .../8-本轮实验/20261119T184132049406Z-verify-reference-baseline/verify.log"}
RC=1
```

被调用的子进程是 `6-源码引用/原始参考包/verify_release.py`（退出码 1），其原始 JSON（`T3-verify-reference.log` 内附全文）关键段：

```
"evidence": { "files": 2571, "aliases": 1145, "power_bindings_checked": 480,
              "power_bindings_without_packaged_view": 0, "missing_at_packaging": [],
              "omitted_files": 0, "omitted_bytes": 0 },
"problems": [
  "manifest mismatch: physical/gpu/vortex_physical_top_q0/6_final.spef.gz",
  "manifest mismatch: sources/tools/gatesim/gatesim.cpp",
  "evidence file missing: physical/gpu/vortex_physical_top_q0/6_final.spef.gz"
],
"problem_count": 3
```

（CPU 记录 1000 PASS、GPU 记录 1000 PASS 均成立，`release_status` = `PARTIAL_NOT_RELEASED`，与交付“未发布”的声明一致。）

**根因定位**

- `physical/gpu/vortex_physical_top_q0/6_final.spef.gz`：73,728,085 字节，超过上传的单文件 50 MiB 阈值，`GITHUB-UPLOAD-OMISSIONS.json` 登记为 “larger than 50 MiB; retained locally”，同时被 `.gitignore` 第 25 行整条排除 → 文件不存在，于是同时产生 “manifest mismatch” 与 “evidence file missing” 两条。
- `sources/tools/gatesim/gatesim.cpp`：整个目录 `6-源码引用/原始参考包/sources/tools/` 被**目录级排除**（omissions 中登记为目录条目）→ 文件不存在 → manifest mismatch。

两处都是“发布快照缺件”，不是校验逻辑错误。

**补充诊断（附录 B）**：把上述 2 个文件从本机完整交付目录只读复制回克隆后重跑：

```
"status": "REFERENCE_OFFLINE_VERIFIED"      （VERIFY_RC_AFTER_RESTORE=0）
子进程: "problem_count": 0, "problems": [], "evidence": {"files": 2572, ...}
```

→ 校验逻辑本身可用且能通过；3.4 的失败 100% 由发布快照缺件引起。

## 5 与交付自身记录的差异（需上游确认，本次未改任何东西）

- 交付内 `7-审计与验收/维护记录-20261120-证据恢复与文档同步.md` 记载“本机 `python audit_delivery.py` → `SELECTED_SEALED_EVIDENCE_PASS_WITH_OPEN_GATES`，rc=0”。该结论依赖 `RouteB-复现验收冻结快照-20261114.zip`（924,387,948 字节）；但该 ZIP **在 `D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付\` 根目录不存在**（WSL `ls`/`[ -e ]` 与 PowerShell `Test-Path` 双向确认；`Get-ChildItem D:\ -Recurse -Depth 3 -Filter 'RouteB-复现*'` 无结果，C:/D: 两盘同样无结果）。
- 结论：该 rc=0 在当前交付目录**无法复现**，除非 ZIP 被移动到了别处（本次未做全盘扫描，仅覆盖两盘深度 ≤3）。
- 另观察：仓库自带的历史运行目录 `8-本轮实验/20261029T052136530455Z-verify-reference-baseline/status.json` 里记录的是 Windows 路径 `C:\Users\Camellia\Desktop\集成电路设计与分析-RouteB交付\…`，其 problems 为 `sources/integration/litex/bios/Makefile`。属历史遗留证据，与本次 WSL 复现不是同一环境、同一结论，引用时需区分。

## 6 卡在哪一步（定位结论）

| 步骤 | 状态 | 卡点 |
|---|---|---|
| 3.1 克隆 | 通过 | — |
| 3.2 依赖安装 | 通过 | — |
| 3.3 离线审计 | 失败 rc=1 | 封存清单缺 `replay-source-and-binary/device_compat.o`（`*.o` 被忽略）；补齐后下一个卡点是缺 `RouteB-复现验收冻结快照-20261114.zip`（本机亦无） |
| 3.4 参考完整性 | 失败 rc=1 | 缺 `6_final.spef.gz`（>50MiB 被排除）与 `sources/tools/gatesim/gatesim.cpp`（目录级排除）；补齐后 rc=0 |

## 7 下一步建议（供决策，非本次执行）

1. 若要让“干净克隆可自检”，需把封存清单与被排除文件对齐：在 `evidence-sha256.json` 中显式允许“已声明排除”的条目，或改为校验 `GITHUB-UPLOAD-OMISSIONS.json` 的排除声明 + 剩余文件哈希，而不是硬要求文件存在。
2. 924MB 冻结 ZIP 与 `student-mini-v1-cpu-gpu/` 树属“发布快照不含”的大件；建议明确“发布快照只能跑哪些门”，把 `audit_delivery.py` 的完整门与“公开快照门”分成两个入口，避免 rc=1 被误读为造假。
3. 交付内那份声称本机 audit rc=0 的维护记录需要与当前目录实际内容复核（ZIP 已不在位）。

## 8 证据清单（本目录，UTF-8）

| 文件 | 内容 |
|---|---|
| `T3-clone.txt` | commit、git log、追踪文件数、du、耗时、工作树状态 |
| `T3-venv.txt` | Python/pip 版本、requirements 选择、安装退出码与耗时、pip freeze 前 40 行 |
| `T3-audit.log` | 3.3 两条命令的原始输出与退出码 |
| `T3-verify-reference.log` | 3.4 原始输出 + 子进程 `verify_release.py` 全文 + status.json |
| `T3-report.md` | 本报告 |
| `T3-supp-restore.log` | 附录 B：补回 3 个被排除文件后的重跑原始日志（.o 补回后仍因缺 ZIP 失败；2 个参考包文件补回后 verify-reference rc=0），以及补件删除后克隆回到固定提交状态的核对 |

附：`reproduce.py` 每轮会在克隆内新建 `8-本轮实验/<UTC时间戳>-verify-reference-baseline/`（本次共 4 个），属工具自身行为，均在 WSL 克隆内，未触碰 Windows 交付目录。
