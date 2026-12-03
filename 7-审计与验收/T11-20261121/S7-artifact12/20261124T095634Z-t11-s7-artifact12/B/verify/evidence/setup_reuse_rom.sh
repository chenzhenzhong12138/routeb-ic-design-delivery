#!/bin/bash
set -e
MY="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S7-artifact12/20261124T095634Z-t11-s7-artifact12/B/verify/repro/root"
echo "=== regenerate q02/q06 ROM from my own bios copies (for reuse-row bios linkage)"
python3 "$MY/tools/rom12.py" --root "$MY" --bid A0 --questions 02,06 --out "$MY/build/A0/rom"
python3 "$MY/tools/rom12.py" --root "$MY" --bid M0 --questions 02,06 --out "$MY/build/M0/rom"
echo "=== pgrep"
pgrep -x -c Vsim || true
