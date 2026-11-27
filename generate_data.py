"""
generate_data.py -- STEP 2: create realistic synthetic students (no real data needed to start).
We create 3 "personality archetypes" + noise so the data has real structure.
"""
import numpy as np, pandas as pd

rng = np.random.default_rng(42)

def make_students(n=40):
    rows = []
    for i in range(n):
        archetype = rng.choice(["early_bird", "night_owl", "balanced"], p=[0.35, 0.35, 0.30])
        if archetype == "early_bird":
            base = dict(sleep_time=2, wake_time=2, study_silence=5, cleanliness=4.5, noise_level=1.5, guests=1.5, social=2, temperature=3)
        elif archetype == "night_owl":
            base = dict(sleep_time=7, wake_time=6, study_silence=2, cleanliness=2.5, noise_level=4, guests=4, social=4.5, temperature=3)
        else:
            base = dict(sleep_time=4, wake_time=4, study_silence=3, cleanliness=3.5, noise_level=3, guests=3, social=3, temperature=3)
        row = {"student_id": f"S{i+1:03d}", "name": f"Student_{i+1}",
               "gender": "M" if i % 2 == 0 else "F", "archetype_hidden": archetype}
        for k, v in base.items():
            row[k] = float(np.clip(round(v + rng.normal(0, 1.0)), 0 if k in ("sleep_time","wake_time") else 1,
                                   8 if k in ("sleep_time","wake_time") else 5))
        row["smoker"] = int(rng.random() < 0.10)
        row["smoke_ok"] = 1 if row["smoker"] else int(rng.random() < 0.75)
        row["non_veg"] = int(rng.random() < 0.65)
        rows.append(row)
    return pd.DataFrame(rows)

if __name__ == "__main__":
    df = make_students(40)
    df.to_csv("data/students.csv", index=False)
    show = ["student_id", "gender", "archetype_hidden", "sleep_time", "study_silence", "cleanliness", "noise_level", "guests", "smoker"]
    print(df[show].head(8).to_string(index=False))
    print("\nShape:", df.shape)
    print("Gender split:", df.gender.value_counts().to_dict())
