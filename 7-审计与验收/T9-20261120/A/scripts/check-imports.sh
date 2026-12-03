#!/bin/bash
set -u
~/t9/venv/bin/python -m pip install --quiet litedram liteeth litescope 2>&1 | tail -3
~/t9/venv/bin/python - <<'PY'
import sys
sys.path.insert(0,"/home/czz/t9/tree")
mods=["from migen import If","from litex.build.sim.config import SimConfig",
"from litex.soc.integration.builder import Builder",
"from litex.soc.integration.common import get_mem_data",
"from litex.soc.integration.soc import SoCRegion",
"from litex.soc.interconnect import wishbone",
"from litex.soc.interconnect.csr import AutoCSR",
"from litex.soc.interconnect.csr_eventmanager import EventManager",
"from litedram.frontend.wishbone import LiteDRAMWishbone2Native",
"from litex.gen import LiteXModule","from litex.tools.litex_sim import SimSoC"]
for m in mods:
    try:
        exec(m); print("OK  ",m)
    except Exception as e:
        print("FAIL",m,type(e).__name__,e)
PY
