#!/usr/bin/env python3
"""tester 独立复跑器：只 kill 自己 setsid 起的进程组；pgrep 前后必须为 0；300 s 上限。"""
import os,sys,json,shutil,subprocess,hashlib,time,argparse,signal,re
CAP=300
TOKEN_RE=re.compile(r'^STUDENT_NATIVE_TOKEN step=(\d+) token=(\d+) elapsed_cycles=(\S+) hidden=(\S+) logits=(\S+)$')
CPU_RE=re.compile(r'^STUDENT_NATIVE_CPU status=(\d+) count=(\d+) cycles=(\d+):(\d+) instructions=(\d+):(\d+) ibus_bytes=(\d+):(\d+) dbus_bytes=(\d+):(\d+) dma_bytes=(\d+):(\d+)')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
def pgr():
    o=subprocess.run('pgrep -x -c Vsim',shell=True,capture_output=True,text=True)
    return (o.stdout.strip() or '0')
ap=argparse.ArgumentParser()
ap.add_argument('--root',required=True); ap.add_argument('--bid',required=True)
ap.add_argument('--q',required=True); ap.add_argument('--out',required=True)
a=ap.parse_args()
q='q'+a.q if not a.q.startswith('q') else a.q
R=a.out
assert not os.path.exists(R),'out dir must be fresh: '+R
PF=a.root+'/preflight'; rom='%s/build/%s/rom/%s.init'%(a.root,a.bid,q)
os.makedirs(R)
for fn in os.listdir(PF):
    s=os.path.join(PF,fn)
    shutil.copytree(s,os.path.join(R,fn)) if os.path.isdir(s) else shutil.copy2(s,os.path.join(R,fn))
shutil.copy2(rom,R+'/sim_rom.init')
for fn in ('sim_mem.init','sim_mem_1.init','sim_mem_2.init','sim_mem_3.init','sim_mem_4.init','sim_sram.init'):
    shutil.copy2('%s/images/%s/%s'%(a.root,q,fn),R+'/'+fn)
os.chmod(R+'/Vsim',0o755)
pre=pgr(); open(R+'/pgrep_before.txt','w').write(pre+'\n')
if int(pre)>0:
    print(json.dumps({'error':'VSIM_ALREADY_RUNNING','pgrep_before':pre})); sys.exit(2)
log=R+'/console.log'; t0=time.time(); done=False; timedout=False
with open(log,'wb') as fo:
    p=subprocess.Popen(['./Vsim'],cwd=R,stdin=subprocess.DEVNULL,stdout=fo,stderr=subprocess.STDOUT,preexec_fn=os.setsid)
    pid=p.pid; open(R+'/vsim.pid','w').write(str(pid)+'\n')
    while time.time()-t0<CAP:
        time.sleep(1.0)
        try: txt=open(log,encoding='utf-8',errors='replace').read()
        except Exception: txt=''
        if 'STUDENT_NATIVE_CPU_COMPLETE' in txt: done=True; time.sleep(1.5); break
        if p.poll() is not None: done=True; break
    else: timedout=True
    try: os.killpg(os.getpgid(pid),signal.SIGTERM)
    except ProcessLookupError: pass
    try: p.wait(timeout=15)
    except Exception: p.kill()
post=pgr(); open(R+'/pgrep_after.txt','w').write(post+'\n')
subprocess.run("tr -d '\\r' < console.log > console.raw",shell=True,cwd=R)
subprocess.run('python3 %s/tools/norm_console.py console.raw console.norm'%a.root,shell=True,cwd=R,capture_output=True,text=True)
dig=open(R+'/console.norm.digest').read().strip()
raw=open(R+'/console.raw',encoding='utf-8',errors='replace').read()
ex={'bid':a.bid,'q':q,'wall_s':round(time.time()-t0,1),'complete':done,'timeout':timedout,'pid':pid,
    'pgrep_before':pre,'pgrep_after':post,'digest':dig,'steps':[],'cpu_raw':None,'cpu':None,
    'complete_line':None,'n_token':0,'n_hidden':0,'n_logits':0,'anomaly':[],
    'rom_sha':sha(R+'/sim_rom.init'),'bios_sha':sha('%s/build/%s/software/bios/bios.bin'%(a.root,a.bid)),
    'vsim_sha':sha(R+'/Vsim'),'tester':'tester-12q independent run'}
for ln in raw.splitlines():
    m=TOKEN_RE.match(ln)
    if m:
        s,t,el,h,l=m.groups(); hh,ll=h.split(','),l.split(',')
        ex['n_token']+=1; ex['n_hidden']+=len(hh); ex['n_logits']+=len(ll)
        if len(hh)!=16 or len(ll)!=256: ex['anomaly'].append('width step=%s'%s)
        ex['steps'].append({'step':int(s),'token':int(t),'elapsed':int(el.split(':')[-1]),'hidden_n':len(hh),'logits_n':len(ll)}); continue
    if ln.startswith('STUDENT_NATIVE_CPU_COMPLETE '): ex['complete_line']=ln.strip(); continue
    m=CPU_RE.match(ln)
    if m:
        g=[int(x) for x in m.groups()]; ex['cpu_raw']=ln.strip()
        ex['cpu']={'status':g[0],'count':g[1],'cycles':g[3],'instructions':g[5],'ibus_bytes':g[7],'dbus_bytes':g[9],'dma_bytes':g[11]}
ex['steps'].sort(key=lambda s:s['step'])
ex['tokens']=[s['token'] for s in ex['steps']]
if ex['steps']:
    ex['ttft']=ex['steps'][0]['elapsed']
    d=[ex['steps'][i+1]['elapsed']-ex['steps'][i]['elapsed'] for i in range(len(ex['steps'])-1)]
    ex['decode']=(sum(d)/len(d)) if d else None
else: ex['ttft']=None; ex['decode']=None
ex['nonempty_ok']=(ex['n_token']>0 and ex['n_hidden']>0 and ex['n_logits']>0 and not ex['anomaly'])
json.dump(ex,open(R+'/run.json','w'),ensure_ascii=False,indent=1)
print(json.dumps({k:ex[k] for k in ('bid','q','complete','timeout','pid','pgrep_before','pgrep_after','digest','n_token','n_hidden','n_logits','ttft','decode','tokens','nonempty_ok','rom_sha','bios_sha','vsim_sha')},ensure_ascii=False))
