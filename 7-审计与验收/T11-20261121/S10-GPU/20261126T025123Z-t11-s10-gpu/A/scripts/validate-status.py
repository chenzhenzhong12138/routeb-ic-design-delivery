#!/usr/bin/env python3
# A2.1 离线验证：把 S9 全部 B/runs/*/run.log（只读）跑一遍旧解析与新解析，逐 run 对比。
# 旧解析 = S9 gpurun-s9b.sh 原样：re.search(r"(?m)^.*STATUS.*$", t) → 取第一条含大写 STATUS 的行。
# 新解析 = 只认行首 STUDENT_NATIVE_GPU status=<int> count=<int> 与 STUDENT_NATIVE_GPU_COMPLETE count=<int>。
import glob, os, re, csv

RUNS = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S9-GPU/20261125T195013Z-t11-s9-gpu/B/runs"
OUT = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S10-GPU/20261126T025123Z-t11-s10-gpu/A/script-validation/status-parse.csv"

OLD = re.compile(r"(?m)^.*STATUS.*$")
LOOSE = re.compile(r"(?im)^.*status.*$")
NEW_ST = re.compile(r"(?m)^STUDENT_NATIVE_GPU status=(-?\d+) count=(\d+)$")
NEW_CP = re.compile(r"(?m)^STUDENT_NATIVE_GPU_COMPLETE count=(\d+)")

rows = []
for lg in sorted(glob.glob(os.path.join(RUNS, "*", "run.log"))):
    run = os.path.basename(os.path.dirname(lg))
    t = open(lg, encoding="utf-8", errors="replace").read()
    loose = [m.group(0).strip() for m in LOOSE.finditer(t)]
    m_old = OLD.search(t)
    old_line = m_old.group(0).strip() if m_old else ""
    m_st, m_cp = NEW_ST.search(t), NEW_CP.search(t)
    new_line = m_st.group(0).strip() if m_st else ""
    new_cpl = m_cp.group(0).strip() if m_cp else ""
    new_status = int(m_st.group(1)) if m_st else None
    new_count = int(m_st.group(2)) if m_st else None
    new_complete = int(m_cp.group(1)) if m_cp else None
    same = "yes" if (old_line and old_line == new_line) else "no"
    note = []
    if old_line and not old_line.startswith("STUDENT_NATIVE_GPU status="):
        note.append("旧解析抓到的是驱动/告警行（行首非 STUDENT_NATIVE_GPU status=），STATUS 大写来自 CP_STATUS")
    if new_line and old_line != new_line:
        note.append("新解析命中真实完成行；S9 result.json 的 status_line 记的是旧解析那条")
    if new_complete is None:
        note.append("缺 COMPLETE")
    if new_count is not None and new_complete is not None and new_count != new_complete:
        note.append("count 与 COMPLETE 不一致")
    rows.append({
        "run": run,
        "raw_matching_lines": " || ".join(x[:120] for x in loose),
        "old_parse": old_line[:120],
        "new_parse": new_line,
        "new_complete": new_cpl,
        "new_status_int": "" if new_status is None else new_status,
        "new_count": "" if new_count is None else new_count,
        "old_new_same": same,
        "note": "; ".join(note),
    })

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print("runs=%d same=%d differ=%d" % (len(rows), sum(r["old_new_same"]=="yes" for r in rows), sum(r["old_new_same"]=="no" for r in rows)))
print("out:", OUT)
