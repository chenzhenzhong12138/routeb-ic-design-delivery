
import os,json,datetime
PKG='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/M0-certification/20261124T143319Z-t11-m0-certify/B/M0-candidate'
t=open(PKG+'/README.md',encoding='utf-8').read().splitlines()
print('\n'.join('%d: %s'%(i,l) for i,l in enumerate(t,1) if 28<=i<=42))
print('---ENV 10-20---')
e=open(PKG+'/env/requirements.md',encoding='utf-8').read().splitlines()
print('\n'.join('%d: %s'%(i,l) for i,l in enumerate(e,1) if 8<=i<=20))
OLD={'README.md':8396,'bin/A0/bios.bin':46132,'bin/A0/bios.elf':377340,'bin/C0/bios.bin':45996,'bin/C0/bios.elf':376212,'bin/M0/bios.bin':46332,'bin/M0/bios.elf':377888,'bin/Vsim':11848488,'bin/modules/clocker.so':26840,'bin/modules/ethernet.so':81056,'bin/modules/gmii_ethernet.so':85448,'bin/modules/jtagremote.so':35192,'bin/modules/serial2console.so':30016,'bin/modules/serial2tcp.so':36632,'bin/modules/spdeeprom.so':29208,'bin/modules/xgmii_ethernet.so':93360,'bin/sim.v':622609,'bin/sim_config.js':380,'bin/sim_header.h':615,'bin/sim_init.cpp':972,'bin/sim_mem.init':51,'bin/sim_mem_1.init':557568,'bin/sim_mem_2.init':557568,'bin/sim_mem_3.init':544368,'bin/sim_mem_4.init':540672,'bin/sim_rom.init':103545,'bin/sim_sram.init':0,'docs/limits-and-rollback.md':3826,'docs/relation-to-baselines.md':2600,'env/requirements.md':2856,'images/q09/sim_mem.init':51,'images/q09/sim_mem_1.init':557568,'images/q09/sim_mem_2.init':557568,'images/q09/sim_mem_3.init':544368,'images/q09/sim_mem_4.init':540672,'images/q09/sim_rom.init':103491,'images/q09/sim_sram.init':0,'manifest.json':8888,'repro/log.md':6508,'results/bind12.csv':2902,'results/evidence-index.md':3848,'results/per-question.csv':2353,'results/results.json':2227,'source/A0_V5_nano.c':11721,'source/C0_baseline_combo_nano.c':11195,'source/M0_combined_nano.c':12413,'source/M0_vs_A0.patch':2422,'source/M0_vs_C0.patch':4553,'tools/build4.py':7674,'tools/norm_console.py':2252,'tools/rom12.py':5843,'tools/run1.py':7065}
man=json.load(open(PKG+'/manifest.json',encoding='utf-8'))
new={e['path']:e for e in man['files']}
diff=[]
for r,s in OLD.items():
    if r in ('README.md','env/requirements.md','manifest.json'): continue
    cur=os.path.getsize(os.path.join(PKG,r))
    mt=datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(PKG,r))).isoformat()
    nb=new.get(r,{}).get('bytes')
    if cur!=s or nb!=cur or mt>'2026-11-25T00:19:00': diff.append((r,s,cur,nb,mt))
print('---49_CHECK--- files=',len([r for r in OLD if r not in ('README.md','env/requirements.md','manifest.json')]))
print('SIZE_OR_MTIME_DIFFS=',len(diff),diff[:5])
print('NEW_README_BYTES=',os.path.getsize(PKG+'/README.md'),'NEW_ENV_BYTES=',os.path.getsize(PKG+'/env/requirements.md'))
print('SUM_NEW=',man['expanded_bytes'])
