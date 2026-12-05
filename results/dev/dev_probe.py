"""Development-slice probe (before the seal): GED timing on 24 dev pairs from the validation split, training-step timing."""
import json, sys, time, random, statistics
sys.path.insert(0, "src"); sys.path.insert(0, "scripts")
import torch, data
from concurrent.futures import ProcessPoolExecutor
from train_eval import featurize
from model import SimGNN
gs = data.load_small_graphs(); tr, va, te = data.split_graphs(gs)
rng = random.Random(123); pairs = [(rng.choice(va), rng.choice(va)) for _ in range(24)]
def job(p): return data.exact_ged(gs[p[0]], gs[p[1]], timeout=60.0)
if __name__ == "__main__":
    t = time.time()
    with ProcessPoolExecutor(12) as ex: res = list(ex.map(job, pairs))
    wall = time.time() - t
    sims = [data.ged_to_sim(g, gs[i].number_of_nodes(), gs[j].number_of_nodes()) for (g, _), (i, j) in zip(res, pairs) if g is not None]
    feats, nlab = featurize(gs); torch.set_num_threads(1)
    m = SimGNN(nlab); opt = torch.optim.Adam(m.parameters(), 1e-3); t2 = time.time()
    for _ in range(10):
        rows = [rng.sample(tr, 2) for _ in range(128)]
        loss = torch.stack([m(feats[a], feats[b]) for a, b in rows]).sub(0.5).pow(2).mean(); opt.zero_grad(); loss.backward(); opt.step()
    out = {"pairs": len(pairs), "timeouts": sum(g is None for g, _ in res), "ged_wall_s_12_workers": round(wall, 1),
           "ged_cpu_s": [round(s, 2) for _, s in res], "geds": [g for g, _ in res], "sim_mean": statistics.mean(sims), "sim_sd": statistics.stdev(sims),
           "train_s_per_iter_b128": round((time.time() - t2) / 10, 3)}
    json.dump(out, open("results/dev/dev_probe.json", "x"), indent=1); print(out)
