#!/bin/bash
set -u
O=~/t9/out/A-cand-q00
cd $O/work/soc/gateware
timeout -s TERM 900 ./obj_dir/Vsim > $O/console.log 2>&1
echo "cand-sim rc=$? $(date -Is)" >> ~/t9/logs/A-target-run.txt
grep -c STUDENT_NATIVE_TOKEN $O/console.log || true
