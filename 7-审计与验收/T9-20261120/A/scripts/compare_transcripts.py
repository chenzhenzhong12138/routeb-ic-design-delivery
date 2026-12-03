#!/usr/bin/env python3
"""Extract (step, token, hidden[16], logits[256]) from host or target transcripts and diff."""
import re, sys, json, hashlib
from pathlib import Path

TOK = re.compile(r"(?:STUDENT_NATIVE_TOKEN|TOKEN) step=(\d+) token=(\d+)(?: elapsed_cycles=(\d+:\d+))? hidden=([0-9a-f,]+) logits=([0-9a-f,]+)")

def parse(path):
    rows = []
    for line in Path(path).read_text(errors="replace").splitlines():
        m = TOK.search(line)
        if m:
            step, tok, cyc, hid, log = m.groups()
            rows.append(dict(step=int(step), token=int(tok), cycles=cyc,
                             hidden=hid.split(","), logits=log.split(",")))
    return rows

def cmp(a, b, la, lb):
    if len(a) != len(b):
        return dict(identical=False, reason=f"step count {len(a)} vs {len(b)}")
    diffs = []
    for x, y in zip(a, b):
        if x["step"] != y["step"]:
            diffs.append(dict(step=x["step"], field="index"))
            continue
        if x["token"] != y["token"]:
            diffs.append(dict(step=x["step"], field="token", a=x["token"], b=y["token"]))
        for name in ("hidden", "logits"):
            for j, (p, q) in enumerate(zip(x[name], y[name])):
                if p != q:
                    diffs.append(dict(step=x["step"], field=name, index=j, a=p, b=q,
                                      delta=int(q, 16) - int(p, 16)))
                    break
    return dict(identical=not diffs, steps=len(a), first_diffs=diffs[:8],
                tokens=[r["token"] for r in a], tokens_b=[r["token"] for r in b],
                sha_a=hashlib.sha256(json.dumps([[r["token"], r["hidden"], r["logits"]] for r in a]).encode()).hexdigest(),
                sha_b=hashlib.sha256(json.dumps([[r["token"], r["hidden"], r["logits"]] for r in b]).encode()).hexdigest())

if __name__ == "__main__":
    a_path, b_path = sys.argv[1], sys.argv[2]
    a, b = parse(a_path), parse(b_path)
    out = cmp(a, b, a_path, b_path)
    out.update(a_path=a_path, b_path=b_path, steps_a=len(a), steps_b=len(b))
    print(json.dumps(out, indent=2))
    sys.exit(0 if out["identical"] else 1)
