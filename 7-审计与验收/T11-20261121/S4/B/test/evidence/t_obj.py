import subprocess, json, sys, collections, re
W='/mnt/d/RouteB-work/T11-20261121-S4'
OBJ='riscv64-unknown-elf-objdump'
NM='riscv64-unknown-elf-nm'
def syms(bid):
    elf=W+'/build/'+bid+'/software/bios/bios.elf'
    o=subprocess.run([NM,'-n','-S','--defined-only',elf],capture_output=True,text=True).stdout
    r=[]
    for ln in o.splitlines():
        p=ln.split()
        if len(p)==4:
            try: r.append({'addr':int(p[0],16),'size':int(p[1],16),'type':p[2],'name':p[3]})
            except ValueError: pass
    return elf,r
def dis(elf):
    o=subprocess.run([OBJ,'-d','--no-show-raw-insn',elf],capture_output=True,text=True).stdout
    out={}
    cur=None
    for ln in o.splitlines():
        m=re.match(r'^([0-9a-f]+) <([^>]+)>:',ln)
        if m:
            cur=m.group(2); out[cur]=[]; continue
        m2=re.match(r'^\s+([0-9a-f]+):\s+([a-z][a-z0-9._]*)',ln)
        if m2 and cur is not None:
            out[cur].append((int(m2.group(1),16),m2.group(2)))
    return out
res={}
for bid in ['A0','B0','TB0']:
    elf,r=syms(bid)
    d=dis(elf)
    key={}
    for s in r:
        if s['name'] in ('mini_native_scalar_expert','bf16_scaled.part.0','bf16_scaled','__floatsisf','__mulsf3','course_bf16_rne_bits','__divsi3','__udivdi3','__muldi3','__ashldi3','__lshrdi3'):
            key[s['name']]={'addr':hex(s['addr']),'size':s['size'],'insns':len(d.get(s['name'],[]))}
    ex=d.get('mini_native_scalar_expert',[])
    hist=collections.Counter(m for _,m in ex)
    jals=[hex(a) for a,m in ex if m=='jal' or m=='jalr']
    res[bid]={'syms':key,'expert_static_insns':len(ex),'expert_mnemonic':dict(hist.most_common(20)),'expert_jal_addrs':jals}
    # 完整 ELF 中函数数/总指令
    res[bid]['elf_funcs']=len(d)
json.dump(res,open(sys.argv[1],'w'),indent=1)
print(json.dumps(res,indent=1)[:6000])
