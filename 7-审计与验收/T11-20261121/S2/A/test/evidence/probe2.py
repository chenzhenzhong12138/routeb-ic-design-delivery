# -*- coding: utf-8 -*-
import sys, os, json, hashlib, glob, csv
ROOT=sys.argv[1]
S0=os.path.join(ROOT,"7-审计与验收","T11-20261121","S0")
def rd(p): return open(p,encoding="utf-8",errors="replace").read()
vm=rd(os.path.join(S0,"variant-matrix.json"))
print("== variant-matrix.json (first 1800 chars) ==")
print(vm[:1800])
print("\n== COLD-MANIFEST.csv header + 3 rows ==")
lines=rd(os.path.join(S0,"COLD-MANIFEST.csv")).splitlines()
print("\n".join(lines[:4]))
print("total lines:",len(lines))
print("\n== audit-before.json (first 900) ==")
print(rd(os.path.join(S0,"audit-before.json"))[:900])
print("\n== audit-compare.json (first 900) ==")
print(rd(os.path.join(S0,"audit-compare.json"))[:900])
