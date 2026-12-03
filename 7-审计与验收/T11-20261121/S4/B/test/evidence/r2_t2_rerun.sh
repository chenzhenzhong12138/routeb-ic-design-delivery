#!/bin/bash
set -u
W=/mnt/d/RouteB-work/T11-20261121-S4
for BID in Cp Vp; do
  R=$W/runs/T2_$BID
  rm -rf $R; mkdir -p $R
  cp -r $W/preflight/. $R/
  cp $W/build/$BID/sim_rom.init $R/sim_rom.init
  echo "=== $BID rom_sha=$(sha256sum $W/build/$BID/sim_rom.init | cut -c1-16) build_rom_bytes=$(( $(stat -c%s $W/build/$BID/sim_rom.init) / 9 * 4 ))"
  cd $R
  pgrep -x -c Vsim > pgrep_before.txt || true
  ./Vsim < /dev/null > console.log 2>&1 &
  P=$!
  for i in $(seq 1 400); do if grep -q STUDENT_NATIVE_CPU_COMPLETE console.log 2>/dev/null; then break; fi; sleep 0.2; done
  sleep 0.3
  kill $P 2>/dev/null; wait $P 2>/dev/null
  pgrep -x -c Vsim > pgrep_after.txt || true
  echo "pgrep $(cat pgrep_before.txt)/$(cat pgrep_after.txt)"
  grep -E 'STUDENT_NATIVE_CPU status|STUDENT_NATIVE_CPU_COMPLETE' console.log
  tr -d '\r' < console.log | python3 -c 'import sys;sys.path.insert(0,"/mnt/d/RouteB-work/T11-20261121-S4/tools");from norm_console import norm;b,*_=norm(sys.stdin.read());sys.stdout.write(b)' > console.norm
  echo "norm_sha256=$(sha256sum console.norm | cut -c1-64)"
  cd $W
done
