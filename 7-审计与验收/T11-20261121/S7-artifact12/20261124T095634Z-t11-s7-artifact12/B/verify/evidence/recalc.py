
import os,json,hashlib,statistics,re,csv,sys
RES = r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付\7-审计与验收\T11-20261121\S7-artifact12\20261124T095634Z-t11-s7-artifact12"
RUN = r"D:\RouteB-work\T11-S7-artifact12-20261124T095634Z-t11-s7-artifact12"
OLD = r"D:\RouteB-work\T11-S7-followup-20261124T071008Z-t11-s7-followup"
OUT = os.path.join(RES,"B","verify")
os.makedirs(os.path.join(OUT,"evidence"),exist_ok=True)

FROZEN = {
 "q00":(6,4,[23,52,109,4],"b32cfaa817060a9f8135ce97cf63b9745d394ffd5f36ba5a0415ee263ba7a5b6"),
 "q01":(6,4,[23,52,109,4],"faf7a43557be8fc0a4efd1240caa3f59547d6884f4c983f9804ef406501c860c"),
 "q02":(4,4,[23,52,109,4],"324c7cb8d628421f31f6c4598013b6684e4be400ffb39fa9c23f6dcd9899f7b0"),
 "q03":(7,7,[67,73,58,30,68,8,4],"bb19729f2e93869f8f57056de133bf0478b0e035d32ca43911151c8a9a5796d5"),
 "q04":(7,7,[67,73,58,30,68,8,4],"1c1f52e5f0fc6bed5cc1562fc97ae4341039b2fd01bab7203ef71a58e5f061a3"),
 "q05":(7,7,[67,73,58,30,68,8,4],"0ca6d6f091244c4e74c83fba50d79acf2932494bd1b9aa50938f3957c70bfbac"),
 "q06":(11,11,[67,69,84,97,90,56,71,51,82,8,4],"88953f841b504d473bc17f6ce5648ef3d265a7e1e2c0abb02ad46230399428c0"),
 "q07":(10,11,[67,69,84,97,90,56,71,51,82,8,4],"d9c3b34efe828ba50b4c1443bbfc638ff7220b4a92e7aa5c71120438e6023119"),
 "q08":(9,11,[67,69,84,97,90,56,71,51,82,8,4],"57d5ba63ff45789e354b95e33ac6a4f33319e4c295c2acadc828b131ece438e2"),
 "q09":(10,5,[92,16,15,8,4],"c66bd521e1df022495e362c47531f645fef881abad5f54cf77b62705a014318e"),
 "q10":(10,5,[92,16,15,8,4],"80caa89102eb76f039b2fb15b10a6d99e0a032b2aa96a8ae97774978c9dc350c"),
 "q11":(7,5,[92,16,15,8,4],"c6bc4e13ea0eb5d2c5192464bc30dfe57095f4c9aa4bd36b35d725629682b734"),
}
BIOS = {"A0":"125210f59af14f930acec3062b48bfde68f949963d0f8c5d964564ef5cab177b",
        "M0":"5aa7a54dcdb66845f60668ebbcc54218fb7d1c0fd7ce344b8f4472fca7d26432"}
VSIM = "aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf"
REUSE = {("q02","A0"):os.path.join(OLD,"runs","A0-q02"),
         ("q02","M0"):os.path.join(OLD,"runs","M0-q02"),
         ("q06","A0"):os.path.join(OLD,"runs","B","A0-q06-bare"),
         ("q06","M0"):os.path.join(OLD,"runs","B","M0-q06-bare")}

def sha(p):
    if not os.path.exists(p): return None
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()

# bind12
bind={}
with open(os.path.join(RES,"A","bind12.csv"),encoding="utf-8") as f:
    for row in csv.DictReader(f): bind[(row["q"],row["member"])]=row

