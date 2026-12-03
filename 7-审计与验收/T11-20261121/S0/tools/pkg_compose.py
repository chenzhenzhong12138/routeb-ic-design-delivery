# -*- coding: utf-8 -*-
import json
from collections import Counter
from pathlib import Path
d = json.loads(Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付\7-审计与验收\T11-20261121\S0\\package-plan.json").read_text(encoding="utf-8"))
sel = d["selected_files"]
top = Counter(); two = Counter()
for r in sel:
    parts = r["path"].split("/")
    top[parts[0]] += r["bytes"]
    if len(parts) > 1: two[parts[0] + "/" + parts[1]] += r["bytes"]
print("== by top-level ==")
for k, v in top.most_common():
    print(f"{v:15,d} {v/2**30:8.3f} GiB  {k}")
print("== by 2-level (top 20) ==")
for k, v in two.most_common(20):
    print(f"{v:15,d} {v/2**30:8.3f} GiB  {k}")
print("== biggest selected files ==")
for r in sorted(sel, key=lambda x: -x["bytes"])[:20]:
    print(f"{r['bytes']:15,d}  {r['path']}")
