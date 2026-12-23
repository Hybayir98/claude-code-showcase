"""Self-contained interactive dashboard (plotly)."""
from html import escape

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from analysis import fmt_lean
from config import DASHBOARD, DEM, GRID, INK, MUTED, REP, SOURCE_NOTE, STATE_COLORS, STATES, YEARS

FONT = {"family": 'system-ui, -apple-system, "Segoe UI", sans-serif', "color": INK, "size": 13}
METRICS = {"Total popular vote": "lean", "Two-party vote": "two_party_lean"}
SYMBOLS = {"California": "circle", "Texas": "square", "Georgia": "triangle-up",
           "Michigan": "diamond", "Vermont": "triangle-down"}
TICKS = list(range(-30, 31, 10))
TICK_TEXT = ["Even" if t == 0 else fmt_lean(t, 0) for t in TICKS]


def layout(fig: go.Figure, height: int, **kwargs) -> go.Figure:
    fig.update_layout(height=height, font=FONT, paper_bgcolor="white", plot_bgcolor="white",
                      hoverlabel={"bgcolor": "white", "font": {"color": INK}}, **kwargs)
    return fig


def metric_buttons(updates: dict[str, dict]) -> list[dict]:
    return [{"type": "buttons", "direction": "right", "x": 0, "xanchor": "left", "y": 1.02, "yanchor": "bottom",
             "buttons": [{"label": k, "method": "update", "args": [v]} for k, v in updates.items()]}]


