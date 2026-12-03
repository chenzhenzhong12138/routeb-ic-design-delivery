#!/bin/bash
set -u
~/t9/venv/bin/python -m pip install --quiet pythondata-software-compiler-rt pythondata-misc-traceparser 2>&1 | tail -3
~/t9/venv/bin/python -c "import pythondata_software_compiler_rt as c; print('compiler_rt ok')"
~/t9/venv/bin/python -c "import pythondata_misc_traceparser as t; print('traceparser ok')" 2>&1 | tail -1
