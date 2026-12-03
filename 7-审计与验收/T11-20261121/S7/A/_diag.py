
import hashlib, os, difflib
BASE = r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付"
S4 = r"D:\RouteB-work\T11-20261121-S4"
CAND = os.path.join(BASE, r"7-审计与验收\T10-20261121\A\candidate.c")
V5 = os.path.join(S4, "src", "V5_nano.c")
COMBO = os.path.join(S4, "src", "combo_nano.c")
repro_q = os.path.join(r"C:\Users\czz\AppData\Local\Temp\dsh-70ASV6\s7a_ident_owhi1txu\q0", "nano.c")
repro_a = os.path.join(r"C:\Users\czz\AppData\Local\Temp\dsh-70ASV6\s7a_ident_owhi1txu\a0", "nano.c")

def info(p):
    b = open(p, "rb").read()
    return {"bytes": len(b), "crlf": b.count(b"\r\n"), "lf": b.count(b"\n"), "tail": b[-20:].hex(), "sha": hashlib.sha256(b).hexdigest()}

for n, p in [("combo", COMBO), ("repro_from_combo_T10", repro_q), ("candidate", CAND), ("repro_from_combo_p3", repro_a), ("V5", V5)]:
    print(n, info(p))

a = open(repro_q, "rb").read().decode("utf-8", "replace").splitlines()
b = open(CAND, "rb").read().decode("utf-8", "replace").splitlines()
d = list(difflib.unified_diff(a, b, "repro", "candidate", lineterm="", n=2))
print("=== diff repro(Q0) vs candidate: %d lines ===" % len(d))
print("\n".join(d[:60]))

a2 = open(repro_a, "rb").read().decode("utf-8", "replace").splitlines()
b2 = open(V5, "rb").read().decode("utf-8", "replace").splitlines()
d2 = list(difflib.unified_diff(a2, b2, "repro", "V5", lineterm="", n=2))
print("=== diff repro(A0) vs V5: %d lines ===" % len(d2))
print("\n".join(d2[:60]))
