# -*- coding: utf-8 -*-
"""清场后复验：冷存完整性 + 20 条证据 SHA 追溯。"""
import csv, hashlib, json, random, sys
from pathlib import Path

ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
S0 = ROOT / "7-审计与验收/T11-20261121/S0"
COLD = Path(json.loads((S0 / "move-result.json").read_text(encoding="utf-8"))["cold_root"])

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

rows = []
with open(S0 / "COLD-MANIFEST.csv", newline="", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        rows.append(r)

# 1) 冷存侧完整性
present = missing = 0; cold_bytes = 0; leftover = 0
for r in rows:
    src = ROOT / Path(r["path"]); dst = COLD / Path(r["path"])
    if dst.exists():
        present += 1; cold_bytes += dst.stat().st_size
    else:
        missing += 1
    if src.exists():
        leftover += 1

# 2) 抽样复核 SHA（120 个随机 + 全部 <=4 KiB 的小文件）
rnd = random.Random(20261121)
sample = rnd.sample(rows, 120)
small = [r for r in rows if int(r["bytes"]) <= 4096]
check_set = {r["path"]: r for r in sample + small}
sha_bad = []
for r in check_set.values():
    p = COLD / Path(r["path"])
    if not p.exists() or sha(p) != r["sha256"]:
        sha_bad.append(r["path"])

def evidence_chain():
    out = []
    # CPU 组合收据：验收结论.json -> evidence-sha256.json -> 20 条随机证据
    cpu = ROOT / "8-本轮实验/CPU-Nano组合最终确认-20261110"
    receipt = json.loads((cpu / "验收结论.json").read_text(encoding="utf-8-sig"))
    bind = json.loads((cpu / "evidence-sha256.json").read_text(encoding="utf-8-sig"))
    keys = sorted(bind)
    picked = random.Random(20261121).sample(keys, 20)
    for k in picked:
        p = ROOT / Path(k)
        ok = p.exists() and sha(p) == bind[k]
        out.append({"chain": "CPU组合验收结论 -> evidence-sha256.json", "path": k,
                    "expected": bind[k], "exists": p.exists(), "ok": ok})
    out_meta = {"receipt_status": receipt["status"], "manifest_entries": len(bind),
                "receipt_bound_files": 20, "all_manifest_entries_intact":
                all((ROOT / Path(k)).exists() and sha(ROOT / Path(k)) == v for k, v in bind.items())}
    # GPU 基线与候选板：验收结论.json -> status.json(sha) -> 抽 5 条日志
    gpu = []
    for rel in ("8-本轮实验/GPU同硬件全1000-20261108", "8-本轮实验/GPU完整候选板-20261109"):
        folder = ROOT / rel
        rec = json.loads((folder / "验收结论.json").read_text(encoding="utf-8-sig"))
        st_path = folder / "status.json"
        st = json.loads(st_path.read_text(encoding="utf-8-sig"))
        st_ok = sha(st_path) == rec.get("status_sha256")
        logs = random.Random(20261121).sample(st["records"], 5)
        man = json.loads((folder / "evidence-sha256.json").read_text(encoding="utf-8-sig"))
        for row in logs:
            name = "%04d.log" % row["ordinal"]
            p = folder / name
            exp = man.get(name)
            gpu.append({"chain": rel + " -> status.json -> 日志", "path": (Path(rel) / name).as_posix(),
                        "expected": exp, "exists": p.exists(), "ok": p.exists() and exp is not None and sha(p) == exp})
        out_meta[rel] = {"receipt_status": rec["status"], "status_sha256_matches": st_ok,
                         "records": len(st["records"]), "sampled_logs": 5}
    return out, out_meta, gpu

ev, ev_meta, gpu_ev = evidence_chain()

res = {
    "cold_root": str(COLD),
    "manifest_rows": len(rows),
    "manifest_bytes": sum(int(r["bytes"]) for r in rows),
    "cold_present": present, "cold_missing": missing, "cold_bytes": cold_bytes,
    "still_in_workspace": leftover,
    "sha_sampled": len(check_set), "sha_bad": sha_bad,
    "evidence": {"cpu_meta": ev_meta, "cpu_rows": ev, "gpu_meta": {k: v for k, v in ev_meta.items() if k.startswith("8-")} if False else {}, "gpu_rows": gpu_ev},
}
res["evidence_cpu_pass"] = all(r["ok"] for r in ev)
res["evidence_gpu_pass"] = all(r["ok"] for r in gpu_ev)
(S0 / "verify-result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: v for k, v in res.items() if k != "evidence"}, ensure_ascii=False, indent=1))
print("CPU evidence 20/20:", res["evidence_cpu_pass"], "GPU logs:", len(gpu_ev), "pass:", res["evidence_gpu_pass"])
