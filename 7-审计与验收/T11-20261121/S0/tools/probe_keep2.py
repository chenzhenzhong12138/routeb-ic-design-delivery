# -*- coding: utf-8 -*-
import sys, os
from pathlib import Path
from collections import Counter
sys.path.insert(0, r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付\7-审计与验收\T11-20261121\S0\\tools")
import classify as C
ROOT = C.ROOT
protected = C.load_protected()
keep = []
for p, size in C.walk():
    rel = p.relative_to(ROOT)
    cat, act, why = C.classify(rel, size, str(p.resolve()).lower() in protected)
    if act == "keep":
        keep.append((rel, size))

def show(title, pred, limit=12):
    rows = [(r, s) for r, s in keep if pred(r)]
    tot = sum(s for _, s in rows)
    print(f"-- {title}: {len(rows)} f {tot:,d} B {tot/2**30:.3f} GiB")
    for r, s in sorted(rows, key=lambda x: -x[1])[:limit]:
        print(f"   {s:12,d}  {r.as_posix()}")

show(".so", lambda r: r.suffix.lower() == ".so")
show(".lib", lambda r: r.suffix.lower() == ".lib")
show(".gch", lambda r: r.suffix.lower() == ".gch")
show("tar.gz/zip/7z", lambda r: r.name.lower().endswith((".tar.gz", ".tgz", ".zip", ".7z")))
show("host-simulation-o3", lambda r: r.parts[:1] == ("9-GPU复现",) and r.parts[1:2] == ("host-simulation-o3",), 20)
show("rtlsim-optimization", lambda r: r.parts[:1] == ("9-GPU复现",) and r.parts[1:2] == ("rtlsim-optimization",), 12)
show("8-本轮实验/GPU压缩物理视图复核", lambda r: r.parts[:2] == ("8-本轮实验", "GPU压缩物理视图复核-20261108"), 10)
show("vortex-toolchain-prebuilt", lambda r: r.parts[1:2] == ("vortex-toolchain-prebuilt",), 6)
