#!/bin/bash
set -eu
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
S="$R/student-mini-v1-cpu-gpu/sources"
Q="$R/8-本轮实验/Nano冻结问题GPU目标-20261108"
A="$R/7-审计与验收/T9-20261120/A"
mkdir -p ~/t9/tree ~/t9/img ~/t9/out
# 1. working copy of sources (no build artifacts, no .venv)
if [ ! -f ~/t9/tree/integration/litex/soc.py ]; then
  ( cd "$S" && tar -cf - --exclude=./build --exclude=./.venv . ) | ( cd ~/t9/tree && tar -xf - )
fi
echo "tree bytes: $(du -sh ~/t9/tree | cut -f1)"
cp "$A/scripts/run_t9_target.py" ~/t9/tree/scripts/run_t9_target.py
# 2. question image dirs (copy of frozen fixture + our manifest)
for q in 00 09; do
  mkdir -p ~/t9/img/q$q
  cp "$Q/$q/image/image.bin" "$Q/$q/image/student_mini_native_image.h" ~/t9/img/q$q/
done
~/t9/venv/bin/python - <<'PY'
import hashlib, json, os
from pathlib import Path
Q = Path("/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/Nano冻结问题GPU目标-20261108")
for q in ("00", "09"):
    d = Path.home()/"t9/img"/f"q{q}"
    frozen = json.loads((Q/q/"image/manifest.json").read_text())
    blob = (d/"image.bin").read_bytes()
    m = dict(contains_expected_tokens=False, image_sha256=hashlib.sha256(blob).hexdigest(),
             size_bytes=len(blob), prompt_tokens=frozen["prompt_tokens"],
             question=frozen.get("question"), source_fixture=str(Q/q/"image"),
             note="T9-A working copy; weights/prompt only, no expected tokens")
    (d/"manifest.json").write_text(json.dumps(m, indent=2, ensure_ascii=False))
    print(q, m["image_sha256"][:16], len(blob), m["prompt_tokens"])
PY
echo "PREP_OK"
