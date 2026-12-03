#!/usr/bin/env python3
# T8 generic runner: run one frozen Nano question on the RTLSIM backend.
# Reuses the T7-verified environment (ocl-icd loader, round-local pocl.icd, LLVM clang/ld.lld shim).
import argparse, hashlib, json, os, re, signal, subprocess, sys, threading, time
from datetime import datetime

R = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
BASE = R + "/8-本轮实验/Nano冻结问题GPU目标-20261108"
COMPLETION = R + "/8-本轮实验/Nano冻结问题双端验收-20261108/completion.json"
HOME = os.path.expanduser("~")
OCLDIR = HOME + "/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu"
ICD = HOME + "/t7-q0/icd"
SHIM = HOME + "/t7-q0/shim/llvm"
TOOLS = R + "/9-GPU复现/tools"
RT = R + "/9-GPU复现/rtlsim-optimization"
BUILD = R + "/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build"

POCL = {"POCL_IGNORE_CL_STD":"1","POCL_VORTEX_XLEN":"32","LLVM_PREFIX":"/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/llvm-vortex","POCL_PATH_LLVM_SPIRV":"/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/llvm-vortex/bin/llvm-spirv","POCL_VORTEX_BINTOOL":"OBJCOPY=/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/llvm-vortex/bin/llvm-objcopy /mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/vortex/sw/kernel/scripts/vxbin.py","POCL_VORTEX_CFLAGS":"-O2 -ffp-contract=off -I/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build/sw --target=riscv32-unknown-elf -O3 -mcmodel=medany --sysroot=/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/riscv32-gnu-toolchain/riscv32-unknown-elf --gcc-toolchain=/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/riscv32-gnu-toolchain -fno-rtti -fno-exceptions -nostartfiles -nostdlib -fdata-sections -ffunction-sections -I/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build/sw -I/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build/hw -I/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/vortex/sw/kernel/include -DVX_CFG_XLEN=32 -DVX_CFG_XLEN_32 -DNDEBUG -D__VORTEX__ -Xclang -target-feature -Xclang +xvortex -Xclang -target-feature -Xclang +zicond -mllvm -disable-loop-idiom-all -march=rv32imaf -mabi=ilp32f","POCL_VORTEX_LDFLAGS":"/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu/dcc89284535325e77db3315035b5bfbd571ddf7760d2aae014bbb42425f5254d/device_compat.o -fuse-ld=lld -Wl,-z,norelro -Wl,-Bstatic,--gc-sections,-T/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/vortex/sw/kernel/scripts/link32.ld,--defsym=STARTUP_ADDR=0x80000000 /mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu/dcc89284535325e77db3315035b5bfbd571ddf7760d2aae014bbb42425f5254d/kernel_compat/libvortex2.a -L/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/libc32/lib -lm -lc /mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/libcrt32/lib/baremetal/libclang_rt.builtins-riscv32.a"}

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--qidx", required=True, help="two-digit question index, e.g. 00 or 03")
    ap.add_argument("--out", required=True)
    ap.add_argument("--timeout", type=float, default=1800.0)
    ap.add_argument("--driver", default="rtlsim")
    a = ap.parse_args()
    q = a.qidx
    qdir = os.path.join(BASE, q)
    binp = os.path.join(qdir, "kernel-source-and-binary", "native_nano")
    imgp = os.path.join(qdir, "image", "image.bin")
    out = os.path.abspath(os.path.expanduser(a.out))
    os.makedirs(out, exist_ok=True)

    comp = json.load(open(COMPLETION))
    rec = [r for r in comp["records"] if int(r["index"]) == int(q)][0]

    env = dict(os.environ)
    env.update(POCL)
    env["LLVM_PREFIX"] = SHIM
    env["PATH"] = SHIM + "/bin:" + env.get("PATH", "/usr/bin:/bin")
    env["OCL_ICD_VENDORS"] = ICD
    env["LD_LIBRARY_PATH"] = ":".join([OCLDIR, RT, R + "/9-GPU复现/vortex/third_party/ramulator",
        TOOLS + "/chipstar/lib", TOOLS + "/pocl/lib", BUILD + "/sw/runtime", TOOLS + "/llvm-vortex/lib",
        "/usr/lib/x86_64-linux-gnu"])
    env["VORTEX_DRIVER"] = a.driver
    env["VORTEX_PROFILING"] = "0"
    env["VORTEX_CP_POLL_TIMEOUT_S"] = "1800"

    bsha, isha = sha256(binp), sha256(imgp)
    meta = [
        "round=T8 question=%s (%s)" % (q, rec["question"]),
        "start_local=" + datetime.now().astimezone().isoformat(timespec="seconds"),
        "timeout_budget_s=%s" % a.timeout,
        "cmd=%s %s" % (binp, imgp),
        "bin_sha256=" + bsha,
        "img_sha256=" + isha,
        "expected_tokens=" + ",".join(str(t) for t in rec["tokens"]),
        "expected_steps=%d" % rec["target_steps"],
        "vortex_driver=" + a.driver,
        "ld_library_path=" + env["LD_LIBRARY_PATH"],
        "ocl_icd_vendors=" + ICD,
        "ocl_loader=" + os.path.realpath(OCLDIR + "/libOpenCL.so.1"),
        "pocl_icd=" + open(ICD + "/pocl.icd").read().strip(),
        "llvm_prefix=" + SHIM,
        "clang=" + os.path.realpath(SHIM + "/bin/clang"),
    ]
    open(os.path.join(out, "meta.txt"), "w").write("\n".join(meta) + "\n")

    t0 = time.monotonic()
    log = open(os.path.join(out, "run.log"), "wb")
    p = subprocess.Popen([binp, imgp], cwd=out, env=env, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, start_new_session=True)
    lines = []
    lock = threading.Lock()
    killed = {"v": False}

    def reader():
        buf = b""
        while True:
            chunk = p.stdout.read(4096)
            if not chunk:
                break
            log.write(chunk); log.flush()
            buf += chunk
            while b"\n" in buf:
                ln, buf = buf.split(b"\n", 1)
                with lock:
                    lines.append((time.monotonic() - t0, ln.decode("utf-8", "replace")))
        if buf:
            with lock:
                lines.append((time.monotonic() - t0, buf.decode("utf-8", "replace")))

    th = threading.Thread(target=reader, daemon=True); th.start()

    def watchdog():
        try:
            p.wait(timeout=a.timeout)
        except subprocess.TimeoutExpired:
            killed["v"] = True
            try:
                os.killpg(os.getpgid(p.pid), signal.SIGTERM)
            except Exception:
                pass
    w = threading.Thread(target=watchdog, daemon=True); w.start()
    rc = p.wait()
    th.join(timeout=30)
    wall = time.monotonic() - t0
    log.close()

    text = "".join(l + "\n" for _, l in lines)
    toks = [(int(m.group(1)), int(m.group(2))) for m in re.finditer(r"step=(\d+) token=(\d+)", text)]
    perf = re.search(r"PERF: instrs=(\d+), cycles=(\d+), IPC=([0-9.]+)", text)
    cache = "Loaded from cache" in text
    fresh = "building directly" in text
    first_tok = None
    for t, l in lines:
        if "STUDENT_NATIVE_TOKEN" in l:
            first_tok = t
            break
    tok_times = [t for t, l in lines if "STUDENT_NATIVE_TOKEN" in l]
    res = {
        "round": "T8", "question": q, "question_text": rec["question"],
        "exit": rc, "timed_out": killed["v"], "wall_s": round(wall, 3),
        "end_local": datetime.now().astimezone().isoformat(timespec="seconds"),
        "tokens": [t for _, t in toks], "steps": len(toks),
        "expected_tokens": rec["tokens"], "expected_steps": rec["target_steps"],
        "instrs": int(perf.group(1)) if perf else None,
        "cycles": int(perf.group(2)) if perf else None,
        "ipc": float(perf.group(3)) if perf else None,
        "cache_hit": cache, "fresh_build": fresh,
        "ttft_wall_s": round(first_tok, 3) if first_tok else None,
        "token_wall_s": [round(x, 3) for x in tok_times],
        "bin_sha256": bsha, "img_sha256": isha,
    }
    open(os.path.join(out, "result.json"), "w").write(json.dumps(res, ensure_ascii=False, indent=1) + "\n")
    open(os.path.join(out, "timings.json"), "w").write(json.dumps(
        [{"t": round(t, 4), "line": l} for t, l in lines], ensure_ascii=False, indent=0) + "\n")
    print(json.dumps({k: res[k] for k in ("question", "exit", "timed_out", "wall_s", "tokens", "cycles", "instrs", "cache_hit")}, ensure_ascii=False))
    return 0 if rc == 0 else (124 if killed["v"] else rc)

if __name__ == "__main__":
    sys.exit(main())
