# -*- coding: utf-8 -*-
import difflib
from pathlib import Path
ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
BASE = ROOT / "8-本轮实验/nano-fixedrom-baseline-1794284177187099883/student_mini_native_nano.c"
CAND = ROOT / "8-本轮实验/nano-fixedrom-final-stride_rne15-1794285560216420872/student_mini_native_nano.c"
a = BASE.read_text(encoding="utf-8").splitlines()
b = CAND.read_text(encoding="utf-8").splitlines()
print("base lines", len(a), "cand lines", len(b))
d = list(difflib.unified_diff(a, b, fromfile="baseline/student_mini_native_nano.c", tofile="stride_rne15/student_mini_native_nano.c", lineterm="", n=3))
print("\n".join(d))
add = sum(1 for l in d if l.startswith("+") and not l.startswith("+++"))
rem = sum(1 for l in d if l.startswith("-") and not l.startswith("---"))
print("ADD", add, "DEL", rem, "HUNKS", sum(1 for l in d if l.startswith("@@")))
