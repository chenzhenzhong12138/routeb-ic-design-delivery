#!/bin/bash
set -o pipefail
cd "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S4/C/tools"
python3 -u run12.py 2>&1 | tee run12.log
echo "EXIT=$?"
