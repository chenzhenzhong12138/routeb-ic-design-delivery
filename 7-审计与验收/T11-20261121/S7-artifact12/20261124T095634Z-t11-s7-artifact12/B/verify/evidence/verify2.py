
import os,json,re,hashlib,csv,glob
RES=r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付\7-审计与验收\T11-20261121\S7-artifact12\20261124T095634Z-t11-s7-artifact12"
RUN=r"D:\RouteB-work\T11-S7-artifact12-20261124T095634Z-t11-s7-artifact12"
OLD=r"D:\RouteB-work\T11-S7-followup-20261124T071008Z-t11-s7-followup"
MY=os.path.join(RES,"B","verify","repro","root")
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
CPU_RE=re.compile(r'^STUDENT_NATIVE_CPU status=(\d+) count=(\d+) cycles=(\d+):(\d+) instructions=(\d+):(\d+) ibus_bytes=(\d+):(\d+) dbus_bytes=(\d+):(\d+)')
bind={}
for row in csv.DictReader(open(os.path.join(RES,"A","bind12.csv"),encoding="utf-8")): bind[(row["q"],row["member"])]=row
REUSE={("q02","A0"):os.path.join(OLD,"runs","A0-q02"),("q02","M0"):os.path.join(OLD,"runs","M0-q02"),
       ("q06","A0"):os.path.join(OLD,"runs","B","A0-q06-bare"),("q06","M0"):os.path.join(OLD,"runs","B","M0-q06-bare")}
out={"xcheck":[],"reuse":[],"valid_mismatch":[],"grep":{},"repro":{},"rom_build":[]}
for q in ["q%02d"%i for i in range(12)]:
    for m in ("A0","M0"):
        d=REUSE.get((q,m)) or os.path.join(RES,"A","runs",m,q)
        rj=json.load(open(os.path.join(d,"run.json"),encoding="utf-8"))
        log=open(os.path.join(d,"console.log"),encoding="utf-8",errors="replace").read()
        m2=None
        for ln in log.splitlines():
            if ln.startswith("STUDENT_NATIVE_CPU status="): m2=CPU_RE.match(ln); break
        ok = bool(m2) and int(m2.group(1))==0 and int(m2.group(4))==rj["cpu"]["cycles"] and int(m2.group(2))==rj["cpu"]["count"]
        out["xcheck"].append({"q":q,"m":m,"console_cpu_line":bool(m2),"status":int(m2.group(1)) if m2 else None,
            "console_cycles":int(m2.group(4)) if m2 else None,"json_cycles":rj["cpu"]["cycles"],"match":ok})
        # build rom sha
        rp=os.path.join(RUN,"build",m,"rom",q+".init")
        out["rom_build"].append({"q":q,"m":m,"build_rom_sha":sha(rp) if os.path.exists(rp) else None,
            "bind":bind[(q,m)]["init_sha256"],"ok":os.path.exists(rp) and sha(rp)==bind[(q,m)]["init_sha256"]})
# reuse audit
for (q,m),d in REUSE.items():
    rj=json.load(open(os.path.join(d,"run.json"),encoding="utf-8"))
    cop=os.path.join(RES,"A","runs",m,q)
    rec={"q":q,"m":m,"dir":d.replace("\\","/"),
         "norm_sha":sha(os.path.join(d,"console.norm")),
         "digest_file":open(os.path.join(d,"console.norm.digest")).read().strip(),
         "json_digest":rj["digest"],
         "frozen_bind_rom":bind[(q,m)]["init_sha256"],
         "old_rom_sha":sha(os.path.join(d,"sim_rom.init")),
         "my_rom_sha":sha(os.path.join(MY,"build",m,"rom",q+".init")),
         "old_vsim_sha":sha(os.path.join(d,"Vsim")) if os.path.exists(os.path.join(d,"Vsim")) else None,
         "old_runjson_sha":sha(os.path.join(d,"run.json")),
         "copied_runjson_sha":sha(os.path.join(cop,"run.json")),
         "copied_rom_sha":sha(os.path.join(cop,"sim_rom.init")),
         "session":rj["cpu"]["cycles"],"ttft":rj["ttft"],"decode":rj["decode"],
         "complete":rj["complete"],"timeout":rj["timeout"],"n_token":rj["n_token"],
         "n_hidden":rj["n_hidden"],"n_logits":rj["n_logits"],"status":rj["cpu"]["status"],
         "tokens":rj["tokens"],"pid":rj["pid"],"pgrep_before":rj["pgrep_before"],"pgrep_after":rj["pgrep_after"]}
    rec["ok"]=(rec["norm_sha"]==rec["digest_file"]==rec["json_digest"]==bind[(q,m)] and False) or (
        rec["norm_sha"]==rec["digest_file"]==rec["json_digest"] and
        rec["old_rom_sha"]==rec["my_rom_sha"]==bind[(q,m)]["init_sha256"] and
        rec["old_vsim_sha"]=="aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf" and
        rec["old_runjson_sha"]==rec["copied_runjson_sha"] and rec["copied_rom_sha"]==rec["old_rom_sha"] and
        rec["pgrep_before"]=="0" and rec["pgrep_after"]=="0")
    out["reuse"].append(rec)
