import sys

import pandas as pd

from ingest.weather import LOCATIONS
from validate.checks import run_all

df = pd.read_parquet("data/catalog")
df["date"] = df["date"].astype(str)

problems = run_all(df, expected_locations=LOCATIONS.keys())

if problems:
    print("VALIDATION FAILED:")
    for p in problems:
        print(f" - {p}")
    sys.exit(1)

print(f"All checks passed on {len(df)} rows.")