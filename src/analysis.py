"""Partisan lean calculations. All values are percentage points, unrounded."""
import pandas as pd

from config import NATIONAL, STATES


def fmt_lean(value: float, digits: int = 1) -> str:
    """6.4 -> 'D+6.4', -11.2 -> 'R+11.2', 0 -> 'EVEN'."""
    rounded = round(value, digits)
    if rounded == 0:
        return "EVEN"
    return f"{'D' if rounded > 0 else 'R'}+{abs(rounded):.{digits}f}"


def compute_lean(clean: pd.DataFrame) -> pd.DataFrame:
    df = clean.copy()
    two_party = df["dem_votes"] + df["rep_votes"]
    df["margin"] = 100 * (df["dem_votes"] - df["rep_votes"]) / df["total_votes"]
    df["dem_two_party_pct"] = 100 * df["dem_votes"] / two_party
    df["two_party_margin"] = 100 * (df["dem_votes"] - df["rep_votes"]) / two_party

    cols = ["margin", "dem_two_party_pct", "two_party_margin"]
    nation = df[df["state"] == NATIONAL].set_index("year")[cols].add_prefix("national_")
    out = df[df["state"] != NATIONAL].join(nation, on="year", validate="many_to_one")
    out = out.rename(columns={"margin": "state_margin"})
    out["lean"] = out["state_margin"] - out["national_margin"]
    out["two_party_lean"] = out["two_party_margin"] - out["national_two_party_margin"]

    out["state"] = pd.Categorical(out["state"], STATES, ordered=True)
    out = out.sort_values(["state", "year"]).reset_index(drop=True)
    out["state"] = out["state"].astype(str)
    for col in ("lean", "two_party_lean"):
        grouped = out.groupby("state")[col]
        out[f"{col}_shift"] = grouped.diff()
        out[f"{col}_net_shift"] = grouped.transform("last") - grouped.transform("first")
    out["lean_label"] = out["lean"].map(fmt_lean)
    out["two_party_lean_label"] = out["two_party_lean"].map(fmt_lean)
    return out[[
        "year", "state", "dem_votes", "rep_votes", "total_votes", "dem_pct", "rep_pct",
        "state_margin", "national_margin", "lean", "lean_label", "lean_shift",
        "lean_net_shift", "dem_two_party_pct", "national_dem_two_party_pct",
        "two_party_margin", "national_two_party_margin", "two_party_lean",
        "two_party_lean_label", "two_party_lean_shift", "two_party_lean_net_shift",
    ]]
