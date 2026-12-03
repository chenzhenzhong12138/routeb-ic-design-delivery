# -*- coding: utf-8 -*-
import sys, os, json, hashlib, glob, re
ROOT=sys.argv[1]
EV=os.path.join(ROOT,"7-审计与验收","T11-20261121","S2","A","test","evidence")
def sha_file(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for c in iter(lambda: f.read(1<<20), b""): h.update(c)
    return h.hexdigest()

print("########## PART 1: precise symbol multiset comparison ##########")
D=json.load(open(os.path.join(EV,"elfsym.json")))
for i in range(1,6):
    C,A="C%d"%i,"A%d"%i
    for key in ("text","all"):
        lc=sorted(D[C][key]); la=sorted(D[A][key])
        print("pair%d %-4s lines C=%d A=%d identical_multiset=%s" % (i,key,len(lc),len(la),lc==la))
        if lc!=la:
            sc,sa=set(lc),set(la)
            print("      onlyC=%s onlyA=%s" % (sorted(sc-sa)[:4], sorted(sa-sc)[:4]))
            from collections import Counter
            cc,ca=Counter(lc),Counter(la)
            print("      multiplicity diffs=%s" % [(k,cc[k],ca[k]) for k in set(cc)|set(ca) if cc[k]!=ca[k]][:6])
print("\nV0 vs C1 text multiset identical=%s ; V0 vs A1=%s" % (sorted(D["V0"]["text"])==sorted(D["C1"]["text"]), sorted(D["V0"]["text"])==sorted(D["A1"]["text"])))

print("\n########## PART 2: S0 records structure ##########")
S0=os.path.join(ROOT,"7-审计与验收","T11-20261121","S0")
vm=json.load(open(os.path.join(S0,"variant-matrix.json")))
print("variant-matrix.json top keys:", list(vm.keys())[:20] if isinstance(vm,dict) else type(vm))
s=json.dumps(vm,ensure_ascii=False)
print("len(json)=%d ; mentions sim.v: %d ; mentions sha256: %d" % (len(s), s.count("sim.v"), s.count("sha256")))
print("sample:", s[:600].replace("\n"," "))
