#!/usr/bin/env python3
# per-question rom generator: symbol-range + instruction-pattern, no bare offsets
import subprocess,sys,zlib,os
def nm(elf):
    o=subprocess.run(['riscv64-unknown-elf-nm','-n','-S','--defined-only',elf],capture_output=True,text=True).stdout
    r=[]
    for ln in o.splitlines():
        p=ln.split()
        if len(p)==4:
            try: r.append((int(p[0],16),int(p[1],16),p[2],p[3]))
            except: pass
    return r
def sites(bios,elf,cur):
    lo=hi=None
    for a,s,t,n in nm(elf):
        if n=='student_mini_native_session': lo,hi=a,a+s
    assert lo is not None,'symbol missing'
    out=[]
    for o in range(lo,hi-3,4):
        w=int.from_bytes(bios[o:o+4],'little')
        if (w&0x7f)==0x13 and ((w>>12)&7)==0 and ((w>>15)&31)==0 and ((w>>7)&31) in (11,12) and ((w>>20)&0xfff)==cur:
            out.append((o,(w>>7)&31))
    return out
def patch(bios,elf,L,cur=9):
    b=bytearray(bios); s=sites(b,elf,cur)
    assert len(s)==2,('sites=%r'%s)
    for o,rd in s:
        w=int.from_bytes(b[o:o+4],'little'); w=(w&0x000fffff)|((L&0xfff)<<20); b[o:o+4]=w.to_bytes(4,'little')
    b[-4:]=zlib.crc32(bytes(b[:-4])).to_bytes(4,'little')
    return bytes(b),s
def toinit(bios,path):
    with open(path,'w') as f:
        for i in range(0,len(bios),4): f.write('%08x\n'%int.from_bytes(bios[i:i+4],'little'))
if __name__=='__main__':
    elf,inp,out,L=[sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4])]
    bios=open(inp,'rb').read()
    b,s=patch(bios,elf,L)
    toinit(b,out)
    print('in=%s bytes=%d sites=%r L=%d out=%s bytes=%d'%(inp,len(bios),s,L,out,len(b)))
