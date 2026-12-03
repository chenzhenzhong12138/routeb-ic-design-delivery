#!/bin/bash
set -u
S="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources"
mkdir -p ~/t9/tree/build
cp -a "$S/build/vexriscv-profiles" ~/t9/tree/build/
ls -l ~/t9/tree/build/vexriscv-profiles/
