"""06_figures.py: the project's figures, drawn in the project style.

Run from anywhere:   python3 scripts/06_figures.py

Reads only data/processed/las_hourly_2025.csv. Loads the style and colours
from scripts/figure_style.py, and the codebook labels and the correlation
variables from scripts/05_explore.py, so figures and tables use the same ones.
Writes each figure to output/figures/ as PNG and PDF:
- correlation_heatmap and correlation_heatmap_report: the Pearson
  correlation matrix of 10 numeric variables, at slide size (13.33 x 7.5 in)
  and at report size (6.5 in wide). Rows carry the short labels from
  figure_style.py.
- q03_gap_by_hour_of_day: the mean pax_gap for each hour of the day, with the
  mean printed on the six bars the title names (report size, 6.5 in wide).
- q05_week_168: two heat maps of the 168 hours of the week (day by hour of
  day), each with its own diverging colour scale centred on zero: the median
  pax_gap of each slot and its 10th percentile, with the values printed in
  the four slots the title's finding names (report size, 6.5 in wide).
- q08_cxl_by_overdue: the share of hours with any_cxl_div = 1 for each count
  of flights overdue at the decision time, as a line with a point per group
  for 0 to 7 and a lone point for the open-ended "8 or more", after a gap in
  the axis; the hours in each group printed under it (report size, 6.5 in
  wide).
- q10_nov_daily: the share of each November 2025 date's 24 hours with
  any_cxl_div = 1, as bars in date order coloured by flight-cut day (7 to 16
  November), with a dashed line at the share for the whole year (report size,
  6.5 in wide).

Each figure has the analyst's finding as its title and a short note with the
source and the number of rows. Before drawing, the script
checks the group sizes and the numbers quoted in the titles against the data;
if one differs, it stops and saves nothing.
"""

import importlib
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))  # scripts/
import figure_style as fs  # noqa: E402  the project's figure style and colours
import matplotlib.pyplot as plt  # noqa: E402  (after figure_style, which selects the file-only backend)
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import FuncFormatter, MultipleLocator  # noqa: E402
from matplotlib.transforms import blended_transform_factory, offset_copy  # noqa: E402

ex = importlib.import_module("05_explore")  # codebook labels, correlation variables, checks

ROOT, DATA, FIG = ex.ROOT, ex.DATA, fs.FIGURES
SOURCE = "Source: BTS on-time and T-100 data, 2025."
TITLE = {  # the analyst's findings, word for word
    "correlation_heatmap": ("How busy the hour is and what has already departed relate most strongly "
                            "to the passenger gap"),
    "q03_gap_by_hour_of_day": ("Midnight and 6 a.m. gain about 500 passengers an hour; 9 a.m., 11 a.m., "
                               "2 p.m. and 11 p.m. each come in about 320 short"),
}
TITLE["q05_week_168"] = ("Sunday and Monday late evenings fall furthest short of the timetable, "
                         "and a bad night is several times worse")
# The four slots (day_of_week, hour_of_day) the Q5 finding names, with their median and 10th
# percentile of pax_gap in output/tables/q05_week_168.csv. Checked, and printed in both panels.
Q5_FINDING_SLOTS = {(1, 23): (-726.28, -1272.24), (7, 21): (-665.39, -1452.29),
                    (7, 23): (-529.70, -1164.96), (5, 21): (-147.60, -1190.96)}
DAY_SHORT = {1: "Mon", 2: "Tue", 3: "Wed", 4: "Thu", 5: "Fri", 6: "Sat", 7: "Sun"}  # codebook: 1 = Monday
DAY_NAME = {1: "Monday", 2: "Tuesday", 3: "Wednesday", 4: "Thursday", 5: "Friday", 6: "Saturday",
            7: "Sunday"}

TITLE["q08_cxl_by_overdue"] = ("Two hours ahead, each overdue flight raises the chance of a cancellation or "
                               "diversion: 4% with none, 72% with eight or more")
# The overdue groups of output/tables/q08_by_overdue.csv: (hours, hours with any_cxl_div = 1).
# The script checks these counts; the percentage is printed beside the groups in Q8_LABELLED.
Q8_GROUPS = {"0": (4937, 198), "1": (1823, 336), "2": (970, 188), "3": (488, 128), "4": (248, 103),
             "5": (130, 60), "6": (60, 35), "7": (39, 18), "8 or more": (65, 47)}
Q8_LABELLED = ("0", "1", "4", "8 or more")

TITLE["q10_nov_daily"] = ("The FAA flight cuts explain November: 48% of hours had a cancellation or diversion "
                          "on 7 to 16 November, against 8% on the other 20 days")
