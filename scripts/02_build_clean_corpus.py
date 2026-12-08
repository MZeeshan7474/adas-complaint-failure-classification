"""
Step 2. Build the clean complaint corpus.

Starting from the keyword-matched records of step 1, this script
  1. keeps complaints with a failure year of 2015 or later,
  2. keeps complaints whose narrative contains at least one strict ADAS term,
  3. cleans the narrative text and drops narratives shorter than 40 characters,
  4. removes duplicate narratives (the flat file repeats a complaint once for each component it lists),
  5. assigns a stable complaint_id and writes the corpus.

The number of records remaining after each step is printed.

Input : data/keyword_matched_complaints.csv
Output: data/clean_corpus.csv

Run from the repository root:
    python scripts/02_build_clean_corpus.py
"""
import os
import re

import pandas as pd

DATA = "data"
IN_PATH = os.path.join(DATA, "keyword_matched_complaints.csv")
OUT_PATH = os.path.join(DATA, "clean_corpus.csv")

# Column positions in the headerless NHTSA flat file (0-indexed)
COL_ODINO = "1"
COL_MFR = "2"
COL_MAKE = "3"
COL_MODEL = "4"
COL_YEAR_VEH = "5"
COL_CRASH = "6"
COL_FIRE = "8"
COL_INJURED = "9"
COL_DEATHS = "10"
COL_COMPDESC = "11"
COL_FAILDATE = "16"
COL_NARRATIVE = "19"

# Strict ADAS terms. Ambiguous screening terms (for example autopark, summon, autonomous) are not included.
STRICT_TERMS = [
    "autopilot", "full self-driving", "self-driving", "self driving", " fsd",
    "phantom brak", "lane keep", "lane centering", "lane departure",
    "adaptive cruise", "automatic emergency brak", "auto emergency brak",
    "driver assist", "blind spot", "collision warning", "collision avoidance",
    "lane departure warning", "forward collision", "traffic aware",
]

MIN_YEAR = 2015
MIN_NARRATIVE_CHARS = 40


def clean_text(t):
    if not isinstance(t, str):
        return ""
    t = t.replace("\r", " ").replace("\n", " ")
    t = re.sub(r"\*[A-Z]{2,4}\b", " ", t)      # NHTSA redaction codes such as *AK, *TT
    t = re.sub(r"\s+", " ", t).strip()
    return t


def main():
    df = pd.read_csv(IN_PATH, dtype=str, low_memory=False)
    print(f"Keyword-matched records: {len(df):,}")

    low = df[COL_NARRATIVE].fillna("").str.lower()
    yr = pd.to_numeric(df[COL_FAILDATE].fillna("").str[:4], errors="coerce")
    era_mask = yr >= MIN_YEAR
    term_mask = pd.Series(False, index=df.index)
    for t in STRICT_TERMS:
        term_mask |= low.str.contains(t, regex=False)

    sub = df[era_mask & term_mask].copy()
    print(f"Failure year {MIN_YEAR} or later and a strict ADAS term: {len(sub):,}")

    sub["narrative"] = sub[COL_NARRATIVE].apply(clean_text)
    sub = sub[sub["narrative"].str.len() >= MIN_NARRATIVE_CHARS]
    print(f"Narrative of at least {MIN_NARRATIVE_CHARS} characters: {len(sub):,}")

    before = len(sub)
    sub = sub.drop_duplicates(subset="narrative").reset_index(drop=True)
    print(f"After removing {before - len(sub):,} duplicate narratives: {len(sub):,}")

    out = pd.DataFrame({
        "complaint_id": ["AVC-" + str(i + 1).zfill(6) for i in range(len(sub))],
        "odino": sub[COL_ODINO].fillna(""),
        "fail_year": pd.to_numeric(sub[COL_FAILDATE].str[:4], errors="coerce").astype("Int64"),
        "make": sub[COL_MAKE].fillna(""),
        "model": sub[COL_MODEL].fillna(""),
        "veh_year": sub[COL_YEAR_VEH].fillna(""),
        "mfr": sub[COL_MFR].fillna(""),
        "component": sub[COL_COMPDESC].fillna(""),
        "crash": sub[COL_CRASH].fillna(""),
        "fire": sub[COL_FIRE].fillna(""),
        "injured": pd.to_numeric(sub[COL_INJURED], errors="coerce").fillna(0).astype(int),
        "deaths": pd.to_numeric(sub[COL_DEATHS], errors="coerce").fillna(0).astype(int),
        "narrative": sub["narrative"],
        "char_len": sub["narrative"].str.len(),
        "word_count": sub["narrative"].str.split().str.len(),
    })
    out.to_csv(OUT_PATH, index=False)
    print(f"Failure years: {int(out.fail_year.min())} to {int(out.fail_year.max())}")
    print(f"Saved: {OUT_PATH}")


if __name__ == "__main__":
    main()
