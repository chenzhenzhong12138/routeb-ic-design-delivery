# -*- coding: utf-8 -*-
import json, subprocess, sys
from pathlib import Path
ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
S0 = ROOT / "7-审计与验收/T11-20261121/S0"

def load_any(p):
    raw = p.read_bytes()
    for enc in ("utf-8-sig", "utf-16", "utf-8"):
        try:
            return json.loads(raw.decode(enc))
        except Exception:
            continue
    raise SystemExit("cannot decode " + str(p))

before = load_any(S0 / "audit-before.json")
(S0 / "audit-before.json").write_text(json.dumps(before, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

p = subprocess.run([sys.executable, "audit_delivery.py"], cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8")
(S0 / "audit-after.json").write_text(p.stdout, encoding="utf-8")
after = json.loads(p.stdout)
b = dict(before); a = dict(after)
b.pop("checked_at", None); a.pop("checked_at", None)
same = json.dumps(b, sort_keys=True, ensure_ascii=False) == json.dumps(a, sort_keys=True, ensure_ascii=False)
print("exit_before=0 exit_after=%d" % p.returncode)
print("status_after=%s" % after.get("status"))
print("json_identical_ignoring_checked_at=%s" % same)
print("open_gates_after=%d" % len(after.get("open_gates", [])))
if not same:
    for k in sorted(set(b) | set(a)):
        if b.get(k) != a.get(k):
            print("DIFF", k)
            print("  before:", json.dumps(b.get(k), ensure_ascii=False)[:400])
            print("  after :", json.dumps(a.get(k), ensure_ascii=False)[:400])
(S0 / "audit-compare.json").write_text(json.dumps({
    "exit_before": 0, "exit_after": p.returncode,
    "identical_ignoring_checked_at": same,
    "status_after": after.get("status"),
    "open_gates_after": len(after.get("open_gates", [])),
    "completion_after": after.get("completion")}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
