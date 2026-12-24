"""Validate fresh EMT evidence against archived inputs, without MATLAB."""
import argparse
import hashlib
import csv
import json
import math
from pathlib import Path
from statistics import mean

def rows(path):
    with path.open(encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))

def finite(row,columns):
    vals=[float(row[k]) for k in columns]
    if not all(math.isfinite(x) for x in vals): raise ValueError("Nonfinite metric")
    return vals

def direct(root):
    old=rows(root/"verify_results.csv"); new=rows(root/"fresh_verification.csv")
    if len(old)!=32 or len(new)!=32 or {int(r["row"]) for r in new}!=set(range(1,33)):
        raise ValueError("Not a complete 32-row reproduction")
    thd=[]; dc=[]; std=[]
    for r in new:
        a=old[int(r["row"])-1]
        if (r["set"],float(r["wind"]),float(r["SCR"]))!=(a["set"],float(a["wind"]),float(a["SCR"])):
            raise ValueError("Case mismatch")
        if r["status"]!="MATCH_SCREEN" or r["error_identifier"]: raise ValueError("Unmatched simulation")
        ar,fr,ad,fd,asd,fsd=finite(r,("archived_THD","fresh_THD","archived_DCmean","fresh_DCmean","archived_DCstd","fresh_DCstd"))
        for x,k in ((ar,"sim_THD"),(ad,"DCmean"),(asd,"DCstd")):
            if not math.isclose(x,float(a[k]),rel_tol=1e-12,abs_tol=1e-11): raise ValueError("Archived value mismatch")
        thd.append(abs(fr-ar));dc.append(abs(fd-ad));std.append(abs(fsd-asd))
    if max(thd)>0.1 or max(dc)>1.0:raise ValueError("Outside declared screening tolerance")
    return {"cases":32,"match_screen":32,"max_abs_THD_delta_percentage_points":max(thd),"max_abs_DC_mean_delta_V":max(dc),"max_abs_DC_std_delta_V":max(std)}

def lut(root):
    old={(float(r["wind"]),float(r["SCR"])):float(r["THD"]) for r in rows(root/"lut_results.csv")}
    new=rows(root/"fresh_lut_gateoff.csv")
    methods=("LUT_APF","GATE_OFF_BRIDGE_CONNECTED")
    data={m:{} for m in methods}
    for r in new:
        m=r["method"];k=(float(r["wind"]),float(r["SCR"]))
        if k in data[m] or k not in old: raise ValueError("Duplicate or unknown LUT case")
        if r["status"] not in ("MATCH_SCREEN","NEW_GATE_OFF_CASE") or r["error_identifier"]:
            raise ValueError("Invalid LUT run")
        data[m][k]=finite(r,("phaseA_THD","phaseB_THD","phaseC_THD","DCmean","DCstd"))
    if any(set(v)!=set(old) for v in data.values()):raise ValueError("Incomplete LUT/gate-off comparison")
    maxdelta=max(abs(data[methods[0]][k][0]-v) for k,v in old.items())
    if maxdelta>0.1: raise ValueError("LUT screen mismatch")
    return {"scenarios":len(old),"simulations":len(new),"max_LUT_phaseA_delta_pp":maxdelta,
            "mean_phaseA_THD_pct":{m:mean(a[0] for a in d.values()) for m,d in data.items()},
            "LUT_lower_phaseA_than_gate_off":sum(data[methods[0]][k][0]<data[methods[1]][k][0] for k in old),
            "note":"Gate-off bridge remains electrically connected; not a fully isolated APF baseline."}

def prospective(root):
    cond={r["scenario_id"]:tuple(float(r[k]) for k in ("wind","SCR","XR")) for r in rows(root/"prospective_scenarios.csv")}
    new=rows(root/"prospective_results.csv")
    methods=("DEFAULT_PI","HIGH_KP_PI","INTERPOLATED_RL_TABLE")
    data={m:{} for m in methods}
    for r in new:
        k=r["scenario_id"];m=r["method"]
        if m not in data or k in data[m] or k not in cond:raise ValueError("Invalid prospective case")
        if tuple(float(r[q]) for q in ("wind","SCR","XR"))!=cond[k] or r["status"]!="SIM_OK" or r["error_identifier"]:
            raise ValueError("Invalid prospective simulation")
        a,b,c,dcm,dcs,peak=finite(r,("phaseA_THD","phaseB_THD","phaseC_THD","DCmean","DCstd","max_DC_abs_deviation"))
        data[m][k]=(max(a,b,c),a,dcm,dcs,peak)
    if len(cond)!=8 or any(set(v)!=set(cond) for v in data.values()):raise ValueError("Incomplete prospective grid")
    return {"scenarios":len(cond),"simulations":len(new),
        "mean_worst_phase_THD_pct":{m:mean(a[0] for a in d.values()) for m,d in data.items()},
        "worst_phase_THD_pct":{m:max(a[0] for a in d.values()) for m,d in data.items()},
        "RL_table_lower_worst_phase_than_highKp":sum(data[methods[2]][k][0]<data[methods[1]][k][0] for k in cond),
        "RL_table_lower_worst_phase_than_default":sum(data[methods[2]][k][0]<data[methods[0]][k][0] for k in cond),
        "note":"New combinations in existing harmonic-proxy plant; no claims of hardware or training holdout verification."}

def run(root):
    out={"evidence":"Fresh MATLAB R2024b simulation records, verified offline from saved CSVs",
         "direct":direct(root)}
    if (root/"fresh_lut_gateoff.csv").is_file():out["lut_gate_off"]=lut(root)
    if (root/"prospective_results.csv").is_file():out["prospective"]=prospective(root)
    names=["verify_results.csv","fresh_verification.csv","model_stage1.slx","lut_results.csv","model_lut2.slx","model_noapf.slx"]
    names += [n for n in ("fresh_lut_gateoff.csv","prospective_scenarios.csv","prospective_results.csv") if (root/n).is_file()]
    out["evidence_sha256"]={n:hashlib.sha256((root/n).read_bytes()).hexdigest() for n in names}
    return out

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--root",type=Path,default=Path(__file__).parent)
    p.add_argument("--output",type=Path);a=p.parse_args()
    result=json.dumps(run(a.root),indent=2,allow_nan=False)
    if a.output:a.output.write_text(result+"\n",encoding="utf-8")
    print(result)



