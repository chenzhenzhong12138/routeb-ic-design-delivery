
import json, collections
def load(p):
    rows=[]
    for ln in open(p, encoding='utf-8'):
        ln=ln.strip()
        if not ln: continue
        n,a,s=ln.rsplit(',',2)
        rows.append({'name':n,'addr':int(a,16),'size':int(s,16)})
    return rows
C0=load('/mnt/d/RouteB-work/T11-20261121-S6/tc/sym/C0.csv')
B0=load('/mnt/d/RouteB-work/T11-20261121-S6/tc/sym/B0.csv')
Cp=load('/mnt/d/RouteB-work/T11-20261121-S6/tc/sym/Cp.csv')
def byname(rs):
    d=collections.defaultdict(list)
    for r in rs: d[r['name']].append(r)
    for k in d: d[k].sort(key=lambda r:r['addr'])
    return d
n0,nb,np_=byname(C0),byname(B0),byname(Cp)
def one(d,k):
    v=d.get(k) or []
    return v[0] if v else None
def pair(ra,rb):
    if len(ra)==len(rb): return list(zip(ra,rb))
    return []
common=[]
for name in sorted(set(n0)|set(nb)):
    for x,y in pair(n0.get(name,[]),nb.get(name,[])): common.append(name)
only_one=[(name,'C0' if name in n0 else 'B0') for name in sorted(set(n0)|set(nb)) if not pair(n0.get(name,[]),nb.get(name,[]))]
res={'counts':{'C0':len(C0),'B0':len(B0),'Cp':len(Cp)},'common_C0_B0':len(common),'only_one_side':only_one}
def cmp_vs(A,B,label):
    rows=[]
    for name in sorted(set(A)|set(B)):
        for x,y in pair(A.get(name,[]),B.get(name,[])):
            rows.append({'name':name,'d_addr':y['addr']-x['addr'],'d_size':y['size']-x['size'],
                         'addr_a':x['addr'],'addr_b':y['addr'],'size_a':x['size'],'size_b':y['size']})
    bad=[r for r in rows if not(r['d_addr']==0 and r['d_size']==0)]
    return {'label':label,'instances':len(rows),'ok':len(rows)-len(bad),'bad':bad,'rows':rows}
res['cp_vs_b0']=cmp_vs(np_,nb,'Cp_vs_B0')
res['c0_vs_b0']=cmp_vs(n0,nb,'C0_vs_B0')
def s(d,k):
    v=one(d,k); return None if v is None else {'addr':hex(v['addr']),'addr_d':v['addr'],'size':v['size'],'size_hex':hex(v['size'])}
res['key']={k:{'C0':s(n0,k),'B0':s(nb,k),'Cp':s(np_,k)} for k in
  ['mini_native_scalar_expert','mini_native_scalar_attention.part.0','mini_native_scalar_attention','bf16_scaled.part.0','matmul','norm','rope','mini_native_generate']}
def win(d):
    return [(hex(r['addr']),r['name'],hex(r['size'])) for r in sorted([x for n in d for x in d[n]],key=lambda r:r['addr']) if 0x3000<=r['addr']<=0x3a00]
res['order_window']={'C0':win(n0),'B0':win(nb),'Cp':win(np_)}
e0=one(n0,'mini_native_scalar_expert'); eb=one(nb,'mini_native_scalar_expert'); ep=one(np_,'mini_native_scalar_expert')
head_need=eb['addr']-e0['addr']
a0=one(n0,'mini_native_scalar_attention.part.0'); ab=one(nb,'mini_native_scalar_attention.part.0')
res['arith']={'expert_C0':[hex(e0['addr']),e0['size']],'expert_B0':[hex(eb['addr']),eb['size']],'expert_Cp':[hex(ep['addr']),ep['size']],
  'head_need':head_need,'head_words':head_need//4,'budget_528':528,'shortfall':528-head_need,
  'total_if_1520_tail160':45996+head_need+160,'T':46524,
  'expert_size_C0_plus_528':e0['size']+528,'expert_size_B0':eb['size'],
  'ap_C0':hex(a0['addr']),'ap_B0':hex(ab['addr']),'ap_need_shift':ab['addr']-a0['addr'],
  'ap_delta_vs_B0_in_Cp':one(np_,'mini_native_scalar_attention.part.0')['addr']-ab['addr'],
  'bf16_adjacent': (one(nb,'bf16_scaled.part.0')['addr']+one(nb,'bf16_scaled.part.0')['size']==eb['addr']),
  'matmul_Cp':hex(one(np_,'matmul')['addr']),'matmul_B0':hex(one(nb,'matmul')['addr'])}
m=one(nb,'matmul')['addr']
res['tail']={'from_matmul_instances':sum(1 for r in res['cp_vs_b0']['rows'] if r['addr_b']>=m),
  'from_matmul_bad':[r['name'] for r in res['cp_vs_b0']['bad'] if r['addr_b']>=m]}
# monotonicity C0 -> Cp
minshift=None; neg=[]
for name in set(n0)&set(np_):
    for x,y in pair(n0[name],np_[name]):
        d=y['addr']-x['addr']
        minshift=d if minshift is None else min(minshift,d)
        if d<0: neg.append((name,x['addr'],y['addr']))
res['mono']={'min_shift_C0_to_Cp':minshift,'negatives':neg}
json.dump(res, open('/mnt/d/RouteB-work/T11-20261121-S6/tc/analysis.json','w'), indent=1, ensure_ascii=False)
print('COUNTS',res['counts'],'common_C0_B0',res['common_C0_B0'],'only_one',res['only_one_side'])
print('CP_VS_B0',res['cp_vs_b0']['instances'],'ok',res['cp_vs_b0']['ok'],json.dumps(res['cp_vs_b0']['bad'],ensure_ascii=False))
print('C0_VS_B0',res['c0_vs_b0']['instances'],'ok',res['c0_vs_b0']['ok'])
print('KEY',json.dumps(res['key'],ensure_ascii=False))
print('ARITH',json.dumps(res['arith'],ensure_ascii=False))
print('TAIL',json.dumps(res['tail'],ensure_ascii=False))
print('MONO',json.dumps(res['mono'],ensure_ascii=False))
print('ORDER_C0',json.dumps(res['order_window']['C0'],ensure_ascii=False))
print('ORDER_B0',json.dumps(res['order_window']['B0'],ensure_ascii=False))
print('ORDER_CP',json.dumps(res['order_window']['Cp'],ensure_ascii=False))
