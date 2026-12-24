"""Regenerate public evidence and compare numeric results, using temp output only."""
import argparse
import csv
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

def compare(a,b,path="$"):
    if isinstance(a,(float,int)) and not isinstance(a,bool) and isinstance(b,(float,int)) and not isinstance(b,bool):
        if not math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-10):
            raise ValueError(f"Numeric mismatch {path}: {a} vs {b}")
    elif isinstance(a,dict) and isinstance(b,dict):
        if a.keys()!=b.keys(): raise ValueError(f"Key mismatch {path}")
        for k in a: compare(a[k],b[k],f"{path}.{k}")
    elif isinstance(a,list) and isinstance(b,list):
        if len(a)!=len(b): raise ValueError(f"Length mismatch {path}")
        for i,(x,y) in enumerate(zip(a,b)): compare(x,y,f"{path}[{i}]")
    elif a!=b:
        raise ValueError(f"Value mismatch {path}: {a!r} vs {b!r}")

def csv_rows(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        out=[]
        for row in csv.DictReader(f):
            record={}
            for k,v in row.items():
                try: record[k]=float(v)
                except (ValueError,TypeError): record[k]=v
            out.append(record)
        return out

def check(root):
    root=root.resolve()
    with tempfile.TemporaryDirectory(prefix="apf-evidence-") as tmp:
        p=Path(tmp)
        commands=[
            ("apf_benchmark.py",["--data",str(root),"--output",str(p)],["benchmark_summary.json","paired_benchmark.csv","grouped_cv_predictions.csv"]),
            ("network_sweep.py",["--output",str(p)],["network_summary.json","synthetic_network_cases.csv"]),
            ("offline_policy.py",["--data",str(root/"sweep_results2.csv"),"--output",str(p)],["policy_summary.json","policy_folds.csv"]),
            ("audit_models.py",["--models",str(root),"--output",str(p/"model_audit.json")],["model_audit.json"]),
            ("harmonic_demo.py",["--input",str(root/"example_cases.json"),"--output",str(p/"example_results.json")],["example_results.json"]),
            ("validate_sim_results.py",["--root",str(root),"--output",str(p/"fresh_sim_summary.json")],["fresh_sim_summary.json"])]
        verified=[]
        for script,args,outputs in commands:
            subprocess.run([sys.executable,"-B",str(root/script),*args],check=True,cwd=root,stdout=subprocess.DEVNULL)
            for n in outputs:
                old=root/n; new=p/n
                if n.endswith(".json"):
                    a=json.loads(old.read_text(encoding="utf-8-sig")); b=json.loads(new.read_text(encoding="utf-8-sig"))
                    compare(a,b,n)
                else: compare(csv_rows(old),csv_rows(new),n)
                verified.append(n)
                print(f"PASS {n}")
    print(f"Reproduced {len(verified)} published evidence files. MATLAB simulations intentionally not rerun here; saved simulation records are verified.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=Path(__file__).resolve().parent)
    check(p.parse_args().root)



