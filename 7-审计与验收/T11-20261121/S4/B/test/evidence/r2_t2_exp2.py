import subprocess
W='/mnt/d/RouteB-work/T11-20261121-S4'
NM='riscv64-unknown-elf-nm'
want=('mini_native_scalar_expert','norm','matmul','rope','mini_native_scalar_session','mini_native_generate')
for bid in ['C-norm','A-norm','Cp','Vp','Xp','C0','A0']:
    elf=W+'/build/'+bid+'/software/bios/bios.elf'
    o=subprocess.run([NM,'-n','-S','--defined-only',elf],capture_output=True,text=True).stdout
    row={}
    for ln in o.splitlines():
        p=ln.split()
        if len(p)==4 and p[3] in want: row[p[3]]=(hex(int(p[0],16)), int(p[1],16))
    print(bid, {k:v for k,v in row.items() if k in ('norm','matmul','rope','mini_native_scalar_expert')})
