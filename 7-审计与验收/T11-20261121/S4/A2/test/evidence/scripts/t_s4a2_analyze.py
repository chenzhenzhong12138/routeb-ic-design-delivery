#!/usr/bin/env python3
# S4-A2 tester: independent TF2/TF5 recomputation.
import os,glob,zlib,json,hashlib,subprocess,sys,re
W='/mnt/d/RouteB-work/T11-20261121-S4'
COLD='/mnt/d/RouteB-cold/T11-20261121T0710Z/8-本轮实验'
ARCH='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703'
OUT=[]
def P(*a):
    s=' '.join(str(x) for x in a); print(s); OUT.append(s)
def sh(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
def qdir(i):
    g=sorted(glob.glob(COLD+'/nano-fixedrom-frozen-combo-%d-*'%i)); assert len(g)==1,(i,g); return g[0]
def decrom(p):
    b=bytearray(); n=0
    for ln in open(p):
        ln=ln.strip()
        if not ln: continue
        assert len(ln)==8,(p,len(ln))
        b+=int(ln,16).to_bytes(4,'little'); n+=1
    return bytes(b),n
def nm(elf):
    o=subprocess.run(['riscv64-unknown-elf-nm','-n','-S','--defined-only',elf],capture_output=True,text=True).stdout
    r=[]
    for ln in o.splitlines():
        pp=ln.split()
        if len(pp)==4:
            try: r.append((int(pp[0],16),int(pp[1],16),pp[2],pp[3]))
            except: pass
    return r
def sess_range(elf):
    for a,s,t,n in nm(elf):
        if n=='student_mini_native_session': return a,s
    raise SystemExit('symbol not found')
def find_imm(b,val,lo=0,hi=None):
    hi=len(b) if hi is None else hi
    out=[]
    for o in range(lo,hi-3,4):
        w=int.from_bytes(b[o:o+4],'little')
        if (w&0x7f)==0x13 and ((w>>12)&7)==0 and ((w>>15)&31)==0 and ((w>>7)&31) in (11,12) and ((w>>20)&0xfff)==val:
            out.append((o,(w>>7)&31))
    return out
def elf_sh(elf):
    o=subprocess.run(['riscv64-unknown-elf-readelf','-SW',elf],capture_output=True,text=True).stdout
    rows=[]
    for ln in o.splitlines():
        m=re.match(r'\s*\[\s*\d+\]\s+(\S+)\s+(\S+)\s+([0-9a-f]+)\s+([0-9a-f]+)\s+([0-9a-f]+)',ln)
        if m:
            name,typ,addr,off,size=m.groups(); rows.append((name,int(addr,16),int(off,16),int(size,16)))
    return rows

C0=W+'/build/C0/software/bios/bios.bin'; A0=W+'/build/A0/software/bios/bios.bin'
c0=open(C0,'rb').read(); a0=open(A0,'rb').read()
P('== C0 ==',len(c0),sh(C0)); P('== A0 ==',len(a0),sh(A0))
SR_C=sess_range(W+'/build/C0/software/bios/bios.elf'); SR_A=sess_range(W+'/build/A0/software/bios/bios.elf')
P('student_mini_native_session C0 addr=0x%x size=0x%x ; A0 addr=0x%x size=0x%x'%(SR_C[0],SR_C[1],SR_A[0],SR_A[1]))

rom_path=qdir(0)+'/soc/gateware/sim_rom.init'
r0,n0=decrom(rom_path)
P('decoded q00 rom: lines=%d bytes=%d sha=%s'%(n0,len(r0),hashlib.sha256(r0).hexdigest()))
diffs=[(i,c0[i],r0[i]) for i in range(len(c0)) if c0[i]!=r0[i]]
P('diff count C0 vs q00 =',len(diffs))
for i,a,b in diffs:
    o=i-(i%4)
    P('  off 0x%04X  C0=0x%02x -> q00=0x%02x  (word@0x%04X C0=0x%08x q00=0x%08x)'%(i,a,b,o,int.from_bytes(c0[o:o+4],'little'),int.from_bytes(r0[o:o+4],'little')))
for name,addr,off,size in elf_sh(W+'/build/C0/software/bios/bios.elf'):
    if name in ('.text','.rodata','.init','.data','.bss'):
        P('SECTION %-8s addr=0x%08x fileoff=0x%08x size=0x%x'%(name,addr,off,size))
tp=W+'/out/s4a2/text.bin'; os.makedirs(W+'/out/s4a2',exist_ok=True)
subprocess.run(['riscv64-unknown-elf-objcopy','-O','binary','-j','.text',W+'/build/C0/software/bios/bios.elf',tp],check=True)
tb=open(tp,'rb').read()
P('.text bin size=%d, prefix equal bios.bin[0:%d]: %s'%(len(tb),len(tb),tb==c0[:len(tb)]))
od=subprocess.run(['riscv64-unknown-elf-objdump','-d','--start-address=0x29a0','--stop-address=0x2a04',W+'/build/C0/software/bios/bios.elf'],capture_output=True,text=True).stdout
P('---- objdump C0 0x29a0..0x2a04 ----')
for ln in od.splitlines():
    if ln.strip(): P(ln)
for off in (0x29B0,0x29F4):
    for base,nm_ in ((c0,'C0'),(r0,'q00')):
        w=int.from_bytes(base[off:off+4],'little')
        P('%s word@0x%04X = 0x%08x  imm=%d rd=x%d addi_zero=%s'%(nm_,off,w,(w>>20)&0xfff,(w>>7)&31,(w&0x7f)==0x13 and ((w>>12)&7)==0 and ((w>>15)&31)==0))
P('---- CRC32 trailer ----')
P('C0 trailer=%s crc32_le(bios[:-4])=%s match=%s'%(c0[-4:].hex(),zlib.crc32(c0[:-4]).to_bytes(4,'little').hex(),c0[-4:]==zlib.crc32(c0[:-4]).to_bytes(4,'little')))
crc_hits=0
for i in range(12):
    rr,_=decrom(qdir(i)+'/soc/gateware/sim_rom.init')
    calc=zlib.crc32(rr[:-4]).to_bytes(4,'little'); ok=calc==rr[-4:]; crc_hits+=ok
    P('q%02d bytes=%d trailer=%s crc32_le=%s match=%s'%(i,len(rr),rr[-4:].hex(),calc.hex(),ok))
P('CRC hits = %d/13'%(crc_hits+int(c0[-4:]==zlib.crc32(c0[:-4]).to_bytes(4,'little'))))
P('C0 imm==9 whole-file:',find_imm(c0,9),' inside session:',find_imm(c0,9,SR_C[0],SR_C[0]+SR_C[1]))
P('A0 imm==9 whole-file:',find_imm(a0,9),' inside session:',find_imm(a0,9,SR_A[0],SR_A[0]+SR_A[1]))
P('---- per-question prompt_tokens & imm & reconstruct ----')
all_eq=True; imm_eq=True
for i in range(12):
    d=qdir(i)
    src=ARCH+'/%02d/image-manifest.json'%i
    j=json.load(open(src,encoding='utf-8')); pt=j.get('prompt_tokens')
    L=len(pt) if pt is not None else None
    rr,_=decrom(d+'/soc/gateware/sim_rom.init')
    imms=[(o,w) for o,w in find_imm(rr,L if L is not None else -1,SR_C[0],SR_C[0]+SR_C[1])]
    bb=bytearray(c0); locs=find_imm(bb,9,SR_C[0],SR_C[0]+SR_C[1])
    if len(locs)!=2: P('!! q%02d locs != 2'%i,locs)
    for o,rd in locs:
        w=int.from_bytes(bb[o:o+4],'little'); w=(w & 0x000fffff) | ((L&0xfff)<<20); bb[o:o+4]=w.to_bytes(4,'little')
    bb[-4:]=zlib.crc32(bytes(bb[:-4])).to_bytes(4,'little')
    eq=bytes(bb)==rr; all_eq&=eq
    imm_eq &= (len(imms)==2 and all(v==L for _,v in imms))
    cl=open(ARCH+'/%02d/console.log'%i,encoding='utf-8',errors='replace').read()
    beg=[x for x in cl.splitlines() if 'STUDENT_NATIVE_CPU_BEGIN' in x]
    P('q%02d len=%s imm=%s recalc_crc=%s arch_crc=%s recon_eq=%s begin=%s'%(i,L,imms,bytes(bb[-4:]).hex(),rr[-4:].hex(),eq,beg[0].strip() if beg else 'NONE'))
P('ALL_12_RECON_EQ_ARCHIVE =',all_eq); P('ALL_12_ARCH_IMM_EQ_LEN =',imm_eq)
P('---- symbol sets (TF5) ----')
for filt,name in (('tT','t/T'),('tTwW','t/T/w/W'),('all','all')):
    dc={s[3]:s for s in nm(W+'/build/C0/software/bios/bios.elf') if filt=='all' or s[2] in filt}
    da={s[3]:s for s in nm(W+'/build/A0/software/bios/bios.elf') if filt=='all' or s[2] in filt}
    common=sorted(set(dc)&set(da))
    ad=sum(1 for k in common if dc[k][0]!=da[k][0]); sd=sum(1 for k in common if dc[k][1]!=da[k][1])
    P('symbol set %-8s common=%d addr_diff=%d size_diff=%d'%(name,len(common),ad,sd))
csv='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S4/A/pin/symbols.csv'
P('A symbols.csv exists:',os.path.exists(csv))
if os.path.exists(csv):
    lines=open(csv,encoding='utf-8').read().splitlines(); P(' header:',lines[0],' rows=',len(lines)-1)
open(W+'/out/s4a2/tf2-analyze.txt','w',encoding='utf-8').write('\n'.join(OUT)+'\n')
P('wrote',W+'/out/s4a2/tf2-analyze.txt')