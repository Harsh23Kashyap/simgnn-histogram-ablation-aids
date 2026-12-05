"""Train SimGNN (full), AttLearnableGC (s1) and SimpleMean (mean) on sealed labels and score the test pairs.
Usage: train_eval.py <labels_run> <run_name> --seeds S [S ...] [--iters 2000]"""
import argparse
import json
import os
import random

import torch

import common
import data
from model import MODES, SimGNN


def featurize(graphs):
    labels = sorted({d["symbol"] for g in graphs for _, d in g.nodes(data=True)})
    index = {s: k for k, s in enumerate(labels)}
    out = []
    for g in graphs:
        nodes = list(g.nodes())
        pos = {n: k for k, n in enumerate(nodes)}
        x = torch.zeros(len(nodes), len(labels))
        for n in nodes:
            x[pos[n], index[g.nodes[n]["symbol"]]] = 1.0
        e = [(pos[a], pos[b]) for a, b in g.edges()] + [(pos[b], pos[a]) for a, b in g.edges()]
        ei = torch.tensor(e, dtype=torch.long).t() if e else torch.zeros(2, 0, dtype=torch.long)
        out.append((x, ei))
    return out, len(labels)


def evaluate(model, feats, rows):
    model.eval()
    with torch.no_grad():
        return [float(model(feats[r["i"]], feats[r["j"]])) for r in rows]


def train_one(mode, seed, feats, nlab, train, val, iters, batch=128):
    torch.manual_seed(seed)
    rng = random.Random(seed)
    model = SimGNN(nlab, mode=mode)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    best, best_state = float("inf"), None
    for it in range(iters):
        model.train()
        rows = [rng.choice(train) for _ in range(batch)]
        pred = torch.stack([model(feats[r["i"]], feats[r["j"]]) for r in rows])
        loss = ((pred - torch.tensor([r["sim"] for r in rows])) ** 2).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
        if (it + 1) % 100 == 0:
            vp = evaluate(model, feats, val)
            vl = sum((p - r["sim"]) ** 2 for p, r in zip(vp, val)) / len(val)
            if vl < best:
                best, best_state = vl, {k: v.clone() for k, v in model.state_dict().items()}
    model.load_state_dict(best_state)
    return model, best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("labels_run")
    ap.add_argument("run_name")
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--iters", type=int, default=2000)
    a = ap.parse_args()
    common.require_seal()
    torch.set_num_threads(1)
    graphs = data.load_small_graphs()
    feats, nlab = featurize(graphs)
    rows = [json.loads(line) for line in open(os.path.join(common.PKG, "results", a.labels_run, "labels.jsonl"))]
    rows = [r for r in rows if r["ged"] is not None]
    for r in rows:
        r["sim"] = data.ged_to_sim(r["ged"], r["n_i"], r["n_j"])
    split = {s: [r for r in rows if r["split"] == s] for s in ("train", "val", "test")}
    out = common.new_run_dir(a.run_name)
    with common.integrity.open_new(os.path.join(out, "predictions.jsonl")) as f:
        for seed in a.seeds:
            for mode in MODES:
                model, val_mse = train_one(mode, seed, feats, nlab, split["train"], split["val"], a.iters)
                for r, p in zip(split["test"], evaluate(model, feats, split["test"])):
                    f.write(json.dumps({"seed": seed, "mode": mode, "i": r["i"], "j": r["j"], "sim": r["sim"], "pred": p}) + "\n")
                w = model.head[0].weight.detach()
                rec = {"seed": seed, "mode": mode, "val_mse": val_mse, "ntn_weight_norm": float(w[:, :16].norm())}
                if mode == "full":
                    rec["hist_weight_norm"] = float(w[:, 16:].norm())
                common.integrity.append_progress(os.path.join(out, "progress.jsonl"), rec)


if __name__ == "__main__":
    main()
