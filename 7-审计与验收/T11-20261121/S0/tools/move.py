# -*- coding: utf-8 -*-
"""T11 S0 执行清场：按 COLD-MANIFEST.csv 移动到冷存目录（只移动，不删除）。"""
import csv, json, os, shutil, sys, time
from pathlib import Path

ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
S0 = ROOT / "7-审计与验收/T11-20261121/S0"
MANIFEST = S0 / "COLD-MANIFEST.csv"
STAMP = time.strftime("%Y%m%dT%H%MZ", time.gmtime())
COLD = Path(r"D:\RouteB-cold") / ("T11-" + STAMP)

rows = []
with open(MANIFEST, newline="", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        rows.append(r)

COLD.mkdir(parents=True, exist_ok=False)
moved = missing = mismatch = failed = 0
moved_bytes = 0
errors = []
t0 = time.time()
for i, r in enumerate(rows, 1):
    rel = r["path"]; want = int(r["bytes"]); digest = r["sha256"]
    src = ROOT / Path(rel)
    if not src.exists():
        missing += 1; errors.append(("missing", rel)); continue
    if src.stat().st_size != want:
        mismatch += 1; errors.append(("size", rel)); continue
    dst = COLD / Path(rel)
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.replace(src, dst)
    except OSError:
        try:
            shutil.move(str(src), str(dst))
        except Exception as e:  # noqa: BLE001
            failed += 1; errors.append(("fail", rel, str(e))); continue
    moved += 1; moved_bytes += want
    if i % 10000 == 0:
        print("  %d/%d moved, %.1f GiB, %.0fs" % (i, len(rows), moved_bytes/2**30, time.time()-t0), file=sys.stderr, flush=True)

# MANIFEST.sha256（sha256sum 兼容格式，路径用 / 分隔的相对路径）
with open(COLD / "MANIFEST.sha256", "w", encoding="utf-8", newline="\n") as f:
    for r in rows:
        if (COLD / Path(r["path"])).exists():
            f.write("%s  %s\n" % (r["sha256"], r["path"]))

summary = {"cold_root": str(COLD), "rows": len(rows), "moved": moved, "moved_bytes": moved_bytes,
           "missing": missing, "size_mismatch": mismatch, "failed": failed,
           "seconds": round(time.time() - t0, 1), "errors": errors[:50]}
(S0 / "move-result.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=1))
