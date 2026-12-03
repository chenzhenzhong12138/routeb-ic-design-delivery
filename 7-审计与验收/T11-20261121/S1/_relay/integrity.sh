#!/bin/bash
WS="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
CUT="2026-11-21 16:20"
echo "=== files modified after 16:20 OUTSIDE S1/ (should be empty) ==="
find "$WS" -newermt "2026-11-21 16:20:00" -type f \
  ! -path "*/7-审计与验收/T11-20261121/S1/*" \
  ! -path "*/__pycache__/*" -print 2>/dev/null | sed "s|$WS/||" | head -40
echo "=== forbidden artifacts ==="
find "$WS" -name "验收结论.json" -newermt "2026-11-21 16:20:00" 2>/dev/null | head
echo "=== .sv/.v modified after cut ==="
find "$WS" -newermt "2026-11-21 16:20:00" \( -name "*.sv" -o -name "*.v" \) 2>/dev/null | head
echo "=== S1 size ==="
du -sh "$WS/7-审计与验收/T11-20261121/S1"
echo "=== top-level S1 ==="
ls "$WS/7-审计与验收/T11-20261121/S1"
echo "=== Vsim procs ==="
pgrep -c Vsim || true
