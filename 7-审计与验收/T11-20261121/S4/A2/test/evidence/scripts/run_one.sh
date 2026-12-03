#!/bin/bash
# tester S4-A2: serial Vsim runs, kill on CPU_COMPLETE, record wall_s / pgrep / digest
set -u
W=/mnt/d/RouteB-work/T11-20261121-S4
P=$W/preflight
run_one(){
  name=$1; rom=$2; memq=$3
  d=$W/test-s4a2/runs/$name
  rm -rf "$d"; mkdir -p "$d"
  cp -r $P/. "$d"/
  cp "$rom" "$d/sim_rom.init"
  if [ -n "$memq" ]; then
    for f in sim_mem.init sim_mem_1.init sim_mem_2.init sim_mem_3.init sim_mem_4.init sim_sram.init; do
      cp $W/images/$memq/$f "$d/$f"
    done
  fi
  cd "$d" || return
  pgrep -x -c Vsim > pgrep_before.txt 2>/dev/null || echo 0 > pgrep_before.txt
  t0=$(date +%s%N)
  ./Vsim < /dev/null > console.log 2>&1 &
  vp=$!
  for i in $(seq 1 480); do
    grep -q STUDENT_NATIVE_CPU_COMPLETE console.log 2>/dev/null && break
    kill -0 $vp 2>/dev/null || break
    sleep 0.25
  done
  sleep 0.5
  kill $vp 2>/dev/null
  wait $vp 2>/dev/null
  t1=$(date +%s%N)
  ms=$(( (t1-t0)/1000000 ))
  pgrep -x -c Vsim > pgrep_after.txt 2>/dev/null || echo 0 > pgrep_after.txt
  tr -d '\r' < console.log | python3 -c "import sys;sys.path.insert(0,'$W/tools');from norm_console import norm;b,*_=norm(sys.stdin.read());sys.stdout.write(b)" > console.norm
  dg=$(sha256sum console.norm | cut -d' ' -f1)
  tok=$(grep -o 'STUDENT_NATIVE_TOKEN step=[0-9]* token=[0-9]*' console.log | sed 's/.*token=//' | tr '\n' ' ')
  comp=$(grep -o 'STUDENT_NATIVE_CPU_COMPLETE.*' console.log | head -1)
  cpu=$(grep -o 'STUDENT_NATIVE_CPU_STATS.*' console.log | head -1)
  echo "RUN|$name|rom=$(basename $rom)|mem=$memq|wall_ms=$ms|pgrep=$(cat pgrep_before.txt)/$(cat pgrep_after.txt)|digest=$dg|tokens=$tok|$comp|$cpu"
}
run_one q03_arch   /mnt/d/RouteB-work/T11-20261121-S4/images/q03/sim_rom.init q03
run_one q08_arch   /mnt/d/RouteB-work/T11-20261121-S4/images/q08/sim_rom.init q08
run_one cand_q03   /mnt/d/RouteB-work/T11-20261121-S4/test-s4a2/roms/A0_q03.init q03
run_one re_C_norm  /mnt/d/RouteB-work/T11-20261121-S4/test-s4a2/clean/build/C-norm/sim_rom.init ""
run_one re_A_norm  /mnt/d/RouteB-work/T11-20261121-S4/test-s4a2/clean/build/A-norm/sim_rom.init ""
echo "PGREP_FINAL_Vsim=$(pgrep -x -c Vsim || echo 0) native_nano=$(pgrep -x -c native_nano || echo 0)"
