#!/bin/bash
set -u
A="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T9-20261120/A"
rm -rf "$A/runs/a-group"
mkdir -p "$A/runs/a-group/A-parent-q00" "$A/runs/a-group/A-cand-q00"
for t in A-parent-q00 A-cand-q00; do
  cp ~/t9/out/$t/console.log "$A/runs/a-group/$t/" 2>/dev/null
  cp ~/t9/out/$t/status.json "$A/runs/a-group/$t/" 2>/dev/null
  cp ~/t9/out/$t/work/build.log "$A/runs/a-group/$t/build.log" 2>/dev/null
done
# drop oversized/stale artifacts
find "$A/runs" -name '*.build.err' -delete 2>/dev/null
cd "$A"
find . -type f | sort | xargs sha256sum > SHA256SUMS.txt 2>/dev/null
echo "files: $(wc -l < SHA256SUMS.txt)  size: $(du -sh "$A" | cut -f1)"
find "$A" -maxdepth 2 -type f | sed "s|$A/||" | sort | head -30
