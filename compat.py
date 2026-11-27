"""
compat.py -- STEP 4: compatibility score for EVERY pair  ->  an n x n matrix.

score(a,b) = sum_k  w_k * (1 - |a_k - b_k|)          (features already in 0..1)
Hard constraint: smoking conflict -> score = 0 (pair is blocked).
Vectorised with NumPy broadcasting: no Python loop over pairs.
"""
import numpy as np, pandas as pd
from questionnaire import QUESTIONS
from features import normalise

def compatibility_matrix(df: pd.DataFrame) -> np.ndarray:
    norm = normalise(df)
    cols = list(QUESTIONS)
    X = norm[cols].to_numpy()                                   # shape (n, k)
    w = np.array([QUESTIONS[c]["weight"] for c in cols])        # shape (k,)

    diff = np.abs(X[:, None, :] - X[None, :, :])                # (n, n, k) via broadcasting
    S = ((1 - diff) * w).sum(axis=2)                            # (n, n) weighted similarity

    smoker = df["smoker"].to_numpy(); ok = df["smoke_ok"].to_numpy()
    # blocked if a smokes & b is not ok with it  OR  b smokes & a is not ok with it
    blocked = ((smoker[:, None] == 1) & (ok[None, :] == 0)) | ((smoker[None, :] == 1) & (ok[:, None] == 0))
    S[blocked] = 0.0

    np.fill_diagonal(S, 0.0)                                    # a student can't pair with self
    return S

if __name__ == "__main__":
    df = pd.read_csv("data/students.csv")
    S = compatibility_matrix(df)
    print("Matrix shape:", S.shape, "| symmetric:", np.allclose(S, S.T))
    print("Top-left 5x5 block:")
    print(np.round(S[:5, :5], 2))
    # the two students from the problem statement (same block, no smoking conflict):
    F = df[(df.gender == "F") & (df.smoker == 0) & (df.smoke_ok == 1)]
    ow = F.index[F.archetype_hidden == "night_owl"][0]
    eb1, eb2 = F.index[F.archetype_hidden == "early_bird"][:2]
    print()
    print(f"Early-bird vs Night-owl  ({df.student_id[eb1]} vs {df.student_id[ow]}): {S[eb1, ow]:.2f}")
    print(f"Early-bird vs Early-bird ({df.student_id[eb1]} vs {df.student_id[eb2]}): {S[eb1, eb2]:.2f}")
