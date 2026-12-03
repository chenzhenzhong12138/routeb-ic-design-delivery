#!/bin/bash
set -u
S="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources"
cat "$S/integration/litex/native_nano_bios/student_mini_native_session.c"
echo "=== q00 golden cpu-console ==="
G="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/Nano冻结问题双端验收-20261108"
ls "$G" | head -5; ls "$G/00" 2>&1
echo "--- golden head 3 ---"
head -3 "$G/00/cpu-console.log" 2>&1
echo "--- q09 image ---"
ls -l "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/Nano冻结问题GPU目标-20261108/09/image"
