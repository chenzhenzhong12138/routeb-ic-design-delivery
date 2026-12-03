#!/bin/bash
set -u
echo "parent-q00.launch:"; cat ~/t9/logs/parent-q00.launch 2>&1
echo "cand-q00.launch:"; cat ~/t9/logs/cand-q00.launch 2>&1
echo "A-target-run.txt:"; cat ~/t9/logs/A-target-run.txt 2>&1
echo "out dirs:"; ls -1 ~/t9/out 2>&1
echo "status:"; head -25 ~/t9/out/A-parent-q00/status.json 2>&1
