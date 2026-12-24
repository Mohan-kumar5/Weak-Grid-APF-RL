"""Portable per-case harmonic compensation screening: input public JSON, output JSON.
Research-only analytic calculations. No equipment connections or control output.
"""
import argparse
import cmath
import json
import math
from pathlib import Path
from harmonic_network import Grid, current_rms, voltage_thd, proportional, weighted_allocation, validate_spectrum

def evaluate_case(case):
    required={"case_id","grid","harmonics","budget_A_rms"}
    if set(case)!=required: raise ValueError("Case requires exactly case_id, grid, harmonics, budget_A_rms")
    if not isinstance(case["case_id"],str) or not case["case_id"].strip():
        raise ValueError("Nonempty case ID required")
    g=case["grid"]
    if set(g)!={"vll_rms","base_va","scr","xr","frequency"}:
        raise ValueError("Unexpected grid keys")
    grid=Grid(**g)
    spectrum={}
    for row in case["harmonics"]:
        if set(row)!={"order","amps_rms","phase_deg"}: raise ValueError("Invalid spectrum row")
        h=row["order"]; amps=row["amps_rms"]; phase=row["phase_deg"]
        if h in spectrum or not isinstance(h,int): raise ValueError("Duplicate or noninteger order")
        if not all(math.isfinite(v) for v in (amps,phase)) or amps<0:
            raise ValueError("Invalid phasor")
        spectrum[h]=cmath.rect(amps,math.radians(phase))
    spectrum=validate_spectrum(spectrum)
    budget=case["budget_A_rms"]
    flat=proportional(spectrum,budget); best=weighted_allocation(grid,spectrum,budget)
    def report(plan):
        return {"PCC_THD_pct":voltage_thd(grid,spectrum,plan),
                "compensation_current_A_rms":current_rms(plan)}
    return {"case_id":case["case_id"],"evidence":"Synthetic R-L phasor estimate; no EMT or controller settings",
            "source_R_ohm":grid.r,"source_L_H":grid.inductance_h,
            "load_harmonic_current_A_rms":current_rms(spectrum),
            "no_compensation":report({}),"proportional":report(flat),"weighted":report(best)}

def run(data):
    if not isinstance(data,list) or not data: raise ValueError("Input must be a nonempty case list")
    out=[evaluate_case(r) for r in data]
    if len({r["case_id"] for r in out})!=len(out): raise ValueError("Duplicate case ID")
    return out
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path,default=Path(__file__).with_name("example_cases.json"))
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    data=json.loads(a.input.read_text(encoding="utf-8-sig"))
    result=json.dumps(run(data),indent=2,allow_nan=False)
    if a.output:
        if a.input.resolve()==a.output.resolve(): p.error("Do not overwrite input")
        a.output.write_text(result+"\n",encoding="utf-8")
    print(result)

