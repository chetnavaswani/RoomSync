"""
features.py -- STEP 3: turn raw answers into clean numbers in [0, 1].
Min-max normalisation: x' = (x - min) / (max - min)
"""
import pandas as pd
from questionnaire import QUESTIONS

def normalise(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col, q in QUESTIONS.items():
        out[col] = (df[col] - q["min"]) / (q["max"] - q["min"])
    return out

if __name__ == "__main__":
    df = pd.read_csv("data/students.csv")
    norm = normalise(df)
    cols = ["student_id"] + list(QUESTIONS)
    print(norm[cols].head(5).round(2).to_string(index=False))
