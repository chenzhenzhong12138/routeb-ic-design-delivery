#!/bin/bash
set -u
~/t9/venv/bin/python -m pip install --quiet pythondata-software-picolibc 2>&1 | tail -3
~/t9/venv/bin/python -c "import pythondata_software_picolibc as p; print('picolibc', p.__file__)"
