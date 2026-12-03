#!/bin/bash
WS="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
cd "$WS"
echo "=== [A] 引用扫描：交付树内是否还有文件提到被搬走的东西 ==="
for kw in "nanoprobe" "T11-20261121-S1-work" "S1/work"; do
  echo "--- keyword: $kw ---"
  grep -rIl --exclude-dir=8-本轮实验 --exclude-dir=.git "$kw" . 2>/dev/null | head -20
done
echo
echo "=== [B] S1 报告里的死链 ==="
python3 - <<'PY'
import re,os
base="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121"
for doc in ["S1/S1-REPORT.md","S1/S1-HANDOFF.md","S1/_relay/housekeeping.md"]:
    p=os.path.join(base,doc)
    if not os.path.exists(p): continue
    t=open(p,encoding="utf-8").read()
    refs=sorted(set(re.findall(r"S1/[A-Za-z0-9_\-]+(?:/[A-Za-z0-9_.\-]+)*",t)))
    miss=[r for r in refs if not os.path.exists(os.path.join(base,r))]
    print(f"{doc}: refs={len(refs)} missing={len(miss)} {miss}")
PY
echo
echo "=== [C] 关键证据文件 SHA 抽验（应与封存记录一致）==="
sha256sum \
  "8-本轮实验/nano-fixedrom-baseline-1794284177187099883/soc/gateware/obj_dir/Vsim" \
  "8-本轮实验/历史原始证据归档/native-nano/"*/ptq.npz \
  "8-本轮实验/nano-fixedrom-baseline-1794284177187099883/soc/software/bios/bios.bin" 2>/dev/null | awk '{print substr($1,1,16)"  "$2}'
echo
echo "=== [D] S1 结果文件行数/摘要 ==="
wc -l 7-审计与验收/T11-20261121/S1/T-B/results.csv 7-审计与验收/T11-20261121/S1/T-D/parent-12.csv
md5sum 7-审计与验收/T11-20261121/S1/T-B/results.csv 7-审计与验收/T11-20261121/S1/T-C/results.json 2>/dev/null
echo
echo "=== [E] Vsim 进程 ==="
pgrep -c Vsim || echo 0
