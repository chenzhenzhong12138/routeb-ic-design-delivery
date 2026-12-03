#!/bin/bash
set -u
python3 -m venv ~/t9/venv
~/t9/venv/bin/python -m pip install --quiet --upgrade pip
~/t9/venv/bin/python -m pip install "litex" "migen" "numpy" 2>&1 | tail -5
~/t9/venv/bin/python -c "import litex,migen,numpy;print('litex',litex.__version__ if hasattr(litex,'__version__') else 'ok');print('numpy',numpy.__version__)"
echo "PIP_DONE rc=$?"
