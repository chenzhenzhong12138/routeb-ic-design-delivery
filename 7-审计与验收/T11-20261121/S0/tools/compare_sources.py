# -*- coding: utf-8 -*-
import hashlib, json
from pathlib import Path
ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
A = ROOT / "student-mini-v1-cpu-gpu/sources"
B = ROOT / "6-源码引用/原始参考包/sources"
EXT = {".v", ".sv", ".c", ".h", ".cu", ".S", ".py", ".json", ".txt"}
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def index(root):
    m = {}
    for p in root.rglob("*"):
        if p.is_file() and p.suffix in EXT:
            m[p.relative_to(root).as_posix()] = sha(p)
    return m
ia, ib = index(A), index(B)
onlyA = sorted(set(ia) - set(ib)); onlyB = sorted(set(ib) - set(ia))
both = sorted(set(ia) & set(ib))
diff = [k for k in both if ia[k] != ib[k]]
def extcount(paths):
    from collections import Counter
    c = Counter(Path(p).suffix for p in paths); return dict(c)
print("A files", len(ia), "B files", len(ib))
print("only in A", len(onlyA), extcount(onlyA))
print("only in B", len(onlyB), extcount(onlyB))
print("common", len(both), "differing", len(diff), extcount(diff))
print("--- differing ---")
for k in diff: print("  ", k)
print("--- only in A (first 30) ---")
for k in onlyA[:30]: print("  ", k)
print("--- only in B (first 30) ---")
for k in onlyB[:30]: print("  ", k)
print("--- RTL under A: gateware v/sv count ---")
rtl = [k for k in ia if k.startswith("gateware/") and Path(k).suffix in (".v", ".sv")]
print(len(rtl), "rtl files")
diffs_rtl = [k for k in diff if Path(k).suffix in (".v", ".sv")]
print("differing RTL:", diffs_rtl)
