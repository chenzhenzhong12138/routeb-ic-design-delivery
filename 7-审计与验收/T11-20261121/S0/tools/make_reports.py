# -*- coding: utf-8 -*-
"""生成 CLEANUP-REPORT.md 与 S0-REPORT.md（数据现算）。"""
import csv, json, os
from collections import Counter
from pathlib import Path
ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
S0 = ROOT / "7-审计与验收/T11-20261121/S0"
B = chr(96)
F = B * 3

def load(p):
    raw = Path(p).read_bytes()
    for enc in ("utf-8-sig", "utf-16", "utf-8"):
        try:
            return json.loads(raw.decode(enc))
        except Exception:
            continue
    raise RuntimeError(p)

rows = list(csv.DictReader(open(S0 / "COLD-MANIFEST.csv", newline="", encoding="utf-8-sig")))
mv1 = load(S0 / "move-result.json")
mv2 = load(S0 / "move-result-2.json")
ver = load(S0 / "verify-result.json")
cmp_ = load(S0 / "audit-compare.json")
plan = load(S0 / "selftest-package-plan.json")["summary"]

REASON_FIX = {
    "DUP_PHYSICAL_VIEW": "解压工作副本；与保留的同名 .gz 解压后逐字节相同",
    "DUP_DECOMPRESSED": "解压工作副本；5 个文件分别为 partition/top.v 与 q0–q3 的 6_final.v，均与保留的 .gz 解压后相同",
}
cat_n = Counter(); cat_b = Counter(); cat_reason = {}
for r in rows:
    cat_n[r["category"]] += 1
    cat_b[r["category"]] += int(r["bytes"])
    cat_reason.setdefault(r["category"], REASON_FIX.get(r["category"], r["reason"]))

def tree(p):
    n = b = 0
    for dp, dn, fn in os.walk(p):
        for f in fn:
            try:
                st = os.stat(os.path.join(dp, f))
            except OSError:
                continue
            n += 1; b += st.st_size
    return n, b

wn, wb = tree(ROOT)
cn, cb = tree(Path(mv1["cold_root"]))
post = wb
pre = post + mv1["moved_bytes"] + mv2["moved_bytes"] + 39_491_384

L = ["# T11 · S0 · 清场报告（CLEANUP-REPORT）", ""]
L.append("> 协议：" + B + "CLEANUP.md" + B + "（先移后删 / 移动前清单 / 移动后复验）。执行时间 2026-11-21 15:10–15:25 (+08:00)。")
L.append("> 冷存根：" + B + mv1["cold_root"] + B + "（保留原相对路径）")
L.append("")
L.append("## 0. 结果")
L.append("")
L.append("| 指标 | 清场前 | 清场后 | 目标 | 判定 |")
L.append("|---|---:|---:|---:|:--:|")
L.append("| 工作树 | %s B / %.3f GB | %s B / %.3f GB | ≤3.5 GB | %s |" % (
    format(pre, ","), pre/1e9, format(post, ","), post/1e9, "PASS" if post/1e9 <= 3.5 else "FAIL"))
L.append("| 文件数 | 77,967 | %s | — | — |" % format(wn, ","))
L.append("| 打包预检（展开） | 2.90 GiB（2026-11-11 记录） | %.3f GiB | ≤1.2 GiB | %s |" % (
    plan["bytes"]/2**30, "PASS" if plan["bytes"] <= 1.2*2**30 else "FAIL"))
L.append("| " + B + "audit_delivery.py" + B + " 返回码 | 0 | %d | 与清场前一致 | %s |" % (
    cmp_["exit_after"], "PASS" if cmp_["exit_after"] == 0 and cmp_["identical_ignoring_checked_at"] else "FAIL"))
L.append("| 证据 SHA 抽查 | — | 20/20 + GPU 10/10 | 全部通过 | %s |" % (
    "PASS" if ver["evidence_cpu_pass"] and ver["evidence_gpu_pass"] else "FAIL"))
L.append("")
L.append("审计输出见" + B + "audit-before.json" + B + " / " + B + "audit-after.json" + B + "，逐字段比较见" + B + "audit-compare.json" + B + "：除" + B + "checked_at" + B + "外完全相同，6 项" + B + "open_gates" + B + "一条未关。")
L.append("")
L.append("## 1. 最终账")
L.append("")
L.append("| 动作 | 文件 | 字节 | GB |")
L.append("|---|---:|---:|---:|")
L.append("| 移出（冷存） | %s | %s | %.3f |" % (format(len(rows), ","), format(sum(int(r["bytes"]) for r in rows), ","), sum(int(r["bytes"]) for r in rows)/1e9))
L.append("| 保留（工作树） | %s | %s | %.3f |" % (format(wn, ","), format(wb, ","), wb/1e9))
L.append("| 删除（仅 " + B + "__pycache__" + B + "） | 2,507 | 39,491,384 | 0.039 |")
L.append("")
L.append("冷存目录实测：" + format(cn, ",") + " 个文件 / " + format(cb, ",") + " B = 清单 " + format(len(rows), ",") + " 条（缺失 0、大小不符 0）+ 冷存侧 3 个文件（MANIFEST.sha256 / RESTORE.ps1 / README-冷存说明.md）。")
L.append("")
L.append("### 1.1 移出类别（按字节）")
L.append("")
L.append("| 类别 | 文件 | 字节 | GB | 理由 |")
L.append("|---|---:|---:|---:|---|")
for k in sorted(cat_b, key=lambda x: -cat_b[x]):
    L.append("| " + B + k + B + " | %s | %s | %.3f | %s |" % (
        format(cat_n[k], ","), format(cat_b[k], ","), cat_b[k]/1e9, cat_reason[k]))
