#!/bin/bash
set -u
Q="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/Nano冻结问题GPU目标-20261108"
H=~/t9/out/host
for q in 00 09; do
  for v in parent candidate; do
    $H/$v-q$q "$Q/$q/image/image.bin" > $H/$v-q$q.txt 2>&1
    echo "$v q$q rc=$?  lines=$(wc -l < $H/$v-q$q.txt)"
  done
done
echo "=== head parent-q00.txt (cut) ==="
cut -c1-120 $H/parent-q00.txt | head -4
echo "=== head candidate-q00.txt (cut) ==="
cut -c1-120 $H/candidate-q00.txt | head -4
