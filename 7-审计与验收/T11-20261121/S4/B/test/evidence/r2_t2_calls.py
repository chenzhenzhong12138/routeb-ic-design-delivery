import subprocess,re,collections
W='/mnt/d/RouteB-work/T11-20261121-S4'
OBJ='riscv64-unknown-elf-objdump'
for bid,fn in [('TB0','bf16_scaled.part.0'),('F1','bf16_q.part.0')]:
    elf=W+'/build/'+bid+'/software/bios/bios.elf'
    o=subprocess.run([OBJ,'-d','--no-show-raw-insn',elf],capture_output=True,text=True).stdout
    cur=None; ins=[]; tgt=[]
    for ln in o.splitlines():
        m=re.match(r'^([0-9a-f]+) <([^>]+)>:',ln)
        if m: cur=m.group(2); continue
        m2=re.match(r'^\s+([0-9a-f]+):\s+([a-z][a-z0-9._]*)\s*(.*)$',ln)
        if m2 and cur==fn:
            ins.append(m2.group(2))
            if m2.group(2) in ('jal','call','tail'):
                tgt.append(m2.group(3).strip())
    print(bid, fn, 'insns=',len(ins), 'calls=',collections.Counter(tgt))