# Flight-cut days, 7 to 16 November 2025: the FAA emergency order took effect on 7 November and its
# cancellation on 17 November (documentation/eda_plan.md, Q10). Days of November, first and last.
Q10_CUT_DAYS = (7, 16)
# (hours, hours with any_cxl_div = 1) in output/tables/q10_nov_groups.csv and, for the year,
# output/tables/q06_cxl_overall.csv. The script checks these counts.
Q10_GROUPS = {"cut": (240, 116), "other": (480, 39)}
YEAR_CXL = (8760, 1113)

# The hours the Q3 title names, with their mean pax_gap in output/tables/q03_by_hour_of_day.csv.
# The script checks these means and prints them, rounded, on these bars only.
Q3_TITLE_HOURS = {0: 556.68, 6: 472.45, 9: -322.25, 11: -312.91, 14: -317.85, 23: -340.35}


def clock(h):
    """Clock time of an hour of the day: 0 -> 12 a.m., 13 -> 1 p.m."""
    return f"{(h - 1) % 12 + 1} {'a.m.' if h < 12 else 'p.m.'}"


def hour_tick(h):
    """The label under a bar: midnight, noon, or the hour on the 12-hour clock."""
    return {0: "midnight", 12: "noon"}.get(h, str((h - 1) % 12 + 1))


def clock_word(h):
    """Clock time in words: midnight, 1 a.m., ... 11 a.m., noon, 1 p.m., ... 11 p.m."""
    return {0: "midnight", 12: "noon"}.get(h, clock(h))


def week_summary(H):
    """Hours, median and 10th percentile of pax_gap for each of the 168 (day, hour) slots."""
    g = H.groupby(["day_of_week", "hour_of_day"]).pax_gap
    return pd.DataFrame({"hours": g.size(), "median": g.median(), "p10": g.quantile(0.10)})


def print_week_summary(W):
    rows = [{"Slot": f"{DAY_NAME[d]} {clock_word(hh)}", "Hours (n)": int(W.loc[(d, hh), "hours"]),
             "Median (left panel)": round(W.loc[(d, hh), "median"], 2),
             "Printed left": fs.minus(W.loc[(d, hh), "median"], ",.0f"),
             "10th percentile (right panel)": round(W.loc[(d, hh), "p10"], 2),
             "Printed right": fs.minus(W.loc[(d, hh), "p10"], ",.0f")} for d, hh in Q5_FINDING_SLOTS]
    print(pd.DataFrame(rows).to_string(index=False))


def overdue_summary(H):
    """Hours, hours with any_cxl_div = 1, and their share (%) for each overdue group, grouped as in q08."""
    D = pd.DataFrame({"group": ex.overdue_groups(H["overdue_at_decision"]), "cxl": H["any_cxl_div"]})
    g = D.groupby("group", observed=True, sort=True)["cxl"]
    O = pd.DataFrame({"hours": g.size(), "cxl": g.sum()})
    O.index = O.index.astype(str)
    O["pct"] = 100 * O["cxl"] / O["hours"]
    return O


def print_overdue_summary(O):
    print(pd.DataFrame({
        "Flights overdue, 2 hours ahead": O.index,
        "Hours (n)": O["hours"].to_numpy(),
        f"Hours with: {fs.short_label('any_cxl_div')}": O["cxl"].to_numpy(),
        "% (point height)": O["pct"].round(1).to_numpy(),
        "Printed beside the point": [f"{v:.1f}%" if g in Q8_LABELLED else "" for g, v in O["pct"].items()],
    }).to_string(index=False))


def nov_summary(H):
    """Hours, hours with any_cxl_div = 1 and their share (%) for each date in November 2025, and whether
    the date is a flight-cut day; as in q10_nov_daily.csv."""
    N = H[H["month"] == 11]
    day = N["hour_start"].str.slice(8, 10).astype(int).rename("day")  # hour_start is YYYY-MM-DD HH:MM
    g = N.groupby(day)["any_cxl_div"]
    D = pd.DataFrame({"hours": g.size(), "cxl": g.sum()})
    D["pct"] = 100 * D["cxl"] / D["hours"]
    D["cut"] = D.index.to_series().between(*Q10_CUT_DAYS)
    return D


def print_nov_summary(D):
    print(pd.DataFrame({
        "Date": [f"2025-11-{d:02d}" for d in D.index],
        "Flight-cut day": ["yes" if c else "no" for c in D["cut"]],
        "Hours (n)": D["hours"].to_numpy(),
        f"Hours with: {fs.short_label('any_cxl_div')}": D["cxl"].to_numpy(),
        "% (bar height)": D["pct"].round(1).to_numpy(),
        "Bar colour": [fs.CATEGORY["flight_cut_day"]["cut" if c else "other"].label for c in D["cut"]],
    }).to_string(index=False))


