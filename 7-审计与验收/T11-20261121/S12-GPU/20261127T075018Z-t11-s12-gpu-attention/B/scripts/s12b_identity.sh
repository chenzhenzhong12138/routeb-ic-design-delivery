#!/bin/bash
# S12G-B 来源绑定：本轮重采（不复用 A 的采样时刻）
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
ROOT=/home/czz/t11s9gpu-20261125T195013Z
TOOLS="$ROOT/tools"; RT="$R/9-GPU复现/rtlsim-optimization"
EXZ="/mnt/d/RouteB-work/T11-S12-GPU-20261127T075018Z-t11-s12-gpu-attention"
EVD="$R/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention/B"
S11B="$R/7-审计与验收/T11-20261121/S11-GPU/20261126T082107Z-t11-s11-gpu-rne/B"
OUT="$EVD/raw/identity-raw.txt"
{
  echo "=== identity raw $(date -Is) ==="
  echo "--- git（工作根非仓库，E1 替代口径 ①原文）---"
  git -C "$R" rev-parse --show-toplevel 2>&1 || true
  git -C "$R" status --porcelain 2>&1 | head -3 || true
  echo "--- rtlsim（本轮重采）---"
  sha256sum "$RT/librtlsim.so" "$RT/libvortex-rtlsim.so" 2>&1
  stat -c '%s %y %n' "$RT/librtlsim.so" "$RT/libvortex-rtlsim.so" 2>&1
  echo "--- cucc ---"
  sha256sum "$TOOLS/chipstar/bin/cucc" 2>&1; "$TOOLS/chipstar/bin/cucc" --version 2>&1 | head -3 || true
  echo "--- 镜像 ---"
  sha256sum /home/czz/t10/img/q02/image.bin /home/czz/t10/img/q06/image.bin 2>&1
  stat -c '%s %y %n' /home/czz/t10/img/q02/image.bin /home/czz/t10/img/q06/image.bin 2>&1
  echo "--- 12 件（源码 4 / 二进制 4 / 镜像 2 / rtlsim 2）sha + mtime ---"
  for f in "$S11B/src/cand_q02.cu" "$S11B/src/cand_q06.cu" \
           "$EVD/../A/candidate/src/cand_q02_s12.cu" "$EVD/../A/candidate/src/cand_q06_s12.cu" \
           "$EXZ/bin/b/ctrl_s12_q02" "$EXZ/bin/b/ctrl_s12_q06" \
           "$EXZ/bin/b/cand_s12_q02" "$EXZ/bin/b/cand_s12_q06" \
           /home/czz/t10/img/q02/image.bin /home/czz/t10/img/q06/image.bin \
           "$RT/librtlsim.so" "$RT/libvortex-rtlsim.so"; do
    if [ -f "$f" ]; then sha256sum "$f"; stat -c '  %s bytes  mtime=%y' "$f"; else echo "MISSING $f"; fi
  done
  echo "--- S9/S11 四件只读 sha（与 profile 冻结值比对）---"
  sha256sum "$S11B/src/cand_q02.cu" "$S11B/src/cand_q06.cu" /home/czz/t10/img/q02/image.bin /home/czz/t10/img/q06/image.bin 2>&1
  echo "--- 采样时刻无并发仿真进程 ---"
  ps -eo pid,etimes,args | grep -Ei 'rtlsim|vortex|native_nano|Vsim|cucc|ctrl_s12|cand_s12' | grep -v grep || echo "NONE"
} > "$OUT" 2>&1
echo "IDENTITY_RAW=$OUT"
cat "$OUT"
