# -*- coding: utf-8 -*-
import json, hashlib
from pathlib import Path
ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
trace = json.loads(Path(r"C:\Users\czz\AppData\Local\Temp\t11s0\audit-access-trace.json").read_text(encoding="utf-8"))
bound = {str(Path(p).resolve()).lower() for p in trace["opened"]}
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
vsims = [p for p in ROOT.rglob("*") if p.is_file() and p.name.lower() in ("vsim", "vsim.exe")]
print("count", len(vsims))
tot_bound = 0
for p in vsims:
    b = str(p.resolve()).lower() in bound
    tot_bound += b
    print(("BOUND " if b else "free  "), f"{p.stat().st_size:12,d}", sha(p)[:12], p.relative_to(ROOT).as_posix())
print("bound", tot_bound)
