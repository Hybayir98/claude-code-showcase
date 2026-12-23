import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd

import clean_data
from analysis import compute_lean, fmt_lean
from config import NATIONAL, STATES, YEARS
from validate import validate


def get_mock_results(overrides=None):
    """Every state ties at 45-45-10; the nation is 50-40-10. Overrides: {(year, state): (dem, rep)}."""
    rows = []
    for year in YEARS:
        for state in [*STATES, NATIONAL]:
            dem, rep = (500, 400) if state == NATIONAL else (450, 450)
            dem, rep = (overrides or {}).get((year, state), (dem, rep))
            other = 1000 - dem - rep
            rows.append((year, state, dem, rep, 1000, dem / 10, rep / 10, other, other / 10))
    return pd.DataFrame(rows, columns=["year", "state", "dem_votes", "rep_votes", "total_votes",
                                       "dem_pct", "rep_pct", "other_votes", "other_pct"])


@pytest.mark.parametrize("value,label", [(6.4, "D+6.4"), (-11.2, "R+11.2"), (0.04, "EVEN"), (-0.04, "EVEN")])
def test_labels(value, label):
    assert fmt_lean(value) == label


def test_lean_is_state_margin_minus_national_margin():
    out = compute_lean(get_mock_results())
    assert out["lean"].tolist() == pytest.approx([-10] * 40)
    assert out["two_party_lean"].tolist() == pytest.approx([-100 / 9] * 40)


def test_shifts():
    out = compute_lean(get_mock_results({(2004, "Texas"): (300, 600)}))
    texas = out[out["state"] == "Texas"].set_index("year")
    assert pd.isna(texas.loc[1976, "lean_shift"])
    assert texas.loc[2004, "lean_shift"] == pytest.approx(-30)
    assert texas["lean_net_shift"].tolist() == pytest.approx([-30] * 8)


def test_validation_accepts_complete_data():
    validate(get_mock_results())


def test_validation_rejects_missing_row():
    with pytest.raises(ValueError, match="48 unique"):
        validate(get_mock_results().iloc[1:])


def test_validation_rejects_bad_percentages():
    bad = get_mock_results()
    bad.loc[0, "dem_pct"] = 99
    with pytest.raises(ValueError, match="sum to 100"):
        validate(bad)


def test_cleaning_credits_fusion_votes_to_the_nominee():
    raw = pd.DataFrame([{"year": 1980, "state": NATIONAL, "dem_votes": 40, "rep_votes": 45, "rep_fusion_votes": 5,
                         "total_votes": 100, "source_id": "x"}])
    row = clean_data.clean(raw).iloc[0]
    assert (row["rep_votes"], row["rep_pct"], row["other_votes"]) == (50, 50, 10)
