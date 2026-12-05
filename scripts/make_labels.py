"""Exact GED labels for the sealed pair cohort. Usage: make_labels.py <run_name> [--workers N]"""
import argparse
import json
import os
import random
import time
from concurrent.futures import ProcessPoolExecutor

import common
import data

TRAIN_PAIRS, VAL_PAIRS, TEST_QUERIES, TEST_PER_QUERY, TIMEOUT = 1500, 200, 100, 10, 60.0


def cohort(graphs, seed=0):
    tr, va, te = data.split_graphs(graphs, seed=seed)
    rng = random.Random(seed)
    pairs = [("train", *rng.sample(tr, 2)) for _ in range(TRAIN_PAIRS)]
    pairs += [("val", rng.choice(va), rng.choice(tr)) for _ in range(VAL_PAIRS)]
    for q in rng.sample(te, TEST_QUERIES):
        pairs += [("test", q, t) for t in rng.sample(tr, TEST_PER_QUERY)]
    return pairs


def _job(args):
    split, i, j = args
    g = _job.graphs
    ged, took = data.exact_ged(g[i], g[j], timeout=TIMEOUT)
    return {"split": split, "i": i, "j": j, "n_i": g[i].number_of_nodes(), "n_j": g[j].number_of_nodes(),
            "ged": ged, "seconds": round(took, 3)}


def _init(graphs):
    _job.graphs = graphs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_name")
    ap.add_argument("--workers", type=int, default=12)
    a = ap.parse_args()
    common.require_seal()
    out = common.new_run_dir(a.run_name)
    graphs = data.load_small_graphs()
    pairs = cohort(graphs)
    started = time.time()
    with common.integrity.open_new(os.path.join(out, "labels.jsonl")) as f, \
            ProcessPoolExecutor(a.workers, initializer=_init, initargs=(graphs,)) as ex:
        for k, rec in enumerate(ex.map(_job, pairs, chunksize=4)):
            f.write(json.dumps(rec) + "\n")
            if k % 100 == 0:
                common.integrity.append_progress(os.path.join(out, "progress.jsonl"),
                                                 {"done": k, "of": len(pairs), "elapsed": round(time.time() - started, 1)})
    with common.integrity.open_new(os.path.join(out, "labels-summary.json")) as f:
        json.dump({"graphs": len(graphs), "pairs": len(pairs), "seconds": round(time.time() - started, 1)}, f)


if __name__ == "__main__":
    main()
