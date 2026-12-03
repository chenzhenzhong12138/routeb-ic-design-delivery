#!/bin/bash
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
P="$R/8-本轮实验/nano-fixedrom-final-stride_rne15-1794285560216420872/student_mini_native_nano.c"
mkdir -p ~/t9/src ~/t9/out ~/t9/logs
echo "=== parent source ==="
ls -l "$P"
sha256sum "$P"
cp "$P" ~/t9/src/parent.c
wc -c ~/t9/src/parent.c
echo "=== manifest keys ==="
python3 - <<'PY'
import json,os
m=json.load(open("/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/Nano冻结问题GPU目标-20261108/00/image/manifest.json"))
print(sorted(m.keys()))
for k,v in sorted(m.get("bindings",{}).items()):
    if "nano" in k or "software" in k: print(k,v[:16])
print("image_sha256",m.get("image_sha256","")[:16])
PY
