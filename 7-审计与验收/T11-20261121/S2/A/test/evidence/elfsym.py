# -*- coding: utf-8 -*-
"""Tester independent ELF symbol-vector + bios.bin size/SHA check (no nm available)."""
import sys, os, struct, hashlib, json, glob

ROOT = sys.argv[1]
BUILD = os.path.join(r"\\".join([ROOT]) if False else ROOT, "..")  # unused
W = r"D:\RouteB-work\T11-20261121-S2\build"

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for c in iter(lambda: f.read(1<<20), b""): h.update(c)
    return h.hexdigest()

def parse_elf(p):
    d = open(p,"rb").read()
    assert d[:4] == b"\x7fELF", "not ELF"
    cls = d[4]; end = "<" if d[5]==1 else ">"
    if cls == 1:
        e_shoff, = struct.unpack_from(end+"I", d, 0x20)
        e_shentsize, e_shnum, e_shstrndx = struct.unpack_from(end+"HHH", d, 0x2E)
        sh_fmt = end+"IIIIIIIIII"; sym_size = 16; sym_fmt = end+"IIIBBH"
    else:
        e_shoff, = struct.unpack_from(end+"Q", d, 0x28)
        e_shentsize, e_shnum, e_shstrndx = struct.unpack_from(end+"HHH", d, 0x3A)
        sh_fmt = end+"IIQQQQIIQQ"; sym_size = 24; sym_fmt = end+"IBBHQQ"
    secs=[]
    for i in range(e_shnum):
        v = struct.unpack_from(sh_fmt, d, e_shoff + i*e_shentsize)
        secs.append(dict(name_off=v[0], type=v[1], offset=v[4], size=v[5], link=v[6], entsize=v[9]))
    # shstrtab
    shstr = secs[e_shstrndx]
    def name_at(tab, off):
        e = d.index(b"\x00", tab["offset"]+off)
        return d[tab["offset"]+off:e].decode("utf-8","replace")
    for s in secs: s["name"] = name_at(shstr, s["name_off"])
    text_idx = [i for i,s in enumerate(secs) if s["name"]==".text"]
    symtab = [s for s in secs if s["type"]==2][0]
    strtab = secs[symtab["link"]]
    n = symtab["size"]//sym_size
    syms=[]
    for i in range(n):
        st_name, st_value, st_size, st_info, st_other, st_shndx = struct.unpack_from(sym_fmt, d, symtab["offset"]+i*sym_size)
        nm = name_at(strtab, st_name) if st_name else ""
        typ = st_info & 0xf
        if not nm or st_shndx == 0: continue
        syms.append(dict(name=nm, addr=st_value, size=st_size, type=typ, shndx=st_shndx))
    return secs, syms, (text_idx[0] if text_idx else None)

def vec(syms, only_text=None):
    s = [x for x in syms if (only_text is None or x["shndx"]==only_text)]
    s.sort(key=lambda x:(x["addr"], x["name"]))
    return ["%s:0x%x" % (x["name"], x["addr"]) for x in s], s

def h(v): return sha_bytes(("\n".join(v)+"\n").encode())

print("== bios.bin sizes + SHA256 (measured on disk) ==")
bins={}
for b in ["V0","C1","A1","C2","A2","C3","A3","C4","A4","C5","A5"]:
    p = os.path.join(W,b,"software","bios","bios.bin")
    bins[b]=(os.path.getsize(p), sha_file(p), p)
    print("%-3s size=%-6d sha256=%s" % (b, bins[b][0], bins[b][1]))

print("\n== ELF symbol vectors ==")
res={}
for b in ["V0","C1","A1","C2","A2","C3","A3","C4","A4","C5","A5"]:
    elf = os.path.join(W,b,"software","bios","bios.elf")
    secs, syms, tidx = parse_elf(elf)
    va, sa = vec(syms)
    vt, st = vec(syms, tidx)
    res[b]=dict(all=va, text=vt, n_all=len(va), n_text=len(vt), sha_all=h(va), sha_text=h(vt), elf_sha=sha_file(elf))
    print("%-3s syms_all=%-4d syms_text=%-4d sha_alltext=%s sha_text=%s elf_sha=%s" % (b,res[b]["n_all"],res[b]["n_text"],res[b]["sha_all"][:16],res[b]["sha_text"][:16],res[b]["elf_sha"][:16]))

print("\n== pair symbol-vector equality (self-computed) ==")
for i in range(1,6):
    C,A="C%d"%i,"A%d"%i
    same_all = res[C]["sha_all"]==res[A]["sha_all"]
    same_text= res[C]["sha_text"]==res[A]["sha_text"]
    diff=[]
    if not same_text:
        dc={l.split(":")[0]:l for l in res[C]["text"]}; da={l.split(":")[0]:l for l in res[A]["text"]}
        for k in sorted(set(dc)|set(da)):
            if dc.get(k)!=da.get(k): diff.append((k,dc.get(k),da.get(k)))
    print("pair%d same_all=%s same_text=%s nmismatch=%d %s" % (i,same_all,same_text,len(diff),diff[:3]))

print("\n== cross-check: my sha_text vs pairs.csv symvec_sha256 ==")
import csv
rows={r["build_id"]:r for r in csv.DictReader(open(os.path.join(ROOT,"7-审计与验收","T11-20261121","S2","A","pairs.csv"),encoding="utf-8"))}
for b in res:
    print("%-3s csv=%s  mine(text)=%s  match=%s" % (b, rows[b]["symvec_sha256"][:16], res[b]["sha_text"][:16], rows[b]["symvec_sha256"]==res[b]["sha_text"]))

print("\n== V0 anchor: sealed bios.bin + status.json ==")
anchor_dir = os.path.join(ROOT,"8-本轮实验","nano-fixedrom-baseline-1794284177187099883")
print("anchor_dir exists:", os.path.isdir(anchor_dir))
for p in glob.glob(os.path.join(anchor_dir,"**","bios.bin"), recursive=True)+glob.glob(os.path.join(anchor_dir,"status.json")):
    print("  %s size=%d sha=%s" % (p, os.path.getsize(p), sha_file(p)))
print("  V0 rebuilt bios.bin size=%d sha=%s" % (bins["V0"][0], bins["V0"][1]))
print("  match size=%s match sha=%s" % (bins["V0"][0]==46020, bins["V0"][1]=="a785f1420368fbb5ba5932d17654975dd83fc5a1dbd9b1e8b01d8f71e823a59c"))

json.dump({b:res[b] for b in res}, open(os.path.join(ROOT,"7-审计与验收","T11-20261121","S2","A","test","evidence","elfsym.json"),"w"), indent=1)
print("\nDONE")
