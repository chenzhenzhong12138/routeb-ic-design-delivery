# -*- coding: utf-8 -*-
import sys, os
from pathlib import Path
from collections import Counter
sys.path.insert(0, r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付\7-审计与验收\T11-20261121\S0\\tools")
import classify as C
ROOT = C.ROOT
protected = C.load_protected()
top = Counter(); ext = Counter(); bydir = Counter()
rows = []
for p, size in C.walk():
    rel = p.relative_to(ROOT)
    cat, act, why = C.classify(rel, size, str(p.resolve()).lower() in protected)
    if act != "keep":
        continue
    rows.append((rel, size))
    top[rel.parts[0]] += size
    ext[(rel.suffix.lower() or "<none>")] += size
    if len(rel.parts) > 2:
        bydir["/".join(rel.parts[:2])] += size
print("== KEEP by top-level ==")
for k, v in top.most_common():
    print(f"{v:15,d} {v/2**30:8.3f} GiB  {k}")
print("== KEEP by extension ==")
for k, v in ext.most_common(18):
    print(f"{v:15,d} {v/2**30:8.3f} GiB  {k}")
print("== KEEP by 2-level dir (top 25) ==")
for k, v in bydir.most_common(25):
    print(f"{v:15,d} {v/2**30:8.3f} GiB  {k}")
print("== biggest keep files ==")
for rel, size in sorted(rows, key=lambda r: -r[1])[:30]:
    print(f"{size:15,d}  {rel.as_posix()}")
