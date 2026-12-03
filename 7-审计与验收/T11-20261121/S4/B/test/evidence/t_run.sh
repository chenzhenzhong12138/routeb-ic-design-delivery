#!/bin/bash
set -u
W=/mnt/d/RouteB-work/T11-20261121-S4
BID=TB0
R=$W/runs/T_$BID
rm -rf $R; mkdir -p $R
cp -r $W/preflight/. $R/
cp $W/build/$BID/sim_rom.init $R/sim_rom.init
cd $R
pgrep -x -c Vsim > pgrep_before.txt
./Vsim < /dev/null > console.log 2>&1 &
P=$!
for i in $(seq 1 400); do if grep -q STUDENT_NATIVE_CPU_COMPLETE console.log 2>/dev/null; then break; fi; sleep 0.2; done
sleep 0.3
kill $P 2>/dev/null; wait $P 2>/dev/null
pgrep -x -c Vsim > pgrep_after.txt
echo "pgrep before/after: $(cat pgrep_before.txt)/$(cat pgrep_after.txt)"
grep -E 'STUDENT_NATIVE_CPU' console.log
echo "token_lines=$(grep -c STUDENT_NATIVE_TOKEN console.log)"
tr -d '\r' < console.log | python3 -c 'import sys;sys.path.insert(0,"/mnt/d/RouteB-work/T11-20261121-S4/tools");from norm_console import norm;b,*_=norm(sys.stdin.read());sys.stdout.write(b)' > console.norm
echo "norm_sha256: $(sha256sum console.norm | cut -d" " -f1)"
echo "--- ref digest 1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8"
