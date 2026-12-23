"""Build the cleaned 48-row table from the transcribed official vote counts."""
import pandas as pd

from config import CLEAN_CSV, RAW_CSV

VOTES = ["dem_votes", "rep_votes", "total_votes"]


def add_percentages(df: pd.DataFrame) -> pd.DataFrame:
    """Recompute from votes: the printed percentages contain typos (e.g. Michigan 1984)."""
    out = df.copy()
    out["other_votes"] = out["total_votes"] - out["dem_votes"] - out["rep_votes"]
    for part in ("dem", "rep", "other"):
        out[f"{part}_pct"] = 100 * out[f"{part}_votes"] / out["total_votes"]
    return out


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    """Credit the nominee's fusion-line votes, which the source prints separately."""
    out = raw.copy()
    out["rep_votes"] = out["rep_votes"] + out["rep_fusion_votes"]
    columns = ["year", "state", *VOTES, "dem_pct", "rep_pct", "other_votes", "other_pct", "source_id"]
    return add_percentages(out)[columns]


def run() -> pd.DataFrame:
    cleaned = clean(pd.read_csv(RAW_CSV))
    cleaned.to_csv(CLEAN_CSV, index=False, float_format="%.6f")
    return cleaned
