# -*- coding: utf-8 -*-
"""第二批冷存：重复副本 + 解压工作副本 + 链接映射表。移动前逐个算 SHA 并写入清单。"""
import csv, hashlib, json, os, shutil, time
from pathlib import Path

ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
S0 = ROOT / "7-审计与验收/T11-20261121/S0"
COLD = Path(json.loads((S0 / "move-result.json").read_text(encoding="utf-8"))["cold_root"])
trace = json.loads(Path(r"C:\Users\czz\AppData\Local\Temp\t11s0\audit-access-trace.json").read_text(encoding="utf-8"))
bound = {str(Path(p).resolve()).lower() for p in trace["opened"]}

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

rows = []
for r in json.loads((S0 / "cut-plan-v2.json").read_text(encoding="utf-8")):
    rows.append(dict(path=r["path"], category=r["category"], reason=r["reason"]))
for p in sorted((ROOT / "8-本轮实验").rglob("bios.elf.map")):
    rows.append(dict(path=p.relative_to(ROOT).as_posix(), category="BUILD_MAP",
                     reason="BIOS 链接映射表，构建副产物；bios.elf 与 *.disasm 已保留"))

moved = 0; moved_bytes = 0; failed = []; skipped = []
added = []
for r in rows:
    p = ROOT / Path(r["path"])
    if not p.exists():
        skipped.append(r["path"]); continue
    if str(p.resolve()).lower() in bound:
        failed.append(("bound", r["path"])); continue
    size = p.stat().st_size
    digest = sha(p)
    dst = COLD / Path(r["path"])
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.replace(p, dst)
    except OSError:
        try:
            shutil.move(str(p), str(dst))
        except Exception as e:  # noqa: BLE001
            failed.append((str(e), r["path"])); continue
    added.append(dict(path=r["path"], bytes=size, sha256=digest, category=r["category"], reason=r["reason"]))
    moved += 1; moved_bytes += size

with open(S0 / "COLD-MANIFEST.csv", "a", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    for a in added:
        w.writerow([a["path"], a["bytes"], a["sha256"], a["category"], a["reason"]])

all_rows = []
with open(S0 / "COLD-MANIFEST.csv", newline="", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        all_rows.append(r)
with open(COLD / "MANIFEST.sha256", "w", encoding="utf-8", newline="\n") as f:
    for r in all_rows:
        f.write("%s  %s\n" % (r["sha256"], r["path"]))

res = {"cold_root": str(COLD), "batch2_rows": len(rows), "moved": moved, "moved_bytes": moved_bytes,
       "skipped_missing": len(skipped), "failed": failed[:20],
       "manifest_rows_total": len(all_rows),
       "manifest_bytes_total": sum(int(r["bytes"]) for r in all_rows)}
(S0 / "move-result-2.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
