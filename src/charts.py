"""Static 300 DPI charts (matplotlib / seaborn)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from analysis import fmt_lean
from config import (CHARTS, DEM, GRID, INK, MUTED, REP, SOURCE_NOTE, STATE_COLORS,
                    STATE_MARKERS, STATES, YEARS)

DIVERGING = LinearSegmentedColormap.from_list("rep_dem", [REP, "#ffffff", DEM])


def style() -> None:
    sns.set_theme(style="white", rc={
        "font.family": "DejaVu Sans", "text.color": INK, "axes.labelcolor": MUTED,
        "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": "#c2c2c2",
        "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
    })


def titles(fig, title: str, subtitle: str) -> None:
    height = fig.get_figheight()
    fig.text(0.02, 1 - 0.18 / height, title, fontsize=16, fontweight="bold", va="top")
    fig.text(0.02, 1 - 0.55 / height, subtitle, fontsize=10.5, color=MUTED, va="top")
    fig.text(0.02, 0.12 / height, SOURCE_NOTE, fontsize=8, color=MUTED, va="bottom")


def save(fig, name: str) -> None:
    CHARTS.mkdir(parents=True, exist_ok=True)
    fig.savefig(CHARTS / name, dpi=300, facecolor="white")
    plt.close(fig)


def lean_axis(value: float, _pos=None) -> str:
    return "Even" if value == 0 else fmt_lean(value, 0)


def shift_text(value: float) -> str:
    return f"{abs(value):.1f} pts toward {'D' if value > 0 else 'R'}"


def trajectory(lean: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(12, 7.6))
    fig.subplots_adjust(left=0.075, right=0.845, top=0.87, bottom=0.12)
    limit = 38
    ax.axhspan(0, limit, color=DEM, alpha=0.06, lw=0)
    ax.axhspan(-limit, 0, color=REP, alpha=0.06, lw=0)
    ax.axhline(0, color=INK, lw=2.4, ls=(0, (6, 4)), zorder=2)
    for y, side, va in ((limit - 1.2, "DEMOCRATIC", "top"), (-limit + 1.2, "REPUBLICAN", "bottom")):
        ax.text(2004.1, y, f"MORE {side} THAN THE NATION", fontsize=8.5, color=MUTED, ha="right", va=va)
    ax.text(2004.6, 0, "National average", fontsize=9.5, color=MUTED, va="center")

    table = lean.pivot(index="year", columns="state", values="lean")
    for state in STATES:
        ax.plot(YEARS, table[state], color=STATE_COLORS[state], lw=2.4, marker=STATE_MARKERS[state],
                ms=8, mec="white", mew=1.3, zorder=3, clip_on=False)
        ax.text(2004.6, table.loc[2004, state], f"{state}  {fmt_lean(table.loc[2004, state])}",
                fontsize=10.5, fontweight="bold", va="center")

    def note(xy, text, xy_text, ha="left"):
        ax.annotate(text, xy, xytext=xy_text, fontsize=8.8, ha=ha, va="center", linespacing=1.35, zorder=5,
                    arrowprops={"arrowstyle": "-", "color": MUTED, "lw": 0.9, "shrinkB": 6})

    shift = lean.pivot(index="year", columns="state", values="lean_shift")
    georgia, texas = shift.loc[1984, "Georgia"], shift.loc[2000, "Texas"]
    note((1976, table.loc[1976, "Georgia"]), f"1976: Georgia {fmt_lean(table.loc[1976, 'Georgia'])}\n"
         "with Georgian Jimmy Carter\non the ballot", (1978.4, 32.5))
    note((1981, table.loc[1980, "Georgia"] + georgia / 4), f"1980–84: Georgia shifts {shift_text(georgia)}\n"
         "in the first race without Carter", (1983.4, 23.5))
    note((1980, table.loc[1980, "Vermont"]), "1980: Vermont crosses to the\nDemocratic side of the nation",
         (1978.6, 11.3), "center")
    note((1984, table.loc[1984, "California"]), "1984: California crosses to the\nDemocratic side and stays",
         (1986.6, 12.5), "center")
    note((2000, table.loc[2000, "Texas"]), f"1996–2000: Texas shifts {shift_text(texas)}\n"
         "as Gov. George W. Bush runs", (1992.4, -25.5))

    ax.set(xlim=(1975, 2004.35), ylim=(-limit, limit), xticks=YEARS, yticks=range(-30, 31, 10))
    ax.yaxis.set_major_formatter(lean_axis)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_ylabel("Partisan lean relative to the nation (points)")
    handles = [Line2D([], [], color=STATE_COLORS[s], marker=STATE_MARKERS[s], ms=8, mec="white", lw=2.4, label=s)
               for s in STATES]
    ax.legend(handles=handles, ncols=5, loc="upper right", bbox_to_anchor=(1.0, 1.055), frameon=False,
              fontsize=9.5, handletextpad=0.5, columnspacing=1.4)
    titles(fig, "How five states voted relative to the nation, 1976–2004",
           "State Dem–Rep margin minus national Dem–Rep margin, in percentage points")
    save(fig, "1_partisan_lean_trajectory.png")


def small_multiples(lean: pd.DataFrame) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(13, 8.2), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.065, right=0.98, top=0.85, bottom=0.10, hspace=0.25, wspace=0.08)
    for ax, state in zip(axes.flat, STATES):
        d = lean[lean["state"] == state]
        x, s, n = (d[c].to_numpy() for c in ("year", "state_margin", "national_margin"))
        ax.fill_between(x, s, n, where=s >= n, interpolate=True, color=DEM, alpha=0.28, lw=0)
        ax.fill_between(x, s, n, where=s <= n, interpolate=True, color=REP, alpha=0.28, lw=0)
        ax.axhline(0, color="#c2c2c2", lw=1)
        ax.plot(x, n, color=MUTED, lw=2, ls=(0, (4, 2)))
        ax.plot(x, s, color=INK, lw=2.2, marker="o", ms=5.5, mec="white", mew=1)
        first, last = d["lean_label"].iloc[[0, -1]]
        ax.set_title(state, fontsize=12.5, fontweight="bold", color=INK, pad=7)
        ax.set_title(f"lean {first} → {last}", loc="right", fontsize=9.5, color=MUTED, pad=7)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set(xticks=YEARS, ylim=(-34, 40))
        ax.yaxis.set_major_formatter(lean_axis)
        ax.tick_params(axis="x", labelbottom=True, labelsize=9)
        ax.tick_params(axis="y", labelsize=9)
    for ax in axes[:, 0]:
        ax.set_ylabel("Dem–Rep margin (points)")
    legend_ax = axes.flat[-1]
    legend_ax.axis("off")
    legend_ax.legend(handles=[
        Line2D([], [], color=INK, lw=2.2, marker="o", ms=5.5, mec="white", label="State margin"),
        Line2D([], [], color=MUTED, lw=2, ls=(0, (4, 2)), label="National margin"),
        Patch(color=DEM, alpha=0.28, lw=0, label="State voted left of the nation"),
        Patch(color=REP, alpha=0.28, lw=0, label="State voted right of the nation"),
    ], loc="center", frameon=False, fontsize=11, labelspacing=1.1)
    titles(fig, "State margin vs. national margin, 1976–2004",
           "Democratic minus Republican share of the total popular vote; the shaded gap is the partisan lean")
    save(fig, "2_state_vs_national_small_multiples.png")


def dumbbell(lean: pd.DataFrame) -> None:
    table = lean.pivot(index="state", columns="year", values="lean")
    net = (table[2004] - table[1976]).sort_values()
    fig, ax = plt.subplots(figsize=(12, 5.9))
    fig.subplots_adjust(left=0.10, right=0.83, top=0.79, bottom=0.17)
    ax.axvline(0, color=INK, lw=1.5, ls=(0, (6, 4)), zorder=1)
    for y, state in enumerate(net.index):
        start, end = table.loc[state, 1976], table.loc[state, 2004]
        color = DEM if end > start else REP
        ax.annotate("", (end, y), (start, y), zorder=2,
                    arrowprops={"arrowstyle": "-|>", "color": color, "lw": 3, "shrinkA": 0, "shrinkB": 6})
        ax.scatter(start, y, s=110, color="white", edgecolor=color, lw=2.2, zorder=3)
        ax.scatter(end, y, s=125, color=color, edgecolor="white", lw=1.2, zorder=4)
        side = 1 if end > start else -1
        for value, direction in ((start, -side), (end, side)):
            ax.annotate(fmt_lean(value), (value, y), xytext=(11 * direction, 0), textcoords="offset points",
                        ha="left" if direction > 0 else "right", va="center", fontsize=10)
        ax.text(1.02, y, shift_text(net[state]), transform=ax.get_yaxis_transform(),
                fontsize=11, fontweight="bold", va="center")
    ax.text(1.02, len(net) - 0.42, "NET SHIFT", transform=ax.get_yaxis_transform(), fontsize=8.5, color=MUTED)
    ax.set(yticks=range(len(net)), xlim=(-30, 40), ylim=(-0.6, len(net) - 0.3), xticks=range(-30, 41, 10))
    ax.set_yticklabels(net.index, fontsize=11.5, color=INK)
    ax.xaxis.set_major_formatter(lean_axis)
    ax.set_xlabel("Partisan lean relative to the nation (points)")
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.spines["left"].set_visible(False)
    ax.legend(handles=[
        Line2D([], [], marker="o", ls="", ms=9.5, mfc="white", mec=MUTED, mew=2, label="1976 lean"),
        Line2D([], [], marker="o", ls="", ms=10, color=MUTED, label="2004 lean"),
    ], loc="lower right", bbox_to_anchor=(1.0, 1.0), ncols=2, frameon=False, fontsize=10)
    titles(fig, "Net shift in partisan lean, 1976 to 2004",
           "Each state's lean relative to the nation; swing is the 2004 lean minus the 1976 lean")
    save(fig, "3_net_shift_dumbbell.png")


def heatmap(lean: pd.DataFrame) -> None:
    table = lean.pivot(index="state", columns="year", values="lean").loc[STATES]
    limit = float(np.ceil(table.abs().to_numpy().max() / 5) * 5)
    fig, ax = plt.subplots(figsize=(12, 5.6))
    fig.subplots_adjust(left=0.10, right=1.0, top=0.80, bottom=0.13)
    sns.heatmap(table, ax=ax, cmap=DIVERGING, center=0, vmin=-limit, vmax=limit, annot=table.map(fmt_lean),
                fmt="", linewidths=2, linecolor="white", annot_kws={"color": INK, "fontsize": 11.5, "fontweight": "bold"},
                cbar_kws={"pad": 0.02, "format": lean_axis, "label": "Lean relative to the nation (points)"})
    ax.set(xlabel="", ylabel="")
    ax.tick_params(length=0)
    ax.set_yticklabels(STATES, rotation=0, fontsize=11.5, color=INK)
    ax.xaxis.tick_top()
    ax.tick_params(axis="x", length=0, labelsize=11.5)
    ax.collections[0].colorbar.outline.set_visible(False)
    titles(fig, "Partisan lean by state and election, 1976–2004",
           "D+ = more Democratic than the nation; R+ = more Republican than the nation")
    save(fig, "4_partisan_lean_heatmap.png")


def run(lean: pd.DataFrame) -> None:
    style()
    for chart in (trajectory, small_multiples, dumbbell, heatmap):
        chart(lean)