rows=[]; issues=[]
for q in sorted(FROZEN):
    pt,exp_steps,exp_tokens,frozen_digest=FROZEN[q]
    for m in ("A0","M0"):
        d=REUSE.get((q,m)) or os.path.join(RES,"A","runs",m,q)
        rj=json.load(open(os.path.join(d,"run.json"),encoding="utf-8"))
        cn=os.path.join(d,"console.norm")
        raw=open(cn,"rb").read()
        dig=hashlib.sha256(raw).hexdigest()
        txt=raw.decode("utf-8",errors="replace")
        toks=[];hid=[];log=[];stp=[]
        for ln in txt.splitlines():
            mm=re.match(r"^TOKEN\s+(\d+)\s+(-?\d+)\s+(\S+)\s+(\S+)$",ln)
            if mm:
                stp.append(int(mm.group(1))); toks.append(int(mm.group(2)))
                hid.append(len(mm.group(3).split(","))); log.append(len(mm.group(4).split(",")))
        comp=re.search(r"STUDENT_NATIVE_CPU_COMPLETE count=(\d+)",txt)
        cpu=re.search(r"STUDENT_NATIVE_CPU status=(\d+) count=(\d+) cycles=0:(\d+) instructions=0:(\d+) ibus_bytes=0:(\d+) dbus_bytes=0:(\d+)",txt)
        begin=re.search(r"prompt_tokens=(\d+)",txt)
        sess=rj["cpu"]["cycles"]; ttft=rj["ttft"]
        dec=sum(rj["steps"][i+1]["elapsed"]-rj["steps"][i]["elapsed"] for i in range(len(rj["steps"])-1))/max(1,len(rj["steps"])-1)
        romp=os.path.join(d,"sim_rom.init")
        rom_sha=sha(romp)
        rows.append(dict(q=q,member=m,dir=d,layer="reuse" if (q,m) in REUSE else "fresh",
            session=sess,ttft=ttft,decode=dec,instr=rj["cpu"]["instructions"],
            ibus=rj["cpu"]["ibus_bytes"],dbus=rj["cpu"]["dbus_bytes"],
            digest=dig,dig_file=open(os.path.join(d,"console.norm.digest"),encoding="utf-8").read().strip(),
            rj_digest=rj["digest"],frozen=frozen_digest,
            steps=len(stp),exp_steps=exp_steps,hidden=sum(hid),logits=sum(log),
            hw=set(hid),lw=set(log),tokens=toks,tokens_ok=(toks==exp_tokens),
            complete=(int(comp.group(1)) if comp else -1),
            status=(int(cpu.group(1)) if cpu else -1),
            cpu_cycles=(int(cpu.group(3)) if cpu else -1),
            cpu_count=(int(cpu.group(2)) if cpu else -1),
            prompt=(int(begin.group(1)) if begin else -1),exp_prompt=pt,
            rom_sha=rom_sha,bind_rom=bind[(q,m)]["init_sha256"],
            bios_sha=sha(os.path.join(RUN,"build",m,"software","bios","bios.bin")),
            vsim_sha=sha(os.path.join(RUN,"preflight","Vsim")),
            wall=rj.get("wall_s"),pid=rj.get("pid"),
            pgrep_before=rj.get("pgrep_before"),pgrep_after=rj.get("pgrep_after"),
            nonempty=rj.get("nonempty_ok"),timeout=rj.get("timeout"),anomaly=rj.get("anomaly")))
        r=rows[-1]
        def chk(name,ok,detail=""):
            if not ok: issues.append(f"{q}/{m} {name} {detail}")
        chk("digest",dig==frozen_digest and dig==r["dig_file"]==r["rj_digest"],dig[:12])
        chk("steps",r["steps"]==exp_steps,f'{r["steps"]} vs {exp_steps}')
        chk("hidden",r["hidden"]==16*exp_steps and r["hw"]=={16},str(r["hidden"]))
        chk("logits",r["logits"]==256*exp_steps and r["lw"]=={256},str(r["logits"]))
        chk("tokens",r["tokens_ok"],str(toks))
        chk("complete",r["complete"]==exp_steps,str(r["complete"]))
        chk("status",r["status"]==0,str(r["status"]))
        chk("session_xcheck",sess==r["cpu_cycles"],f'{sess} vs {r["cpu_cycles"]}')
        chk("rom",rom_sha==r["bind_rom"],str(rom_sha))
        chk("bios",r["bios_sha"]==BIOS[m],str(r["bios_sha"]))
        chk("vsim",r["vsim_sha"]==VSIM,str(r["vsim_sha"]))
        chk("prompt",r["prompt"]==pt,f'{r["prompt"]} vs {pt}')
        chk("nonempty",bool(r["nonempty"]) and bool(dig))
        chk("pgrep",r["pgrep_before"]=="0" and r["pgrep_after"]=="0")

# r(q)
S={}
for r in rows: S[(r["q"],r["member"])]=r
perq=[]
for q in sorted(FROZEN):
    a=S[(q,"A0")]; c=S[(q,"M0")]
    r_pct=100.0*(a["session"]-c["session"])/a["session"]
    perq.append(dict(q=q,ctrl=a["session"],cand=c["session"],r=r_pct,
        ttft_c=a["ttft"],ttft_m=c["ttft"],ttft_reg=100.0*(c["ttft"]-a["ttft"])/a["ttft"],
        dec_c=a["decode"],dec_m=c["decode"],dec_reg=100.0*(c["decode"]-a["decode"])/a["decode"],
        sess_reg=100.0*(c["session"]-a["session"])/a["session"],
        instr_d=c["instr"]-a["instr"],ibus_d=c["ibus"]-a["ibus"],dbus_d=c["dbus"]-a["dbus"],
        identical=(a["digest"]==c["digest"]==FROZEN[q][3])))