# valid.csv vs my checks
val={(r["q"],r["member"]):r for r in csv.DictReader(open(os.path.join(RES,"A","valid.csv"),encoding="utf-8"))}
for k,r in val.items():
    if any(r[c]!="True" for c in ("digest_ok","steps_ok","count_ok","hidden_ok","logits_ok","tokens_ok","complete_ok","rom_ok","nonempty_ok","pgrep_ok")):
        out["valid_mismatch"].append({"row":k,"vals":r})
# grep forbidden tokens in A/*
pats=["pkill","sandbox_permissions","rm -rf","shutil.rmtree","删除"]
for p in pats:
    hits=[]
    for f in glob.glob(os.path.join(RES,"A","**","*.*"),recursive=True):
        if f.endswith((".csv",".md",".json",".py",".txt",".log")) and "console" not in os.path.basename(f):
            try: t=open(f,encoding="utf-8",errors="replace").read()
            except: continue
            if p in t: hits.append(os.path.relpath(f,RES))
    out["grep"][p]=hits
# repro
for m,ema in (("A0",7126919),("M0",6306442)):
    d=os.path.join(RES,"B","verify","repro","q09",m)
    rj=json.load(open(os.path.join(d,"run.json"),encoding="utf-8"))
    out["repro"][m]={"session":rj["cpu"]["cycles"],"A_session":ema,
        "rel_diff_pct":round(100.0*(rj["cpu"]["cycles"]-ema)/ema,6),
        "ttft":rj["ttft"],"decode":rj["decode"],"digest":rj["digest"],"steps":len(rj["steps"]),
        "n_hidden":rj["n_hidden"],"n_logits":rj["n_logits"],"tokens":rj["tokens"],
        "pid":rj["pid"],"wall_s":rj["wall_s"],"complete":rj["complete"],
        "pgrep_before":rj["pgrep_before"],"pgrep_after":rj["pgrep_after"],
        "cpu":rj["cpu"],"digest_ok":rj["digest"]=="c66bd521e1df022495e362c47531f645fef881abad5f54cf77b62705a014318e",
        "steps_ok":len(rj["steps"])==5,"rom_sha":rj["rom_sha"],"bios_sha":rj["bios_sha"]}
json.dump(out,open(os.path.join(RES,"B","verify","evidence","verify2.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("XCHECK all match:",all(x["match"] for x in out["xcheck"]), sum(1 for x in out["xcheck"]))
print("ROM build all ok:",all(x["ok"] for x in out["rom_build"]), sum(1 for x in out["rom_build"]))
print("REUSE all ok:",all(r["ok"] for r in out["reuse"]))
for r in out["reuse"]:
    print(" ",r["q"],r["m"],"ok=",r["ok"],"norm=",r["norm_sha"][:12],"rom=",r["old_rom_sha"][:12],"myrom=",r["my_rom_sha"][:12],"vsim=",str(r["old_vsim_sha"])[:12],"rjson_eq=",r["old_runjson_sha"]==r["copied_runjson_sha"],"pid=",r["pid"],"s=",r["session"])
print("VALID mismatch:",out["valid_mismatch"])
print("GREP:",json.dumps(out["grep"],ensure_ascii=False)[:800])
print("REPRO:",json.dumps(out["repro"],ensure_ascii=False,indent=1))
