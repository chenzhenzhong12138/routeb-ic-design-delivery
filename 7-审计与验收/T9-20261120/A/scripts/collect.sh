#!/bin/bash
set -u
A="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T9-20261120/A"
mkdir -p "$A/runs/target"
cp ~/t9/out/A-parent-q00/console.log "$A/runs/target/parent-q00-console.log"
cp ~/t9/out/A-cand-q00/console.log "$A/runs/target/cand-q00-console.log"
cp ~/t9/out/A-parent-q00/status.json "$A/runs/target/parent-q00-status.json"
cp ~/t9/out/A-cand-q00/status.json "$A/runs/target/cand-q00-status.json"
cp ~/t9/out/A-parent-q00/work/soc/software/bios/bios.bin "$A/runs/target/parent-q00-bios.bin" 2>/dev/null
cp ~/t9/out/A-cand-q00/work/soc/software/bios/bios.bin "$A/runs/target/cand-q00-bios.bin" 2>/dev/null
python3 "$A/scripts/extract_metrics.py" ~/t9/out/A-parent-q00/console.log ~/t9/out/A-cand-q00/console.log > "$A/compare/target-metrics-q00.json"
cat "$A/compare/target-metrics-q00.json"
echo "=== target transcript diff parent vs cand (q00) ==="
python3 "$A/scripts/compare_transcripts.py" ~/t9/out/A-parent-q00/console.log ~/t9/out/A-cand-q00/console.log > "$A/compare/target-parent-vs-cand-q00.json"
echo "rc=$?"
head -14 "$A/compare/target-parent-vs-cand-q00.json"
echo "=== bios sha ==="
sha256sum "$A/runs/target/"*.bin 2>/dev/null
