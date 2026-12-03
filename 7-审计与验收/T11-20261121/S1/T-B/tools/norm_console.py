#!/usr/bin/env python3
"""bit-exact-v1 归一化（plan.md 2.1）+ 两处已记录的修订：
 (1) FORMAT: hidden/logits 是逗号分隔的 bf16 hex 列表，按元素个数校验（16 / 256），不按字符宽度。
 (2) RULE: STUDENT_NATIVE_CPU status=... 行内含 cycles/instructions/ibus/dbus/dma（都是因变量/计时量），
     按 2.1 "必须丢弃 cycles" 的同一原则只保留 status= 与 count=。严格版另存 console.norm.strict。
"""
import sys, re, hashlib
TOKEN = re.compile(r'^STUDENT_NATIVE_TOKEN step=(\d+) token=(\d+) elapsed_cycles=\S+ hidden=(\S+) logits=(\S+)$')
OPER  = re.compile(r'^STUDENT_NATIVE_OPERATOR op=(\d+) cycles=\S+$')
CPU   = re.compile(r'^STUDENT_NATIVE_CPU status=(\d+) count=(\d+) .*$')
def norm(text, strict=False):
    out=[]; nt=nh=nl=0; an=[]
    for raw in text.split('\n'):
        line=raw.rstrip('\r').rstrip()
        if not line.startswith('STUDENT_NATIVE_'): continue
        m=TOKEN.match(line)
        if m:
            s,t,h,l=m.groups(); nt+=1
            nh+=len(h.split(',')); nl+=len(l.split(','))
            if len(h.split(','))!=16 or len(l.split(','))!=256:
                an.append('width step=%s hidden=%d logits=%d'%(s,len(h.split(',')),len(l.split(','))))
            out.append('TOKEN %s %s %s %s'%(s,t,h,l)); continue
        m=OPER.match(line)
        if m: out.append('OPERATOR %s'%m.group(1)); continue
        m=CPU.match(line)
        if m: out.append(line if strict else 'CPU status=%s count=%s'%m.groups()); continue
        out.append(line)
    return '\n'.join(out)+'\n', nt, nh, nl, an
if __name__=='__main__':
    src,dst=sys.argv[1],sys.argv[2]
    txt=open(src,encoding='utf-8',errors='replace').read()
    body,nt,nh,nl,an=norm(txt)
    open(dst,'w',encoding='utf-8',newline='\n').write(body)
    d=hashlib.sha256(body.encode()).hexdigest()
    open(dst+'.digest','w').write(d+'\n')
    sbody,_,_,_,_=norm(txt,strict=True)
    open(dst+'.strict','w',encoding='utf-8',newline='\n').write(sbody)
    open(dst+'.strict.digest','w').write(hashlib.sha256(sbody.encode()).hexdigest()+'\n')
    print('digest=%s strict=%s n_steps=%d n_hidden=%d n_logits=%d anomaly=%s'%(d,hashlib.sha256(sbody.encode()).hexdigest()[:12],nt,nh,nl,';'.join(an) if an else 'none'))