def trajectory(lean: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    updates = {label: {"y": [], "customdata": [], "text": []} for label in METRICS}
    for state in STATES:
        d = lean[lean["state"] == state]
        for label, col in METRICS.items():
            shifts = ["–" if pd.isna(v) else f"{v:+.1f} pts" for v in d[f"{col}_shift"]]
            updates[label]["y"].append(d[col].tolist())
            updates[label]["customdata"].append(np.column_stack([d[f"{col}_label"], shifts]).tolist())
            updates[label]["text"].append([""] * 7 + [f"  {state} {d[f'{col}_label'].iloc[-1]}"])
        base = updates["Total popular vote"]
        fig.add_scatter(
            x=YEARS, y=base["y"][-1], customdata=base["customdata"][-1], text=base["text"][-1], name=state,
            mode="lines+markers+text", textposition="middle right", cliponaxis=False,
            line={"color": STATE_COLORS[state], "width": 2.5},
            marker={"size": 10, "symbol": SYMBOLS[state], "line": {"color": "white", "width": 1.5}},
            hovertemplate="%{customdata[0]} (shift %{customdata[1]})")
    fig.add_hrect(y0=0, y1=38, fillcolor=DEM, opacity=0.06, line_width=0, layer="below")
    fig.add_hrect(y0=-38, y1=0, fillcolor=REP, opacity=0.06, line_width=0, layer="below")
    fig.add_hline(y=0, line={"color": INK, "width": 2.5, "dash": "dash"}, layer="below")
    fig.add_annotation(x=1, xref="paper", y=0, text="National average", showarrow=False, xanchor="left",
                       xshift=8, font={"color": MUTED})
    fig.update_xaxes(tickvals=YEARS, range=[1975, 2004.6], showgrid=False)
    fig.update_yaxes(tickvals=TICKS, ticktext=TICK_TEXT, range=[-38, 38], gridcolor=GRID, zeroline=False,
                     title="Lean relative to the nation (points)")
    return layout(fig, 580, hovermode="x unified", updatemenus=metric_buttons(updates),
                  legend={"orientation": "h", "x": 1, "xanchor": "right", "y": 1.02, "yanchor": "bottom"},
                  margin={"l": 70, "r": 150, "t": 60, "b": 40})


def with_crossings(x, state, nation):
    """Insert the points where the two lines cross so fills switch colour exactly there."""
    xs, ss, ns = [float(x[0])], [state[0]], [nation[0]]
    for i in range(1, len(x)):
        before, after = state[i - 1] - nation[i - 1], state[i] - nation[i]
        if before * after < 0:
            t = before / (before - after)
            cross = nation[i - 1] + t * (nation[i] - nation[i - 1])
            xs.append(x[i - 1] + t * (x[i] - x[i - 1]))
            ss.append(cross)
            ns.append(cross)
        xs.append(float(x[i]))
        ss.append(state[i])
        ns.append(nation[i])
    return np.array(xs), np.array(ss), np.array(ns)


def small_multiples(lean: pd.DataFrame) -> go.Figure:
    fig = make_subplots(rows=2, cols=3, subplot_titles=STATES, shared_yaxes=True,
                        horizontal_spacing=0.03, vertical_spacing=0.13)
    for i, state in enumerate(STATES):
        pos = {"row": i // 3 + 1, "col": i % 3 + 1}
        d = lean[lean["state"] == state]
        x, s, n = with_crossings(d["year"].tolist(), d["state_margin"].tolist(), d["national_margin"].tolist())
        for edge, colour in ((np.maximum(s, n), "rgba(37,125,224,.28)"), (np.minimum(s, n), "rgba(220,60,61,.28)")):
            quiet = {"mode": "lines", "line": {"width": 0}, "hoverinfo": "skip", "showlegend": False}
            fig.add_scatter(x=x, y=n, **quiet, **pos)
            fig.add_scatter(x=x, y=edge, fill="tonexty", fillcolor=colour, **quiet, **pos)
        fig.add_scatter(x=d["year"], y=d["national_margin"], name="National margin", mode="lines",
                        line={"color": MUTED, "width": 2, "dash": "dash"}, legendgroup="n", showlegend=i == 0,
                        customdata=d["national_margin"].map(fmt_lean), hovertemplate="%{customdata}", **pos)
        fig.add_scatter(x=d["year"], y=d["state_margin"], name="State margin", mode="lines+markers",
                        line={"color": INK, "width": 2.2}, legendgroup="s", showlegend=i == 0,
                        customdata=np.column_stack([d["state_margin"].map(fmt_lean), d["lean_label"]]),
                        hovertemplate="%{customdata[0]} (lean %{customdata[1]})", **pos)
    fig.update_xaxes(tickvals=YEARS, showgrid=False, tickfont={"size": 11})
    fig.update_yaxes(tickvals=TICKS, ticktext=TICK_TEXT, range=[-34, 40], gridcolor=GRID, zerolinecolor="#c2c2c2")
    return layout(fig, 640, hovermode="x unified", margin={"l": 60, "r": 20, "t": 70, "b": 40},
                  legend={"orientation": "h", "x": 1, "xanchor": "right", "y": 1.06, "yanchor": "bottom"})


def dumbbell(lean: pd.DataFrame) -> go.Figure:
    table = lean.pivot(index="state", columns="year", values="lean")
    net = (table[2004] - table[1976]).sort_values()
    fig = go.Figure()
    for state in net.index:
        start, end = table.loc[state, 1976], table.loc[state, 2004]
        colour, side = (DEM, 1) if end > start else (REP, -1)
        places = ["middle left", "middle right"][::side]
        fig.add_scatter(x=[start, end], y=[state, state], mode="lines+markers+text", showlegend=False,
                        line={"color": colour, "width": 3}, text=[f" {fmt_lean(start)} ", f" {fmt_lean(end)} "],
                        textposition=places, customdata=["1976", "2004"], name=state,
                        marker={"size": 14, "color": ["white", colour], "line": {"color": colour, "width": 2.5}},
                        hovertemplate="%{customdata}: %{text}")
        fig.add_annotation(x=1, xref="paper", xanchor="left", xshift=10, y=state, showarrow=False,
                           text=f"<b>{abs(net[state]):.1f} pts toward {'D' if side > 0 else 'R'}</b>")
    fig.add_vline(x=0, line={"color": INK, "width": 1.5, "dash": "dash"}, layer="below")
    ticks = [*TICKS, 40]
    fig.update_xaxes(tickvals=ticks, ticktext=[*TICK_TEXT, "D+40"], range=[-30, 40], gridcolor=GRID, zeroline=False,
                     title="Hollow = 1976 lean, filled = 2004 lean")
    fig.update_yaxes(showgrid=False)
    return layout(fig, 400, margin={"l": 80, "r": 170, "t": 20, "b": 60})


def heatmap(lean: pd.DataFrame) -> go.Figure:
    updates = {}
    for label, col in METRICS.items():
        table = lean.pivot(index="state", columns="year", values=col).loc[STATES]
        updates[label] = {"z": [table.to_numpy().tolist()], "text": [table.map(fmt_lean).to_numpy().tolist()]}
    first = updates["Total popular vote"]
    limit = float(np.ceil(lean[list(METRICS.values())].abs().to_numpy().max() / 5) * 5)
    fig = go.Figure(go.Heatmap(
        x=[str(y) for y in YEARS], y=STATES, z=first["z"][0], text=first["text"][0], texttemplate="<b>%{text}</b>",
        textfont={"color": INK}, colorscale=[[0, REP], [0.5, "#ffffff"], [1, DEM]], zmid=0, zmin=-limit, zmax=limit,
        xgap=2, ygap=2, hovertemplate="%{y}, %{x}: %{text}<extra></extra>",
        colorbar={"tickvals": TICKS, "ticktext": TICK_TEXT, "outlinewidth": 0}))
    fig.update_xaxes(type="category", showgrid=False)
    fig.update_yaxes(autorange="reversed", showgrid=False)
    return layout(fig, 420, updatemenus=metric_buttons(updates), margin={"l": 80, "r": 20, "t": 60, "b": 40})


def data_table(lean: pd.DataFrame) -> str:
    head = ["State", "Year", "State margin", "National margin", "Lean", "Shift", "Two-party lean"]
    rows = []
    for r in lean.itertuples():
        shift = "–" if pd.isna(r.lean_shift) else f"{r.lean_shift:+.1f}"
        cells = [r.state, r.year, fmt_lean(r.state_margin), fmt_lean(r.national_margin), r.lean_label, shift,
                 r.two_party_lean_label]
        rows.append("<tr>" + "".join(f"<td>{escape(str(c))}</td>" for c in cells) + "</tr>")
    return ("<table><thead><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>"
            + "".join(rows) + "</tbody></table>")


PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Partisan lean of five states, 1976–2004</title>
<style>
body{{font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;color:#191919;background:#fff;margin:0}}
main{{max-width:1180px;margin:auto;padding:28px 20px}} h1{{font-size:26px;margin:0 0 4px}}
h2{{font-size:18px;margin:36px 0 2px}} p{{color:#666;margin:0 0 8px}} .chart{{overflow-x:auto}} .chart>div{{min-width:860px}}
table{{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}} th,td{{text-align:left;padding:5px 10px;border-bottom:1px solid #e7e7e7}}
summary{{cursor:pointer;font-weight:600;margin:32px 0 8px}}
</style></head><body><main>
<h1>How five states voted relative to the nation, 1976–2004</h1>
<p>Lean = state Dem–Rep margin minus national Dem–Rep margin, in percentage points. D+ is more Democratic than the nation, R+ more Republican.</p>
{sections}
<details><summary>Data table</summary>{table}</details>
<p>{source}</p>
</main></body></html>
"""


def run(lean: pd.DataFrame) -> None:
    charts = [
        ("Partisan lean over time", "Switch between total-vote and two-party margins to see third-party effects.", trajectory),
        ("State margin vs. national margin", "Shaded blue where the state voted left of the nation, red where right.", small_multiples),
        ("Net shift, 1976 to 2004", "Change in lean relative to the nation.", dumbbell),
        ("Lean by state and election", "Centered on zero, the national average.", heatmap),
    ]
    sections = []
    for i, (title, text, make) in enumerate(charts):
        plot = make(lean).to_html(full_html=False, include_plotlyjs=i == 0, div_id=f"chart-{i + 1}",
                                  config={"displaylogo": False, "responsive": True})
        sections.append(f'<h2>{title}</h2><p>{text}</p><div class="chart">{plot}</div>')
    DASHBOARD.parent.mkdir(parents=True, exist_ok=True)
    DASHBOARD.write_text(PAGE.format(sections="\n".join(sections), table=data_table(lean), source=SOURCE_NOTE), encoding="utf-8")
