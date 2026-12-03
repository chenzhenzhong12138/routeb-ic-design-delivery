#!/bin/bash
set -u
A="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T9-20261120/A"
echo "=== metadata ==="
~/t9/venv/bin/python -c "import litex,migen,numpy,sys;print('python',sys.version.split()[0]);print('litex',litex.__version__ if hasattr(litex,'__version__') else 'n/a');print('migen',migen.__version__ if hasattr(migen,'__version__') else 'n/a');print('numpy',numpy.__version__)"
/usr/bin/verilator --version
riscv64-unknown-elf-gcc --version | head -1
nproc; free -g | head -2
echo "=== shas ==="
sha256sum ~/t9/src/parent.c ~/t9/src/candidate.c "$A/diff/A-parent-to-candidate.patch"
sha256sum ~/t9/img/q00/image.bin ~/t9/img/q09/image.bin
sha256sum "$A/../"*.md 2>/dev/null | head
echo "=== host transcripts sizes ==="
wc -c ~/t9/out/host/*.txt
