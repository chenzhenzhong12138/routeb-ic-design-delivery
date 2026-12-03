# -*- coding: utf-8 -*-
"""Tester independent recompute for S2-T-A. Uses ORIGINAL norm_console.py unmodified."""
import sys, os, re, csv, json, hashlib, subprocess

ROOT = sys.argv[1]          # workroot
PKG  = os.path.join(ROOT, "7-审计与验收/T11-20261121/S2/A")
NORM = os.path.join(ROOT, "7-审计与验收/T11-20261121/S1/T-B/tools/norm_console.py")
EV   = os.path.join(PKG, "test/evidence")
NORM_OUT = os.path.join(EV, "norm")
os.makedirs(NORM_OUT, exist_ok=True)

BUILDS = ["V0","C1","A1","C2","A2","C3","A3","C4","A4","C5","A5"]
ANCHOR = "1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8"
X_V0 = 7184546

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1<<20), b""):
            h.update(b)
    return h.hexdigest()

print("== norm_console.py ==")
print("path:", NORM)
print("sha256:", sha(NORM))

rows = {}
print("\n== per-build normalization via original norm_console.py ==")
for b in BUILDS:
    src = os.path.join(PKG, "runs", b, "console.log")
    dst = os.path.join(NORM_OUT, b + ".console.norm")
    p = subprocess.run([sys.executable, NORM, src, dst], capture_output=True, text=True)
    out = p.stdout.strip()
    print("[%s] rc=%d %s %s" % (b, p.returncode, out, p.stderr.strip()))
    digest = open(dst + ".digest").read().strip()
    strict = open(dst + ".strict.digest").read().strip()
    tgt = os.path.join(PKG, "gates", b, "digest.txt")
    gate = open(tgt).read().strip() if os.path.exists(tgt) else "<missing>"
    gate_norm_sha = sha(os.path.join(PKG, "gates", b, "console.norm")) if os.path.exists(os.path.join(PKG,"gates",b,"console.norm")) else "<missing>"
    my_norm_sha = sha(dst)
    txt = open(src, encoding="utf-8", errors="replace").read()
    n_tok = len(re.findall(r"(?m)^STUDENT_NATIVE_TOKEN ", txt))
    hidden = set(); logits = set(); bad = []
    for m in re.finditer(r"(?m)^STUDENT_NATIVE_TOKEN step=(\d+) token=\d+ elapsed_cycles=\S+ hidden=(\S+) logits=(\S+)$", txt):
        h = m.group(2).split(","); l = m.group(3).split(",")
        hidden.add(len(h)); logits.add(len(l))
        if len(h)!=16 or len(l)!=256: bad.append((m.group(1),len(h),len(l)))
    cpu = re.search(r"(?m)^STUDENT_NATIVE_CPU status=(-?\d+) count=(\d+) cycles=(\d+):(\d+) instructions=(\d+):(\d+) ibus_bytes=(\d+):(\d+) dbus_bytes=(\d+):(\d+) dma_bytes=(\d+):(\d+)", txt)
    comp = re.search(r"(?m)^STUDENT_NATIVE_CPU_COMPLETE count=(\d+) p1=(\d+) p2=(\d+) p3=(\d+)", txt)
    rows[b] = dict(
        console_sha=sha(src),
        digest=digest, strict=strict, gate_digest=gate,
        digest_ok=(digest==ANCHOR), gate_ok=(gate==digest),
        gate_console_norm_sha=gate_norm_sha, my_norm_sha=my_norm_sha,
        norm_file_equal=(gate_norm_sha==my_norm_sha),
        n_token=n_tok, hidden_widths=sorted(hidden), logits_widths=sorted(logits), bad_width=bad,
        cpu=(cpu.groups() if cpu else None), complete=(comp.groups() if comp else None),
        session=int(cpu.group(4)) if cpu else None,
        instructions=int(cpu.group(6)) if cpu else None,
        ibus=int(cpu.group(8)) if cpu else None,
        dbus=int(cpu.group(10)) if cpu else None,
        dma=int(cpu.group(12)) if cpu else None,
    )
    r = rows[b]
    print("   digest=%s ok=%s counts: TOKEN=%d hidden=%s logits=%s bad=%s" % (digest[:16], r["digest_ok"], r["n_token"], r["hidden_widths"], r["logits_widths"], r["bad_width"]))
    print("   CPU=%s COMPLETE=%s" % (r["cpu"], r["complete"]))
    print("   gate digest equal=%s ; my norm bytes == gates/console.norm : %s" % (r["gate_ok"], r["norm_file_equal"]))

