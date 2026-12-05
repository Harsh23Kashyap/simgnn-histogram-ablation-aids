"""IAM AIDS graphs (GXL) to networkx, plus exact GED labels for sampled pairs."""
import glob
import math
import os
import random
import time
import xml.etree.ElementTree as ET

import networkx as nx

AIDS_DIR = "../../cache/datasets/simgnn-aids-old/AIDS/data"


def read_gxl(path):
    root = ET.parse(path).getroot()
    graph = root.find("graph")
    g = nx.Graph(id=graph.get("id"), file=os.path.basename(path))
    for node in graph.findall("node"):
        sym = node.find("attr[@name='symbol']/string").text.strip()
        g.add_node(node.get("id"), symbol=sym)
    for edge in graph.findall("edge"):
        g.add_edge(edge.get("from"), edge.get("to"))
    return g


def load_small_graphs(max_nodes=10, data_dir=AIDS_DIR):
    """Graphs with at most max_nodes nodes, sorted by file name; edge labels dropped as in the paper."""
    out = []
    for path in sorted(glob.glob(os.path.join(data_dir, "*.gxl"))):
        g = read_gxl(path)
        if 0 < g.number_of_nodes() <= max_nodes:
            out.append(g)
    return out


def _node_match(a, b):
    return a["symbol"] == b["symbol"]


def exact_ged(g1, g2, timeout=60.0):
    """Unit-cost GED with node labels. Returns (ged, seconds); ged is None when the search hit the timeout,
    because networkx then returns a bound that is not proven optimal."""
    start = time.time()
    ged = nx.graph_edit_distance(g1, g2, node_match=_node_match, timeout=timeout)
    took = time.time() - start
    return (None if took >= timeout else ged), took


def ged_to_sim(ged, n1, n2):
    return math.exp(-ged / ((n1 + n2) / 2.0))


def split_graphs(graphs, seed=0, frac=(0.6, 0.2, 0.2)):
    idx = list(range(len(graphs)))
    random.Random(seed).shuffle(idx)
    a = int(frac[0] * len(idx))
    b = a + int(frac[1] * len(idx))
    return idx[:a], idx[a:b], idx[b:]
