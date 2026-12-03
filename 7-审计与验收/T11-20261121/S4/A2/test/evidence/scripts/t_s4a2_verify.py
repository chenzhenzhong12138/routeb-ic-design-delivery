#!/usr/bin/env python3
import re,os,json
W='/mnt/d/RouteB-work/T11-20261121-S4'
ARCH='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703'
def toks(p):
    t=open(p,encoding='utf-8',errors='replace').read()
    return [int(x) for x in re.findall(r'STUDENT_NATIVE_TOKEN step=\d+ token=(\d+)',t)]
def keylines(p,pat):
    t=open(p,encoding='utf-8',errors='replace').read()
    return [l.strip() for l in t.splitlines() if re.search(pat,l)]
P=lambda *a: print(*a)
for q in ('03','08'):
    a=toks(ARCH+'/'+q+'/console.log')
    r=toks(W+'/test-s4a2/runs/q%s_arch/console.log'%q)
    P('q%s archive(%d)=%s'%(q,len(a),a)); P('q%s rerun  (%d)=%s  equal=%s'%(q,len(r),r,r==a))
    P('   archive complete:',keylines(ARCH+'/'+q+'/console.log','CPU_COMPLETE')[0] if keylines(ARCH+'/'+q+'/console.log','CPU_COMPLETE') else 'NONE')
    P('   rerun   complete:',keylines(W+'/test-s4a2/runs/q%s_arch/console.log'%q,'CPU_COMPLETE')[0])
a3=toks(ARCH+'/03/console.log'); c3=toks(W+'/test-s4a2/runs/cand_q03/console.log')
P('cand_q03 (%d)=%s equal_archive=%s'%(len(c3),c3,c3==a3))
P('cand_q03 complete:',keylines(W+'/test-s4a2/runs/cand_q03/console.log','CPU_COMPLETE')[0])
for n in ('q03_arch','q08_arch','cand_q03','re_C_norm','re_A_norm'):
    ls=keylines(W+'/test-s4a2/runs/%s/console.log'%n,r'cycles|CPU_|COMPLETE')
    P('-- %s lines: %s'%(n,[l for l in ls if 'TOKEN' not in l][:6]))
P('=== A runs/C-norm console stats lines ===')
P([l for l in keylines(W+'/runs/C-norm/console.log',r'cycles|CPU_') if 'TOKEN' not in l][:6])
P('=== q08 archive rom vs C0 ===')
c0=open(W+'/build/C0/software/bios/bios.bin','rb').read()
def dec(p):
    b=bytearray()
    for ln in open(p):
        ln=ln.strip()
        if ln: b+=int(ln,16).to_bytes(4,'little')
    return bytes(b)
r8=dec('/mnt/d/RouteB-cold/T11-20261121T0710Z/8-本轮实验/nano-fixedrom-frozen-combo-8-1794287094120246911/soc/gateware/sim_rom.init')
P('q08 rom==C0:',r8==c0,'diffbytes=',sum(1 for i in range(len(c0)) if c0[i]!=r8[i]))
