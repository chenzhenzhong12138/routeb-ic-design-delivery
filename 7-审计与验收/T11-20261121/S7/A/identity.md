# S7-A · identity（身份与父链，2026-11-23 实测）

    status: 身份段 PASS；构建段 BLOCKED(env)（见 A/self-check.md）
    方法: 全部在本机 Windows 侧实测（Get-FileHash + Python3.11 hashlib + git 2.x apply），不依赖 WSL
    说明: 本文件只记「源与补丁」的身份事实；rom/bios/符号表等产物身份因构建被环境阻塞，一律记 NOT_RUN，不用 S4 的数字冒充本轮实测

## 1. 三个已知源（逐字节与 profile §3.1 对照）

| 成员 | 文件 | 字节 | SHA-256 | 与 profile §3.1 |
|---|---|---:|---|---|
| C0 | `D:/RouteB-work/T11-20261121-S4/src/combo_nano.c` | 11,195 | `b3ccf5cb4f48245a32cb0a37995ad2cfce868f5c0408cb9c0fc2764f6658225b` | **相同** |
| Q0 | `7-审计与验收/T10-20261121/A/candidate.c` | 11,887 | `2b58635771f833644211980f0495c2548d31813aef9b74fb134c8c9762729fc2` | **相同** |
| A0 | `D:/RouteB-work/T11-20261121-S4/src/V5_nano.c` | 11,721 | `1f8ade4eadbb6009c466a695760062801c0de76627d696b760fcc12423883512` | **相同** |
| M0 | `A/src/combined_nano.c`（本包新增） | 12,413 | `c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0` | 本包登记 |

归档 Vsim：`11,848,488` / `aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf`，与 profile §6 登记值逐位相同（**未重建、未替换**）。

## 2. 两个 patch 的身份与父链复现（profile §3.1 直接父链）

| patch | 原件字节 / SHA-256 | 规整后（a/nano.c 头）SHA-256 |
|---|---|---|
| `T10-20261121/A/parent-to-candidate.patch` | 2,969 / `b1288738a8c3b714ca373977830b7a47ceb74ee388c8dd7412d5dcd73082e73e` | `e4c3dcbd133aef660f5b9f6220ac7b94b09a3975a2798746ab4ba49116347193` |
| `T11-20261121/S3/A/r1/p3-v3.patch` | 2,324 / `3e1b3388ab503b797daf5810fb8cf0f7c5900c63d433febb482526b55fd922f6` | `cd59fc47b1a6f554055c2745824155a15eefc531c18cba437f0deaa9c41742cd` |

复现命令（原件头部是 WSL 转义串/带 `#` 注释行，不能直接 `-p1`；先把 `@@` 之前的行整体换成规整头，hunk 正文一字不改）：

```bash
# 规整：保留 '@@ ' 起的全部行，前缀换成  --- a/nano.c / +++ b/nano.c
# 应用（必须关掉 git 的行尾转换，否则写出 CRLF，逐字节判失败——本轮首次就踩到，见 self-check.md）
git -c core.autocrlf=false -c core.eol=lf -c core.safecrlf=false apply -p1 --whitespace=nowarn normalized-t10.patch
```

| 复现 | 命令输入 | apply 返回码 | 结果字节 | 判定 |
|---|---|---:|---|---|
| Q0 | combo_nano.c + normalized-t10.patch | 0 | 11,887 / `2b586357…29fc2` | **与 candidate.c 逐字节相同** |
| A0 | combo_nano.c + normalized-p3.patch | 0 | 11,721 / `1f8ade4e…83512` | **与 V5_nano.c 逐字节相同** |

⇒ 两条父链都可从 combo 用 patch 语义机械复现，**不依赖任何人工编辑**。A-F2 的「两 patch 复现」段成立。

## 3. 与 S4/T10 登记值对照

| 项 | 登记值（上游文件） | 本轮实测 | 判定 |
|---|---|---|---|
| combo SHA | profile §3.1 / `S4/A/pin/build-deliverable.md` 的 C0 源 | 同 | 一致 |
| quant SHA | profile §3.1 / `T10/FINAL-TABLE.md` | 同 | 一致 |
| V5 SHA | profile §3.1 / `S4/A/pin/build-deliverable.md` 的 A0 源 | 同 | 一致 |
| Vsim SHA | profile §6 | 同 | 一致 |
| combo 裸建 rom 45,996 B / A0 46,132 B | `S4/A/pin/build-deliverable.md` §0 | **未复算（构建被阻塞）** | NOT_RUN |

## 4. 结论边界

本文件证明的是**源与补丁的身份**，不证明任何产物。四组裸建、`compiled_src_sha == 声明源 SHA`、ROM 尺寸、符号表、q02 冒烟一致性全部未做，
不得用 S4/T10 的既有数字代替（profile §3.4：整件数字只作观测，且必须本轮实测）。
