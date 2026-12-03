# -*- coding: utf-8 -*-
import hashlib, difflib
from pathlib import Path
ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
A = ROOT / "student-mini-v1-cpu-gpu/sources/scripts/run_student_mini_cpu.py"
B = ROOT / "6-源码引用/原始参考包/sources/scripts/run_student_mini_cpu.py"
print("A", sha(A), A.stat().st_size)
print("B", sha(B), B.stat().st_size)
a = A.read_text(encoding="utf-8").splitlines(); b = B.read_text(encoding="utf-8").splitlines()
d = [l for l in difflib.unified_diff(b, a, lineterm="", n=0) if l.startswith(("+", "-")) and not l.startswith(("+++", "---"))]
print("changed lines", len(d), "add", sum(1 for x in d if x[0]=='+'), "del", sum(1 for x in d if x[0]=='-'))
print("\n".join(d[:12]))
