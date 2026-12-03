#!/bin/bash
# S12G-A 冻结材料：sha/字节/mtime 清单 + 唯一差异 diff + 末次 ps 采样 + 体积
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
ROOT=/home/czz/t11s9gpu-20261125T195013Z
RT="$R/9-GPU复现/rtlsim-optimization"
S11="$R/7-审计与验收/T11-20261121/S11-GPU/20261126T082107Z-t11-s11-gpu-rne"
S9=/mnt/d/RouteB-work/T11-S9-GPU-20261125T195013Z-t11-s9-gpu/gpu
EXZ="/mnt/d/RouteB-work/T11-S12-GPU-20261127T075018Z-t11-s12-gpu-attention"; EVD="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention"
echo "=== SAMPLED_AT $(date -Is) ==="
echo "=== sha256  bytes  mtime  path ==="
for f in "$EXZ/src/s11/cand_q02.cu" "$EXZ/src/s11/cand_q06.cu" "$EXZ/src/cand/cand_q02_s12.cu" "$EXZ/src/cand/cand_q06_s12.cu" "$EXZ/src/micro/micro_s12a.cu" "$EXZ/src/probe/probe_s12a_q02.cu" "$EXZ/src/probe/probe_s12a_q06.cu" "$EXZ/bin/probe_s12a_q02" "$EXZ/bin/probe_s12a_q06" "$EXZ/bin/cand_q02_s12" "$EXZ/bin/cand_q06_s12" "$EXZ/bin/micro_s12a" "$ROOT/tools/chipstar/bin/cucc" "$RT/librtlsim.so" "$RT/libvortex-rtlsim.so" /home/czz/t10/img/q02/image.bin /home/czz/t10/img/q06/image.bin "$S9/src/port1_q02.cu" "$S9/src/port1_q06.cu" "$S9/bin/port1_q02" "$S9/bin/port1_q06"; do
  printf '%s  %s  %s  %s\n' "$(sha256sum "$f" | cut -d' ' -f1)" "$(stat -c %s "$f")" "$(date -d @$(stat -c %Y "$f") -Is)" "$f"
done
echo "=== 唯一源码差异（候选 vs S11 起点，q02）==="
diff -u "$EXZ/src/s11/cand_q02.cu" "$EXZ/src/cand/cand_q02_s12.cu" > "$EVD/A/onecut.diff"; echo "diff_rc=$?"
echo "diff_total_lines=$(wc -l < "$EVD/A/onecut.diff") added=$(grep -c '^+[^+]' "$EVD/A/onecut.diff") removed=$(grep -c '^-[^-]' "$EVD/A/onecut.diff") hunks=$(grep -c '^@@' "$EVD/A/onecut.diff")"
echo "=== q06 同构（候选 vs S11 起点，q06）==="
diff -u "$EXZ/src/s11/cand_q06.cu" "$EXZ/src/cand/cand_q06_s12.cu" > "$EXZ/logs/onecut-q06.diff"; echo "diff_rc=$?"
echo "q06_total_lines=$(wc -l < "$EXZ/logs/onecut-q06.diff") added=$(grep -c '^+[^+]' "$EXZ/logs/onecut-q06.diff") removed=$(grep -c '^-[^-]' "$EXZ/logs/onecut-q06.diff") hunks=$(grep -c '^@@' "$EXZ/logs/onecut-q06.diff")"
echo "=== 两题候选仍只差 3 行宏 ==="
diff "$EXZ/src/cand/cand_q02_s12.cu" "$EXZ/src/cand/cand_q06_s12.cu" > "$EXZ/logs/cand-q02-vs-q06.diff"; echo "rc=$?"; cat "$EXZ/logs/cand-q02-vs-q06.diff"
echo "=== 候选目录落证据 ==="
mkdir -p "$EVD/A/candidate/src" "$EVD/A/micro" "$EVD/A/probe"
cp "$EXZ/src/cand/cand_q02_s12.cu" "$EXZ/src/cand/cand_q06_s12.cu" "$EVD/A/candidate/src/"
cp "$EXZ/src/micro/micro_s12a.cu" "$EVD/A/micro/"
cp "$EXZ/src/probe/probe_s12a_q02.cu" "$EXZ/src/probe/probe_s12a_q06.cu" "$EVD/A/probe/"
cp "$EXZ/logs/onecut-q06.diff" "$EXZ/logs/cand-q02-vs-q06.diff" "$EVD/A/" 2>/dev/null || true
cp "$EXZ/runs/probe_q02/result.json" "$EXZ/runs/probe_q06/result.json" "$EXZ/runs/micro_s12a/result.json" "$EVD/A/probe/" 2>/dev/null || true
cp "$EXZ/runs/probe_q02/probelines.txt" "$EVD/A/probe/probelines-q02.txt"
cp "$EXZ/runs/probe_q06/probelines.txt" "$EVD/A/probe/probelines-q06.txt"
cp "$EXZ/runs/probe_q02/maps-window.txt" "$EVD/A/probe/maps-window-q02.txt"
cp "$EXZ/runs/probe_q06/maps-window.txt" "$EVD/A/probe/maps-window-q06.txt"
echo "=== 末次 ps（单实例串行，PATS 覆盖本轮全部程序名）==="
PATS='rtlsim|vortex|native_nano|Vsim|port1_q[0-9]|cucc|micro_s12|probe_s12|cand_q[0-9]|ctrl_q[0-9]|s12a_|s12b_'
ps -eo pid,etimes,args | grep -Ei "$PATS" | grep -v grep || echo "NONE (no matching process)"
echo "=== 证据体积 ==="
du -sb "$EVD" | awk '{printf "evidence_bytes=%s (%.2f MiB)\n",$1,$1/1048576}'
find "$EVD" -type f | wc -l | sed 's/^/evidence_files=/'
echo "=== S11 只读件 sha（应与冻结值逐条一致）==="
sha256sum "$EXZ/src/s11/cand_q02.cu" "$EXZ/src/s11/cand_q06.cu" "$S9/bin/port1_q02" "$S9/bin/port1_q06" "$S9/src/port1_q02.cu" "$S9/src/port1_q06.cu"
echo "=== FILES_DONE $(date -Is) ==="
