#!/bin/bash
WS="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
D="$WS/8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703"
python3 - "$D" <<'PY'
import json,sys,os,hashlib
d=sys.argv[1]
for i in range(12):
    p=os.path.join(d,f"{i:02d}","case-status.json")
    j=json.load(open(p,encoding="utf-8"))
    r=j["runs"][0]
    q=j["question"]
    print(f"{i:02d} | qsha={hashlib.sha256(q.encode()).hexdigest()[:8]} | q={q!r} | tokens={'|'.join(map(str,r['tokens']))} | sess={r['session_cycles']} | ttft={r['ttft_cycles']} | instr={r['target_logical_counters']['instructions']}")
PY
