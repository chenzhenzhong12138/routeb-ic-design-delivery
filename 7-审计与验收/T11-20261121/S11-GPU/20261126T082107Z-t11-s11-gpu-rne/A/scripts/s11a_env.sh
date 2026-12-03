#!/bin/bash
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
EVD="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S11-GPU/20261126T082107Z-t11-s11-gpu-rne"
RT="$R/9-GPU复现/rtlsim-optimization"
S9BIN=/mnt/d/RouteB-work/T11-S9-GPU-20261125T195013Z-t11-s9-gpu/gpu/bin/port1_q02
echo "=== SAMPLE_TIME $(date -Is) ==="
echo "--- images ---"
for q in 02 06; do
  f=/home/czz/t10/img/q$q/image.bin
  if [ -f "$f" ]; then echo "$(sha256sum "$f" | cut -d' ' -f1) $(stat -c %s "$f") $f"; else echo "MISSING $f"; fi
done
echo "--- ldd frozen port1_q02 (rtlsim/vortex/pocl lines) ---"
ldd "$S9BIN" 2>&1 | grep -Ei 'vortex|pocl|chipstar|OpenCL|ramulator' || echo "NONE"
echo "--- rtlsim-optimization dir ---"
ls -l "$RT" 2>&1 | head -20
echo "--- rtlsim .so sha256 ---"
for f in "$RT"/*.so*; do [ -f "$f" ] && echo "$(sha256sum "$f" | cut -d' ' -f1) $(stat -c %s "$f") $f"; done
echo "--- rtlsim version strings ---"
for f in "$RT"/*.so*; do [ -f "$f" ] && { echo "## $f"; strings "$f" 2>/dev/null | grep -Eio 'rtlsim[^ ]{0,30}|VX_[A-Z_]+' | sort -u | head -8; }; done
echo "--- workroot git ---"
git -C "$R" rev-parse HEAD 2>&1; echo "rc=$?"
git -C "$R" status --porcelain 2>&1 | head -40; echo "status_rc=$?"
echo "--- numeric_luts ---"
grep -n 'course_silu_q11_q6_lut' "$R/student-mini-v1-cpu-gpu/sources/software/include/numeric_luts.h" | head -5
echo "--- ps snapshot ---"
ps -eo pid,etimes,args | grep -Ei 'rtlsim|vortex|native_nano|port1_q|port_q|attr[0-9]|micro' | grep -v grep || echo "NONE (no matching process)"
echo "=== DONE $(date -Is) ==="
