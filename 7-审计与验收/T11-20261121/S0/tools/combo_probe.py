# -*- coding: utf-8 -*-
import hashlib
from pathlib import Path
from collections import defaultdict
ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
EXP = ROOT / "8-本轮实验"
dirs = sorted(EXP.glob("nano-fixedrom-frozen-combo-*"))
print("combos:", len(dirs))
d0 = dirs[0]
print("== composition of", d0.name, "==")
for p in sorted(d0.rglob("*")):
    if p.is_file():
        print(f"{p.stat().st_size:12,d}  {p.relative_to(d0).as_posix()}")
print("== per-combo totals ==")
for d in dirs:
    t = sum(p.stat().st_size for p in d.rglob("*") if p.is_file())
    print(f"{t:12,d}  {d.name}")
