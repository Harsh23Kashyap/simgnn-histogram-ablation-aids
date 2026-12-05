"""Run the sealed PROTOCOL.md commands in order, one receipt per expensive call.
Usage: run_extension.py  (run under prt heavy; writes results/receipts/ and results/extension-progress.jsonl)"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import common

PY = os.path.join(common.PKG, "environment", ".venv", "bin", "python")
REC = os.path.join(common.PKG, "results", "receipts")
PROG = os.path.join(common.PKG, "results", "extension-progress.jsonl")


def log(**kw):
    kw["at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    common.integrity.append_progress(PROG, kw)
    print(json.dumps(kw), flush=True)


def call(name, args, timeout):
    log(step=name, event="start", args=args)
    r = common.integrity.run_with_receipt([PY] + args, os.path.join(REC, name + ".json.gz"),
                                          cwd=os.path.join(common.PKG, "scripts"), timeout=timeout)
    log(step=name, event="end", returncode=r["returncode"], timed_out=r["timed_out"], seconds=r["seconds"])
    return r["returncode"] == 0


def stop(reason):
    log(step="stop", reason=reason)
    sys.exit(2)


def main():
    common.require_seal()
    os.makedirs(REC, exist_ok=False)
    if not call("labels-v1", ["make_labels.py", "labels-v1", "--workers", "12"], 3 * 3600):
        stop("labels failed")
    rows = [json.loads(x) for x in open(os.path.join(common.PKG, "results", "labels-v1", "labels.jsonl"))]
    timeouts = sum(r["ged"] is None for r in rows)
    log(step="labels-check", pairs=len(rows), timeouts=timeouts)
    if timeouts > 0.10 * len(rows):
        stop(f"{timeouts} of {len(rows)} pairs timed out (over 10%)")
    with ThreadPoolExecutor(3) as ex:
        ok = list(ex.map(lambda s: call(f"train-v1-s{s}", ["train_eval.py", "labels-v1", f"train-v1-s{s}", "--seeds", str(s)],
                                        3 * 3600), (0, 1, 2)))
    if not all(ok):
        stop("a training run failed")
    prog = [json.loads(x) for s in (0, 1, 2)
            for x in open(os.path.join(common.PKG, "results", f"train-v1-s{s}", "progress.jsonl"))]
    val = {(p["seed"], p["mode"]): p["val_mse"] for p in prog}
    ordered = sum(val[(s, "mean")] > max(val[(s, "full")], val[(s, "s1")]) for s in (0, 1, 2))
    log(step="ordering-check", seeds_mean_worst=ordered, of=3, val_mse={f"{k[0]}:{k[1]}": v for k, v in val.items()})
    if ordered < 2:
        stop("SimpleMean not worse than both attention models in at least 2 of 3 seeds (validation mse)")
    if not call("analysis-v1", ["analyze.py", "analysis-v1", "train-v1-s0", "train-v1-s1", "train-v1-s2"], 1800):
        stop("analysis failed")
    log(step="done")


if __name__ == "__main__":
    main()