rs=[p["r"] for p in perq]
mean=sum(rs)/len(rs); med=statistics.median(rs)
mn=min(perq,key=lambda p:p["r"])
summary=dict(mean_r=round(mean,4),median_r=round(med,4),min_r=round(mn["r"],4),min_q=mn["q"],
    regressions=[p["q"] for p in perq if p["r"]<0],
    j1=all(p["identical"] and S[(p["q"],"A0")]["steps"]==S[(p["q"],"M0")]["steps"]==FROZEN[p["q"]][1] for p in perq),
    j2=mean>0,
    j3_max=max(p["sess_reg"] for p in perq), j4_max=max(p["ttft_reg"] for p in perq),
    j5_max=max(p["dec_reg"] for p in perq),
    issues=issues)
# distinct pids / pgrep
pids=[r["pid"] for r in rows]
summary["pids_distinct"]=len(set(pids)); summary["pids_total"]=len(pids)
summary["pgrep_all_zero"]=all(r["pgrep_before"]=="0" and r["pgrep_after"]=="0" for r in rows)

# compare to A/per-question.csv
Aq={}
with open(os.path.join(RES,"A","per-question.csv"),encoding="utf-8") as f:
    for row in csv.DictReader(f): Aq[row["q"]]=row
diffs=[]
for p in perq:
    a=Aq[p["q"]]
    for k,mine,theirs in (("ctrl_session",p["ctrl"],int(a["ctrl_session"])),
                          ("cand_session",p["cand"],int(a["cand_session"])),
                          ("r_pct",round(p["r"],2),float(a["r_pct"])),
                          ("ttft_ctrl",p["ttft_c"],float(a["ttft_ctrl"])),
                          ("ttft_cand",p["ttft_m"],float(a["ttft_cand"])),
                          ("decode_ctrl",round(p["dec_c"],4),float(a["decode_ctrl"])),
                          ("decode_cand",round(p["dec_m"],4),float(a["decode_cand"])),
                          ("ttft_reg",round(p["ttft_reg"],2),float(a["ttft_regress_pct"])),
                          ("dec_reg",round(p["dec_reg"],2),float(a["decode_regress_pct"]))):
        if abs(float(mine)-float(theirs))>0.011: diffs.append(f'{p["q"]}.{k}: mine={mine} A={theirs}')
summary["diff_vs_A"]=diffs

with open(os.path.join(OUT,"recalc.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["q","ctrl_session","cand_session","r_pct","p_pp","ttft_ctrl","ttft_cand","ttft_regress_pct","decode_ctrl","decode_cand","decode_regress_pct","session_regress_pct","delta_instr","delta_ibus","delta_dbus","out_identical","A_r_pct","diff"])
    for p in perq:
        a=Aq[p["q"]]
        w.writerow([p["q"],p["ctrl"],p["cand"],round(p["r"],4),round(100.0*(p["ctrl"]-p["cand"])/7184546,2),
            p["ttft_c"],p["ttft_m"],round(p["ttft_reg"],2),round(p["dec_c"],4),round(p["dec_m"],4),
            round(p["dec_reg"],2),round(p["sess_reg"],2),p["instr_d"],p["ibus_d"],p["dbus_d"],p["identical"],
            a["r_pct"],"same" if abs(round(p["r"],2)-float(a["r_pct"]))<=0.011 else "DIFF"])
with open(os.path.join(OUT,"evidence","members_raw.csv"),"w",newline="",encoding="utf-8") as f:
    ks=["q","member","layer","session","ttft","decode","instr","ibus","dbus","digest","steps","hidden","logits","tokens","complete","status","prompt","rom_sha","bind_rom","bios_sha","vsim_sha","wall","pid"]
    w=csv.writer(f); w.writerow(ks)
    for r in rows: w.writerow([ (json.dumps(r[k]) if k=="tokens" else r[k]) for k in ks])
json.dump(summary,open(os.path.join(OUT,"evidence","summary.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(summary,ensure_ascii=False,indent=1))
print("PERQ")
for p in perq: print(p["q"],p["ctrl"],p["cand"],round(p["r"],4),round(p["ttft_reg"],2),round(p["dec_reg"],2),p["identical"])