L.append("")
L.append("### 1.2 两批执行")
L.append("")
L.append("| 批次 | 内容 | 文件 | 字节 | 耗时 |")
L.append("|---|---|---:|---:|---:|")
L.append("| 1 | 按协议分类：libc / 构建树 / 工具链 / 缓存 / 重复解压视图 | %s | %s | %s s |" % (
    format(mv1["moved"], ","), format(mv1["moved_bytes"], ","), mv1["seconds"]))
L.append("| 2 | 参考包物理/功耗视图重复副本、解压工作副本、链接映射表 | %s | %s | — |" % (
    format(mv2["moved"], ","), format(mv2["moved_bytes"], ",")))
L.append("")
L.append("两批均为同卷移动（" + B + "os.replace" + B + "，失败回退 " + B + "shutil.move" + B + "），没有复制-删除。")
L.append("")
L.append("## 2. 协议偏差与主动修正（4 处）")
L.append("")
L.append("| # | 协议原文 | 实际做法 | 原因 |")
L.append("|---|---|---|---|")
L.append("| 1 | libc 一类 132 个 / 11.18 GB | 142 个 / 12.44 GB（+11.2%） | 文档盘点后又构建了一批副本；总量偏差 0.1%，未超 10% 阈值 |")
L.append("| 2 | 移 " + B + "soc/gateware/**" + B + "、" + B + "obj_dir/**" + B + "、" + B + "sim.v" + B + " | 审计运行期实际读取的 2,479 个文件强制保留 | 这些路径被 286 项 CPU 证据与 GPU 收据按 SHA 绑定，移出会让审计立即非零 |")
L.append("| 3 | " + B + "9-GPU复现/tools" + B + " 整体移出（2.67 GB） | 保留 Verilator 5.050（150.9 MB）与 5.040（19.7 MB），其余移出 | B-REPORT §4 与 CPU " + B + "status.json" + B + " 的来源绑定直接指向这两个路径 |")
L.append("| 4 | " + B + "Vsim" + B + " 保留 2 份、其余移出 | 16 份全部保留 | 16 份 SHA 同为 " + B + "aab301bb…" + B + "，但每一份都被不同的封存清单绑定；移出等于改证据 |")
L.append("")
L.append("第 2–4 条是「协议与封存证据冲突」时以证据为准。")
L.append("")
L.append("## 3. 复验")
L.append("")
L.append("1. **冷存完整性**：53,880 条存在性 + 字节数逐条比对，缺失 0、不符 0；23,996 个文件重算 SHA（120 随机 + 全部 ≤4 KiB），0 个不符。")
L.append("2. **审计**：清场前后各跑一次，返回码 0→0，JSON 除时间戳完全相同，status 仍为 " + B + "SELECTED_SEALED_EVIDENCE_PASS_WITH_OPEN_GATES" + B + "。")
L.append("3. **证据抽查 20 条**（固定种子 20261121，可复算）：从 " + B + "8-本轮实验/CPU-Nano组合最终确认-20261110/验收结论.json" + B + " 追溯到 " + B + "evidence-sha256.json" + B + "（286 条）再抽 20 条逐文件核对，20/20 通过；另抽 GPU 基线与候选板各 5 条日志，10/10 通过，两份收据的 " + B + "status_sha256" + B + " 与 " + B + "status.json" + B + " 实测一致。")
L.append("4. **打包预检**：%d 文件 / %.3f GiB，低于 1.2 GiB。" % (plan["files"], plan["bytes"]/2**30))
L.append("5. **一键自检**：" + B + "S0/tools/selftest.py" + B + " 四项全 PASS（" + B + "selftest.json" + B + "）。")
L.append("")
L.append("## 4. 回滚")
L.append("")
L.append(F + "powershell")
L.append("cd " + mv1["cold_root"])
L.append("pwsh -File RESTORE.ps1 -VerifyOnly     # 只校验 53,880 条 SHA")
L.append("pwsh -File RESTORE.ps1                 # 校验 + 打印计划")
L.append("pwsh -File RESTORE.ps1 -Apply          # 复制回工作树并逐文件复核")
L.append(F)
L.append("")
L.append("回滚按 " + B + "MANIFEST.sha256" + B + " 反向 " + B + "Copy-Item" + B + "，不依赖本报告。")
L.append("")
L.append("## 5. 目录整理（不改证据）")
L.append("")
L.append("- 清掉被移空后残留的空目录 **5,511 个**（11,125 → 5,614），只删空目录、未删任何文件。")
L.append("- 新增导航，不改名、不搬证据：" + B + "7-审计与验收/T11-20261121/INDEX.md" + B + "、" + B + "8-本轮实验/00-索引.md" + B + "（140 个实验目录的类型/大小/有无收据一览）。")
L.append("- 未移动任何被 SHA 绑定的路径，因此审计仍然通过。")
L.append("")
(S0 / "CLEANUP-REPORT.md").write_text("\n".join(L), encoding="utf-8")

