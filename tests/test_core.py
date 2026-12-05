import os
import subprocess
import sys

import networkx as nx
import pytest
import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import analyze  # noqa: E402
import common  # noqa: E402
import data  # noqa: E402
from model import MODES, SimGNN  # noqa: E402


def _g(symbols, edges):
    g = nx.Graph()
    for k, s in enumerate(symbols):
        g.add_node(str(k), symbol=s)
    g.add_edges_from((str(a), str(b)) for a, b in edges)
    return g


def test_ged_identity_and_relabel():
    a = _g("CCO", [(0, 1), (1, 2)])
    assert data.exact_ged(a, a)[0] == 0
    b = _g("CCN", [(0, 1), (1, 2)])
    assert data.exact_ged(a, b)[0] == 1


def test_sim_formula():
    assert data.ged_to_sim(0, 5, 5) == 1.0
    assert abs(data.ged_to_sim(5, 4, 6) - 2.718281828 ** -1) < 1e-6


def test_split_disjoint():
    tr, va, te = data.split_graphs(list(range(100)))
    assert len(set(tr) | set(va) | set(te)) == 100 and (len(tr), len(va), len(te)) == (60, 20, 20)


@pytest.mark.parametrize("mode", MODES)
def test_model_output_range(mode):
    torch.manual_seed(0)
    m = SimGNN(4, mode=mode)
    g1 = (torch.eye(4)[:3], torch.tensor([[0, 1], [1, 0]]))
    g2 = (torch.eye(4)[:5], torch.tensor([[0, 1, 2], [1, 2, 3]]))
    p = m(g1, g2)
    assert 0.0 < float(p) < 1.0
    assert m.head[0].in_features == (32 if mode == "full" else 16)


def test_histogram_normalized():
    m = SimGNN(4)
    h = m.histogram(torch.randn(3, 16), torch.randn(5, 16))
    assert abs(float(h.sum()) - 1.0) < 1e-5 and h.numel() == 16


def test_runner_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit):
        common.require_seal(str(tmp_path))


def test_runner_refuses_overwrite(tmp_path):
    (tmp_path / "results" / "x").mkdir(parents=True)
    with pytest.raises(SystemExit):
        common.new_run_dir("x", str(tmp_path))


def test_bootstrap_sign():
    rows = []
    for q in range(5):
        for t in range(3):
            rows.append({"seed": 0, "mode": "full", "i": q, "j": t, "sim": 0.5, "pred": 0.5})
            rows.append({"seed": 0, "mode": "s1", "i": q, "j": t, "sim": 0.5, "pred": 0.6})
    p, lo, hi, n = analyze.query_bootstrap(rows)
    assert n == 5 and p < 0 and hi < 0