# ---- recompute timing metrics from raw console numbers (not from CSV) ----
print("\n== session/instructions parsed from console (self-parsed) ==")
for b in BUILDS:
    c = rows[b]["cpu"]
    pass  # already parsed at normalize step
    print("%-3s session=%-9d instr=%-9d ibus=%-9d dbus=%-8d dma=%d" % (b, rows[b]["session"], rows[b]["instructions"], rows[b]["ibus"], rows[b]["dbus"], rows[b]["dma"]))

def pp(x): return 100.0*(x - X_V0)/X_V0

print("\n== CSV read ==")
csvrows = {}
with open(os.path.join(PKG,"pairs.csv"), newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        csvrows[r["build_id"]] = r
print("csv builds:", list(csvrows.keys()))

print("\n== pp(C_c), pp(A_c), Delta_pair (self-computed) ==")
pairs = []
for i in range(1,6):
    C, A = "C%d"%i, "A%d"%i
    pc, pa = pp(rows[C]["session"]), pp(rows[A]["session"])
    d = pa - pc
    pairs.append(d)
    ccsv = csvrows[C]; acsv = csvrows[A]
    print("c=%d C=%d pp=%.4f (csv %s) | A=%d pp=%.4f (csv %s) | D_pair=%.4f (csv %s) | D_instr=%d (csv %s)" % (
        i, rows[C]["session"], pc, ccsv["pp_vs_V0"], rows[A]["session"], pa, acsv["pp_vs_V0"], d, acsv["pp_delta_in_pair"],
        rows[A]["instructions"]-rows[C]["instructions"], acsv["delta_instr"]))

pcs = [pp(rows["C%d"%i]["session"]) for i in range(1,6)]
maxpw = 0.0; arg=None
for i in range(5):
    for j in range(i+1,5):
        v = abs(pcs[i]-pcs[j])
        if v > maxpw: maxpw, arg = v, (i+1,j+1)
spread = max(pairs) - min(pairs)
print("\npp(C): %s" % ["%.4f"%x for x in pcs])
print("F2 max pairwise = %.6f  (pair C%d vs C%d); csv/manifest = 2.1242" % (maxpw, arg[0], arg[1]))
print("Delta_pair = %s" % ["%.4f"%x for x in pairs])
print("spread = max-min = %.6f  (manifest 0.0066)" % spread)
print("precision_unpaired = F2/2 = %.6f (manifest l1_half_range 1.0621)" % (maxpw/2))
print("precision_paired   = spread = %.6f" % spread)
print("F2 > 0.5 ? %s ; k = %d (>=5 required: %s)" % (maxpw > 0.5, len(pairs), len(pairs)>=5))

# ---- rom_bytes / sizes from CSV and pairs consistency ----
print("\n== F3 equal-size check from CSV ==")
for i in range(1,6):
    C,A = "C%d"%i, "A%d"%i
    r1, r2 = int(csvrows[C]["rom_bytes"]), int(csvrows[A]["rom_bytes"])
    print("pair%d rom_bytes C=%d A=%d equal=%s ==46140:%s" % (i, r1, r2, r1==r2, (r1==46140 and r2==46140)))
print("V0 rom_bytes csv=%s (expect 46020)" % csvrows["V0"]["rom_bytes"])

print("\n== F4 symvec equality from CSV ==")
for i in range(1,6):
    C,A = "C%d"%i, "A%d"%i
    print("pair%d symvec equal=%s  sim_rom_init equal=%s (must be False)  %s" % (
        i, csvrows[C]["symvec_sha256"]==csvrows[A]["symvec_sha256"],
        csvrows[C]["sim_rom_init_sha256"]==csvrows[A]["sim_rom_init_sha256"],
        csvrows[C]["symvec_sha256"][:16]))

print("\n== CSV vs console digest column ==")
for b in BUILDS:
    print("%-3s csv_digest_ok=%s console_ok=%s bit_exact_col=%s" % (b, csvrows[b]["digest_sha256"]==ANCHOR, rows[b]["digest_ok"], csvrows[b]["bit_exact"]))

print("\n== console.log byte-identity across builds ==")
shas = {b: rows[b]["console_sha"] for b in BUILDS}
groups = {}
for b,s in shas.items(): groups.setdefault(s, []).append(b)
for s,bs in groups.items(): print("%s : %s" % (s[:20], ",".join(bs)))

json.dump({b:{k:v for k,v in rows[b].items() if k!="cpu"} for b in BUILDS}, open(os.path.join(EV,"recompute-builds.json"),"w"), ensure_ascii=False, indent=1)
print("\nDONE")