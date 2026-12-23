"""Shared constants: paths, scope, sources and chart colours."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SOURCES_CSV = DATA / "sources.csv"
RAW_CSV = DATA / "election_results_raw.csv"
CLEAN_CSV = DATA / "election_results_clean.csv"
OUTPUT = ROOT / "output"
CHARTS = OUTPUT / "charts"
LEAN_CSV = OUTPUT / "partisan_lean_1976_2004.csv"
DASHBOARD = OUTPUT / "dashboard.html"
SUMMARY = OUTPUT / "summary.md"

YEARS = [1976, 1980, 1984, 1988, 1992, 1996, 2000, 2004]
STATES = ["California", "Texas", "Georgia", "Michigan", "Vermont"]
NATIONAL = "National"

DEM = "#257de0"
REP = "#dc3c3d"
INK = "#191919"
MUTED = "#666666"
GRID = "#e7e7e7"
# Five hues checked for colour-blind separation; marker shapes are the second cue.
STATE_COLORS = {
    "California": "#6a4ce2",
    "Texas": "#8a4a10",
    "Georgia": "#f2a600",
    "Michigan": "#ee7fac",
    "Vermont": "#008a17",
}
STATE_MARKERS = {"California": "o", "Texas": "s", "Georgia": "^", "Michigan": "D", "Vermont": "v"}

SOURCE_NOTE = ("Source: Clerk of the U.S. House (1976–1980) and Federal Election Commission (1984–2004). "
               "Margins use the total popular vote.")
