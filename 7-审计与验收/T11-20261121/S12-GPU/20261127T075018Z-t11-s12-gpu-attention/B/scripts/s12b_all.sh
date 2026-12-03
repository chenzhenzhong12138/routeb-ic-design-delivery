#!/bin/bash
# S12G-B 一键：构建 → 身份 → 8 次串行运行
set -u
S="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention/B/scripts"
bash "$S/s12b_build.sh" 2>&1 | tee "$S/../raw/build-stage.log"
bash "$S/s12b_identity.sh" 2>&1 | tee "$S/../raw/identity-stage.log" | tail -5
bash "$S/s12b_run.sh" 2>&1 | tee "$S/../raw/run-stage.log"
echo ALL_STAGES_DONE $(date -Is)
