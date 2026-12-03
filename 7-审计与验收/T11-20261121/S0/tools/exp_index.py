# -*- coding: utf-8 -*-
"""生成 8-本轮实验/00-索引.md：不移动、不改名，只做导航。"""
import json
from pathlib import Path
ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
EXP = ROOT / "8-本轮实验"
B = chr(96)

def load(p):
    try:
        raw = p.read_bytes()
    except OSError:
        return None
    for enc in ("utf-8-sig", "utf-16", "utf-8"):
        try:
            return json.loads(raw.decode(enc))
        except Exception:
            continue
    return None

def kind(n):
    if n.startswith("GPU") or "gpu" in n.lower() or "DMA" in n or "SRAM" in n or "物理" in n or "FF" in n:
        return "GPU/物理"
    if n.startswith("nano") or "Nano" in n or "CPU-Nano" in n:
        return "CPU/Nano"
    if any(k in n for k in ("OpenSTA", "Verilator", "工具", "环境")):
        return "工具链"
    return "历史/其他"

rows = []
for d in sorted([p for p in EXP.iterdir() if p.is_dir()]):
    files = [p for p in d.rglob("*") if p.is_file()]
    size = sum(p.stat().st_size for p in files)
    rec = (d / "验收结论.json").exists()
    state = ""
    st = d / "status.json"
    if st.exists():
        j = load(st)
        if isinstance(j, dict):
            state = str(j.get("status") or j.get("experiment") or "")
    seal = ""
    if rec:
        j = load(d / "验收结论.json")
        if isinstance(j, dict):
            seal = str(j.get("status") or "")
    rows.append(dict(name=d.name, kind=kind(d.name), files=len(files), bytes=size,
                     receipt=rec, state=state[:60], seal=seal[:60]))

L = []
L.append("# 8-本轮实验 · 目录索引（自动生成，只读）")
L.append("")
L.append("> 目的：不打开每个目录也能知道「这是什么、有没有收据、多大」。")
L.append("> 生成脚本：" + B + "7-审计与验收/T11-20261121/S0/tools/exp_index.py" + B + "；本文件不参与任何判据。")
L.append("")
L.append("| 目录 | 类型 | 文件 | 大小 | 收据 | 状态 |")
L.append("|---|---|---:|---:|:--:|---|")
for r in sorted(rows, key=lambda x: (-x["receipt"], -x["bytes"])):
    L.append("| " + B + r["name"] + B + " | " + r["kind"] + " | %d | %.1f MB | %s | %s |" % (
        r["files"], r["bytes"] / 2**20, "Y" if r["receipt"] else "-", (r["seal"] or r["state"] or "")))
tot = sum(r["bytes"] for r in rows)
L.append("")
L.append("合计：%d 个目录、%d 个文件、%.2f MB（%.2f GB）。" % (len(rows), sum(r["files"] for r in rows), tot/2**20, tot/1e9))
L.append("")
L.append("## 怎么挑目录看")
L.append("")
L.append("1. **先看有收据的（收据列 = Y）**：这些是独立封存过的结论，" + B + "验收结论.json" + B + " 里有 status 与 SHA 绑定。")
L.append("2. **CPU 主线**：" + B + "nano-fixedrom-*" + B + "（baseline / stride / rne15 / stride_rne15 / frozen-combo-0…11）。")
L.append("3. **GPU 主线**：" + B + "GPU同硬件全1000-*" + B + "、" + B + "GPU完整候选板-*" + B + "。")
L.append("4. **物理/PPA**：" + B + "GPU生成规则物理恢复-*" + B + "、" + B + "GPU新FF*" + B + "、" + B + "GPU公开SRAM*" + B + "—— 结论一律 HOLD，属代价测量。")
L.append("")
(EXP / "00-索引.md").write_text("\n".join(L), encoding="utf-8")
print("\n".join([x for x in L if x.startswith("|")][:12]))
print("total dirs", len(rows), "bytes", tot)