def hour_summary(H):
    """Hours and mean pax_gap for each hour of the day, the bar colour, and the number printed on the bar."""
    g = H.groupby("hour_of_day").pax_gap
    S = pd.DataFrame({"hours": g.size(), "mean": g.mean()})
    S["colour"] = [fs.gap_colour(m) for m in S["mean"]]
    S["printed"] = [fs.minus(m, ",.0f") if h in Q3_TITLE_HOURS else "" for h, m in S["mean"].items()]
    return S


def print_hour_summary(S):
    names = {c.colour: c.label for c in fs.CATEGORY["gap_direction"].values()}
    T = pd.DataFrame({
        "Hour (Las Vegas time)": [clock(h) for h in S.index],
        "Hours (n)": S["hours"].to_numpy(),
        "Mean of pax_gap (bar height)": S["mean"].round(2).to_numpy(),
        "Printed on the bar": S["printed"].to_numpy(),
        "Bar colour": [names[c] for c in S["colour"]],
    })
    print(T.to_string(index=False))


def draw_hour_of_day(S, n):
    """Q3: mean pax_gap per hour of the day as bars coloured by sign; the means the title names printed."""
    fs.apply("report")
    pt = fs.SIZE["report"].text
    w, h = fs.REPORT_WIDTH, 4.4
    fig = plt.figure(figsize=(w, h))
    top = fs.title(fig, TITLE["q03_gap_by_hour_of_day"])
    bottom = fs.note(fig, f"{SOURCE} {n:,} hours, {int(S['hours'].iloc[0]):,} per bar.")

    # Legend under the title: the two bar colours (grey too, if a mean were exactly 0)
    kinds = [("more", "Mean: more than scheduled"), ("fewer", "Mean: fewer than scheduled"),
             ("zero", "Mean: as scheduled")]
    used = set(S["colour"])
    handles = [Patch(facecolor=fs.CATEGORY["gap_direction"][k].colour, label=lab)
               for k, lab in kinds if fs.CATEGORY["gap_direction"][k].colour in used]
    pad = 0.1 / h
    leg = fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(fs.MARGIN / w, top - pad),
                     ncol=len(handles), borderaxespad=0, borderpad=0, handlelength=1.1,
                     handleheight=0.8, handletextpad=0.4, columnspacing=1.4)
    leg_bottom = fs.edges(fig, leg)[0]

    # Label of the vertical axis, read across, above the plot
    ylab = fig.text(fs.MARGIN / w, leg_bottom - pad, "Passenger gap (estimated passengers per hour)",
                    ha="left", va="top", fontsize=fs.SIZE["report"].label)
    ax_top = fs.edges(fig, ylab)[0] - 0.08 / h
    ax_bottom = bottom + 0.68 / h
    left, right = fs.MARGIN + 0.4, w - fs.MARGIN
    ax = fig.add_axes([left / w, ax_bottom, (right - left) / w, ax_top - ax_bottom])

    x = S.index.to_numpy()
    ax.bar(x, S["mean"], width=0.7, color=S["colour"], zorder=2)
    ax.axhline(0, color=fs.TEXT_SECONDARY, linewidth=0.8, zorder=2.5)
    for hour, m in S["mean"].items():  # the means the title names, above or below their bar
        if S.loc[hour, "printed"]:
            ax.annotate(S.loc[hour, "printed"], (hour, m), xytext=(0, 2 if m > 0 else -2),
                        textcoords="offset points", ha="center", va="bottom" if m > 0 else "top",
                        fontsize=pt * fs.VALUE_SCALE, color=fs.TEXT)

    # The vertical axis fits the bars, with room for the printed means
    room = 0.12 * (S["mean"].max() - S["mean"].min())
    ax.set_ylim(S["mean"].min() - room, S["mean"].max() + room)
    ax.yaxis.set_major_locator(MultipleLocator(250))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: fs.minus(v, ",.0f")))
    ax.set_xlim(-0.5, 23.5)
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(False)

    # Hours as clock times: midnight, 1, ... 11, noon, 1, ... 11, and a.m. / p.m. under each half day.
    # "midnight" and "noon" are wider than one bar: "midnight" ends at its bar's right edge and runs
    # into the margin; "noon" moves 1.5 pt right, to sit evenly between "11" and "1".
    ax.set_xticks(x)
    ax.set_xticklabels(["" if v in (0, 12) else hour_tick(v) for v in x])
    base = blended_transform_factory(ax.transData, ax.transAxes)
    pad = plt.rcParams["xtick.major.pad"]  # the tick labels' distance below the plot, in points
    for hour, xpos, nudge, align in ((0, 0.35, 0, "right"), (12, 12, 1.5, "center")):
        ax.text(xpos, 0, hour_tick(hour), ha=align, va="top",
                transform=offset_copy(base, fig=fig, x=nudge, y=-pad, units="points"))
    for a, b, half in ((-0.35, 11.35, "a.m."), (11.65, 23.35, "p.m.")):
        ax.plot([a, b], [0, 0], transform=offset_copy(base, fig=fig, y=-16, units="points"),
                color=fs.AXIS, linewidth=0.8, clip_on=False)
        ax.text((a + b) / 2, 0, half, transform=offset_copy(base, fig=fig, y=-19, units="points"),
                ha="center", va="top")
    ax.set_xlabel("Hour of day (Las Vegas time)", labelpad=19)
    fs.save(fig, FIG / "q03_gap_by_hour_of_day")
    return fig


