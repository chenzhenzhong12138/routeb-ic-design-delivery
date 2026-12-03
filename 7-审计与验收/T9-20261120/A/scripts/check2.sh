#!/bin/bash
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
A="$R/7-审计与验收/T9-20261120/A"
echo "=== venv python3? ==="
ls -l ~/t9/venv/bin/python3 2>&1
echo "=== locked verilator? ==="
ls -l "$R/9-GPU复现/locked-verilator-5.040/bin/verilator" 2>&1
find "$R/9-GPU复现/locked-verilator-5.040" -maxdepth 3 -name 'verilator*' -type f 2>/dev/null | head -5
