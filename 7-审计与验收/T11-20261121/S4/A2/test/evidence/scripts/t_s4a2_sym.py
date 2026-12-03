#!/usr/bin/env python3
import subprocess,os,hashlib,csv
W='/mnt/d/RouteB-work/T11-20261121-S4'
C=W+'/test-s4a2/clean'
def nm(elf,filt=None):
    o=subprocess.run(['riscv64-unknown-elf-nm','-n','-S','--defined-only',elf],capture_output=True,text=True).stdout
    r=[]
    for ln in o.splitlines():
        p=ln.split()
        if len(p)==4:
            try: a,s=int(p[0],16),int(p[1],16)
            except: continue
            if filt and p[2] not in filt: continue
            r.append((a,s,p[2],p[3]))
    return r
def sess(elf):
    for a,s,t,n in nm(elf):
        if n=='student_mini_native_session': return a,s
for pair,tag in (((C+'/build/C-norm/software/bios/bios.elf',C+'/build/A-norm/software/bios/bios.elf'),'pinned C-norm/A-norm'),):
    for filt,name in ((('t','T'),'t/T'),(('t','T','w','W'),'t/T/w/W'),(None,'all')):
        c=nm(pair[0],filt); a=nm(pair[1],filt)
        dc={x[3]:x for x in c}; da={x[3]:x for x in a}
        common=sorted(set(dc)&set(da))
        ad=[k for k in common if dc[k][0]!=da[k][0]]; sd=[k for k in common if dc[k][1]!=da[k][1]]
        print('%s %-8s C=%d A=%d common=%d addr_diff=%d size_diff=%d'%(tag,name,len(c),len(a),len(common),len(ad),len(sd)))
        if name=='t/T/w/W':
            for x in a:
                if x[2] in ('w','W'): print('   weak sym:',x)
            print('   t/T names not in w/W set:',set(dc)-set(da) if False else '')
# A csv
p='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S4/A/pin/symbols.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8')))
print('A symbols.csv rows',len(rows),'cols',list(rows[0].keys()))
c=nm(C+'/build/C-norm/software/bios/bios.elf',('t','T')); a=nm(C+'/build/A-norm/software/bios/bios.elf',('t','T'))
dc={x[3]:x for x in c}; da={x[3]:x for x in a}
names=[r['name'] for r in rows]
print('csv==t/T set:',set(names)==set(dc),' t/T-only names missing from csv:',sorted(set(dc)-set(names))[:5],' csv extra:',sorted(set(names)-set(dc))[:5])
# compare csv addr/size to my nm
bad=0
for r in rows:
    k=r['name']
    if k in dc and k in da:
        if int(r['addr_C'],16)!=dc[k][0] or int(r['addr_A'],16)!=da[k][0] or int(r['size_C'],16)!=dc[k][1] or int(r['size_A'],16)!=da[k][1]: bad+=1
print('csv rows disagreeing with my nm:',bad)
