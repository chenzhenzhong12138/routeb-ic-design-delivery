#!/bin/bash
set -u
EXZ="/mnt/d/RouteB-work/T11-S11-GPU-20261126T082107Z-t11-s11-gpu-rne"
EVD="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S11-GPU/20261126T082107Z-t11-s11-gpu-rne"
cd "$EXZ/hostdiff"
gcc -O2 -std=gnu11 -Wall -Wextra -o s11a_hostdiff s11a_hostdiff.c > build-gcc.txt 2>&1
echo "GCC_RC=$?"; cat build-gcc.txt
sha256sum s11a_hostdiff
/usr/bin/time -f "HOSTDIFF_HOST_SECONDS=%e" ./s11a_hostdiff > run.txt 2> run-time.txt
echo "RUN_RC=$?"; cat run-time.txt
grep -E 'S11_HOSTDIFF_(BOUNDARY_END|TOTAL|RC|DIST|LUT_RANGE|VERDICT)|BC_NOTE' run.txt
cp s11a_hostdiff.c build-gcc.txt run.txt run-time.txt "$EVD/A/host-diff/"
echo HOSTDIFF_DONE $(date -Is)
