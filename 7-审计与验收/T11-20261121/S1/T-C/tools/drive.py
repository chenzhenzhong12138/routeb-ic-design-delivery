#!/usr/bin/env python3
import os,sys,subprocess,hashlib,json,re,shutil,time
REPO='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付'
W=REPO+'/7-审计与验收/T11-20261121/S1/work'
TC=REPO+'/7-审计与验收/T11-20261121/S1/T-C'
TB=REPO+'/7-审计与验收/T11-20261121/S1/T-B'
BL=REPO+'/8-本轮实验/nano-fixedrom-baseline-1794284177187099883'
RT=REPO+'/8-本轮实验/NanoCPU可搬移运行包-20261109/clean-runtime/00'
V0DIG='1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8'
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest() if os.path.isfile(p) else 'n/a'
def sh(c): return subprocess.run(c,shell=True,capture_output=True,text=True)
name=sys.argv[1]
B=W+'/build/'+name; R=W+'/runs/'+name; G=TC+'/gates/'+name
if not os.path.isdir(B): subprocess.run(['cp','-a',W+'/build/V0',B],check=True)
mak=B+'/soc/software/include/generated/variables.mak'
t=open(mak).read()
if '/build/V0/' in t: open(mak,'w').write(t.replace('/build/V0/','/build/%s/'%name))
shutil.copy(TC+'/instr/%s/student_mini_native_nano.c'%name, B+'/course/software/student_mini_native_nano.c')
shutil.copy(TC+'/instr/%s/tc_probe.h'%name, B+'/course/software/tc_probe.h')
r=subprocess.run(['make','-j2'],cwd=B+'/soc/software/bios',capture_output=True,text=True)
if r.returncode:
    print('BUILD_FAIL',name); print(r.stdout[-3000:]); print(r.stderr[-3000:]); sys.exit(2)
binp=B+'/soc/software/bios/bios.bin'
os.makedirs(R,exist_ok=True)
for f in os.listdir(BL+'/soc/gateware'):
    if f.endswith('.init') and f!='sim_rom.init': shutil.copy(BL+'/soc/gateware/'+f, R+'/'+f)
shutil.copy(BL+'/soc/gateware/sim_config.js', R+'/sim_config.js')
if not os.path.isfile(R+'/Vsim'): shutil.copy(BL+'/soc/gateware/obj_dir/Vsim', R+'/Vsim')
if not os.path.isdir(R+'/modules'): subprocess.run(['cp','-r',RT+'/modules',R+'/modules'],check=True)
g=sh('python3 %s/tools/gen_init.py %s %s/sim_rom.init'%(TB,binp,R)); print(g.stdout.strip(),g.stderr.strip()[:300])
pre=(sh('pgrep -xc Vsim').stdout.strip() or '0')
if pre!='0': print('PGREP_PRE_BAD',pre); sys.exit(3)
lc=R+'/console.log'
if os.path.exists(lc): os.remove(lc)
fh=open(lc,'w'); p=subprocess.Popen(['./Vsim'],cwd=R,stdout=fh,stderr=subprocess.STDOUT)
t0=time.time(); ok=False
while time.time()-t0<420:
    time.sleep(1)
    try: txt=open(lc,errors='replace').read()
    except Exception: continue
    if txt.count('STUDENT_NATIVE_TOKEN')>=5: ok=True; time.sleep(4); break
if p.poll() is None: p.terminate()
try: p.wait(timeout=20)
except Exception: p.kill()
fh.close()
post=(sh('pgrep -xc Vsim').stdout.strip() or '0')
txt=open(lc,encoding='utf-8',errors='replace').read()
os.makedirs(G,exist_ok=True)
n=sh('python3 %s/tools/norm_console.py %s %s/console.norm'%(TB,lc,G)); print(n.stdout.strip())
dig=open(G+'/console.norm.digest').read().strip()
cyc=re.search(r'cycles=(\d+):(\d+) instructions=(\d+):(\d+)',txt)
S=int(cyc.group(1))*2**32+int(cyc.group(2)); I=int(cyc.group(3))*2**32+int(cyc.group(4))
probes={}
m=re.search(r'^PROBE_TC2 #(.*)$',txt,re.M)
if m:
    for a,b,c in re.findall(r'(\d+):(\d+)/(\d+)',m.group(1)): probes[int(a)]=[int(b),int(c)]
dm=re.search(r'^PROBE_TC4 dump=(\d+)',txt,re.M); dump=int(dm.group(1)) if dm else -1
om=re.search(r'^PROBE_TC4 dump=(\d+) outer=(\d+)',txt,re.M); outer=int(om.group(2)) if om else -1
bm=re.search(r'^PROBE_TC5 bench_pairs=256 cycles=(\d+)',txt,re.M); bench=int(bm.group(1)) if bm else -1
out={'name':name,'s_instr':S,'instr':I,'digest':dig,'bit_exact':dig==V0DIG,'complete':ok,
 'probes':probes,'dump_cost':dump,'outer':outer,'bench_cycles':bench,'overlap_lines':txt.count('STUDENT_NATIVE_PROBE_OVERLAP'),
 'n_token':txt.count('STUDENT_NATIVE_TOKEN'),'pgrep_pre':pre,'pgrep_post':post,'secs':round(time.time()-t0,1),
 'sha':{'source':sha(TC+'/instr/%s/student_mini_native_nano.c'%name),'bios_bin':sha(binp),
        'sim_rom_init':sha(R+'/sim_rom.init'),'console':sha(lc),'console_norm':sha(G+'/console.norm'),'Vsim':sha(R+'/Vsim')},
 'rom_bytes':os.path.getsize(binp)}
os.makedirs(TC+'/raw',exist_ok=True)
open(TC+'/raw/'+name+'.json','w').write(json.dumps(out,indent=1,ensure_ascii=False))
print(json.dumps({k:out[k] for k in ('name','s_instr','bit_exact','complete','dump_cost','bench_cycles','overlap_lines','n_token','pgrep_pre','pgrep_post','secs','rom_bytes')}))
print('probes',json.dumps(probes))
