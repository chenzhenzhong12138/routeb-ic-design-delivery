
import hashlib, json, os, shutil, subprocess, tempfile

GIT = r"D:\downlaod\Git\cmd\git.exe"
GITCFG = ["-c", "core.autocrlf=false", "-c", "core.eol=lf", "-c", "core.safecrlf=false"]
BASE = r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付"
S4 = r"D:\RouteB-work\T11-20261121-S4"
OUT = os.path.join(BASE, r"7-审计与验收\T11-20261121\S7\A")
COMBO = os.path.join(S4, "src", "combo_nano.c")
V5 = os.path.join(S4, "src", "V5_nano.c")
CAND = os.path.join(BASE, r"7-审计与验收\T10-20261121\A\candidate.c")
P_T10 = os.path.join(BASE, r"7-审计与验收\T10-20261121\A\parent-to-candidate.patch")
P_P3 = os.path.join(BASE, r"7-审计与验收\T11-20261121\S3\A\r1\p3-v3.patch")
VSIM = os.path.join(S4, "preflight", "Vsim")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def rd(p):
    return open(p, "rb").read()

def norm_patch(text):
    lines = text.splitlines(keepends=True)
    start = next(i for i, l in enumerate(lines) if l.startswith("@@ "))
    return "--- a/nano.c\n+++ b/nano.c\n" + "".join(lines[start:])

def git_apply(cwd, patch, reverse=False):
    args = [GIT] + GITCFG + ["apply", "-p1", "--whitespace=nowarn"]
    if reverse:
        args.append("-R")
    args.append(patch)
    r = subprocess.run(args, cwd=cwd, capture_output=True)
    return r.returncode, (r.stderr or b"").decode("utf-8", "replace")[:400]

def git_diff(a, b):
    r = subprocess.run([GIT] + GITCFG + ["diff", "--no-index", "-u", "--", a, b], capture_output=True)
    return r.stdout.decode("utf-8", "replace")

def renorm(diff_text):
    lines = diff_text.splitlines(keepends=True)
    start = next((i for i, l in enumerate(lines) if l.startswith("@@ ")), None)
    if start is None:
        return None
    return "--- a/nano.c\n+++ b/nano.c\n" + "".join(lines[start:])

tmp = tempfile.mkdtemp(prefix="s7a_v2_")
res = {"tmp": tmp, "files": {}}
for name, p in [("combo", COMBO), ("quant", CAND), ("v5", V5), ("patch_t10", P_T10), ("patch_p3", P_P3), ("Vsim", VSIM)]:
    res["files"][name] = {"path": p, "bytes": os.path.getsize(p), "sha256": sha(p)}

n1 = os.path.join(tmp, "p_t10_norm.patch"); open(n1, "w", encoding="utf-8", newline="\n").write(norm_patch(rd(P_T10).decode("utf-8")))
n2 = os.path.join(tmp, "p_p3_norm.patch"); open(n2, "w", encoding="utf-8", newline="\n").write(norm_patch(rd(P_P3).decode("utf-8")))
res["norm_patch"] = {"t10": {"sha256": sha(n1), "bytes": os.path.getsize(n1)}, "p3": {"sha256": sha(n2), "bytes": os.path.getsize(n2)}}

d1 = os.path.join(tmp, "q0"); os.makedirs(d1); shutil.copyfile(COMBO, os.path.join(d1, "nano.c"))
rc, err = git_apply(d1, n1)
res["q0_repro"] = {"rc": rc, "err": err, "equal_quant": rd(os.path.join(d1, "nano.c")) == rd(CAND), "sha": sha(os.path.join(d1, "nano.c"))}

d2 = os.path.join(tmp, "a0"); os.makedirs(d2); shutil.copyfile(COMBO, os.path.join(d2, "nano.c"))
rc, err = git_apply(d2, n2)
res["a0_repro"] = {"rc": rc, "err": err, "equal_v5": rd(os.path.join(d2, "nano.c")) == rd(V5), "sha": sha(os.path.join(d2, "nano.c"))}

d3 = os.path.join(tmp, "m0"); os.makedirs(d3); shutil.copyfile(V5, os.path.join(d3, "nano.c"))
rc, err = git_apply(d3, n1)
m0 = os.path.join(d3, "nano.c")
res["m0_apply"] = {"rc": rc, "err": err}
res["m0"] = {"bytes": os.path.getsize(m0), "sha256": sha(m0), "lines": rd(m0).count(b"\n")}

dm = renorm(git_diff(os.path.join(d2, "nano.c"), m0))
d4 = os.path.join(tmp, "rev_m"); os.makedirs(d4); shutil.copyfile(m0, os.path.join(d4, "nano.c"))
pm = os.path.join(tmp, "dM.patch"); open(pm, "w", encoding="utf-8", newline="\n").write(dm)
rc, err = git_apply(d4, pm, reverse=True)
res["dM"] = {"patch_sha": sha(pm), "bytes": os.path.getsize(pm), "rc": rc, "err": err, "equal_v5": rd(os.path.join(d4, "nano.c")) == rd(V5)}

dq = renorm(git_diff(CAND, m0))
d5 = os.path.join(tmp, "rev_q"); os.makedirs(d5); shutil.copyfile(m0, os.path.join(d5, "nano.c"))
pq = os.path.join(tmp, "dQ.patch"); open(pq, "w", encoding="utf-8", newline="\n").write(dq)
rc, err = git_apply(d5, pq, reverse=True)
res["dQ"] = {"patch_sha": sha(pq), "bytes": os.path.getsize(pq), "rc": rc, "err": err, "equal_quant": rd(os.path.join(d5, "nano.c")) == rd(CAND)}

# extra: dM only touches T10 delta? compare dM hunks against normalized T10 patch body
body_t10 = [l for l in norm_patch(rd(P_T10).decode("utf-8")).splitlines()[2:] if l.strip()]
body_dm = [l for l in dm.splitlines()[2:] if l.strip()]
res["dM_body_equals_t10_body"] = body_t10 == body_dm
body_p3 = [l for l in norm_patch(rd(P_P3).decode("utf-8")).splitlines()[2:] if l.strip()]
body_dq = [l for l in dq.splitlines()[2:] if l.strip()]
res["dQ_body_equals_p3_body"] = body_p3 == body_dq


os.makedirs(os.path.join(tmp, "out"), exist_ok=True)
shutil.copyfile(m0, os.path.join(tmp, "out", "combined_nano.c"))
shutil.copyfile(n1, os.path.join(tmp, "out", "normalized-t10.patch"))
shutil.copyfile(n2, os.path.join(tmp, "out", "normalized-p3.patch"))
shutil.copyfile(pm, os.path.join(tmp, "out", "dM.patch"))
shutil.copyfile(pq, os.path.join(tmp, "out", "dQ.patch"))
res["combined"] = {"bytes": os.path.getsize(m0), "sha256": sha(m0), "lines": rd(m0).count(b"\n")}
res["outdir"] = os.path.join(tmp, "out")
open(os.path.join(tmp, "out", "_identity.json"), "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=1))
print(json.dumps({k: v for k, v in res.items() if k != "files"}, ensure_ascii=False, indent=1))
print("FILES " + json.dumps(res["files"], ensure_ascii=False))
