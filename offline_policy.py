"""Offline, grouped, logged-action policy selection for APF gain sweeps.
Not online reinforcement learning. No actions executed or gains applied to hardware.
"""
import argparse
import csv
import json
import math
from pathlib import Path
from statistics import mean
from apf_benchmark import read_rows, FEATURES, key, unique_index

THD_DC_REF=800.0
DC_SCREEN=8.0   # illustrative 1% of the historical 800 V setpoint
RIPPLE_SCREEN=8.0 # illustrative screen on recorded standard deviation, not electrical safety
DEFAULT_GAINS=(0.02,10,0.1,5)

def gain_tuple(r):
    return tuple(r[f] for f in FEATURES[2:])

def measured_score(r):
    # Predeclare cost: THD percentage points + measured DC deviation and violation penalty.
    # Coefficients are illustrative research choices; compare sensitivity in future studies.
    error=abs(r["DCmean"]-THD_DC_REF)
    ripple=r["DCstd"]
    fail=error>DC_SCREEN or ripple>RIPPLE_SCREEN
    return r["THD"]+0.1*error+0.1*ripple+10*int(fail),fail

def fit(train,k=5):
    if len(train)<k:
        raise ValueError("Too few training cases")
    limits={f:(min(r[f] for r in train),max(r[f] for r in train)) for f in FEATURES}
    scored=[(r,measured_score(r)[0]) for r in train]
    def predict(query):
        # Only decision features are read from the held-out query.
        def dist(pair):
            r,_=pair
            return sum(((r[f]-query[f])/(hi-lo))**2 if hi>lo else 0
                       for f,(lo,hi) in limits.items())
        return mean(v for _,v in sorted(scored,key=dist)[:k])
    return predict

def evaluate(sweep):
    unique_index(sweep,lambda r:tuple(r[f] for f in FEATURES))
    conditions=sorted({key(r) for r in sweep})
    folds=[]
    for cond in conditions:
        train=[r for r in sweep if key(r)!=cond]
        test=[r for r in sweep if key(r)==cond]
        if not train or not test: raise ValueError("Empty fold")
        predict=fit(train)
        # Candidate menu includes test actions but not their outcomes.
        # We use measured outcomes only after the predicted-score selection.
        candidate=min(test,key=lambda r:(predict(r),gain_tuple(r)))
        defaults=[r for r in test if gain_tuple(r)==DEFAULT_GAINS]
        if len(defaults)!=1: raise ValueError("Expected one logged fixed-default candidate")
        baseline=defaults[0]
        oracle=min(test,key=lambda r:(measured_score(r)[0],gain_tuple(r)))
        cost,fail=measured_score(candidate)
        fixedcost,fixedfail=measured_score(baseline)
        oraclecost,oraclefail=measured_score(oracle)
        folds.append(dict(wind=cond[0],SCR=cond[1],
            selected_Kp_i=candidate["Kp_i"],selected_Ki_i=candidate["Ki_i"],
            selected_Kp_dc=candidate["Kp_dc"],selected_Ki_dc=candidate["Ki_dc"],
            learned_predicted_score=predict(candidate),learned_observed_score=cost,
            fixed_observed_score=fixedcost,oracle_observed_score=oraclecost,
            uniform_candidate_expected_score=mean(measured_score(r)[0] for r in test),
            regret=cost-oraclecost,learned_THD=candidate["THD"],fixed_THD=baseline["THD"],
            learned_DC_screen_fail=int(fail),fixed_DC_screen_fail=int(fixedfail),
            oracle_DC_screen_fail=int(oraclefail)))
    return folds

def run(data):
    rows=read_rows(data,FEATURES+("THD","Fund","DCmean","DCstd"))
    if any(r["THD"]<0 or r["DCstd"]<0 for r in rows): raise ValueError("Invalid metrics")
    folds=evaluate(rows)
    return folds,{
        "evidence":"Archived deterministic simulations; logged-action contextual policy replay, not online RL.",
        "conditions":len(folds),"training_protocol":"Whole condition held out; fixed k=5, no test outcome at selection",
        "mean_scores":{name:mean(r[name] for r in folds) for name in
                      ("learned_observed_score","fixed_observed_score","oracle_observed_score","uniform_candidate_expected_score")},
        "mean_THD_pct":{name:mean(r[name] for r in folds) for name in ("learned_THD","fixed_THD")},
        "observed_score_below_fixed":sum(r["learned_observed_score"]<r["fixed_observed_score"] for r in folds),
        "mean_regret_to_logged_oracle":mean(r["regret"] for r in folds),
        "DC_screen_fails":{name:sum(r[name] for r in folds) for name in ("learned_DC_screen_fail","fixed_DC_screen_fail","oracle_DC_screen_fail")},
        "limitations":"No unseen continuous-action outcome, no causal claim, no safety/stability guarantees; exploratory cost."
    }

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,default=Path(__file__).with_name("sweep_results2.csv"))
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    rows,summary=run(a.data)
    a.output.mkdir(exist_ok=True,parents=True)
    with (a.output/"policy_folds.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    (a.output/"policy_summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2))

