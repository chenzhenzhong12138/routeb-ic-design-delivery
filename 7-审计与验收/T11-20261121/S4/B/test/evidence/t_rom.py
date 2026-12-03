import subprocess, json, zlib, struct
W='/mnt/d/RouteB-work/T11-20261121-S4'
NM='riscv64-unknown-elf-nm'
def symrange(bid, name):
    elf=W+'/build/'+bid+'/software/bios/bios.elf'
    o=subprocess.run([NM,'-n','-S','--defined-only',elf],capture_output=True,text=True).stdout
    for ln in o.splitlines():
        p=ln.split()
        if len(p)==4 and p[3]==name: return int(p[0],16), int(p[1],16)
    return None,None
def scan(buf, lo, hi, imm):
    hits=[]
    for off in range(lo, hi, 4):
        w=struct.unpack_from('<I', buf, off)[0]
        op=w & 0x7f; rd=(w>>7)&0x1f; f3=(w>>12)&0x7; rs1=(w>>15)&0x1f; im=w>>20
        if im>=0x800: im-=0x1000
        if op==0x13 and f3==0 and rs1==0 and rd in (11,12) and im==imm: hits.append(hex(off))
    return hits
out={}
for bid,path,size in [('A0',W+'/build/A0/software/bios/bios.bin',46132),('C0par',W+'/build/C0/software/bios/bios.bin',45996)]:
    b=open(path,'rb').read()
    s,e=symrange(bid if bid=='A0' else 'C0','student_mini_native_session')
    insym=scan(b,s,s+e,9) if s is not None else None
    full=scan(b,0,len(b),9)
    crc_ok=None
    try:
        crc_ok = (zlib.crc32(b[:-4]) & 0xffffffff) == struct.unpack('<I', b[-4:])[0]
    except Exception as ex: crc_ok=str(ex)
    out[bid]={'bytes':len(b),'expected_size':size,'size_ok':len(b)==size,
              'sym':{'name':'student_mini_native_session','addr':hex(s) if s is not None else None,'size':hex(e) if e is not None else None},
              'addi_imm9_in_symbol':insym,'count_in_symbol':len(insym) if insym is not None else None,
              'addi_imm9_whole_file':full,'count_whole_file':len(full),
              'extra_hits_outside_symbol':[h for h in full if h not in (insym or [])],
              'tail4_hex':b[-4:].hex(),'crc32_of_prefix_ok':crc_ok,
              'crc32_prefix':hex(zlib.crc32(b[:-4]) & 0xffffffff)}
json.dump(out,open('/mnt/d/RouteB-work/T11-20261121-S4/tester/t_rom.json','w'),indent=1)
print(json.dumps(out,indent=1))
