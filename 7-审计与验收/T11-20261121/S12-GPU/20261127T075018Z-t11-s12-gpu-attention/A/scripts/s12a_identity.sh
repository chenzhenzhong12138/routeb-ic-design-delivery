#!/bin/bash
# S12G-A 环境/来源绑定采样：sha + mtime + 字节 + ps + git（E1/E7）
set -u
EVD_OUT="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention"
exec > >(tee "$EVD_OUT/A/identity-raw.txt") 2>&1
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
EXZ="/mnt/d/RouteB-work/T11-S12-GPU-20261127T075018Z-t11-s12-gpu-attention"
EVD="$R/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention"
ROOT=/home/czz/t11s9gpu-20261125T195013Z
RT="$R/9-GPU复现/rtlsim-optimization"
S11="$R/7-审计与验收/T11-20261121/S11-GPU/20261126T082107Z-t11-s11-gpu-rne"
mkdir -p "$EXZ/src/s11" "$EXZ/bin" "$EXZ/logs" "$EXZ/runs" "$EVD/A/scripts" "$EVD/A/probe" "$EVD/A/micro" "$EVD/A/candidate/src"
cp -p "$S11/B/src/cand_q02.cu" "$EXZ/src/s11/cand_q02.cu"
cp -p "$S11/B/src/cand_q06.cu" "$EXZ/src/s11/cand_q06.cu"
echo "=== sampled_at ==="; date -Is
echo "=== wsl ==="; uname -sr; . /etc/os-release 2>/dev/null && echo "$PRETTY_NAME"
echo "=== git(workroot) ==="; cd "$R" && (git rev-parse --is-inside-work-tree 2>&1 || true); cd /
echo "=== running sims before ===";
ps -eo pid,etimes,args | grep -Ei 'rtlsim|vortex|native_nano|Vsim|port1_q|cucc|micro_s12|probe_s12|cand_q0|ctrl_q0' | grep -v grep || echo "NONE (no matching process)"
echo "=== sha256  bytes  mtime  path ==="
for f in "$EXZ/src/s11/cand_q02.cu" "$EXZ/src/s11/cand_q06.cu" "$ROOT/tools/chipstar/bin/cucc" "$RT/librtlsim.so" "$RT/libvortex-rtlsim.so" /home/czz/t10/img/q02/image.bin /home/czz/t10/img/q06/image.bin; do
  printf '%s  %s  %s  %s\n' "$(sha256sum "$f" | cut -d' ' -f1)" "$(stat -c %s "$f")" "$(date -d @$(stat -c %Y '"$f"') -Is)" "$f"
done
echo "=== S9 port1 只读四件（源与二进制）==="
find /mnt/d/RouteB-work/T11-S9-GPU-20261125T195013Z-t11-s9-gpu -maxdepth 4 \( -name 'port1_q0*.cu' -o -name 'port1_q0*' \) -type f 2>/dev/null | sort | while read -r f; do
  printf '%s  %s  %s\n' "$(sha256sum "$f" | cut -d' ' -f1)" "$(stat -c %s "$f")" "$f"
done
echo "=== 反向：S11 冻结件目录中是否存在未改动 ==="
sha256sum "$S11/B/bin/cand_q02" "$S11/B/bin/cand_q06" 2>/dev/null || true
echo "=== cucc 版本串 ==="
"$ROOT/tools/chipstar/bin/cucc" --version 2>&1 | head -5
echo "=== IDENTITY_DONE ==="; date -Is