Q8_OPEN_GAP = 0.5  # space on the horizontal axis before "8 or more", in group widths


def draw_overdue(O, n):
    """Q8: share of hours with a cancellation or diversion for each overdue group: a line with points for
    0 to 7, and the open-ended "8 or more" group as a lone point after a gap in the axis."""
    fs.apply("report")
    pt, lab = fs.SIZE["report"].text, fs.SIZE["report"].label
    colour = fs.CATEGORY["any_cxl_div"][1].colour
    # One note line taller than before, so the plot keeps its height
    w, h = fs.REPORT_WIDTH, 4.2 + 1.15 * pt / 72
    fig = plt.figure(figsize=(w, h))
    top = fs.title(fig, TITLE["q08_cxl_by_overdue"])
    bottom = fs.note(fig, f"Source: BTS on-time data, 2025. {n:,} hours.\n"
                          "Groups with six or more overdue flights each hold 65 hours or fewer.\n"
                          "'8 or more' is an open-ended group, so it is not joined to the line.")

    # Label of the vertical axis, read across, above the plot
    ylab = fig.text(fs.MARGIN / w, top - 0.12 / h, "Hours with a cancellation or diversion (%)",
                    ha="left", va="top", fontsize=lab)
    ax_top = fs.edges(fig, ylab)[0] - 0.1 / h
    ax_bottom = bottom + 0.72 / h
    left, right = fs.MARGIN + 0.45, w - fs.MARGIN
    # Two plots side by side: the groups 0 to 7, then a gap, then "8 or more" alone
    k = len(O) - 1                                   # groups joined by the line
    unit = (right - left) / (len(O) + Q8_OPEN_GAP)   # width of one group, in inches
    ax = fig.add_axes([left / w, ax_bottom, k * unit / w, ax_top - ax_bottom])
    ax8 = fig.add_axes([(left + (k + Q8_OPEN_GAP) * unit) / w, ax_bottom, unit / w, ax_top - ax_bottom])

    style = dict(color=colour, marker="o", markersize=6, markerfacecolor=colour, markeredgecolor=fs.SURFACE,
                 markeredgewidth=1.0, zorder=3, clip_on=False)
    ax.plot(np.arange(k), O["pct"].iloc[:k], linewidth=1.75, **style)
    ax8.plot([k], O["pct"].iloc[k:], linestyle="none", **style)
    for i, (group, v) in enumerate(O["pct"].items()):  # the percentage beside the named groups
        if group in Q8_LABELLED:
            (ax if i < k else ax8).annotate(f"{v:.1f}%", (i, v), xytext=(-5, 5), textcoords="offset points",
                                            ha="right", va="bottom", fontsize=pt * fs.VALUE_SCALE,
                                            color=fs.TEXT)
    for a, lo in ((ax, -0.5), (ax8, k - 0.5)):
        a.set_ylim(0, 80)
        a.yaxis.set_major_locator(MultipleLocator(20))
        a.spines["left"].set_visible(False)
        a.set_xlim(lo, lo + (k if a is ax else 1))
    ax8.tick_params(axis="y", labelleft=False)

    # Groups along the bottom, and the hours in each group under them
    for a, idx in ((ax, range(k)), (ax8, [k])):
        a.set_xticks(list(idx))
        a.set_xticklabels([O.index[i] for i in idx])
        base = blended_transform_factory(a.transData, a.transAxes)
        below = offset_copy(base, fig=fig, y=-16, units="points")
        for i in idx:
            a.text(i, 0, f"{O['hours'].iloc[i]:,}", transform=below, ha="center", va="top",
                   color=fs.TEXT_SECONDARY)
    base = blended_transform_factory(ax.transData, ax.transAxes)
    ax.text(-0.5, 0, "Hours", transform=offset_copy(base, fig=fig, x=-4, y=-16, units="points"),
            ha="right", va="top", color=fs.TEXT_SECONDARY)
    ax.set_xlabel("Flights overdue two hours before the hour", labelpad=18)
    ax.xaxis.label.set_x((len(O) + Q8_OPEN_GAP) / 2 / k)  # centred under both plots together
    fs.save(fig, FIG / "q08_cxl_by_overdue")
    return fig


