"""Audit recorded simulations and evaluate a simple grouped surrogate baseline.

No MATLAB calls, no RL training, no prediction-based actuation. Standard library only.
"""
import csv
import hashlib
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean, median
import argparse
import json

KEYS = ("wind","SCR")
FEATURES = KEYS + ("Kp_i","Ki_i","Kp_dc","Ki_dc")
GROUPS = ("RL_all", "RL_holdout", "fixed_highKp")
GRID = {(w,s) for w in (.5,1,1.5,1.75,2) for s in (2,3,4)}

def read_rows(path, numeric, categories=()):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader=csv.DictReader(f)
        if not set(numeric+categories) <= set(reader.fieldnames or []):
            raise ValueError(f"Missing columns: {path.name}")
        out=[]
        for i,r in enumerate(reader,2):
            row={k:float(r[k]) for k in numeric}
            if not all(map(math.isfinite,row.values())):
                raise ValueError(f"{path.name}:{i}: non-finite")
            for k in categories:
                row[k]=r[k]
            out.append(row)
    if not out:
        raise ValueError(f"Empty file: {path.name}")
    return out

def key(row):
    return tuple(row[k] for k in KEYS)

def unique_index(rows, index):
    result={}
    for row in rows:
        k=index(row)
        if k in result:
            raise ValueError(f"Duplicate: {k}")
        result[k]=row
    return result

def stat(rows, column):
    values=[r[column] for r in rows]
    if any(v < 0 for v in values):
        raise ValueError(f"Negative {column}")
    return dict(n=len(values),mean=mean(values),median=median(values),worst=max(values),
                above_5=sum(v>5 for v in values),at_or_above_5=sum(v>=5 for v in values))

def errors(actual,pred):
    e=[b-a for a,b in zip(actual,pred,strict=True)]
    return dict(mae=mean(map(abs,e)),rmse=math.sqrt(mean(x*x for x in e)),bias=mean(e))

def knn(train, query, features, k=5):
    """Scale using training fold only. Fixed k chosen before evaluation."""
    bounds={f:(min(r[f] for r in train),max(r[f] for r in train)) for f in features}
    def distance(r):
        return sum(((r[f]-query[f])/(hi-lo))**2 if hi>lo else 0
                   for f,(lo,hi) in bounds.items())
    nearest=sorted(train,key=distance)[:k]
    return mean(r["THD"] for r in nearest)

def grouped_cv(rows):
    ids=sorted({key(r) for r in rows})
    result=[]
    for held in ids:
        train=[r for r in rows if key(r)!=held]
        val=[r for r in rows if key(r)==held]
        if not train or not val:
            raise ValueError("Empty grouped fold")
        for r in val:
            result.append(dict(wind=held[0],SCR=held[1],actual=r["THD"],
                global_mean=mean(x["THD"] for x in train),
                condition_knn=knn(train,r,KEYS),
                gain_knn=knn(train,r,FEATURES)))
    actual=[r["actual"] for r in result]
    metrics={name:errors(actual,[r[name] for r in result])
             for name in ("global_mean","condition_knn","gain_knn")}
    return result, metrics

def run(root):
    v=read_rows(root/"verify_results.csv",FEATURES+("sim_THD","surr_THD","DCmean","DCstd"),("set",))
    l=read_rows(root/"lut_results.csv",KEYS+("THD","DCmean","DCstd"))
    s=read_rows(root/"sweep_results2.csv",FEATURES+("THD","Fund","DCmean","DCstd"))
    if any(r["set"] not in GROUPS for r in v):
        raise ValueError("Unexpected verification group")
    ix=unique_index(v,lambda r:(r["set"],key(r)))
    lut=unique_index(l,key)
    groups={g:[r for r in v if r["set"]==g] for g in GROUPS}
    for g in ("RL_all","fixed_highKp"):
        if {key(r) for r in groups[g]}!=GRID:
            raise ValueError(f"Incomplete {g} grid")
    if set(lut)!=GRID or {key(r) for r in groups["RL_holdout"]}!={(1.5,3),(1.75,4)}:
        raise ValueError("Unexpected LUT or holdout grid")
    if any(r["DCstd"]<0 for r in v+l+s) or any(r["THD"]<0 for r in s+l) or any(r["Fund"]<=0 for r in s):
        raise ValueError("Invalid physical metric")
    if len(s)!=189 or len({key(r) for r in s})!=9:
        raise ValueError("Expected original 189-row, nine-condition sweep")
    counts=defaultdict(int)
    for r in s: counts[key(r)]+=1
    if set(counts.values())!={21}:
        raise ValueError("Unexpected sweep group counts")
    unique_index(s,lambda r:tuple(r[f] for f in FEATURES))
    paired=[]
    for w,c in sorted(GRID):
        a=ix["RL_all",(w,c)]
        b=ix["fixed_highKp",(w,c)]
        z=lut[w,c]
        paired.append(dict(wind=w,SCR=c,rl_thd=a["sim_THD"],fixed_thd=b["sim_THD"],
            lut_thd=z["THD"],rl_minus_fixed=a["sim_THD"]-b["sim_THD"],
            lut_minus_direct=z["THD"]-a["sim_THD"],
            rl_dc_error_abs=abs(a["DCmean"]-800),fixed_dc_error_abs=abs(b["DCmean"]-800),
            lut_dc_error_abs=abs(z["DCmean"]-800)))
    cv,cv_metrics=grouped_cv(s)
    hashes={name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in
            ("verify_results.csv","lut_results.csv","sweep_results2.csv")}
    summary=dict(evidence="Recorded simulations, grouped offline evaluation; not physical validation",
        inputs_sha256=hashes,verification={g:stat(groups[g],"sim_THD") for g in GROUPS},
        lut=stat(l,"THD"),pairing=dict(n=len(paired),
            rl_lower=sum(r["rl_minus_fixed"]<0 for r in paired),
            rl_not_lower=sum(r["rl_minus_fixed"]>=0 for r in paired),
            mean_delta=mean(r["rl_minus_fixed"] for r in paired),
            worst_lut_deviation=max(abs(r["lut_minus_direct"]) for r in paired)),
        surrogate_error={g:errors([r["sim_THD"] for r in groups[g]],[r["surr_THD"] for r in groups[g]]) for g in GROUPS},
        dc_error_abs_max={g:max(abs(r["DCmean"]-800) for r in groups[g]) for g in GROUPS},
        sweep_grouped_cv=dict(folds=len(counts),n=len(cv),errors=cv_metrics))
    return summary,paired,cv

def write_csv(path,rows):
    with path.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument("--output",type=Path,required=True,help="Separate output directory")
    args=parser.parse_args()
    if args.output.resolve()==args.data.resolve():
        parser.error("Output must be separate from input data")
    report,pairs,cv=run(args.data)
    args.output.mkdir(parents=True,exist_ok=True)
    (args.output/"benchmark_summary.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    write_csv(args.output/"paired_benchmark.csv",pairs)
    write_csv(args.output/"grouped_cv_predictions.csv",cv)
    print(json.dumps(report,indent=2))

