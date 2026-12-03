#!/bin/bash
WS="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
D="$WS/8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703"
python3 - "$D" <<'PY'
import json,sys,os
d=sys.argv[1]
for i in range(12):
    p=os.path.join(d,f"{i:02d}","case-status.json")
    j=json.load(open(p,encoding="utf-8"))
    print(f"{i:02d} bios={j.get('bios_sha256','')[:10]} words={j.get('rom_init_words')} bios_size={j.get('bios_size_bytes')} sim={j.get('simulator_sha256','')[:10]} rtl={j.get('rtl_sha256','')[:10]} cand={j.get('candidate_sha256','')[:10]} rne={j.get('fixed_rne_replacements')}")
p=os.path.join(d,"00","rtl-reuse.json")
print("\nrtl-reuse[00]:", json.dumps(json.load(open(p,encoding="utf-8")),ensure_ascii=False)[:900])
PY
