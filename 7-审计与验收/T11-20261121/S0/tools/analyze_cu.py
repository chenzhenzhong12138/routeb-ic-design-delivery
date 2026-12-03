# -*- coding: utf-8 -*-
import hashlib, difflib
from pathlib import Path
ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
B = ROOT / "7-审计与验收/T9-20261120/B"
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def lines(p): return p.read_text(encoding="utf-8", errors="replace").splitlines()
base_cu = B / "native_nano_base_00.cu"
print("base .cu", sha(base_cu), len(lines(base_cu)))
for n in ("00", "03", "09"):
    p = B / f"native_nano_instr_{n}.cu"
    a, b = lines(base_cu), lines(p)
    d = [l for l in difflib.unified_diff(a, b, lineterm="", n=0) if l.startswith(("+", "-")) and not l.startswith(("+++", "---"))]
    print(f"instr_{n}", sha(p), "difflines", len(d), "+", sum(1 for x in d if x[0]=="+"), "-", sum(1 for x in d if x[0]=="-"))
print("--- sample instr_00 diff ---")
a, b = lines(base_cu), lines(B / "native_nano_instr_00.cu")
print("\n".join(list(difflib.unified_diff(a, b, lineterm="", n=0))[:40]))
vs = ROOT / "8-本轮实验/nano-fixedrom-final-stride_rne15-1794285560216420872/soc/gateware/obj_dir/Vsim"
print("Vsim sha", sha(vs), vs.stat().st_size)
