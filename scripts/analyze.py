"""Primary endpoint: test MSE of full minus s1, mean over seeds, with a bootstrap over query graphs.
Usage: analyze.py <run_name> <train_run> [<train_run> ...]"""
import argparse
import json
import os
import random
from collections import defaultdict

import common


def mse_by_mode(rows):
    acc = defaultdict(list)
    for r in rows:
        acc[(r["seed"], r["mode"])].append((r["pred"] - r["sim"]) ** 2)
    return {k: sum(v) / len(v) for k, v in acc.items()}


def query_bootstrap(rows, a="full", b="s1", reps=2000, seed=0):
    per_q = defaultdict(list)
    sq = {(r["seed"], r["mode"], r["i"], r["j"]): (r["pred"] - r["sim"]) ** 2 for r in rows}
    for (s, m, i, j), v in sq.items():
        if m == a and (s, b, i, j) in sq:
            per_q[i].append(v - sq[(s, b, i, j)])
    qs = sorted(per_q)
    means = {q: sum(per_q[q]) / len(per_q[q]) for q in qs}
    point = sum(means.values()) / len(qs)
    rng = random.Random(seed)
    boots = sorted(sum(means[rng.choice(qs)] for _ in qs) / len(qs) for _ in range(reps))
    return point, boots[int(0.025 * reps)], boots[int(0.975 * reps) - 1], len(qs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_name")
    ap.add_argument("train_runs", nargs="+")
    a = ap.parse_args()
    common.require_seal()
    rows = [json.loads(x) for run in a.train_runs
            for x in open(os.path.join(common.PKG, "results", run, "predictions.jsonl"))]
    out = common.new_run_dir(a.run_name)
    m = mse_by_mode(rows)
    res = {"mse": {f"{s}:{k}": v for (s, k), v in sorted(m.items())}}
    for b in ("s1", "mean"):
        p, lo, hi, n = query_bootstrap(rows, b=b)
        res[f"full_minus_{b}"] = {"point": p, "ci95": [lo, hi], "queries": n}
    with common.integrity.open_new(os.path.join(out, "analysis.json")) as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
