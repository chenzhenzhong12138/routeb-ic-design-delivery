# -*- coding: utf-8 -*-
"""T11 S0 清场分类器（唯一规则源）。只读，不改动工作树。

规则顺序：审计保护 > 删除白名单 > 构建/工具产物 > 保留。
"""
import os, json
from pathlib import Path

ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
TRACE = Path(r"C:\Users\czz\AppData\Local\Temp\t11s0\audit-access-trace.json")
COLD = Path(r"D:\RouteB-cold")

LIBC = {"libc.a", "_libc.a", "__libc.a"}
ARCH_EXT = (".tar.gz", ".tgz", ".zip", ".7z")
# 保留的仿真器安装树（B-REPORT §4 / CPU status.json 来源绑定直接引用）
KEEP_GPU_TOOL_TREES = ("verilator", "verilator-5.040")   # 9-GPU复现/tools/<tree>
KEEP_VERILATOR_BINS = {"verilator", "verilator_bin"}     # bin/ 下仅保留启动器与实际二进制

def load_protected():
    if not TRACE.exists():
        raise SystemExit("missing audit trace: " + str(TRACE))
    d = json.loads(TRACE.read_text(encoding="utf-8"))
    return {str(Path(p).resolve()).lower() for p in d["opened"]}

def classify(rel: Path, protected: bool):
    ps = [p.lower() for p in rel.parts]
    name = rel.name
    low = name.lower()
    if protected:
        return ("AUDIT_BOUND", "keep", "audit_delivery.py 运行期读取并校验，移出即破坏审计")
    if "__pycache__" in ps:
        return ("PYCACHE", "delete", "Python 字节码缓存，解释器可重建（协议唯一允许删除项）")
    if low in LIBC:
        return ("LIBC_ARCHIVE", "move", "静态 libc 归档，工具链可重建")
    if any(p == "obj_dir" or p.endswith(".obj_dir") for p in ps):
        return ("OBJ_DIR", "move", "Verilator C++ 构建中间目录，可由 RTL 重建")
    if "obj" in ps and ("build-source" in ps or "build" in ps):
        return ("BUILD_OBJ", "move", "构建目标目录（Verilator 生成的 C++ 与 PCH）")
    if low.endswith(".gch"):
        return ("PCH", "move", "预编译头 .gch，编译副产物")
    if "soc" in ps and "gateware" in ps:
        return ("GATEWARE", "move", "soc/gateware 构建树（litex/verilator 生成）")
    if len(ps) >= 3 and ps[0] == "9-gpu复现" and ps[1] == "tools" and ps[2] in KEEP_GPU_TOOL_TREES:
        if ps[2] == "verilator-5.040":
            return ("KEEP", "keep", "保留：CPU 侧 Verilator 5.040（launcher SHA 与封存 status.json 一致）")
        if len(ps) == 5 and ps[3] == "bin" and ps[4] not in KEEP_VERILATOR_BINS:
            return ("TOOL_DEBUG_BIN", "move", "Verilator 调试/辅助二进制，未参与任何已记录构建")
        return ("KEEP", "keep", "保留：B-REPORT §4 来源绑定引用的 Verilator 5.050 安装树")
    if len(ps) >= 2 and ps[0] == "9-gpu复现" and ps[1] == "tools":
        return ("GPU_TOOLS", "move", "GPU 工具链安装树（安装器不进交付；冷存可回滚）")
    if len(ps) >= 2 and ps[0] == "9-gpu复现" and ps[1] == "downloads":
        return ("GPU_DOWNLOADS", "move", "GPU 源码/安装包下载缓存，可重新获取")
    if ".git" in ps and low.startswith("tmp_pack"):
        return ("GIT_TMP_PACK", "move", "中断的 git clone 残留 tmp pack，非有效仓库对象")
    if ".venv" in ps:
        return ("VENV", "move", "Python 虚拟环境，sources/setup 可重建")
    if low.endswith(ARCH_EXT) and (ps[0] == "9-gpu复现" or (ps[0] == "8-本轮实验" and ps[1].startswith("opensta"))):
        return ("TOOL_ARCHIVE", "move", "第三方工具源码/安装包，官方可重新获取")
    if (rel.as_posix().startswith("8-本轮实验/GPU压缩物理视图复核-20261108/recovered/")
            and rel.as_posix() != "8-本轮实验/GPU压缩物理视图复核-20261108/recovered/power/gpu/replay-top.v"):
        return ("DUP_PHYSICAL_VIEW", "move", "解压工作副本；与保留的同名 .gz 解压后逐字节相同（SHA 见 CLEANUP-REPORT）")
    if low == "sim.v":
        return ("SIM_VERILOG", "move", "Verilator 生成的顶层仿真包装")
    if low.startswith("sim_mem_") and low.endswith(".init"):
        return ("SIM_MEM_INIT", "move", "仿真内存初始化转储，可由运行重建")
    if low in ("vsim", "vsim.exe"):
        return ("SIM_BINARY", "move", "Verilator 仿真可执行，可由 RTL 重建")
    if low.endswith(".d"):
        return ("DEPFILE", "move", "编译依赖文件 .d，可由源码重建")
    if low.endswith(".o"):
        return ("OBJECT", "move", "编译中间产物 .o，可由源码重建")
    if low.endswith(".a"):
        return ("STATIC_LIB", "move", "静态归档 .a（非 libc），可由源码重建")
    return ("KEEP", "keep", "")

def walk():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames.sort()
        for fn in sorted(filenames):
            p = Path(dirpath) / fn
            try:
                st = p.stat()
            except OSError:
                continue
            if st.st_size is not None:
                yield p, st.st_size
