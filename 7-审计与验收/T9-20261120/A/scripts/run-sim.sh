#!/bin/bash
set -u
O=~/t9/out/A-parent-q00
G=$O/work/soc/gateware
cd $G
timeout -s TERM 600 ./obj_dir/Vsim > $O/console.log 2>&1
echo "rc=$?"
grep -c STUDENT_NATIVE_TOKEN $O/console.log || true
grep -E "STUDENT_NATIVE_CPU |STUDENT_NATIVE_CPU_COMPLETE" $O/console.log | head -3
head -3 $O/console.log
