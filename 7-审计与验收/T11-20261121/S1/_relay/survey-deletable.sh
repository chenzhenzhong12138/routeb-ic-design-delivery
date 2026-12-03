#!/bin/bash
WS="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
cd "$WS"
echo "=== 1. workspace total ==="
du -sh . 2>/dev/null
echo
echo "=== 2. __pycache__ ==="
find . -type d -name __pycache__ -prune -print0 2>/dev/null | xargs -0 -r du -sc 2>/dev/null | tail -1
find . -type d -name __pycache__ 2>/dev/null | wc -l
echo
echo "=== 3. top-level dir sizes ==="
du -sh */ 2>/dev/null | sort -h | tail -12
echo
echo "=== 4. biggest 25 files in delivery tree ==="
find . -type f -printf '%s %p\n' 2>/dev/null | sort -rn | head -25 | awk '{printf "%9.1f MB  %s\n", $1/1048576, $2}'
echo
echo "=== 5. S1 tree ==="
du -sh 7-审计与验收/T11-20261121/S1/* 2>/dev/null | sort -h
echo
echo "=== 6. my ad-hoc probe scripts ==="
ls -la 7-审计与验收/T11-20261121/S1/tools 2>/dev/null
ls -la 7-审计与验收/T11-20261121/S1/_relay/*.sh 2>/dev/null
echo
echo "=== 7. WSL leftovers ==="
du -sh /root/nanoprobe /tmp/vsimprobe /tmp/nano* 2>/dev/null
echo
echo "=== 8. routeb-cold ==="
ls -la /mnt/d/RouteB-cold 2>/dev/null
du -sh /mnt/d/RouteB-cold/* 2>/dev/null
