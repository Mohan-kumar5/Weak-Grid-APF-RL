"""Generate public synthetic study cases without MATLAB or external packages."""
import argparse
import csv
import json
from itertools import product
from pathlib import Path
from statistics import mean
from math import sqrt
from harmonic_network import Grid, current_rms, voltage_thd, proportional, weighted_allocation

BASE_PEAK_AMPS={5:28,7:19,11:12,13:10}  # synthetic amplitudes transcribed from original model expressions
SPECS=dict(frequency=(50,60),scr=(1.5,2,3,4,6,10),xr=(1,2,5,10),severity=(.5,1,1.5,1.75,2),budget=(0,10,20,40))

def generate():
    results=[]
    for f,scr,xr,severity,budget in product(*SPECS.values()):
        g=Grid(400,2e6,scr,xr,f)
        currents={h:peak*severity/sqrt(2) for h,peak in BASE_PEAK_AMPS.items()}
        flat=proportional(currents,budget)
        weighted=weighted_allocation(g,currents,budget)
        t0=voltage_thd(g,currents)
        t1=voltage_thd(g,currents,flat)
        t2=voltage_thd(g,currents,weighted)
        if current_rms(weighted)>budget+1e-8 or t2>t1+1e-9:
            raise RuntimeError("Allocation invariant violated")
        results.append(dict(case_id=f"F{f}-S{scr}-XR{xr}-H{severity}-B{budget}",
            frequency_Hz=f,SCR=scr,XR=xr,harmonics_scale=severity,APF_budget_A_rms=budget,
            source_R_ohm=g.r,source_L_H=g.inductance_h,load_harmonic_rms_A=current_rms(currents),
            no_APF_THD_pct=t0,proportional_THD_pct=t1,weighted_THD_pct=t2,
            proportional_comp_A_rms=current_rms(flat),weighted_comp_A_rms=current_rms(weighted),
            improvement_pp=t1-t2))
    if len({r["case_id"] for r in results})!=len(results):
        raise RuntimeError("Duplicate case")
    return results

def summarize(rows):
    active=[r for r in rows if 0<r["APF_budget_A_rms"]<r["load_harmonic_rms_A"]]
    return dict(evidence="Synthetic balanced linear harmonic phasor screening only; no EMT, RL, hardware or compliance",
                scenario_count=len(rows),scope=SPECS,nonzero_partial_compensation_count=len(active),
                weighted_strictly_lower=sum(r["improvement_pp"]>1e-9 for r in active),
                max_weighted_compensation_budget_error=max(max(0,r["weighted_comp_A_rms"]-r["APF_budget_A_rms"]) for r in rows),
                mean_improvement_pp_partial=mean(r["improvement_pp"] for r in active),
                max_improvement_pp=max(r["improvement_pp"] for r in rows),
                max_no_APF_THD_pct=max(r["no_APF_THD_pct"] for r in rows),
                max_weighted_THD_pct=max(r["weighted_THD_pct"] for r in rows),
                note="At fixed SCR/XR, nominal impedance is held constant between 50 and 60 Hz by adjusting physical L; identical THD is expected.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    a.output.mkdir(exist_ok=True,parents=True)
    rows=generate()
    with (a.output/"synthetic_network_cases.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    summary=summarize(rows)
    (a.output/"network_summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2))

