"""Data checks. Any failure raises, which stops the pipeline."""
import numpy as np
import pandas as pd

from config import NATIONAL, STATES, YEARS

COLUMNS = ["year", "state", "dem_votes", "rep_votes", "total_votes", "dem_pct", "rep_pct"]


def validate(clean: pd.DataFrame) -> None:
    missing = [c for c in COLUMNS + ["other_votes", "other_pct"] if c not in clean]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    expected = {(y, s) for y in YEARS for s in [*STATES, NATIONAL]}
    found = list(zip(clean["year"], clean["state"]))
    if len(found) != len(expected) or set(found) != expected:
        raise ValueError(f"Expected {len(expected)} unique year/state rows, got {len(found)}")
    if clean.isna().any().any():
        raise ValueError("Null values in the cleaned data")
    if (clean[["dem_votes", "rep_votes", "total_votes"]] <= 0).any().any():
        raise ValueError("Vote totals must be positive")
    if (clean["other_votes"] < 0).any():
        raise ValueError("Major-party votes exceed total votes")
    parts = clean[["dem_pct", "rep_pct", "other_pct"]].sum(axis=1)
    if not np.allclose(parts, 100, atol=1e-6):
        raise ValueError("Percentages do not sum to 100")
    print(f"  OK: {len(YEARS)} elections x {len(STATES) + 1} entities = {len(clean)} rows; "
          "no nulls; dem + rep + other = 100%")
