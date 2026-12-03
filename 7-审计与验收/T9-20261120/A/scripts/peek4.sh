#!/bin/bash
set -u
echo "=== launch ==="; cat ~/t9/logs/parent-q00.launch 2>&1
echo "=== build.log tail ==="; tail -6 ~/t9/out/A-parent-q00/work/build.log 2>&1
echo "=== console tail ==="; tail -4 ~/t9/out/A-parent-q00/console.log 2>&1
date -Is
