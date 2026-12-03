# -*- coding: utf-8 -*-
import sys, os, json, hashlib
ROOT=sys.argv[1]
D=json.load(open(os.path.join(ROOT,"7-审计与验收","T11-20261121","S2","A","test","evidence","elfsym.json")))
def parse(vec):
    return {l.rsplit(":0x",1)[0]: int(l.rsplit(":0x",1)[1],16) for l in vec}
for i in range(1,6):
    C,A="C%d"%i,"A%d"%i
    c=parse(D[C]["text"]); a=parse(D[A]["text"])
    only_c=sorted(set(c)-set(a)); only_a=sorted(set(a)-set(c))
    common=sorted(set(c)&set(a))
    diff=[(k,c[k],a[k],a[k]-c[k]) for k in common if c[k]!=a[k]]
    print("pair%d: nC=%d nA=%d only_C=%s only_A=%s common=%d addr_diff=%d" % (i,len(c),len(a),only_c[:6],only_a[:6],len(common),len(diff)))
    for d in diff[:6]: print("    %-30s C=0x%05x A=0x%05x d=%+d" % d)
    if len(diff)>6: print("    ... first/last delta: %+d .. %+d" % (diff[0][3], diff[-1][3]))
print()
# name->addr across C family: are C1..C5 mutually identical?
cs=[("C%d"%i,parse(D["C%d"%i]["text"])) for i in range(1,6)]
as_=[("A%d"%i,parse(D["A%d"%i]["text"])) for i in range(1,6)]
def cmp(x,y):
    nx,nv=x; ny,yv=y
    common=set(nv)&set(yv)
    diff=[k for k in common if nv[k]!=yv[k]]
    return len(diff), len(set(nv)^set(yv))
print("== C_i vs C_j text symbol addr diffs ==")
for i in range(5):
    for j in range(i+1,5):
        print("  %s vs %s : addr_diff=%d nameset_diff=%d" % (cs[i][0],cs[j][0],*cmp(cs[i],cs[j])))
print("== A_i vs A_j ==")
for i in range(5):
    for j in range(i+1,5):
        print("  %s vs %s : addr_diff=%d nameset_diff=%d" % (as_[i][0],as_[j][0],*cmp(as_[i],as_[j])))
print("\n== all-symbol (not just .text) pair diffs ==")
for i in range(1,6):
    C,A="C%d"%i,"A%d"%i
    c=parse(D[C]["all"]); a=parse(D[A]["all"])
    diff=[k for k in set(c)&set(a) if c[k]!=a[k]]
    print("pair%d all: nC=%d nA=%d addr_diff=%d nameset_diff=%s" % (i,len(c),len(a),len(diff),sorted(set(c)^set(a))[:8]))
