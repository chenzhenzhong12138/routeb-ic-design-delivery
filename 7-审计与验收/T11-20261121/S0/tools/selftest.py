# -*- coding: utf-8 -*-
"""T11 S0 一键自检：审计 + 冷存 + 打包体积 + 证据 SHA 追溯。全 PASS 才返回 0。"""
import csv, hashlib, json, random, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
S0 = ROOT / "7-审计与验收/T11-20261121/S0"
LIMIT = 1200 * 1024 * 1024  # 1.2 GiB

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def load_any(p):
    raw = Path(p).read_bytes()
    for enc in ("utf-8-sig", "utf-16", "utf-8"):
        try:
            return json.loads(raw.decode(enc))
        except Exception:
            continue
    raise RuntimeError("cannot decode " + str(p))

results = []

# 1) 审计
p = subprocess.run([sys.executable, "audit_delivery.py"], cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8")
ok = p.returncode == 0 and '"SELECTED_SEALED_EVIDENCE_PASS_WITH_OPEN_GATES"' in p.stdout
results.append(("审计 audit_delivery.py", ok, "exit=%d status=%s" % (p.returncode, "PASS_WITH_OPEN_GATES" if ok else "FAIL")))

# 2) 冷存
manifest = S0 / "COLD-MANIFEST.csv"
cold_root = Path(load_any(S0 / "move-result.json")["cold_root"])
rows = list(csv.DictReader(open(manifest, newline="", encoding="utf-8-sig")))
present = missing = badsize = 0
for r in rows:
    f = cold_root / Path(r["path"])
    if not f.exists():
        missing += 1; continue
    present += 1
    if f.stat().st_size != int(r["bytes"]):
        badsize += 1
rnd = random.Random(20261121)
sample = rnd.sample(rows, 200)
badsha = [r["path"] for r in sample if sha(cold_root / Path(r["path"])) != r["sha256"]]
ok = missing == 0 and badsize == 0 and not badsha
results.append(("冷存 MANIFEST 完整性", ok,
                "%d 条：缺失 %d / 大小不符 %d / 抽样 200 SHA 错 %d" % (len(rows), missing, badsize, len(badsha))))

# 3) 打包体积
plan = S0 / "selftest-package-plan.json"
if True:
    q = subprocess.run([sys.executable, "package_delivery.py", "--plan-output", str(plan)],
                       cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8")
    if q.returncode == 0 and plan.exists():
        s = load_any(plan)["summary"]
        ok = s["bytes"] <= LIMIT
        detail = "%d 文件 / %.3f GiB（上限 1.2 GiB）" % (s["files"], s["bytes"] / 2**30)
    else:
        ok = False; detail = "打包计划生成失败 exit=%d" % q.returncode
results.append(("打包预检展开体积", ok, detail))

# 4) 证据 SHA 追溯
ev_ok = True; ev_detail = []
cpu = ROOT / "8-本轮实验/CPU-Nano组合最终确认-20261110"
rec = load_any(cpu / "验收结论.json")
bind = load_any(cpu / "evidence-sha256.json")
picked = random.Random(20261121).sample(sorted(bind), 20)
bad = [k for k in picked if not (ROOT / Path(k)).exists() or sha(ROOT / Path(k)) != bind[k]]
ev_ok = ev_ok and not bad
ev_detail.append("CPU 20/%d 通过" % (20 - len(bad)))
for rel in ("8-本轮实验/GPU同硬件全1000-20261108", "8-本轮实验/GPU完整候选板-20261109"):
    folder = ROOT / rel
    r2 = load_any(folder / "验收结论.json")
    st_ok = sha(folder / "status.json") == r2.get("status_sha256")
    ev_ok = ev_ok and st_ok
    ev_detail.append("%s status_sha256 %s" % (rel.split("/")[-1], "OK" if st_ok else "MISMATCH"))
results.append(("证据 SHA 追溯", ev_ok, "；".join(ev_detail)))

print("T11 S0 自检")
print("-" * 78)
for name, ok, detail in results:
    print("%-4s %-24s %s" % ("PASS" if ok else "FAIL", name, detail))
print("-" * 78)
print("总判定：" + ("PASS" if all(r[1] for r in results) else "FAIL"))
(S0 / "selftest.json").write_text(json.dumps(
    [{"check": n, "pass": o, "detail": d} for n, o, d in results], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
raise SystemExit(0 if all(r[1] for r in results) else 1)
