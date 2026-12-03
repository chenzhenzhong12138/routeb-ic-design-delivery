#!/bin/bash
set -u
O=~/t9/out/A-parent-q00
echo "=== status ==="; grep -E '"status"|simulator_path|run_seconds|build_seconds' $O/status.json
echo "=== console (all) ==="; cat $O/console.log 2>&1 | head -20
echo "=== gateware files ==="; ls -1 $O/work/soc/gateware/*.so $O/work/soc/gateware/Vsim 2>&1 | head
echo "=== manual run from gateware ==="
cd $O/work/soc/gateware
timeout -s TERM 120 ./Vsim 2>&1 | tail -20
echo "manual rc=$?"
