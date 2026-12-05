"""SimGNN reimplemented from arXiv 1808.05689v4 Section 3 on PyTorch Geometric GCNConv (MIT)."""
import torch
import torch.nn.functional as F
from torch import nn
from torch_geometric.nn import GCNConv

MODES = ("full", "s1", "mean")  # full = Strategy 1 + 2 (SimGNN); s1 = AttLearnableGC; mean = SimpleMean


class SimGNN(nn.Module):
    def __init__(self, num_labels, mode="full", k=16, bins=16):
        super().__init__()
        assert mode in MODES
        self.mode, self.k, self.bins = mode, k, bins
        self.convs = nn.ModuleList([GCNConv(num_labels, 64), GCNConv(64, 32), GCNConv(32, 16)])
        self.w_att = nn.Linear(16, 16, bias=False)
        self.ntn_w = nn.Parameter(torch.randn(k, 16, 16) * 0.1)
        self.ntn_v = nn.Linear(32, k)
        head_in = k + (bins if mode == "full" else 0)
        self.head = nn.Sequential(nn.Linear(head_in, 16), nn.ReLU(), nn.Linear(16, 8), nn.ReLU(),
                                  nn.Linear(8, 4), nn.ReLU(), nn.Linear(4, 1))

    def embed_nodes(self, x, edge_index):
        for i, conv in enumerate(self.convs):
            x = conv(x, edge_index)
            if i < len(self.convs) - 1:
                x = F.relu(x)
        return x

    def pool(self, u):
        if self.mode == "mean":
            return u.mean(0)
        c = torch.tanh(self.w_att(u.mean(0)))
        a = torch.sigmoid(u @ c)
        return (a.unsqueeze(1) * u).sum(0)

    def histogram(self, u1, u2):
        n = max(u1.shape[0], u2.shape[0])
        u1 = F.pad(u1, (0, 0, 0, n - u1.shape[0]))
        u2 = F.pad(u2, (0, 0, 0, n - u2.shape[0]))
        s = torch.sigmoid(u1 @ u2.t()).detach().flatten()
        h = torch.histc(s, bins=self.bins, min=0.0, max=1.0)
        return h / h.sum()

    def forward(self, g1, g2):
        """g1, g2: (x, edge_index) tuples for one pair. Returns predicted similarity in (0, 1)."""
        u1, u2 = self.embed_nodes(*g1), self.embed_nodes(*g2)
        h1, h2 = self.pool(u1), self.pool(u2)
        bil = torch.einsum("i,kij,j->k", h1, self.ntn_w, h2)
        ntn = F.relu(bil + self.ntn_v(torch.cat([h1, h2])))
        feats = torch.cat([ntn, self.histogram(u1, u2)]) if self.mode == "full" else ntn
        return torch.sigmoid(self.head(feats)).squeeze()