def draw_nov_daily(D, year_pct):
    """Q10: share of each November date's 24 hours with a cancellation or diversion, bars in date order
    coloured by flight-cut day, with a reference line at the share for the whole year."""
    fs.apply("report")
    pt, lab = fs.SIZE["report"].text, fs.SIZE["report"].label
    cats = fs.CATEGORY["flight_cut_day"]
    w, h = fs.REPORT_WIDTH, 4.4
    fig = plt.figure(figsize=(w, h))
    top = fs.title(fig, TITLE["q10_nov_daily"])
    keep = "\u00a0"  # non-breaking space: a date stays on one line
    bottom = fs.note(fig, "Source: BTS on-time data, 2025; flight-cut dates from the FAA emergency order "
                          f"effective 7{keep}November{keep}2025 and its cancellation effective "
                          f"17{keep}November{keep}2025. {int(D['hours'].sum()):,} hours, "
                          f"{int(D['hours'].iloc[0])} per bar.")

    # Legend under the title: the two bar colours
    pad = 0.1 / h
    handles = [Patch(facecolor=cats[k].colour, label=cats[k].label) for k in ("cut", "other")]
    leg = fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(fs.MARGIN / w, top - pad),
                     ncol=2, borderaxespad=0, borderpad=0, handlelength=1.1, handleheight=0.8,
                     handletextpad=0.4, columnspacing=1.4)

    # Label of the vertical axis, read across, above the plot
    ylab = fig.text(fs.MARGIN / w, fs.edges(fig, leg)[0] - pad, "Hours with a cancellation or diversion (%)",
                    ha="left", va="top", fontsize=lab)
    ax_top = fs.edges(fig, ylab)[0] - 0.1 / h
    ax_bottom = bottom + 0.5 / h
    left, right = fs.MARGIN + 0.35, w - fs.MARGIN
    ax = fig.add_axes([left / w, ax_bottom, (right - left) / w, ax_top - ax_bottom])

    x = D.index.to_numpy()
    ax.bar(x, D["pct"], width=0.7, color=[cats["cut" if c else "other"].colour for c in D["cut"]], zorder=2)

    # The share for the whole year: a thin dashed line across the bars, named over the empty 3 to 6 November
    ax.axhline(year_pct, color=fs.TEXT, linewidth=0.8, linestyle=(0, (4, 2)), zorder=3)
    ax.annotate("2025 average", (2.6, year_pct), xytext=(0, 2), textcoords="offset points", ha="left",
                va="bottom", color=fs.TEXT)

    ax.set_ylim(0, 80)
    ax.yaxis.set_major_locator(MultipleLocator(20))
    ax.set_xlim(x.min() - 0.5, x.max() + 0.5)
    ax.spines["left"].set_visible(False)
    ax.set_xticks(x)
    ax.set_xticklabels([str(d) for d in x])
    ax.set_xlabel("Date in November 2025", labelpad=6)
    fs.save(fig, FIG / "q10_nov_daily")
    return fig


# The two Q5 panels: column of week_summary(), panel title, colour-bar label
Q5_PANELS = (("median", "A typical night (median)", "Typical night: median"),
             ("p10", "A bad night (10th percentile)", "Bad night: 10th percentile"))
BAR_STEPS = (100, 200, 250, 400, 500, 800, 1000, 2000)  # colour-bar tick spacing to choose from


def panel_limit(s):
    """A panel's colour scale runs from -limit to +limit: its largest absolute value, rounded up to 100."""
    return 100 * math.ceil(s.abs().max() / 100)


