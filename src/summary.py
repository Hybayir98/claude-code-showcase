"""Write output/summary.md."""
import pandas as pd

from analysis import fmt_lean
from config import SOURCES_CSV, STATES, SUMMARY, YEARS

CHART_FILES = [
    ("Trajectory", "1_partisan_lean_trajectory.png"),
    ("State vs. national margin", "2_state_vs_national_small_multiples.png"),
    ("Net shift, 1976 vs. 2004", "3_net_shift_dumbbell.png"),
    ("Heatmap", "4_partisan_lean_heatmap.png"),
]


def signed(value: float) -> str:
    return f"{value:+.1f}"


def results_table(lean: pd.DataFrame, column: str) -> list[str]:
    wide = lean.pivot(index="state", columns="year", values=column)
    lines = ["| State | " + " | ".join(map(str, YEARS)) + " | Net shift |", "|---" * (len(YEARS) + 2) + "|"]
    for state in STATES:
        net = wide.loc[state, YEARS[-1]] - wide.loc[state, YEARS[0]]
        cells = " | ".join(fmt_lean(wide.loc[state, y]) for y in YEARS)
        lines.append(f"| {state} | {cells} | {signed(net)} |")
    return lines


def takeaway(d: pd.DataFrame) -> str:
    d = d.reset_index(drop=True)
    big = d.loc[d["lean_shift"].abs().idxmax()]
    left = int((d["lean"] > 0).sum())
    prior = YEARS[YEARS.index(big["year"]) - 1]
    return (f"- **{d['state'][0]}**: {d['lean_label'].iloc[0]} → {d['lean_label'].iloc[-1]} "
            f"({signed(d['lean_net_shift'][0])} pts). Voted left of the nation in {left} of {len(d)} elections. "
            f"Largest single shift: {signed(big['lean_shift'])} in {prior}–{big['year']}.")


def run(lean: pd.DataFrame) -> None:
    national = lean.drop_duplicates("year").set_index("year")["national_margin"]
    gap = (lean["two_party_lean"] - lean["lean"]).abs()
    widest = lean.loc[gap.idxmax()]
    shifts = lean.pivot(index="state", columns="year", values="lean_shift").loc[STATES, YEARS[1:]]
    lines = [
        "# Partisan lean relative to the nation, 1976–2004", "",
        "Lean = state (Dem % − Rep %) − national (Dem % − Rep %), in percentage points of the total popular vote. "
        "D+ is more Democratic than the nation, R+ more Republican. Shifts are positive toward Democrats.", "",
        "## Results", "", *results_table(lean, "lean"), "",
        "National margin: " + ", ".join(f"{y} {fmt_lean(national[y])}" for y in YEARS) + ".", "",
        "### Election-to-election shift (points)", "",
        "| State | " + " | ".join(f"{a}–{str(b)[2:]}" for a, b in zip(YEARS, YEARS[1:])) + " |",
        "|---" * len(YEARS) + "|",
        *[f"| {s} | " + " | ".join(signed(v) for v in shifts.loc[s]) + " |" for s in STATES], "",
        "## Takeaways", "", *[takeaway(lean[lean["state"] == s]) for s in STATES], "",
        "## Two-party comparison", "",
        "Same calculation with third-party votes excluded:", "", *results_table(lean, "two_party_lean"), "",
        f"The two measures differ by at most {gap.max():.1f} points "
        f"({widest['state']} {widest['year']}: {widest['lean_label']} total vote, "
        f"{widest['two_party_lean_label']} two-party).", "",
        "## Charts", "", "[Interactive dashboard](dashboard.html) (download and open in a browser)", "",
    ]
    for title, name in CHART_FILES:
        lines += [f"### {title}", "", f"![{title}](charts/{name})", ""]
    lines += [
        "## Data notes", "",
        "- National figures are the totals published in each source. FEC's 1996 and 2000 totals leave out New York's "
        "combined count of blank, void and write-in ballots.",
        "- 1980 national Republican votes add 256,131 votes for Reagan on New York's Conservative line, "
        "which the Clerk's table lists under \"Other\".",
        "- 2000 uses FEC's December 2001 revision.",
        "- Percentages are recomputed from votes, because FEC's printed 1984 Michigan percentage for Reagan (67.72) "
        "does not match its own vote counts (59.23).", "",
        "## Reproduce", "", "```bash", "pip install -r requirements.txt", "python src/run_all.py",
        "python -m pytest tests          # calculation and validation tests",
        "python src/check_sources.py     # optional: confirm the source files are unchanged online", "```", "",
        "Vote counts were transcribed from the official documents into `data/election_results_raw.csv`, "
        "with the source and page (PDF page number) for each row.", "",
        "## Sources", "",
        *[f"- [{s.title}]({s.url})" for s in pd.read_csv(SOURCES_CSV).itertuples()], "",
    ]
    SUMMARY.write_text("\n".join(lines), encoding="utf-8")
