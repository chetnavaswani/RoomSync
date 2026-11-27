"""
matcher.py -- STEP 5: choose the pairs so TOTAL compatibility is maximum.

This is the Maximum-Weight Matching problem on a general (non-bipartite) graph.
Solved EXACTLY by Edmonds' Blossom algorithm (networkx.max_weight_matching), O(n^3).
We also implement 3 baselines to PROVE the optimiser is better.
"""
import numpy as np, networkx as nx

def optimal_matching(S):
    n = len(S)
    G = nx.Graph()
    for i in range(n):
        for j in range(i + 1, n):
            if S[i, j] > 0:                       # score 0 == blocked pair -> no edge
                G.add_edge(i, j, weight=S[i, j])
    m = nx.max_weight_matching(G, maxcardinality=True)   # prefer pairing everyone
    return sorted(tuple(sorted(p)) for p in m)

def greedy_matching(S):
    """Pick best remaining pair again and again. Fast, but NOT optimal."""
    n = len(S); used = set(); pairs = []
    cand = sorted(((S[i, j], i, j) for i in range(n) for j in range(i+1, n) if S[i, j] > 0), reverse=True)
    for s, i, j in cand:
        if i not in used and j not in used:
            pairs.append((i, j)); used |= {i, j}
    return sorted(pairs)

def first_come_matching(S):
    """What hostels do today: (0,1), (2,3), (4,5) ... in arrival order."""
    return [(i, i + 1) for i in range(0, len(S) - 1, 2)]

def random_matching(S, rng):
    idx = rng.permutation(len(S))
    return [tuple(sorted((idx[i], idx[i+1]))) for i in range(0, len(S) - 1, 2)]

def total_score(S, pairs):
    return float(sum(S[i, j] for i, j in pairs))

def avg_score(S, pairs):
    return total_score(S, pairs) / max(len(pairs), 1)

def violations(S, pairs):
    """How many allocated rooms contain a blocked (deal-breaker) pair."""
    return int(sum(1 for i, j in pairs if S[i, j] == 0))
