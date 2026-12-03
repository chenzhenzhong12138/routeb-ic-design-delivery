#!/bin/bash
set -u
~/t9/venv/bin/python -m pip install pythondata-software-compiler-rt 2>&1 | tail -4
~/t9/venv/bin/python - <<'PY'
import pythondata_software_compiler_rt as c
print("compiler_rt ok", c.__file__)
PY
