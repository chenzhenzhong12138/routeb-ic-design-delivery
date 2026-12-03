#!/bin/bash
# S12G-B 串行时间线：把 8 次运行的 start/end/bin sha/lock 汇总成原始表（single-instance 证据）
set -u
B="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention/B"
O="$B/raw/serial-timeline.txt"
{
  echo "# S12G-B 8 次运行串行时间线（launch.txt 原文摘取）"
  echo "# lock: $(cat /mnt/d/RouteB-work/T11-S12-GPU-20261127T075018Z-t11-s12-gpu-attention/logs/b/gpu-lock.txt)"
  echo "arm,start,end,bin_sha256,img_sha256,rc"
  for t in ctrl_q02 cand_q02 ctrl_q02/rep2 cand_q02/rep2 ctrl_q06 cand_q06 ctrl_q06/rep2 cand_q06/rep2; do
    L="$B/runs/$t/launch.txt"
    s=$(grep -m1 '^start=' "$L" | cut -d= -f2-)
    e=$(grep -m1 '^end=' "$L" | cut -d= -f2-)
    bs=$(grep -m1 '^bin_sha256=' "$L" | cut -d= -f2-)
    im=$(grep -m1 '^img_sha256=' "$L" | cut -d= -f2-)
    rc=$(grep -m1 '^rc=' "$L" | cut -d= -f2-)
    echo "$t,$s,$e,$bs,$im,$rc"
  done
  echo
  echo "# 首条设备运行窗口内 maps 命中（E7）："
  for t in ctrl_q02 cand_q02 ctrl_q06 cand_q06; do
    echo "-- $t --"; grep -E 'MAPS_HIT|librtlsim|libvortex-rtlsim' "$B/runs/$t/maps-window.txt" | head -3
  done
  echo
  echo "# 每次运行首尾 ps 采样（PATS 命中行）"
  for t in ctrl_q02 cand_q02 ctrl_q06 cand_q06; do
    echo "-- $t --"; grep -E '^=== ps-|ctrl_s12|cand_s12|NONE' "$B/runs/$t/launch.txt" | head -6
  done
  echo "# e6b: 脚本清单"; ls -l "$B/scripts"
  echo "# 证据文件数/字节"; find "$B" -type f | wc -l; du -sb "$B" | cut -f1
} > "$O" 2>&1
cat "$O"