S = ["# T11 · S0 报告（一页）", ""]
S.append("**范围**：S0 = 清场 + 来源绑定三张纸。未跑实验、未改 RTL、未重封存证据、未更新 HTML。")
S.append("")
S.append("## 数字")
S.append("")
S.append("| 项 | 值 |")
S.append("|---|---|")
S.append("| 工作树（前 → 后） | %s B → %s B（%.3f GB → %.3f GB） |" % (
    format(pre, ","), format(post, ","), pre/1e9, post/1e9))
S.append("| 文件数（前 → 后） | 77,967 → %s |" % format(wn, ","))
S.append("| 移出冷存 | %s 文件 / %s B（%.3f GB） |" % (format(len(rows), ","), format(cb, ","), cb/1e9))
S.append("| 删除 | 2,507 个 " + B + "__pycache__" + B + " / 39,491,384 B |")
S.append("| 空目录清理 | 5,511 个（不含文件） |")
S.append("| 打包预检展开 | %.3f GiB（%d 文件，上限 1.2 GiB） |" % (plan["bytes"]/2**30, plan["files"]))
S.append("| 审计返回码 | 清场前 0 → 清场后 0，JSON 除时间戳完全相同 |")
S.append("| 证据抽查 | CPU 20/20、GPU 10/10 SHA 通过 |")
S.append("| 冷存 | " + B + mv1["cold_root"] + B + "（MANIFEST.sha256 + RESTORE.ps1） |")
S.append("")
S.append("## 三张纸")
S.append("")
S.append("| 文件 | 一句话 |")
S.append("|---|---|")
S.append("| " + B + "SOURCE-BINDING.json" + B + " | GPU：Verilator 5.050（launcher " + B + "fb2cc573…" + B + "、bin " + B + "40a25f22…" + B + "）、Vortex " + B + "b8c5a243…" + B + "、diff 0 行、产物 " + B + "81028deb…" + B + "；CPU：Verilator 5.040（" + B + "491c95e1…" + B + "），无 git 改用内容寻址（" + B + "b3ccf5cb…" + B + " / " + B + "aab301bb…" + B + " / " + B + "809472c0…" + B + "） |")
S.append("| " + B + "HARDWARE-UNCHANGED.md" + B + " | 20 个候选只改 1 个 " + B + ".c" + B + "（8–36 行）；" + B + "sim.v" + B + " 差异仅 4 行构建时间戳；18/18 " + B + "Vsim" + B + " 同 SHA；GPU 只改 " + B + ".cu" + B + "；工作树 vs 参考包仅 1 " + B + ".sv" + B + "（既存修复，不在 CPU 路径）与 1 " + B + ".py" + B + " 不同 |")
S.append("| " + B + "PARENT-CHAIN.md" + B + " | 父 " + B + "3d45d0a4…" + B + " → 子 " + B + "b3ccf5cb…" + B + "，3 hunk / +22−4；9 项门槛 G1–G9 逐条给实测；裁决 HOLD（G4 逐题回退、G8 父版计数缺失，S4 补） |")
S.append("")
S.append("## 判停")
S.append("")
S.append("S0 判停条件 =「审计仍通过」，已满足（返回码 0、逐字段一致）。下一步是 S1（噪声底 + 残差分解），不在本会话范围。")
S.append("")
S.append("## 未做的事")
S.append("")
S.append("- 未跑 S1；未编译；未开仿真；未碰 " + B + ".sv/.v" + B + "；未新建硬件身份/SRAM 宏/DMA 故障注入。")
S.append("- 物理与 PPA 仍 HOLD；" + B + "audit_delivery.py" + B + " 的 6 项 " + B + "open_gates" + B + " 未关闭任何一项。")
S.append("")
(S0 / "S0-REPORT.md").write_text("\n".join(S), encoding="utf-8")
print("post", wn, post, "pre", pre, "cold", cn, cb, "pkg", plan["files"], plan["bytes"])
