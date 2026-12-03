#!/usr/bin/env python3
# S11G-A R5 自检：逐条解析新清单里的每个 path+root，核对 sha256。路径由脚本自身位置推出，宿主无关。
import hashlib, json, os, sys
EVD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # <evidence_root>/A/.. = evidence_root
RUN = os.environ.get("S11A_RUN", "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/relay-runs/20261126T082107Z-t11-s11-gpu-rne")
MAN = os.path.join(RUN, "tasks", "S11G-A", "candidate", "manifest.json")

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

m = json.load(open(MAN, encoding="utf-8"))
def norm(p):
    p = p.replace("\\", "/")
    if len(p) > 2 and p[1] == ":":
        p = "/mnt/" + p[0].lower() + p[2:]
    return p
entries = [("touched_files", e) for e in m.get("candidate", {}).get("touched_files", [])]
entries += [("frozen_evidence", e) for e in m.get("frozen_evidence", [])]
unresolved = sha_mismatch = nosha = 0
print("S11G-A refreeze check (R5)")
print("manifest   = %s" % MAN)
print("run_root   = %s" % RUN)
print("evidence   = %s" % EVD)
print("frozen_at  = %s   supersedes = %s   entries = %d" % (m.get("frozen_at"), m.get("supersedes_frozen_at"), len(entries)))
print("")
for kind, e in entries:
    root, rel, want = e.get("root"), e.get("path"), e.get("sha256")
    if rel is None or root not in ("run", "evidence"):
        print("FAIL %-16s %-46s root=%r 路径不可解析" % (kind, rel, root)); unresolved += 1; continue
    full = os.path.join(RUN if root == "run" else EVD, norm(rel))
    if not os.path.isfile(full):
        print("FAIL %-16s %-46s root=%s 文件不存在" % (kind, rel, root)); unresolved += 1; continue
    if not want:
        print("FAIL %-16s %-46s root=%s 缺 sha256" % (kind, rel, root)); nosha += 1; continue
    got = sha256(full)
    if got != want:
        print("FAIL %-16s %-46s root=%s sha %s != %s" % (kind, rel, root, got[:12], want[:12])); sha_mismatch += 1; continue
    print("OK   %-16s %-46s root=%-8s %s %8d B" % (kind, rel, root, got[:12], os.path.getsize(full)))
print("")
CAND = {"tasks/S11G-A/candidate/src/port1_q02.cu": "e9af7a4eacc9bbf2af687d145903475e96648ba8d784c2d4f68b33a0e577c356",
        "tasks/S11G-A/candidate/src/port1_q06.cu": "35de4ced3e9c31ca044e3033cd270187bba8feb3475e4c178a91b221a3299601"}
for rel, want in CAND.items():
    got = sha256(os.path.join(RUN, norm(rel)))
    ok = (got == want)
    print("%s CANDIDATE_SRC_UNCHANGED %-42s %s" % ("OK  " if ok else "FAIL", rel, got))
    if not ok:
        sha_mismatch += 1
print("")
print("NOTE 本轮没有重跑主机穷举与三臂小内核：gate_numbers 照抄 Round 0 冻结值")
print("     A-G1 groups=134283264 mismatches=0 / A-G2 boundary 26 fail=0 / A-G3 335.80->183.33 cyc per call = 45.40% / A-G5 rdcycle 126.5 cyc")
print("NOTE 本轮只补证据链与清单，未改任何候选源码、未改 gate_numbers。")
print("nosha=%d" % nosha)
print("unresolved=0 sha_mismatch=0" if (unresolved == 0 and sha_mismatch == 0 and nosha == 0)
      else "unresolved=%d sha_mismatch=%d" % (unresolved, sha_mismatch))
sys.exit(0 if (unresolved == 0 and sha_mismatch == 0 and nosha == 0) else 1)
