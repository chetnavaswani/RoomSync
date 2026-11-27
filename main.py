"""
main.py -- STEP 6: run the full pipeline, per gender block, and compare all strategies.
"""
import numpy as np, pandas as pd, json
from compat import compatibility_matrix
from matcher import *

df = pd.read_csv("data/students.csv")
rng = np.random.default_rng(7)
results, all_pairs = {}, []

# Hostels are gender-separated, so we run the matcher separately for each block.
for g, block in df.groupby("gender"):
    block = block.reset_index(drop=True)
    S = compatibility_matrix(block)
    opt = optimal_matching(S)
    gre = greedy_matching(S)
    fcf = first_come_matching(S)
    rands = [random_matching(S, rng) for _ in range(500)]
    rnd = np.mean([avg_score(S, r) for r in rands])
    rnd_viol = np.mean([violations(S, r) for r in rands])
    results[g] = dict(n=len(block), optimal=avg_score(S, opt), greedy=avg_score(S, gre),
                      first_come=avg_score(S, fcf), random=float(rnd), rooms=len(opt), viol_fcf=violations(S, fcf), viol_random=float(rnd_viol), viol_opt=violations(S, opt))
    matched = {x for p in opt for x in p}
    left = [block.student_id[i] for i in range(len(block)) if i not in matched]
    print(f"\n=== Block {g}: {len(block)} students -> {len(opt)} rooms, unpaired: {left}")
    for i, j in opt:
        print(f"  Room: {block.student_id[i]} + {block.student_id[j]}   score={S[i,j]:.3f}   "
              f"({block.archetype_hidden[i]} / {block.archetype_hidden[j]})")
        all_pairs.append(dict(block=g, a=block.student_id[i], b=block.student_id[j], score=round(float(S[i,j]),3)))

print("\n--- Average compatibility per room (higher = better) ---")
R = pd.DataFrame(results).T
print(R[["n","rooms","optimal","greedy","first_come","random"]].round(3).to_string())
print("\n--- Deal-breaker violations (rooms with a blocked pair) ---")
print(R[["viol_opt","viol_fcf","viol_random"]].round(2).to_string())
pd.DataFrame(all_pairs).to_csv("out/allocations.csv", index=False)
json.dump(results, open("out/results.json", "w"), indent=2)
