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
- q03_gap_by_hour_of_day: the mean pax_gap for each hour of the day, with a
  line from the 10th to the 90th percentile (report size, 6.5 in wide).

Each figure has the analyst's finding as its title and a short note with the
source and the number of rows. Percentiles use linear interpolation, the same
method as PERCENTILE.INC in Excel and in the tables. Before drawing, the script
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
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import FuncFormatter, MultipleLocator  # noqa: E402
from matplotlib.transforms import blended_transform_factory, offset_copy  # noqa: E402

ex = importlib.import_module("05_explore")  # codebook labels, correlation variables, checks

ROOT, DATA, FIG = ex.ROOT, ex.DATA, fs.FIGURES
SOURCE = "Source: BTS on-time and T-100 data, 2025."
TITLE = {  # the analyst's findings, word for word
    "correlation_heatmap": ("How busy the hour is and what has already departed relate most strongly "
                            "to the passenger gap"),
    "q03_gap_by_hour_of_day": ("Midnight and 6 a.m. gain about 500 passengers an hour; mid-morning "
                               "and 11 p.m. come in about 320 short"),
}


def clock(h):
    """Clock time of an hour of the day: 0 -> 12 a.m., 13 -> 1 p.m."""
    return f"{(h - 1) % 12 + 1} {'a.m.' if h < 12 else 'p.m.'}"


def hour_summary(H):
    """Hours, mean, 10th and 90th percentile of pax_gap for each hour of the day."""
    g = H.groupby("hour_of_day").pax_gap
    S = pd.DataFrame({"hours": g.size(), "mean": g.mean(),
                      "p10": g.quantile(0.10), "p90": g.quantile(0.90)})
    S["colour"] = [fs.gap_colour(m) for m in S["mean"]]
    return S


def print_hour_summary(S):
    names = {c.colour: c.label for c in fs.CATEGORY["gap_direction"].values()}
    T = pd.DataFrame({
        "Hour (Las Vegas time)": [clock(h) for h in S.index],
        "Hours (n)": S["hours"].to_numpy(),
        "Mean of pax_gap (bar)": S["mean"].round(2).to_numpy(),
        "10th percentile (line bottom)": S["p10"].round(2).to_numpy(),
        "90th percentile (line top)": S["p90"].round(2).to_numpy(),
        "Bar colour": [names[c] for c in S["colour"]],
    })
    print(T.to_string(index=False))


def draw_hour_of_day(S, n):
    """Q3: mean pax_gap per hour of the day as bars, coloured by sign, with the 10th-90th percentile line."""
    fs.apply("report")
    w, h = fs.REPORT_WIDTH, 4.4
    fig = plt.figure(figsize=(w, h))
    top = fs.title(fig, TITLE["q03_gap_by_hour_of_day"])
    bottom = fs.note(fig, f"{SOURCE} {n:,} hours, {int(S['hours'].iloc[0]):,} per bar.")

    # Legend under the title: the two bar colours first, then the percentile line
    kinds = [("more", "Mean: more than scheduled"), ("fewer", "Mean: fewer than scheduled"),
             ("zero", "Mean: as scheduled")]
    used = set(S["colour"])
    handles = [Patch(facecolor=fs.CATEGORY["gap_direction"][k].colour, label=lab)
               for k, lab in kinds if fs.CATEGORY["gap_direction"][k].colour in used]
    handles.append(Line2D([], [], color=fs.TEXT, linewidth=1.0, label="10th to 90th percentile"))
    pad = 0.1 / h
    leg = fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(fs.MARGIN / w, top - pad),
                     ncol=len(handles), borderaxespad=0, borderpad=0, handlelength=1.1,
                     handleheight=0.8, handletextpad=0.4, columnspacing=1.4)
    leg_bottom = fs.edges(fig, leg)[0]

    # Axis label of pax_gap, read across, above the plot (codebook label; its unit is in the label)
    ylab = fig.text(fs.MARGIN / w, leg_bottom - pad, ex.LABEL["pax_gap"], ha="left", va="top",
                    fontsize=fs.SIZE["report"].label)
    ax_top = fs.edges(fig, ylab)[0] - 0.08 / h
    ax_bottom = bottom + 0.68 / h
    left, right = fs.MARGIN + 0.48, w - fs.MARGIN
    ax = fig.add_axes([left / w, ax_bottom, (right - left) / w, ax_top - ax_bottom])

    x = S.index.to_numpy()
    ax.bar(x, S["mean"], width=0.7, color=S["colour"], zorder=2)
    ax.vlines(x, S["p10"], S["p90"], color=fs.TEXT, linewidth=1.0, zorder=3)
    ax.axhline(0, color=fs.TEXT_SECONDARY, linewidth=0.8, zorder=2.5)

    step = 500
    lo = step * math.floor(S["p10"].min() / step)
    hi = step * math.ceil(S["p90"].max() / step)
    ax.set_ylim(lo, hi)
    ax.yaxis.set_major_locator(MultipleLocator(step))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: fs.minus(v, ",.0f")))
    ax.set_xlim(-0.6, 23.6)
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(False)

    # Hours as clock times: 12, 1, ... 11 on each bar, and a.m. / p.m. under each half day
    ax.set_xticks(x)
    ax.set_xticklabels([clock(v).split()[0] for v in x])
    base = blended_transform_factory(ax.transData, ax.transAxes)
    for a, b, half in ((-0.35, 11.35, "a.m."), (11.65, 23.35, "p.m.")):
        ax.plot([a, b], [0, 0], transform=offset_copy(base, fig=fig, y=-16, units="points"),
                color=fs.AXIS, linewidth=0.8, clip_on=False)
        ax.text((a + b) / 2, 0, half, transform=offset_copy(base, fig=fig, y=-19, units="points"),
                ha="center", va="top")
    ax.set_xlabel("Hour of the day the row covers (Las Vegas time)", labelpad=19)
    fs.save(fig, FIG / "q03_gap_by_hour_of_day")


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
    for hour, planned in ((0, 556.68), (6, 472.45), (9, -322.25), (11, -312.91), (14, -317.85),
                          (23, -340.35)):
        expect(f"mean pax_gap at {clock(hour)}, as in q03", round(S.loc[hour, "mean"], 2), planned)

    # The correlation matrix, computed as in 05_explore.py
    C, n_corr, _, _ = ex.correlation_tables(H)
    expect("hours used in the correlation matrix", n_corr, 8760)
    expect("variables marked as known only after the hour", sorted(fs.KNOWN_AFTER), sorted(ex.AFTER_HOUR))
    expect("variables with a short label", sorted(fs.SHORT_LABEL), sorted(ex.CORR_VARS))
    expect("r pax_gap with est_sched_pax, as in q07", round(C.loc["pax_gap", "est_sched_pax"], 4), -0.3679)
    expect("r pax_gap with projected_shift, as in q09", round(C.loc["pax_gap", "projected_shift"], 4), 0.4411)

    if ex.PROBLEMS:
        sys.exit("STOPPED: " + "; ".join(ex.PROBLEMS) + ". Nothing was saved.")

    print("\nQ3 summary behind the figure (pax_gap = estimated passengers landed minus scheduled):")
    print_hour_summary(S)
    draw_hour_of_day(S, len(H))
    draw_heatmap(C, n_corr, "slide")
    draw_heatmap(C, n_corr, "report")
    print(f"\nSaved to {FIG.relative_to(ROOT)}/: q03_gap_by_hour_of_day, correlation_heatmap and "
          "correlation_heatmap_report (each .png and .pdf)")


if __name__ == "__main__":
    main()
