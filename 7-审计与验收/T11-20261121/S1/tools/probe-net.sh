#!/bin/bash
set +e
echo "=== net ==="
timeout 15 curl -sS -o /dev/null -w '%{http_code}\n' https://pypi.org/simple/litex/ 2>&1
echo "=== pip ==="
python3 -m pip --version 2>&1 | head -2
echo "=== venv module ==="
python3 -c "import venv; print('venv ok')" 2>&1
echo "=== numpy ==="
python3 -c "import numpy; print(numpy.__version__)" 2>&1 | tail -1
echo "=== apt picolibc install test (dry) ==="
timeout 60 apt-get install -s picolibc-riscv64-unknown-elf 2>&1 | tail -5
echo "=== disk ==="
df -h / /mnt/d 2>&1 | head -4
