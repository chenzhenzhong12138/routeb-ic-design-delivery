#!/bin/bash
set -u
O=~/t9/out/A-cand-q00
echo "=== cand console ==="; head -5 $O/console.log 2>&1; wc -l $O/console.log 2>&1
echo "=== cand sim exists ==="; ls -l $O/work/soc/gateware/obj_dir/Vsim 2>&1
echo "=== modules dir ==="; ls -d $O/work/soc/gateware/modules 2>&1
