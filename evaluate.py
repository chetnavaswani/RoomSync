"""
evaluate.py -- STEP 7: prove the optimiser is better, and measure how it scales.
"""
import time, numpy as np, pandas as pd
from generate_data import make_students
from compat import compatibility_matrix
from matcher import *

# 1) Tiny counter-example where GREEDY is provably wrong ------------------------
S = np.zeros((4, 4))
S[0,1] = S[1,0] = 0.90      # A-B  looks best
S[2,3] = S[3,2] = 0.10      # C-D  terrible
S[0,2] = S[2,0] = 0.85      # A-C
S[1,3] = S[3,1] = 0.85      # B-D
print("Counter-example (4 students A,B,C,D):")
print("  greedy  :", greedy_matching(S),  "total =", round(total_score(S, greedy_matching(S)), 2))
print("  optimal :", optimal_matching(S), "total =", round(total_score(S, optimal_matching(S)), 2))

# 2) Greedy vs optimal on many random cohorts -----------------------------------
gaps = []
for seed in range(30):
    import generate_data as gd
    gd.rng = np.random.default_rng(seed)
    d = gd.make_students(60)
    Sm = compatibility_matrix(d)
    gaps.append(total_score(Sm, optimal_matching(Sm)) - total_score(Sm, greedy_matching(Sm)))
print(f"\n30 cohorts of 60 students: optimal never worse than greedy: {min(gaps) >= -1e-9}, "
      f"mean total gain = {np.mean(gaps):.3f}, max gain = {np.max(gaps):.3f}")

# 3) Runtime scaling -------------------------------------------------------------
print("\nRuntime of the optimal matcher:")
import generate_data as gd
gd.rng = np.random.default_rng(1)
for n in (50, 100, 200, 400):
    d = gd.make_students(n)
    Sm = compatibility_matrix(d)
    t = time.time(); optimal_matching(Sm); dt = time.time() - t
    print(f"  n = {n:4d} students -> {dt:6.2f} s")
