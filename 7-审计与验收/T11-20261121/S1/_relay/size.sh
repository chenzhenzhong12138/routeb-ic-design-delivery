#!/bin/bash
WS="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
cd "$WS"
echo "=== mtimes ==="
for f in WORKFLOW.md relay/MAIN-CARD.md relay/IMPLEMENTER-CARD.md relay/TESTER-CARD.md; do
  printf "%-32s %s\n" "$f" "$(stat -c '%y  %s bytes' "$f")"
done
echo
echo "=== S1 subdir sizes ==="
du -sh 7-审计与验收/T11-20261121/S1/* 2>/dev/null | sort -h
echo
echo "=== biggest 20 files in S1 ==="
find 7-审计与验收/T11-20261121/S1 -type f -printf '%s %p\n' 2>/dev/null | sort -rn | head -20 | awk '{printf "%10.1f MB  %s\n", $1/1048576, $2}'
echo
echo "=== .venv / caches inside S1 ==="
find 7-审计与验收/T11-20261121/S1 -maxdepth 3 -type d \( -name '.venv' -o -name 'site-packages' -o -name 'obj_dir' -o -name 'build' \) 2>/dev/null | head -20
