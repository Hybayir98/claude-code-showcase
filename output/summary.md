# Partisan lean relative to the nation, 1976–2004

Lean = state (Dem % − Rep %) − national (Dem % − Rep %), in percentage points of the total popular vote. D+ is more Democratic than the nation, R+ more Republican. Shifts are positive toward Democrats.

## Results

| State | 1976 | 1980 | 1984 | 1988 | 1992 | 1996 | 2000 | 2004 | Net shift |
|---|---|---|---|---|---|---|---|---|---|
| California | R+3.8 | R+7.0 | D+2.0 | D+4.2 | D+7.8 | D+4.4 | D+11.3 | D+12.4 | +16.3 |
| Texas | D+1.1 | R+4.1 | R+9.3 | R+4.9 | R+9.0 | R+13.4 | R+21.8 | R+20.4 | -21.5 |
| Georgia | D+31.8 | D+24.6 | R+2.2 | R+12.5 | R+5.0 | R+9.7 | R+12.2 | R+14.1 | -46.0 |
| Michigan | R+7.5 | D+3.2 | R+0.8 | R+0.2 | D+1.8 | D+4.7 | D+4.6 | D+5.9 | +13.3 |
| Vermont | R+14.3 | D+3.8 | D+1.1 | D+4.2 | D+10.1 | D+13.7 | D+9.4 | D+22.6 | +36.9 |

National margin: 1976 D+2.1, 1980 R+9.7, 1984 R+18.2, 1988 R+7.7, 1992 D+5.6, 1996 D+8.5, 2000 D+0.5, 2004 R+2.5.

### Election-to-election shift (points)

| State | 1976–80 | 1980–84 | 1984–88 | 1988–92 | 1992–96 | 1996–00 | 2000–04 |
|---|---|---|---|---|---|---|---|
| California | -3.2 | +9.0 | +2.2 | +3.7 | -3.5 | +6.9 | +1.1 |
| Texas | -5.2 | -5.2 | +4.4 | -4.2 | -4.4 | -8.4 | +1.4 |
| Georgia | -7.3 | -26.7 | -10.4 | +7.6 | -4.7 | -2.5 | -1.9 |
| Michigan | +10.7 | -4.0 | +0.6 | +2.0 | +2.9 | -0.1 | +1.3 |
| Vermont | +18.1 | -2.7 | +3.1 | +5.9 | +3.6 | -4.3 | +13.2 |

## Takeaways

- **California**: R+3.8 → D+12.4 (+16.3 pts). Voted left of the nation in 6 of 8 elections. Largest single shift: +9.0 in 1980–1984.
- **Texas**: D+1.1 → R+20.4 (-21.5 pts). Voted left of the nation in 1 of 8 elections. Largest single shift: -8.4 in 1996–2000.
- **Georgia**: D+31.8 → R+14.1 (-46.0 pts). Voted left of the nation in 2 of 8 elections. Largest single shift: -26.7 in 1980–1984.
- **Michigan**: R+7.5 → D+5.9 (+13.3 pts). Voted left of the nation in 5 of 8 elections. Largest single shift: +10.7 in 1976–1980.
- **Vermont**: R+14.3 → D+22.6 (+36.9 pts). Voted left of the nation in 7 of 8 elections. Largest single shift: +18.1 in 1976–1980.

## Two-party comparison

Same calculation with third-party votes excluded:

| State | 1976 | 1980 | 1984 | 1988 | 1992 | 1996 | 2000 | 2004 | Net shift |
|---|---|---|---|---|---|---|---|---|---|
| California | R+3.9 | R+8.3 | D+1.9 | D+4.2 | D+10.1 | D+5.0 | D+11.9 | D+12.6 | +16.5 |
| Texas | D+1.1 | R+3.7 | R+9.2 | R+4.9 | R+11.4 | R+14.8 | R+22.4 | R+20.5 | -21.6 |
| Georgia | D+31.8 | D+25.9 | R+2.1 | R+12.6 | R+6.2 | R+10.7 | R+12.5 | R+14.2 | -46.0 |
| Michigan | R+7.6 | D+3.5 | R+0.8 | R+0.2 | D+2.3 | D+5.2 | D+4.7 | D+5.9 | +13.5 |
| Vermont | R+14.8 | D+3.4 | D+1.0 | D+4.2 | D+13.6 | D+16.9 | D+10.3 | D+23.1 | +37.9 |

The two measures differ by at most 3.5 points (Vermont 1992: D+10.1 total vote, D+13.6 two-party).

## Charts

[Interactive dashboard](dashboard.html) (download and open in a browser)

### Trajectory

![Trajectory](charts/1_partisan_lean_trajectory.png)

### State vs. national margin

![State vs. national margin](charts/2_state_vs_national_small_multiples.png)

### Net shift, 1976 vs. 2004

![Net shift, 1976 vs. 2004](charts/3_net_shift_dumbbell.png)

### Heatmap

![Heatmap](charts/4_partisan_lean_heatmap.png)

## Data notes

- National figures are the totals published in each source. FEC's 1996 and 2000 totals leave out New York's combined count of blank, void and write-in ballots.
- 1980 national Republican votes add 256,131 votes for Reagan on New York's Conservative line, which the Clerk's table lists under "Other".
- 2000 uses FEC's December 2001 revision.
- Percentages are recomputed from votes, because FEC's printed 1984 Michigan percentage for Reagan (67.72) does not match its own vote counts (59.23).

## Reproduce

```bash
pip install -r requirements.txt
python src/run_all.py
python -m pytest tests          # calculation and validation tests
python src/check_sources.py     # optional: confirm the source files are unchanged online
```

Vote counts were transcribed from the official documents into `data/election_results_raw.csv`, with the source and page (PDF page number) for each row.

## Sources

- [Clerk of the House, Statistics of the Presidential and Congressional Election of November 2, 1976](https://clerk.house.gov/member_info/electionInfo/1976election.pdf)
- [Clerk of the House, Statistics of the Presidential and Congressional Election of November 4, 1980](https://clerk.house.gov/member_info/electionInfo/1980election.pdf)
- [FEC, Federal Elections 84](https://www.fec.gov/documents/1548/federalelections84.pdf)
- [FEC, Federal Elections 88](https://www.fec.gov/documents/1550/federalelections88.pdf)
- [FEC, Federal Elections 92](https://www.fec.gov/documents/1552/federalelections92.pdf)
- [FEC, 1996 Electoral and Popular Vote Summary (updated 10/97)](https://www.fec.gov/documents/1714/FederalElections96_1996ElectoralandPopularVoteSummary.pdf)
- [FEC, Federal Elections 2000 with December 2001 addendum](https://www.fec.gov/documents/1556/federalelections00.pdf)
- [FEC, Federal Elections 2004 tables](https://www.fec.gov/documents/1631/2004tables.xls)
