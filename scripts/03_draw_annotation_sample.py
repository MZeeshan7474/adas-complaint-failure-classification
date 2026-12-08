"""
Step 3. Draw the stratified sample of complaints for annotation.

Complaints are assigned to one of three strata:
  severe             a crash, an injury or a death is recorded
  likely_behavioral  the narrative contains language that suggests unintended system behavior
  routine            all other complaints
The sample takes up to 500 severe, up to 900 likely_behavioral, and fills the remainder with routine
complaints, so that the less frequent strata are well covered. The strata are a sampling device only;
the class labels come from the annotators.

Input : data/clean_corpus.csv
Output: data/annotation_sample.csv   (2,000 rows, shuffled)

Run from the repository root:
    python scripts/03_draw_annotation_sample.py
"""
import os

import numpy as np
import pandas as pd

DATA = "data"
IN_PATH = os.path.join(DATA, "clean_corpus.csv")
OUT_PATH = os.path.join(DATA, "annotation_sample.csv")

SAMPLE_SIZE = 2000
N_SEVERE = 500
N_LIKELY_BEHAVIORAL = 900
SEED = 42

BEHAVIORAL_HINTS = [
    "phantom", "on its own", "by itself", "for no reason", "no reason",
    "suddenly brak", "slammed", "jerked", "swerv", "veer",
    "would not", "wouldn't", "did not brake", "didn't brake",
    "did not stop", "disengaged", "took over", "without warning",
    "unexpected", "nearly", "almost hit", "almost crash",
]


def main():
    df = pd.read_csv(IN_PATH, dtype=str, low_memory=False)
    df["injured"] = pd.to_numeric(df["injured"], errors="coerce").fillna(0).astype(int)
    df["deaths"] = pd.to_numeric(df["deaths"], errors="coerce").fillna(0).astype(int)
    low = df["narrative"].fillna("").str.lower()

    is_severe = (df["crash"] == "Y") | (df["injured"] > 0) | (df["deaths"] > 0)
    behav_mask = pd.Series(False, index=df.index)
    for h in BEHAVIORAL_HINTS:
        behav_mask |= low.str.contains(h, regex=False)

    stratum = pd.Series("routine", index=df.index)
    stratum[behav_mask] = "likely_behavioral"
    stratum[is_severe] = "severe"          # severe takes precedence
    df["stratum"] = stratum
    print("Strata in the corpus:", df["stratum"].value_counts().to_dict())

    severe = df[df.stratum == "severe"]
    behavioral = df[df.stratum == "likely_behavioral"]
    routine = df[df.stratum == "routine"]

    n_severe = min(len(severe), N_SEVERE)
    n_behav = min(len(behavioral), N_LIKELY_BEHAVIORAL)
    n_routine = max(SAMPLE_SIZE - n_severe - n_behav, 0)

    picks = pd.concat([
        severe.sample(n=n_severe, random_state=SEED),
        behavioral.sample(n=n_behav, random_state=SEED),
        routine.sample(n=min(n_routine, len(routine)), random_state=SEED),
    ])
    if len(picks) < SAMPLE_SIZE:           # small corpus: top up at random from the rest
        remaining = df.drop(picks.index)
        picks = pd.concat([picks, remaining.sample(n=min(SAMPLE_SIZE - len(picks), len(remaining)), random_state=SEED)])

    picks = picks.sample(frac=1, random_state=SEED).reset_index(drop=True)
    print("Strata in the sample:", picks["stratum"].value_counts().to_dict())

    out = picks[["complaint_id", "narrative", "make", "model", "veh_year", "fail_year", "component",
                 "crash", "fire", "injured", "deaths", "stratum"]].copy()
    out.to_csv(OUT_PATH, index=False)
    print(f"Saved: {OUT_PATH} ({len(out):,} rows)")


if __name__ == "__main__":
    main()
