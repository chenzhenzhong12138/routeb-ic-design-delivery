#!/bin/bash
set -u
S="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources"
echo "=== header ==="
cat "$S/software/include/student_mini_native_nano.h"
echo "=== image.h head 60 ==="
head -60 "$S/../../8-本轮实验/Nano冻结问题GPU目标-20261108/00/image/student_mini_native_image.h" 2>/dev/null || head -60 "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/Nano冻结问题GPU目标-20261108/00/image/student_mini_native_image.h"
