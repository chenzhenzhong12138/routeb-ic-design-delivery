#!/bin/bash
set -u
~/t9/venv/bin/python -m pip install --quiet pythondata-misc-tapcfg 2>&1 | tail -2
~/t9/venv/bin/python - <<'PY'
import pythondata_misc_tapcfg as t
print("tapcfg ok")
PY
