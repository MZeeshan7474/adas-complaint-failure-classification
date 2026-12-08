"""
Step 1. First keyword screening of the NHTSA complaint file.

Reads the public NHTSA Office of Defects Investigation flat complaint file (FLAT_CMPL.zip), locates the
narrative column, and keeps every complaint record whose narrative contains at least one of the broad
driver-assistance and automation keywords below.

Input : data/FLAT_CMPL.zip   (downloaded automatically if it is not present)
Output: data/keyword_matched_complaints.csv

Run from the repository root:
    python scripts/01_screen_raw_complaints.py
"""
import io
import os
import urllib.request
import zipfile

import pandas as pd

DATA_DIR = "data"
SOURCE_URL = "https://static.nhtsa.gov/odi/ffdd/cmpl/FLAT_CMPL.zip"
ZIP_PATH = os.path.join(DATA_DIR, "FLAT_CMPL.zip")
TXT_NAME = "FLAT_CMPL.txt"
OUT_PATH = os.path.join(DATA_DIR, "keyword_matched_complaints.csv")

# Broad screening list. Step 2 applies a stricter list.
SCREENING_KEYWORDS = [
    "autopilot", "full self-driving", "self driving", "self-driving",
    "fsd", "autonomous", "driverless", "automated driving",
    "lane keep", "lane keeping", "lane departure", "lane centering",
    "adaptive cruise", "phantom brake", "phantom braking",
    "automatic emergency brak", "auto emergency brak",
    "blind spot", "collision avoidance", "collision warning",
    "driver assist", "adas", "traffic aware", "summon",
    "self-park", "self park", "auto park", "autopark",
    "disengage", "took over", "wouldn't brake", "would not brake",
    "sensor fail", "camera fail",
]


def load_raw():
    """The flat file is tab-separated and has no header row, so columns are numbered 0, 1, 2, ..."""
    with zipfile.ZipFile(ZIP_PATH) as z:
        name = TXT_NAME if TXT_NAME in z.namelist() else z.namelist()[0]
        with z.open(name) as fh:
            raw = fh.read().decode("latin-1", errors="replace")
    return pd.read_csv(io.StringIO(raw), sep="\t", header=None, dtype=str, quoting=3, on_bad_lines="skip", engine="python")


def find_narrative_column(df):
    """The narrative is the column with the longest average text."""
    return max(df.columns, key=lambda c: df[c].fillna("").str.len().mean())


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(ZIP_PATH):
        print(f"Downloading {SOURCE_URL}")
        urllib.request.urlretrieve(SOURCE_URL, ZIP_PATH)

    df = load_raw()
    print(f"Complaint records in the flat file: {len(df):,}")
    narrative_col = find_narrative_column(df)
    print(f"Narrative column: {narrative_col}")

    text = df[narrative_col].fillna("").str.lower()
    keep = pd.Series(False, index=df.index)
    for kw in SCREENING_KEYWORDS:
        keep |= text.str.contains(kw, regex=False)
    print(f"Records matching the screening keywords: {int(keep.sum()):,}")

    df[keep].to_csv(OUT_PATH, index=False)
    print(f"Saved: {OUT_PATH}")


if __name__ == "__main__":
    main()
