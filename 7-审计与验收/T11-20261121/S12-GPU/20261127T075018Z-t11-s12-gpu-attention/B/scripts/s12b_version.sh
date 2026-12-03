#!/bin/bash
# S12G-B 版本串补充（E1 第四项：版本/构建串，查无则记「无，仅符号名」并留命令）
set -u
RT="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/rtlsim-optimization"
ROOT=/home/czz/t11s9gpu-20261125T195013Z
B="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention/B"
O="$B/raw/identity-version.txt"
{
  echo "=== 版本/构建串 $(date -Is) ==="
  echo "--- cmd: strings librtlsim.so | grep -iE 'version|rtlsim v|built|git' | head ---"
  strings "$RT/librtlsim.so" | grep -iE "version|rtlsim v|built|git" | head -8 || echo "NO_MATCH"
  echo "--- cmd: strings libvortex-rtlsim.so | grep -iE 'version|built|git' | head ---"
  strings "$RT/libvortex-rtlsim.so" | grep -iE "version|built|git" | head -5 || echo "NO_MATCH"
  echo "--- cmd: HIP_CLANG_PATH=\$ROOT/shim/llvm/bin cucc --version ---"
  HIP_CLANG_PATH="$ROOT/shim/llvm/bin" PATH="$ROOT/shim/llvm/bin:$PATH" "$ROOT/tools/chipstar/bin/cucc" --version 2>&1 | head -5
} > "$O" 2>&1
cat "$O"
