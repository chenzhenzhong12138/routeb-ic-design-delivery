#!/bin/bash
# S12G-B 收尾：重采 identity（覆盖 8 个二进制/源码齐全的 12 件）+ audit 实跑
set -u
B="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention/B"
cp -p "$B/raw/identity-raw.txt" "$B/raw/identity-raw-pre-run.txt"
bash "$B/scripts/s12b_identity.sh" > /dev/null 2>&1
echo "IDENTITY_RC=$?"
grep -E "cand_s12_q0|ctrl_s12_q0" "$B/raw/identity-raw.txt" | head -8
grep -c . "$B/raw/identity-raw.txt"
cd "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付" || exit 3
date -Is > "$B/raw/audit.txt"
python3 audit_delivery.py >> "$B/raw/audit.txt" 2>&1
echo "AUDIT_RC=$?" | tee -a "$B/raw/audit.txt"
date -Is >> "$B/raw/audit.txt"
tail -4 "$B/raw/audit.txt"
