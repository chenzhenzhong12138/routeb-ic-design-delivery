#!/bin/bash
set -u
S="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources"
Q="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/Nano冻结问题GPU目标-20261108"
A="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T9-20261120/A"
mkdir -p ~/t9/out/host
cd ~/t9/src
for v in parent candidate; do
  for q in 00 09; do
    gcc -O2 -std=c11 -ffp-contract=off -fno-fast-math -Wall -Wextra \
        -I"$S/software" -I"$S/software/include" -I"$Q/$q/image" \
        "$v.c" "$S/software/operator_scalar.c" "$A/scripts/driver_host.c" \
        -o ~/t9/out/host/"$v-q$q" 2>~/t9/out/host/"$v-q$q.build.err"
    echo "build $v q$q rc=$?"
    head -6 ~/t9/out/host/"$v-q$q.build.err"
  done
done
ls -l ~/t9/out/host/ | grep -v '\.err'
