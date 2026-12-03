# S9G-A · audit-baseline.md — A-E3 基线证据（round 1）

生成：2026-11-26（run 20261125T195013Z-t11-s9-gpu, task S9G-A, round 1）
依据：`profile.md §9 变更 1`（A-E3 判据改为「与冻结前实测基线一致」，本轮基线 = rc 1）+ 修复单 R2。

## 1 audit 原始 stdout 与 rc

### 1.1 采集命令原文（可第三方一键复现）

```bat
@echo off
set PYTHONIOENCODING=utf-8
cd /d "D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付"
python audit_delivery.py 1> "C:\Users\czz\AppData\Local\Temp\s9ga\audit_stdout.txt" 2> "C:\Users\czz\AppData\Local\Temp\s9ga\audit_stderr.txt"
if errorlevel 1 ( > "C:\Users\czz\AppData\Local\Temp\s9ga\audit_rc.txt" echo rc=1 ) else ( > "C:\Users\czz\AppData\Local\Temp\s9ga\audit_rc.txt" echo rc=0 )
```

调用方式：`& cmd.exe /c "C:\Users\czz\AppData\Local\Temp\s9ga\audit2.bat"`；产物再从 TEMP 拷进 `A/`（stdout→`audit-stdout.json`、stderr→`audit-stderr.txt`（仅在非空时）、rc→`audit-rc.txt`）。

- **工作目录**：`D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付`（`cd /d` 显式设定）。
- **重定向**：`cmd.exe` 的 `1>` / `2>` 是字节级重定向，不经过 PowerShell 的解码/再编码，故中文不会像 round 1 那样变成 OEM 乱码。
- **退出码取法**：`if errorlevel 1 … else …`（**不用** `%ERRORLEVEL%`，也不用 PowerShell 的 `$?`——`$?` 是布尔值，`echo rc=$?` 只能得到 `rc=`，这正是 round 1 三个空壳的根因）。
- **未加** `--require-final`（会返回 2，与本轮基线无关）。

### 1.2 为什么不照抄 profile §9 变更 5 的 `Start-Process` 片段

本会话尝试了两次 profile §9 变更 5 给出的 `Start-Process -RedirectStandardOutput/-RedirectStandardError` 写法，均在建进程前抛错，原始报错：

```
Start-Process : 已添加项。字典中的关键字:“NO_PROXY”所添加的关键字:“no_proxy”
Start-Process : 已添加项。字典中的关键字:“https_proxy”所添加的关键字:“HTTPS_PROXY”
（连 Get-ChildItem Env: 都报「已添加了具有相同键的项」——本机进程环境里存在大小写重复的代理变量，
  .NET 的 ProcessStartInfo 在复制环境块时直接抛 ArgumentException，属宿主环境缺陷，非脚本问题）
```

因此改用上面 `cmd.exe` 的等价写法：**同样的工作目录、同样的 stdout/stderr 分离、同样取退出码**，只把"宿主进程启动器"从 `Start-Process` 换成 `cmd /c`。这是采集工具替换，不影响 audit 结论。

### 1.3 冻结实物（现测现写，与文件逐字节一致）

| 文件 | 字节数 | sha256 | 内容 |
|---|---|---|---|
| `A/audit-stdout.json` | **113** | `62b433466b5e1d1ae05156a800f172d5b192108fc097977136ee8d040e319717` | 见下 §1.4 |
| `A/audit-rc.txt` | 5 | `91d957f8f2748a950526d4d21e0d5cd3bf5518e6c60b1beb470a13be1f978b1d` | `rc=1` |
| `A/audit-stderr.txt` | — | — | **stderr 未产生（空）**，故不留 0 B 空壳文件（round 1 的 0 B 空壳已删除；profile §9 变更 5 条件 3 的「为空则不留空壳」） |

自检三条（本轮自过，均可机械复跑）：

```
(Get-Item A/audit-stdout.json).Length            → 113   (> 0)
Select-String '"status"' A/audit-stdout.json     → 命中
Get-Content A/audit-rc.txt                      → rc=1
ConvertFrom-Json(A/audit-stdout.json)           → status=OFFLINE_EVIDENCE_AUDIT_FAILED / error=AssertionError: 5-技术报告/技术报告.md
```

### 1.4 stdout 全文

```json
{
  "status": "OFFLINE_EVIDENCE_AUDIT_FAILED",
  "error": "AssertionError: 5-技术报告/技术报告.md"
}
```

## 2 失败断言原文

位置：`7-审计与验收/verify_report_outputs.py:65`

```
L64:                 path = root / evidence["path"]
L65:                 assert path.is_file() and sha(path) == evidence["sha256"], evidence["path"]
```

断言 message 即目标路径 `5-技术报告/技术报告.md`（与 stdout 的 error 字段一致）。含义：该文件**存在**，但与登记表里的 `sha256` **不相等**。

## 3 两个文件的事实（只读实测）

| 项 | 值 |
|---|---|
| `5-技术报告/技术报告.md` 实际 sha256 | `3c61335fe1e2c3f9f4adcbe14d5b170d5716e6b8583f5114025810cfada9e60b` |
| `5-技术报告/技术报告.md` 字节数 | 10,904 |
| `5-技术报告/技术报告.md` mtime | `2026-11-25T00:29:42` |
| `成果汇报数据.json` 登记值（`evidence.report.sha256`） | `010347caeec94e6529593f7156cc65bcfb69328b8809270c34ea1449a59d8fbd` |
| `成果汇报数据.json` 大小 | 114,602 B |
| 两者是否相等 | **否**（绑定漂移） |

登记表原文片段：

```json
  "evidence": {
    "report": {
      "title": "技术报告",
      "path": "5-技术报告/技术报告.md",
      "note": "目标、贡献、结果和边界",
      "sha256": "010347caeec94e6529593f7156cc65bcfb69328b8809270c34ea1449a59d8fbd"
    },
```

## 4 与 `candidate.touched_files` 的对照

`touched_files` = `gpu/src/ctrl_q02.cu`、`gpu/src/port_q02.cu`、`gpu/src/ctrl_q06.cu`、`gpu/src/port_q06.cu`、`gpu/scripts/gpubuild-s9.sh`、`gpu/scripts/gpurun-s9.sh` —— **6 项全部在实验根 `D:\RouteB-work\T11-S9-GPU-…` 下**。

`5-技术报告/技术报告.md` 与 `成果汇报数据.json` **都不在清单内**；本轮全程没有打开写入这两个文件（mtime 复核：`技术报告.md` 仍是 `2026-11-25T00:29:42`，早于 profile 冻结 `2026-11-26T03:50` 与候选构建 `04:05`）。

## 5 结论

**既有绑定漂移，产生于本轮冻结之前，与本候选无关；本轮 A-E3 基线 = rc 1。** 不修交付树文件（`5-技术报告/技术报告.md` 与 `成果汇报数据.json` 一个字节都没动），只记录，漂移本身上报 planner 作「后续议题」。

## 6 判据边界（不夸大）

- profile §9 变更 1 要求「失败断言集合**只有这一条**且与 GPU 无关」。可证部分：`audit_delivery.py` 的 stdout 只报这一条，且失败目标 `5-技术报告/技术报告.md` 与 GPU/工具链/二进制/镜像全无关系。
- **不可证部分（如实记）**：`verify_report_outputs.py` 在首个断言失败处即抛出，故无法从这一次输出证明其后不存在其他断言失败项。要证「唯一失败项」需逐条断言复算，超出本轮「不重跑、只重解析」的边界，未做。
- 未加 `--require-final`（会返回 2，与本轮基线无关）；未改任何阈值。
