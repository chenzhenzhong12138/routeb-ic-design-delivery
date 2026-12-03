#!/bin/bash
set -e
MY="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S7-artifact12/20261124T095634Z-t11-s7-artifact12/B/verify/repro/root"
REP="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S7-artifact12/20261124T095634Z-t11-s7-artifact12/B/verify/repro"
TR="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S7-artifact12/20261124T095634Z-t11-s7-artifact12/B/verify/evidence/tester_run.py"
python3 "$TR" --root "$MY" --bid A0 --q 09 --out "$REP/q09/A0"
echo "--- serial gate"
sleep 2
python3 "$TR" --root "$MY" --bid M0 --q 09 --out "$REP/q09/M0"
echo "--- pgrep after all"
pgrep -x -c Vsim || true
