#!/bin/bash
set -u
WS="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
DEL="/mnt/d/BaiduNetdiskDownload/_可删除_20261121"
echo "=== [1] 搬运前：交付树清单 ==="
rm -f /tmp/inv_before.txt
cd "$WS" && find . -type f -printf '%s\t%p\n' 2>/dev/null | sort -k2 > /tmp/inv_before.txt
echo "files_before=$(wc -l < /tmp/inv_before.txt)"
echo "bytes_before=$(awk -F'\t' '{s+=$1} END{print s}' /tmp/inv_before.txt)"
echo "du_before=$(du -sb "$WS" | cut -f1)"
df -B1 /mnt/d | tail -1 | awk '{print "disk_avail_before="$4}'

echo "=== [2] 建目标文件夹 ==="
mkdir -p "$DEL/01-S1构建垃圾" "$DEL/02-pycache" "$DEL/03-WSL探测副本"
ls -la "$DEL"

echo "=== [3] 搬运 ==="
# 3.1 9.09GB 构建垃圾
if [ -d /mnt/d/RouteB-cold/T11-20261121-S1-work ]; then
  mv /mnt/d/RouteB-cold/T11-20261121-S1-work "$DEL/01-S1构建垃圾/" && echo "moved: S1-work -> 01-S1构建垃圾/T11-20261121-S1-work"
else echo "WARN: S1-work not found"; fi
# 3.2 __pycache__
if [ -d "$WS/7-审计与验收/__pycache__" ]; then
  mv "$WS/7-审计与验收/__pycache__" "$DEL/02-pycache/7-审计与验收__pycache__" && echo "moved: 7-审计与验收/__pycache__"
else echo "WARN: pycache not found"; fi
# 3.3 WSL 探测副本
if [ -d /root/nanoprobe ]; then
  mv /root/nanoprobe "$DEL/03-WSL探测副本/nanoprobe" && echo "moved: /root/nanoprobe"
else echo "WARN: nanoprobe not found"; fi

echo "=== [4] 搬运后：交付树清单 ==="
rm -f /tmp/inv_after.txt
cd "$WS" && find . -type f -printf '%s\t%p\n' 2>/dev/null | sort -k2 > /tmp/inv_after.txt
echo "files_after=$(wc -l < /tmp/inv_after.txt)"
echo "du_after=$(du -sb "$WS" | cut -f1)"
df -B1 /mnt/d | tail -1 | awk '{print "disk_avail_after="$4}'

echo "=== [5] 差异（应只有 __pycache__ 一项） ==="
echo "--- 消失的文件/目录 ---"
diff <(cut -f2 /tmp/inv_before.txt) <(cut -f2 /tmp/inv_after.txt) | grep '^<' | sed 's/^< //'
echo "--- 新增的文件/目录 ---"
diff <(cut -f2 /tmp/inv_before.txt) <(cut -f2 /tmp/inv_after.txt) | grep '^>' | sed 's/^> //'
echo "--- 内容变化（同路径不同大小）---"
join -t$'\t' -1 2 -2 2 <(sort -k2 /tmp/inv_before.txt) <(sort -k2 /tmp/inv_after.txt) 2>/dev/null | awk -F'\t' '$2!=$3{print $1" before="$2" after="$3}' | head -20

echo "=== [6] 目标文件夹体积 ==="
du -sh "$DEL"/* 2>/dev/null
du -sh "$DEL" 2>/dev/null
