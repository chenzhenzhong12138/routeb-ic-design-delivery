# -*- coding: utf-8 -*-
"""T11 S0 只读盘点：生成 COLD-MANIFEST.csv 与试运行三份清单（不移动、不删除）。"""
import sys, os, csv, hashlib, time, json
from pathlib import Path
from collections import Counter
sys.path.insert(0, str(Path(__file__).parent))
import classify as C

ROOT = C.ROOT
S0 = Path(__file__).resolve().parent.parent
OUT = S0 / "dryrun"
OUT.mkdir(exist_ok=True)
BT = chr(96)

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(8 << 20), b""):
            h.update(b)
    return h.hexdigest()

protected = C.load_protected()
rows = []
for p, size in C.walk():
    rel = p.relative_to(ROOT).as_posix()
    cat, act, why = C.classify(p.relative_to(ROOT), str(p.resolve()).lower() in protected)
    rows.append(dict(path=rel, bytes=size, category=cat, action=act, reason=why))

moves = [r for r in rows if r["action"] == "move"]
keeps = [r for r in rows if r["action"] == "keep"]
dels = [r for r in rows if r["action"] == "delete"]

cache = {}
man = S0 / "COLD-MANIFEST.csv"
if man.exists():
    with open(man, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            cache[row["path"]] = (int(row["bytes"]), row["sha256"])

t0 = time.time(); done = 0; mark = 0; reused = 0
for r in moves:
    hit = cache.get(r["path"])
    if hit and hit[0] == r["bytes"]:
        r["sha256"] = hit[1]; reused += 1; continue
    r["sha256"] = sha256(ROOT / r["path"])
    done += r["bytes"]
    if done // (2 << 30) > mark:
        mark = done // (2 << 30)
        print("  hashed %.1f GiB (%.0fs)" % (done/2**30, time.time()-t0), file=sys.stderr, flush=True)

with open(S0 / "COLD-MANIFEST.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["path", "bytes", "sha256", "category", "reason"])
    for r in moves:
        w.writerow([r["path"], r["bytes"], r["sha256"], r["category"], r["reason"]])

with open(OUT / "MOVE-list.txt", "w", encoding="utf-8") as f:
    for r in moves: f.write("%13d  %s  %s\n" % (r["bytes"], r["sha256"], r["path"]))
with open(OUT / "KEEP-list.txt", "w", encoding="utf-8") as f:
    for r in keeps: f.write("%13d  %-14s %s\n" % (r["bytes"], r["category"], r["path"]))
with open(OUT / "DELETE-list.txt", "w", encoding="utf-8") as f:
    for r in dels: f.write("%13d  %s\n" % (r["bytes"], r["path"]))

cat_m = Counter(); cat_b = Counter(); seen = {}
for r in moves:
    cat_m[r["category"]] += 1; cat_b[r["category"]] += r["bytes"]; seen.setdefault(r["category"], r["reason"])
cat_mk = Counter(); cat_bk = Counter()
for r in keeps:
    cat_mk[r["category"]] += 1; cat_bk[r["category"]] += r["bytes"]

nm = len(moves); bm = sum(r["bytes"] for r in moves)
nk = len(keeps); bk = sum(r["bytes"] for r in keeps)
nd = len(dels); bd = sum(r["bytes"] for r in dels)
total = bm + bk + bd

L = []
L.append("# T11 S0 清场 · 试运行清单（未执行）\n")
L.append("- 盘点时间：%s" % time.strftime("%Y-%m-%dT%H:%M:%S%z"))
L.append("- 工作树：%s%s%s" % (BT, ROOT, BT))
L.append("- 冷存目标：%s%s\\T11-<UTC>%s（保留原相对路径）" % (BT, C.COLD, BT))
L.append("- 审计保护集：%d 个文件（audit_delivery.py 运行期实际打开并校验）\n" % len(protected))
L.append("## 总量（1 GB = 10^9 B；括号口径 GiB = 2^30 B）\n")
L.append("| 动作 | 文件数 | 字节 | GB | GiB |")
L.append("|---|---:|---:|---:|---:|")
for name, n, b in (("将移动", nm, bm), ("将保留", nk, bk), ("将删除", nd, bd), ("合计", nm+nk+nd, total)):
    L.append("| %s | %s | %s | %.3f | %.3f |" % (name, format(n, ","), format(b, ","), b/1e9, b/2**30))
L.append("")
L.append("**清场后工作树 = 将保留 %s B = %.3f GB = %.3f GiB**（目标 ≤3.5 GB）\n" % (format(bk, ","), bk/1e9, bk/2**30))
L.append("## 将移动（按类别）\n")
L.append("| 类别 | 文件数 | 字节 | GiB | 理由 |")
L.append("|---|---:|---:|---:|---|")
for cat, b in cat_b.most_common():
    L.append("| %s | %s | %s | %.3f | %s |" % (cat, format(cat_m[cat], ","), format(b, ","), b/2**30, seen[cat]))
L.append("")
L.append("## 将保留（按类别）\n")
L.append("| 类别 | 文件数 | 字节 | GiB |")
L.append("|---|---:|---:|---:|")
for cat, b in cat_bk.most_common():
    L.append("| %s | %s | %s | %.3f |" % (cat, format(cat_mk[cat], ","), format(b, ","), b/2**30))
L.append("")
L.append("## 将删除\n")
L.append("- %s__pycache__%s：%s 个文件 / %s B（%.1f MB）。协议允许的唯一删除项，其余一律只移动。" % (BT, BT, format(nd, ","), format(bd, ","), bd/1e6))
L.append("")
L.append("## 保留侧大头（前 15）\n")
L.append("| 路径 | 字节 |")
L.append("|---|---:|")
for r in sorted(keeps, key=lambda x: -x["bytes"])[:15]:
    L.append("| %s%s%s | %s |" % (BT, r["path"], BT, format(r["bytes"], ",")))
L.append("")
(OUT / "DRYRUN.md").write_text("\n".join(L), encoding="utf-8")
print("\n".join(L))
print("\nHASHED %s B in %.0fs (reused %d cached SHA)" % (format(bm, ","), time.time()-t0, reused), file=sys.stderr)