def bar_ticks(limit):
    """Colour-bar ticks: 0 and two steps either side, the step the largest of BAR_STEPS that fits."""
    step = max(t for t in BAR_STEPS if t <= limit / 2)
    return list(range(-(limit // step) * step, limit + 1, step))


def draw_week(W, n):
    """Q5: median and 10th percentile of pax_gap for the 168 slots of the week, two panels,
    each with its own colour scale centred on zero and its own colour bar."""
    fs.apply("report")
    pt, lab = fs.SIZE["report"].text, fs.SIZE["report"].label
    w, h = fs.REPORT_WIDTH, 7.0
    fig = plt.figure(figsize=(w, h))
    top = fs.title(fig, TITLE["q05_week_168"]) * h  # inches from the bottom
    bottom = fs.note(fig, f"{SOURCE} {n:,} hours; 52 per slot, 53 on Wednesdays.\n"
                          "Each bad-night value rests on about five hours.\n"
                          "The two panels use different colour scales.") * h
    cmap = fs.diverging_cmap()

    # Places, in inches: hour labels and their axis label on the left, two panels, a colour bar
    # under each (its label above it), and the unit, once, under both bars
    left, gap, right = fs.MARGIN + 0.85, 0.15, w - fs.MARGIN
    pw = (right - left - gap) / 2
    unit_y = bottom + 0.1
    bar_y, bar_h = unit_y + 0.4, 0.11
    p_bottom, p_top = bar_y + bar_h + 0.42, top - 0.5
    axes = []
    for k, (col, name, bar_label) in enumerate(Q5_PANELS):
        limit = panel_limit(W[col])
        norm = fs.centred_norm(limit)
        x0 = left + k * (pw + gap)
        ax = fig.add_axes([x0 / w, p_bottom / h, pw / w, (p_top - p_bottom) / h])
        grid = W[col].unstack("day_of_week").loc[list(range(24)), list(range(1, 8))].to_numpy()
        mesh = ax.pcolormesh(np.arange(8), np.arange(25), grid, cmap=cmap, norm=norm,
                             edgecolors=fs.SURFACE, linewidth=0.6)
        ax.set_xlim(0, 7)
        ax.set_ylim(24, 0)  # midnight at the top
        ax.grid(False)
        for side in ax.spines.values():
            side.set_visible(False)
        ax.xaxis.tick_top()
        ax.set_xticks(np.arange(7) + 0.5)
        ax.set_xticklabels([DAY_SHORT[d] for d in range(1, 8)])
        ax.set_yticks(np.arange(24) + 0.5)
        ax.set_yticklabels([clock_word(hh) for hh in range(24)] if k == 0 else [])
        ax.set_title(name, fontsize=lab, pad=17)
        for (d, hh) in Q5_FINDING_SLOTS:  # the four slots the finding names: value printed
            v = W.loc[(d, hh), col]
            ax.text(d - 0.5, hh + 0.5, fs.minus(v, ",.0f"), ha="center", va="center",
                    fontsize=pt * fs.VALUE_SCALE, color=fs.text_on(cmap(norm(v))[:3]))
        axes.append(ax)

        # This panel's colour bar, centred under it
        cw = 0.8 * pw
        cax = fig.add_axes([(x0 + (pw - cw) / 2) / w, bar_y / h, cw / w, bar_h / h])
        ticks = bar_ticks(limit)
        bar = fig.colorbar(mesh, cax=cax, orientation="horizontal", ticks=ticks)
        bar.ax.set_xticklabels([fs.minus(t, ",.0f") for t in ticks])
        bar.outline.set_visible(False)
        bar.ax.set_title(bar_label, fontsize=pt, pad=4)

    # Axis labels: hours down the left, days in the corner above the hour labels; the unit of both bars
    fig.text(fs.MARGIN / w, (p_bottom + p_top) / 2 / h, "Hour of day (Las Vegas time)", rotation=90,
             ha="left", va="center", fontsize=lab)
    day_row = fs.edges(fig, axes[0].get_xticklabels()[0])
    fig.text((left - 0.05) / w, sum(day_row) / 2, "Day of week", ha="right", va="center", fontsize=pt)
    fig.text((left + right) / 2 / w, unit_y / h, "Passenger gap (estimated passengers per hour)",
             ha="center", va="bottom", fontsize=pt)
    fs.save(fig, FIG / "q05_week_168")
    return fig


# The heat map at each size: figure size and file name, the room above the matrix
# for the column numbers and below it before the note, the colour bar's gap and
# width, and the widest a row label may be before it breaks in two (all inches).
HEATMAP = {
    "slide": dict(figsize=fs.SLIDE, stem="correlation_heatmap", above=0.42, below=0.35,
                  bar_gap=0.27, bar_width=0.21, label_width=None),
    "report": dict(figsize=(fs.REPORT_WIDTH, 5.4), stem="correlation_heatmap_report", above=0.3,
                   below=0.25, bar_gap=0.12, bar_width=0.12, label_width=1.45),
}


def draw_heatmap(C, n, size):
    """The correlation matrix as a heat map, r printed in every cell, at "slide" or "report" size.

    Rows carry the numbered short labels; the columns carry the same numbers.
    The matrix is a square as large as the space allows; the matrix, its labels
    and the colour bar sit centred across the figure.
    """
    fs.apply(size)
    spec = HEATMAP[size]
    V, k = ex.CORR_VARS, len(ex.CORR_VARS)
    cmap, norm = fs.diverging_cmap(), fs.centred_norm(1)
    pt = fs.SIZE[size].text
    w, h = spec["figsize"]
    fig = plt.figure(figsize=(w, h))
    top = fs.title(fig, TITLE["correlation_heatmap"])
    bottom = fs.note(fig, f"{fs.DAGGER} Known only after the hour. Left out: hour_of_day, day_of_week and "
                          f"month (categories stored as numbers). {SOURCE[:-1]}; OPM 2025 federal "
                          f"holidays. {n:,} hours.")
    ax_top = top - spec["above"] / h
    ax_bottom = bottom + spec["below"] / h
    ax, cax = fig.add_axes([0, 0, 0.1, 0.1]), fig.add_axes([0, 0, 0.1, 0.1])
    ax.grid(False)
    mesh = ax.pcolormesh(np.arange(k + 1), np.arange(k + 1), C.loc[V, V].to_numpy(),
                         cmap=cmap, norm=norm, edgecolors=fs.SURFACE, linewidth=2 if size == "slide" else 1.5)
    ax.set_xlim(0, k)
    ax.set_ylim(k, 0)  # first variable at the top
    ax.set_aspect("equal")
    for i, a in enumerate(V):
        for j, b in enumerate(V):
            r = C.loc[a, b]
            ax.text(j + 0.5, i + 0.5, fs.minus(r, ".2f"), ha="center", va="center",
                    color=fs.text_on(cmap(norm(r))[:3]))
    ax.xaxis.tick_top()
    ax.set_xticks(np.arange(k) + 0.5)
    ax.set_xticklabels([f"{i}{fs.DAGGER if v in fs.KNOWN_AFTER else ''}" for i, v in enumerate(V, 1)])
    ax.set_yticks(np.arange(k) + 0.5)
    rows = [f"{i}. {fs.short_label(v)}" for i, v in enumerate(V, 1)]
    if spec["label_width"]:
        rows = [fs.wrap_balanced(fig, r, spec["label_width"], fontsize=pt) for r in rows]
    ax.set_yticklabels(rows, linespacing=1.05)
    for side in ax.spines.values():
        side.set_visible(False)
    bar = fig.colorbar(mesh, cax=cax, ticks=[-1, -0.5, 0, 0.5, 1])
    bar.ax.set_yticklabels([fs.minus(t, ".1f") for t in (-1, -0.5, 0, 0.5, 1)])
    bar.outline.set_visible(False)
    bar.set_label("Pearson correlation (r)", size=pt)

    def place(side, left):  # side and left in inches
        y0 = ax_top - side / h
        ax.set_position([left / w, y0, side / w, side / h])
        cax.set_position([(left + side + spec["bar_gap"]) / w, y0, spec["bar_width"] / w, side / h])

    def extent():  # left and right edge of everything drawn around the matrix, in inches
        r = fig.canvas.get_renderer()
        boxes = [a.get_tightbbox(r) for a in (ax, cax)]
        return min(b.x0 for b in boxes) / fig.dpi, max(b.x1 for b in boxes) / fig.dpi

    side = (ax_top - ax_bottom) * h  # as tall as the space allows ...
    place(side, w / 2)
    x0, x1 = extent()
    side = min(side, side + (w - 2 * fs.MARGIN) - (x1 - x0))  # ... and no wider than the figure allows
    place(side, w / 2)
    x0, x1 = extent()
    place(side, w / 2 + (w / 2 - (x0 + x1) / 2))  # centred
    fs.save(fig, FIG / spec["stem"])
    return fig


def main():
    print(f"Reading {DATA.relative_to(ROOT)}")
    H = pd.read_csv(DATA, float_precision="round_trip")
    expect = ex.expect
    expect("rows", len(H), 8760)

    # Q3: the hour-of-day summary behind the bars
    S = hour_summary(H)
    expect("hours of the day", len(S), 24)
    expect("hours behind every bar", sorted(set(S["hours"])), [365])
    for hour, planned in Q3_TITLE_HOURS.items():
        expect(f"mean pax_gap at {clock(hour)}, as in q03", round(S.loc[hour, "mean"], 2), planned)

    # Q5: the 168 slots of the week
    W = week_summary(H)
    expect("slots of the week", len(W), 168)
    expect("hours per slot, Wednesdays", sorted(set(W.loc[3, "hours"])), [53])
    expect("hours per slot, other days", sorted(set(W.drop(index=3, level="day_of_week")["hours"])), [52])
    expect("hours in all slots", int(W["hours"].sum()), 8760)
    for (d, hh), (med, p10) in Q5_FINDING_SLOTS.items():
        expect(f"median and 10th percentile, {DAY_NAME[d]} {clock_word(hh)}, as in q05",
               (round(W.loc[(d, hh), "median"], 2), round(W.loc[(d, hh), "p10"], 2)), (med, p10))

    # Q8: overdue groups, grouped as in q08_by_overdue.csv
    O = overdue_summary(H)
    expect("overdue groups", list(O.index), list(Q8_GROUPS))
    for group, (hours, cxl) in Q8_GROUPS.items():
        expect(f"hours and hours with a cancellation or diversion, {group} overdue, as in q08",
               (int(O.loc[group, "hours"]), int(O.loc[group, "cxl"])), (hours, cxl))
    expect("hours in all overdue groups", int(O["hours"].sum()), 8760)
    expect("largest group with six or more overdue flights, at most 65 hours",
           int(O.loc[["6", "7", "8 or more"], "hours"].max()) <= 65, True)

    # Q10: the 30 dates of November 2025, and the share for the whole year
    D = nov_summary(H)
    expect("November rows dated 2025-11", bool(H.loc[H["month"] == 11, "hour_start"].str.startswith("2025-11-")
                                                .all()), True)
    expect("dates in November", list(D.index), list(range(1, 31)))
    expect("hours behind every November bar", sorted(set(D["hours"])), [24])
    expect("hours in November", int(D["hours"].sum()), 720)
    expect("flight-cut days", int(D["cut"].sum()), 10)
    for key, (hours, cxl) in Q10_GROUPS.items():
        G = D[D["cut"] == (key == "cut")]
        expect(f"hours and hours with a cancellation or diversion, {key} days, as in q10",
               (int(G["hours"].sum()), int(G["cxl"].sum())), (hours, cxl))
    expect("title: 48% on flight-cut days, 8% on the other 20",
           tuple(round(100 * cxl / hours) for hours, cxl in Q10_GROUPS.values()), (48, 8))
    year = (len(H), int(H["any_cxl_div"].sum()))
    expect("hours and hours with a cancellation or diversion in 2025, as in q06", year, YEAR_CXL)
    year_pct = 100 * year[1] / year[0]

    # The correlation matrix, computed as in 05_explore.py
    C, n_corr, _, _ = ex.correlation_tables(H)
    expect("hours used in the correlation matrix", n_corr, 8760)
    expect("variables marked as known only after the hour", sorted(fs.KNOWN_AFTER), sorted(ex.AFTER_HOUR))
    expect("variables with a short label", sorted(fs.SHORT_LABEL), sorted(ex.CORR_VARS))
    expect("r pax_gap with est_sched_pax, as in q07", round(C.loc["pax_gap", "est_sched_pax"], 4), -0.3679)
    expect("r pax_gap with projected_shift, as in q09", round(C.loc["pax_gap", "projected_shift"], 4), 0.4411)

    if ex.PROBLEMS:
        sys.exit("STOPPED: " + "; ".join(ex.PROBLEMS) + ". Nothing was saved.")

    print("\nQ3 summary behind the figure (pax_gap = estimated passengers landed minus scheduled, per hour):")
    print_hour_summary(S)
    draw_hour_of_day(S, len(H))
    print("\nQ5 named slots behind the figure (pax_gap, estimated passengers per hour):")
    print_week_summary(W)
    for col, _, bar_label in Q5_PANELS:
        print(f"{bar_label} colour scale: {fs.minus(-panel_limit(W[col]), ',.0f')} to {panel_limit(W[col]):,}")
    draw_week(W, len(H))
    print("\nQ8 summary behind the figure:")
    print_overdue_summary(O)
    draw_overdue(O, len(H))
    print("\nQ10 summary behind the figure:")
    print_nov_summary(D)
    for key, (hours, cxl) in Q10_GROUPS.items():
        print(f"{fs.CATEGORY['flight_cut_day'][key].label}: {cxl} of {hours} hours, {100 * cxl / hours:.1f}%")
    print(f"Reference line, 2025 average: {year[1]:,} of {year[0]:,} hours, {year_pct:.2f}%")
    draw_nov_daily(D, year_pct)
    draw_heatmap(C, n_corr, "slide")
    draw_heatmap(C, n_corr, "report")
    print(f"\nSaved to {FIG.relative_to(ROOT)}/: q03_gap_by_hour_of_day, q05_week_168, q08_cxl_by_overdue, "
          "q10_nov_daily, correlation_heatmap and correlation_heatmap_report (each .png and .pdf)")


if __name__ == "__main__":
    main()
