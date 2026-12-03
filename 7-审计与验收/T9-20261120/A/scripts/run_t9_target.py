"""T9-A: run the native Nano image on VexRiscv_Full_4k, with a candidate C file
injected through a private BIOS copy.  Adapted from
sources/scripts/run_student_mini_native_cpu.py (serial-queue lock replaced by a
local lock; candidate source is bound and hashed)."""
import argparse, hashlib, json, os, queue, signal, subprocess, sys, threading, time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def build_child(work, image_dir, bios_dir, candidate):
    os.cpu_count = lambda: min(2, len(os.sched_getaffinity(0)))
    from litex.soc.integration.builder import Builder
    from integration.litex.soc import build_soc
    original = Builder.add_software_package
    def add_package(self, name, *args, **kwargs):
        if name == 'bios':
            return original(self, name, str(bios_dir))
        return original(self, name, *args, **kwargs)
    Builder.add_software_package = add_package
    os.environ.update(COURSE_ROOT=str(ROOT), COURSE_NATIVE_IMAGE_DIR=str(image_dir),
                      COURSE_NATIVE_CANDIDATE_DIR=str(Path(candidate).parent))
    image = work / 'loader.bin'
    build_soc(output_dir=work / 'soc', run=False, cpu_b0=True, control_smoke=True,
              cpu_variant='full', student_mini_image=image,
              student_mini_count=image.stat().st_size // 1936)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--image-dir', type=Path, required=True)
    ap.add_argument('--candidate', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--tag', required=True)
    ap.add_argument('--build-only', action='store_true')
    args = ap.parse_args()
    image_dir = args.image_dir.resolve()
    candidate = args.candidate.resolve()
    out = args.out.resolve(); out.mkdir(parents=True, exist_ok=True)
    print(json.dumps(dict(stage='START', tag=args.tag, image=str(image_dir),
                          candidate=str(candidate))), flush=True)

    paths = [candidate, image_dir / 'manifest.json', image_dir / 'image.bin',
             image_dir / 'student_mini_native_image.h',
             ROOT / 'integration/litex/soc.py', ROOT / 'integration/litex/bios/Makefile',
             ROOT / 'software/operator_scalar.c',
             ROOT / 'build/vexriscv-profiles/VexRiscv_Full_4k.v']
    paths += sorted((ROOT / 'integration/litex/native_nano_bios').glob('*'))
    paths += sorted((ROOT / 'software/include').glob('*.h'))
    bindings = {str(p): sha(p) for p in paths if p.is_file()}
    print(json.dumps(dict(stage='BINDINGS', count=len(bindings))), flush=True)

    state = dict(tag=args.tag, status='RUNNING', candidate=str(candidate),
                 candidate_sha256=sha(candidate), image_dir=str(image_dir),
                 image_sha256=sha(image_dir / 'image.bin'),
                 python=sys.executable, verilator=os.environ.get('COURSE_VERILATOR_BIN'),
                 bindings=bindings, started_at=datetime.now(timezone.utc).isoformat())
    (out / 'status.json').write_text(json.dumps(state, indent=2))

    work = out / 'work'
    work.mkdir(parents=True, exist_ok=True)
    blob = (image_dir / 'image.bin').read_bytes()
    loader = work / 'loader.bin'
    loader.write_bytes(blob + bytes((-len(blob)) % 1936))
    state['loader_bytes'] = loader.stat().st_size
    state['blocks'] = loader.stat().st_size // 1936

    bios_dir = work / 'candidate-bios'
    if not bios_dir.exists():
        import shutil
        shutil.copytree(ROOT / 'integration/litex/native_nano_bios', bios_dir)
        mk = bios_dir / 'Makefile'
        mk.write_text(mk.read_text().replace(
            'VPATH = ', 'CFLAGS += -I$(COURSE_ROOT)/software\nVPATH = $(COURSE_NATIVE_CANDIDATE_DIR):'))

    env = dict(os.environ, COURSE_ROOT=str(ROOT), COURSE_NATIVE_IMAGE_DIR=str(image_dir),
               COURSE_NATIVE_CANDIDATE_DIR=str(candidate.parent),
               COURSE_VERILATOR_BIN=os.environ.get('COURSE_VERILATOR_BIN', '/usr/bin/verilator'),
               MAKEFLAGS='-j2', PYTHONUNBUFFERED='1', CUDA_VISIBLE_DEVICES='', HIP_VISIBLE_DEVICES='')
    for k in ('COURSE_STUDENT_MINI',):
        env.pop(k, None)

    t0 = time.monotonic()
    ok = False
    try:
        with (work / 'build.log').open('w') as log:
            child = subprocess.Popen([sys.executable, str(Path(__file__)), '--image-dir', str(image_dir),
                                      '--candidate', str(candidate), '--out', str(out), '--tag', args.tag,
                                      '--build-only'], cwd=ROOT, env=env, stdout=log,
                                     stderr=subprocess.STDOUT, start_new_session=True)
            code = child.wait(timeout=1500)
        state['build_seconds'] = round(time.monotonic() - t0, 2)
        print(json.dumps(dict(stage='BUILD_DONE', rc=code, seconds=state['build_seconds'])), flush=True)
        if code:
            state['status'] = 'BUILD_FAILED'
            return 1
        if args.build_only:
            state['status'] = 'BUILD_OK'
            return 0
        t1 = time.monotonic()
        sim = work / 'soc/gateware/obj_dir/Vsim'
        if not sim.is_file():
            found = sorted(p for p in (work / 'soc/gateware').rglob('*')
                           if p.is_file() and p.name.startswith('Vsim') and os.access(p, os.X_OK))
            if not found:
                raise RuntimeError('simulator binary not found under soc/gateware')
            sim = found[0]
        state['simulator_path'] = str(sim)
        # litex_sim loads its external modules from "./modules/" relative to cwd.
        child = subprocess.Popen([str(sim)], cwd=work / 'soc/gateware',
                                 env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                 errors='replace', bufsize=1, start_new_session=True)
        messages = queue.Queue()
        def drain():
            for line in child.stdout:
                messages.put(line)
            messages.put(None)
        threading.Thread(target=drain, daemon=True).start()
        deadline = time.monotonic() + 900
        complete = False
        with (out / 'console.log').open('w', buffering=1) as log:
            while time.monotonic() < deadline:
                try:
                    line = messages.get(timeout=1)
                except queue.Empty:
                    continue
                if line is None:
                    break
                log.write(line)
                if line.startswith('STUDENT_NATIVE_CPU_COMPLETE '):
                    complete = True
                    break
        state['run_seconds'] = round(time.monotonic() - t1, 2)
        print(json.dumps(dict(stage='RUN_DONE', complete=complete, seconds=state['run_seconds'])), flush=True)
        state['status'] = 'TRANSCRIPTS_COLLECTED' if complete else 'RUN_INCOMPLETE'
        ok = complete
    except Exception as error:
        state['status'] = 'ERROR'
        state['reason'] = f'{type(error).__name__}: {error}'
        print(json.dumps(dict(stage='ERROR', reason=state['reason'])), flush=True)
    finally:
        try:
            if child and child.poll() is None:
                os.killpg(child.pid, signal.SIGTERM)
        except Exception:
            pass
        state['elapsed_seconds'] = round(time.monotonic() - t0, 2)
        state['simulator_sha256'] = sha(work / 'soc/gateware/obj_dir/Vsim') if (work / 'soc/gateware/obj_dir/Vsim').is_file() else None
        state['bios_sha256'] = sha(work / 'soc/software/bios/bios.bin') if (work / 'soc/software/bios/bios.bin').is_file() else None
        state['finished_at'] = datetime.now(timezone.utc).isoformat()
        (out / 'status.json').write_text(json.dumps(state, indent=2))
    return 0 if ok else 1


if __name__ == '__main__':
    if '--build-only' in sys.argv:
        a = argparse.ArgumentParser()
        a.add_argument('--image-dir', type=Path, required=True)
        a.add_argument('--candidate', type=Path, required=True)
        a.add_argument('--out', type=Path, required=True)
        a.add_argument('--tag', required=True)
        a.add_argument('--build-only', action='store_true')
        ns = a.parse_args()
        build_child(ns.out.resolve() / 'work', ns.image_dir.resolve(),
                    ns.out.resolve() / 'work/candidate-bios', ns.candidate.resolve())
        raise SystemExit(0)
    raise SystemExit(main())
