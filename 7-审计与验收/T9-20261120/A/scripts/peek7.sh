#!/bin/bash
set -u
O=~/t9/out/A-parent-q00
echo "=== parent console tail ==="
tail -4 $O/console.log 2>&1 | cut -c1-160
echo "=== tokens ==="
grep -c STUDENT_NATIVE_TOKEN $O/console.log 2>/dev/null || echo 0
grep -E "STUDENT_NATIVE_CPU " $O/console.log 2>/dev/null | head -2
echo "=== A-target-run ==="; tail -4 ~/t9/logs/A-target-run.txt
echo "=== cand launch ==="; cat ~/t9/logs/cand-q00.launch 2>&1 | tail -4
