"""Summarize the existing saved verification CSV; no simulation or training."""
import csv
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean
import sys

def summarize(path):
    groups = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            group = row["set"]
            key = (float(row["wind"]), float(row["SCR"]))
            thd = float(row["sim_THD"])
            if not all(map(math.isfinite, (*key, thd))) or thd < 0:
                raise ValueError(f"Invalid numeric result: {group}, {key}")
            if key in groups[group]:
                raise ValueError(f"Duplicate scenario in {group}: {key}")
            groups[group][key] = thd
    if set(groups) != {"RL_all", "RL_holdout", "fixed_highKp"}:
        raise ValueError("Unexpected group names")
    for name in sorted(groups):
        values = list(groups[name].values())
        print(f"{name}: n={len(values)}, mean THD={mean(values):.3f}%, minimum={min(values):.3f}%, maximum={max(values):.3f}%, above 5%={sum(v>5 for v in values)}")
    rl, fixed = groups["RL_all"], groups["fixed_highKp"]
    keys = rl.keys() & fixed.keys()
    if rl.keys() != fixed.keys():
        raise ValueError("RL and fixed scenarios are not fully paired")
    print(f"Paired RL_all vs fixed_highKp: {len(keys)} scenarios; lower THD in {sum(rl[k]<fixed[k] for k in keys)}, equal in {sum(rl[k]==fixed[k] for k in keys)}, higher in {sum(rl[k]>fixed[k] for k in keys)}.")
    print("PASS: saved CSV row structure, finite THD values, unique keys per set and paired comparison.")
    print("Saved simulation analysis only. Not a new simulation, RL training result or grid-code compliance assessment.")

if __name__ == "__main__":
    summarize(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("verify_results.csv"))
