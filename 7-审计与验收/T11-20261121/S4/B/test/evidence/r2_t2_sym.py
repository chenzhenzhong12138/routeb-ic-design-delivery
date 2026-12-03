import subprocess, json, sys
W='/mnt/d/RouteB-work/T11-20261121-S4'
NM='riscv64-unknown-elf-nm'
def syms(bid):
    elf=W+'/build/'+bid+'/software/bios/bios.elf'
    o=subprocess.run([NM,'-n','-S','--defined-only',elf],capture_output=True,text=True).stdout
    d={}
    for ln in o.splitlines():
        p=ln.split()
        if len(p)==4 and p[2] in ('t','T'):
            d[p[3]]=(int(p[0],16),int(p[1],16))
    return d
pairs=[('Cp','Vp'),('Vp','Xp')]
out={}
for a,b in pairs:
    A,B=syms(a),syms(b)
    common=sorted(set(A)&set(B))
    addr=[k for k in common if A[k][0]!=B[k][0]]
    size=[k for k in common if A[k][1]!=B[k][1]]
    out[a+'_vs_'+b]={'common_text_symbols':len(common),'addr_diff':len(addr),'size_diff':len(size),
                     'addr_diff_syms':addr[:6],'size_diff_syms':size[:6],
                     'only_in_'+b:sorted(set(B)-set(A))[:8],'only_in_'+a:sorted(set(A)-set(B))[:8],
                     'expert_'+a:A.get('mini_native_scalar_expert'),'expert_'+b:B.get('mini_native_scalar_expert')}
json.dump(out,open('/mnt/d/RouteB-work/T11-20261121-S4/tester/t2_sym.json','w'),indent=1)
print(json.dumps(out,indent=1))
