#!/bin/bash
set -u
A="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T9-20261120/A"
echo "=== B-cand cpu line ==="
grep -E "STUDENT_NATIVE_CPU |STUDENT_NATIVE_CPU_COMPLETE" ~/t9/out/B-cand-q00/console.log | head -3
echo "=== B-cand tokens ==="
grep -E "STUDENT_NATIVE_TOKEN" ~/t9/out/B-cand-q00/console.log | sed 's/ hidden=.*//' | head -6
echo "=== B-cand metrics ==="
python3 "$A/scripts/extract_metrics.py" ~/t9/out/B-cand-q00/console.log 2>&1 | tail -25
mkdir -p "$A/runs/target"
cp ~/t9/out/B-cand-q00/console.log "$A/runs/target/B-cand-q00-console.log"
cp ~/t9/out/B-cand-q00/status.json "$A/runs/target/B-cand-q00-status.json" 2>/dev/null
cp ~/t9/logs/B-parent-q00.launch ~/t9/logs/B-cand-q00.launch ~/t9/logs/A-target-run.txt "$A/runs/target/" 2>/dev/null
echo "=== host transcripts + src copied already? ==="
ls "$A/runs" "$A/src" "$A/compare" 2>&1 | head -20
