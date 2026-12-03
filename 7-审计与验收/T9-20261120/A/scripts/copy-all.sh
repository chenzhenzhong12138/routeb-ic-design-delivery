#!/bin/bash
set -u
A="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T9-20261120/A"
mkdir -p "$A/src" "$A/runs/target" "$A/runs/a-group" "$A/scripts"
cp ~/t9/src/parent.c ~/t9/src/candidate.c "$A/src/" 2>/dev/null
cp -r ~/t9/out/A-parent-q00/console.log ~/t9/out/A-cand-q00/console.log "$A/runs/target/" 2>/dev/null
cp -r ~/t9/out/A-parent-q00/status.json "$A/runs/target/parent-q00-status.json" 2>/dev/null
cp -r ~/t9/out/A-cand-q00/status.json "$A/runs/target/cand-q00-status.json" 2>/dev/null
cp -r ~/t9/out/A-parent-q00 "$A/runs/a-group/A-parent-q00" 2>/dev/null
cp -r ~/t9/out/A-cand-q00 "$A/runs/a-group/A-cand-q00" 2>/dev/null
cp ~/t9/logs/*.launch ~/t9/logs/A-target-run.txt "$A/runs/" 2>/dev/null
cp ~/t9/out/A-diff.patch "$A/diff/A-parent-to-candidate.patch" 2>/dev/null
cp ~/t9/out/host/*.txt ~/t9/out/host/*.err "$A/runs/" 2>/dev/null
cp "$A/scripts/run_t9_target.py" "$A/scripts/" 2>/dev/null
cd "$A"
find . -type f | sort | xargs sha256sum > SHA256SUMS.txt 2>/dev/null
echo "files: $(wc -l < SHA256SUMS.txt)"
du -sh "$A"
ls -1 "$A"
