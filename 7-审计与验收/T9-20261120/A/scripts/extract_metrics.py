#!/usr/bin/env python3
"""Extract ttft / per-token decode / session cycles from a CPU Nano console log."""
import json, re, sys
from pathlib import Path

CPU = re.compile(r"STUDENT_NATIVE_CPU status=(\d+) count=(\d+) cycles=(\d+):(\d+) instructions=(\d+):(\d+)")
TOK = re.compile(r"STUDENT_NATIVE_TOKEN step=(\d+) token=(\d+) elapsed_cycles=(\d+):(\d+)")


def val(hi, lo):
    return (int(hi) << 32) | int(lo)


def extract(path):
    text = Path(path).read_text(errors="replace")
    cpu = None
    for m in CPU.finditer(text):
        cpu = dict(status=int(m[1]), count=int(m[2]), cycles=val(m[3], m[4]),
                   instructions=val(m[5], m[6]))
    rows = [dict(step=int(m[1]), token=int(m[2]), elapsed=val(m[3], m[4])) for m in TOK.finditer(text)]
    out = dict(log=str(path), status=cpu and cpu["status"], tokens=[r["token"] for r in rows],
               steps=len(rows), session_cycles=cpu and cpu["cycles"],
               instructions=cpu and cpu["instructions"])
    if rows:
        out["ttft_cycles"] = rows[0]["elapsed"]
        deltas = [rows[i]["elapsed"] - rows[i - 1]["elapsed"] for i in range(1, len(rows))]
        out["decode_deltas"] = deltas
        out["per_token_decode_cycles"] = (sum(deltas) / len(deltas)) if deltas else None
        out["token_elapsed_cycles"] = [r["elapsed"] for r in rows]
    return out


if __name__ == "__main__":
    res = {p: extract(p) for p in sys.argv[1:]}
    print(json.dumps(res, indent=2, ensure_ascii=False))
