import subprocess
W='/mnt/d/RouteB-work/T11-20261121-S4'
NM='riscv64-unknown-elf-nm'
for bid in ['C-norm','A-norm','Cp','Vp','Xp']:
    elf=W+'/build/'+bid+'/software/bios/bios.elf'
    o=subprocess.run([NM,'-n','-S','--defined-only',elf],capture_output=True,text=True).stdout
    for ln in o.splitlines():
        p=ln.split()
        if len(p)==4 and p[3]=='mini_native_scalar_expert':
            print(bid, 'expert addr', hex(int(p[0],16)), 'size', int(p[1],16))
