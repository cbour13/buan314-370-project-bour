"""08_page_data.py: the data inside the interactive report, docs/index.html.

Run from anywhere:   python3 scripts/08_page_data.py

Reads data/processed/las_hourly_2025.csv and works out what each view of
documentation/interactive_plan.md needs, with the same functions as the tables
and figures (05_explore.py, 06_figures.py and 07_models.py). Writes it into
docs/index.html, between the two PAGE DATA markers, as one block of JSON.
Nothing else in the page is touched: its text, style and code are written by
hand.

The views, each with the title of its figure in the static report:
- hour_of_day (Figure 1), week (Figure 2), overdue (Figure 3), november
  (Figure 5) and correlation (Figure 6): the summaries of output/tables, with
  the decimals they have there.
- shift (Figure 4): the projected shift of all 8,760 hours, not rounded and none
  left out, and whether each had a cancellation or diversion. Their passenger
  gaps are the actual gaps of model1, in the same order, so they are stored
  once. Also the two lines of band medians.
- model1 (Figures 7 and 8): the actual and the predicted passenger gap of all
  8,760 hours, not rounded and none left out. The error of Figure 8 is the
  first minus the second.
- model2 (Figure 9): the hours in each step of 0.05 in predicted probability,
  and the probability of every hour for the ticks. Hours with the same
  probability and the same outcome are stored once, with their number.
- explorer (only in the page): for each month, day of the week and hour of the
  day, the hours, the sum of the passenger gap, the hours short of schedule and
  the hours with a cancellation or diversion.
What is summarized is also recorded in documentation/wrangling_log.md.

Before writing, the script compares every view with the files in output/tables
and stops if one number differs. It also stops if the page lacks a colour of
output/figures/figure_colours.css, or would load anything from the internet.
"""

import csv
import importlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))  # scripts/
import figure_style as fs  # noqa: E402  short labels and colours

m7 = importlib.import_module("07_models")   # the two models and their figures' titles
f6, ex = m7.f6, m7.ex                       # 06_figures.py: summaries and titles; 05_explore.py: labels and checks

ROOT, DATA, OUT = ex.ROOT, ex.DATA, ex.OUT
PAGE = ROOT / "docs" / "index.html"
START = "<!-- PAGE DATA START: written by scripts/08_page_data.py from data/processed; do not edit by hand -->"
END = "<!-- PAGE DATA END -->"

MIDDLE = ((-500, 800), (-1000, 1000))   # Figure 4, "Dense middle": projected shift, then passenger gap
SURGES = ("9", "10")                    # Figure 4: the two bands with the largest projected surges
STEP = 0.05                             # Figure 9: the width of a bar
GROUPS = {"none": 0, "any": 1}          # hours without and with a cancellation or diversion


def r2(values):
    """Rounded to 2 decimals, as in output/tables."""
    return [round(float(v), 2) + 0.0 for v in values]


def ints(values):
    return [int(v) for v in values]


# ---------------------------------------------------------------------------
# One function per view
# ---------------------------------------------------------------------------
def hour_of_day(H):
    S = f6.hour_summary(H)
    return {"title": f6.TITLE["q03_gap_by_hour_of_day"], "hour": ints(S.index), "hours": ints(S["hours"]),
            "mean": r2(S["mean"])}


def week(H):
    W = f6.week_summary(H)
    day, hour = zip(*W.index)
    return {"title": f6.TITLE["q05_week_168"], "day": ints(day), "hour": ints(hour), "hours": ints(W["hours"]),
            "median": r2(W["median"]), "p10": r2(W["p10"])}


def overdue(H):
    O = f6.overdue_summary(H)
    return {"title": f6.TITLE["q08_cxl_by_overdue"], "flights": list(O.index), "hours": ints(O["hours"]),
            "affected": ints(O["cxl"])}


def shift(H):
    inside = f6.shift_inside(H)
    (x0, x1), (y0, y1) = MIDDLE
    middle = H["projected_shift"].between(x0, x1) & H["pax_gap"].between(y0, y1)
    counts = {}
    for name, k in GROUPS.items():
        mine = H["any_cxl_div"] == k
        counts[name] = {"hours": int(mine.sum()), "outside": int((mine & ~inside).sum()),
                        "middle": int((mine & middle).sum()), "shift_zero": int((mine & (H["projected_shift"] == 0)).sum())}
    every = f6.shift_summary(H).drop(index=f6.Q9_ZERO_BAND)
    # The same bands of all hours, but only their hours without a cancellation or diversion
    band = pd.Series(ex.make_bands(H["projected_shift"], f6.Q9_ZERO_BAND), index=H.index)
    calm = H[H["any_cxl_div"] == 0]
    g = calm.groupby(band[calm.index], observed=True)
    without = pd.DataFrame({"hours": g.size(), "shift": g["projected_shift"].median(), "gap": g["pax_gap"].median()})
    without.index = without.index.astype(str)
    without = without.drop(index=f6.Q9_ZERO_BAND)
    # The line under the chart when the cancellation hours are off: true in all 10 bands, and the two percentages
    ex.expect("Figure 4, cancellation hours off: the typical gap is below the projection in all 10 bands",
              int((without["gap"] < without["shift"]).sum()), 10)
    return {"title": f6.TITLE["q09_gap_by_shift"], "limits": [list(v) for v in f6.Q9_LIMITS],
            "middle": [list(v) for v in MIDDLE], "counts": counts,
            "bands": {"hours": ints(every["hours"]), "shift": r2(every["shift"]), "gap": r2(every["gap"])},
            "bands_without": {"hours": ints(without["hours"]), "shift": r2(without["shift"]), "gap": r2(without["gap"])},
            "surge_share_without": [round(float(100 * without.loc[b, "gap"] / without.loc[b, "shift"]), 1) for b in SURGES],
            "shift": [float(v) for v in H["projected_shift"]], "affected": ints(H["any_cxl_div"])}


def november(H):
    D = f6.nov_summary(H)
    return {"title": f6.TITLE["q10_nov_daily"], "date": ints(D.index), "cut_day": ints(D["cut"]), "hours": ints(D["hours"]),
            "affected": ints(D["cxl"]), "year": {"hours": len(H), "affected": int(H["any_cxl_div"].sum())}}


def correlation(H):
    V = ex.CORR_VARS
    C = H[V].corr()
    return {"title": f6.TITLE["correlation_heatmap"], "hours": len(H),
            "short": [fs.SHORT_LABEL[v] for v in V], "label": [ex.LABEL[v] for v in V],
            "known_after": [int(v in fs.KNOWN_AFTER) for v in V],
            "r": [[round(float(C.loc[a, b]), 4) + 0.0 for b in V] for a in V]}


def model1(H):
    fit, U, _, _ = m7.fit_model1(H)
    actual, predicted = U[m7.M1_TARGET], fit.fittedvalues
    error = actual - predicted
    high = error[predicted > 1000]
    return {"title_7": m7.M1_TITLE, "title_8": m7.M1_ERRORS_TITLE,
            "root_mean_squared_error": {"model": r2([m7.rmse(error)])[0], "timetable": r2([m7.rmse(actual)])[0]},
            "predicted_above_1000": {"hours": len(high), "mean_error": r2([high.mean()])[0]},
            "actual": [float(v) for v in actual], "predicted": [float(v) for v in predicted]}


def model2(H):
    fit, U, _, _ = m7.fit_model2(H)
    y, p = U[m7.M2_TARGET], fit.fittedvalues
    p = p.where(p.abs() >= m7.TINY, 0.0)     # exactly 0, as in the figure and the tables
    first = int(np.floor(round(p.min() / STEP, 6)))
    last = int(np.ceil(round(p.max() / STEP, 6)))
    edges = np.arange(first, last + 1) * STEP
    out = {"title": m7.M2_TITLE, "cutoff": m7.CUTOFF, "step": STEP, "first_edge": round(first * STEP, 2), "bars": {},
           "ticks": {}, "average": {}}
    for name, k in GROUPS.items():
        mine = y == k
        out["bars"][name] = ints(np.histogram(p[mine], bins=edges)[0])
        # Hours with the same hour of day, overdue flights and scheduled flights have the same probability
        g = p[mine].groupby([U.loc[mine, v] for v in ("hour_of_day", *m7.M2_NUMERIC)])
        if float((g.max() - g.min()).max()) > 1e-12:
            ex.PROBLEMS.append("model 2: hours with the same inputs have different probabilities")
        T = pd.DataFrame({"p": g.first(), "n": g.size()}).sort_values(["p", "n"], kind="stable")
        out["ticks"][name] = {"probability": [float(v) for v in T["p"]], "hours": ints(T["n"])}
        out["average"][name] = round(float(p[mine].mean()), 4)
    return out


def explorer(H):
    g = H.groupby(["month", "day_of_week", "hour_of_day"])
    T = pd.DataFrame({"hours": g.size(), "gap": g["pax_gap"].sum(), "affected": g["any_cxl_div"].sum()})
    T["short"] = H["pax_gap"].lt(0).groupby([H["month"], H["day_of_week"], H["hour_of_day"]]).sum()
    full = pd.MultiIndex.from_product([range(1, 13), range(1, 8), range(24)])
    ex.expect("explorer: every month, day and hour of the day has hours", list(T.index) == list(full), True)
    return {"order": "month 1 to 12, then day 1 (Monday) to 7, then hour of the day 0 to 23",
            "hours": ints(T["hours"]), "gap_sum": [float(v) for v in T["gap"]], "short": ints(T["short"]),
            "affected": ints(T["affected"])}


VIEWS = {  # name: (function, what one record is, how many records a view holds)
    "hour_of_day": (hour_of_day, "hours of the day", lambda v: len(v["hour"])),
    "week": (week, "slots of the week", lambda v: len(v["day"])),
    "overdue": (overdue, "groups of hours", lambda v: len(v["flights"])),
    "shift": (shift, "hours, and 20 band medians", lambda v: len(v["shift"])),
    "november": (november, "dates", lambda v: len(v["date"])),
    "correlation": (correlation, "correlations", lambda v: sum(len(row) for row in v["r"])),
    "model1": (model1, "hours, for two figures", lambda v: len(v["actual"])),
    "model2": (model2, "probabilities, for 8,760 ticks", lambda v: sum(len(t["hours"]) for t in v["ticks"].values())),
    "explorer": (explorer, "month, day and hour groups", lambda v: len(v["hours"])),
}
FIGURE = {"hour_of_day": "Figure 1", "week": "Figure 2", "overdue": "Figure 3", "shift": "Figure 4", "november": "Figure 5",
          "correlation": "Figure 6", "model1": "Figures 7, 8", "model2": "Figure 9", "explorer": "Explorer"}


# ---------------------------------------------------------------------------
# Checks against output/tables
# ---------------------------------------------------------------------------
def table(name):
    """The rows of a file in output/tables, without its header, as text."""
    with open(OUT / f"{name}.csv", encoding="utf-8", newline="") as f:
        return list(csv.reader(f))[1:]


def column(rows, i, kind=float):
    return [kind(r[i]) for r in rows]


def measure(name, label):
    """The value of one row of a model's fit table."""
    return float(next(r[1] for r in table(name) if r[0].startswith(label)))


def compare(V):
    """Every view against output/tables. Returns one total or average per view, page and table side by side."""
    expect, side = ex.expect, []

    q3, v = table("q03_by_hour_of_day"), V["hour_of_day"]
    expect("Figure 1: 24 hours and means, as in q03", (v["hour"], v["hours"], v["mean"]) ==
           (column(q3, 0, int), column(q3, 1, int), column(q3, 2)), True)
    side.append(("hour_of_day", "Mean gap at midnight", v["mean"][0], q3[0][2], "q03_by_hour_of_day.csv"))

    q5, v = table("q05_week_168"), V["week"]
    expect("Figure 2: 168 slots, medians and 10th percentiles, as in q05",
           (v["day"], v["hour"], v["hours"], v["median"], v["p10"]) ==
           (column(q5, 0, int), column(q5, 2, int), column(q5, 3, int), column(q5, 4), column(q5, 5)), True)
    i = (1 - 1) * 24 + 23
    side.append(("week", "Median gap, Monday 11 p.m.", v["median"][i], q5[i][4], "q05_week_168.csv"))

    q8, v = table("q08_by_overdue"), V["overdue"]
    expect("Figure 3: 9 groups and their hours, as in q08", (v["flights"], v["hours"], v["affected"]) ==
           (column(q8, 0, str), column(q8, 1, int), column(q8, 5, int)), True)
    side.append(("overdue", "Hours affected, all groups", sum(v["affected"]), table("q06_cxl_overall")[0][1], "q06_cxl_overall.csv"))

    v = V["shift"]
    for key, name in (("bands", "q09_by_shift_band"), ("bands_without", "q09_by_shift_band_without_cxl")):
        q9, b = table(name)[1:], v[key]
        expect(f"Figure 4: 10 bands, as in {name}", (b["hours"], b["shift"], b["gap"]) ==
               (column(q9, 4, int), column(q9, 3), column(q9, 5)), True)
        if key == "bands_without":
            expect("Figure 4: the two surge percentages, worked out from the table",
                   [round(100 * float(r[5]) / float(r[3]), 1) for r in q9[8:]], v["surge_share_without"])
    # The points the page draws: this view's shifts with the actual gaps stored for Figures 7 and 8
    P = pd.DataFrame({"projected_shift": v["shift"], "pax_gap": V["model1"]["actual"], "any_cxl_div": v["affected"]})
    held = {k: int((P["any_cxl_div"] == i).sum()) for k, i in GROUPS.items()}
    q6 = {r[0]: int(r[1]) for r in table("q06_gap_by_cxl")}
    expect("Figure 4: points without and with a cancellation or diversion, as in q06", held, {"none": q6["0"], "any": q6["1"]})
    outside = {k: int((~f6.shift_inside(P) & (P["any_cxl_div"] == i)).sum()) for k, i in GROUPS.items()}
    expect("Figure 4: points outside the axes, by group and in all, as the figure's note says", (outside, sum(outside.values())),
           ({k: c["outside"] for k, c in v["counts"].items()}, f6.Q9_OUTSIDE))
    again = f6.shift_summary(P).drop(index=f6.Q9_ZERO_BAND)
    expect("Figure 4: the 10 band medians, worked out again from the page's points",
           (r2(again["shift"]), r2(again["gap"])) == (v["bands"]["shift"], v["bands"]["gap"]), True)
    side.append(("shift", "Hours without a cancellation or diversion", held["none"], q6["0"], "q06_gap_by_cxl.csv"))

    q10, v = table("q10_nov_daily"), V["november"]
    expect("Figure 5: 30 dates, as in q10", ([f"2025-11-{d:02d}" for d in v["date"]], ["yes" if c else "no" for c in v["cut_day"]],
           v["hours"], v["affected"]) == (column(q10, 0, str), column(q10, 1, str), column(q10, 2, int), column(q10, 3, int)), True)
    cut = sum(a for a, c in zip(v["affected"], v["cut_day"]) if c)
    side.append(("november", "Hours affected, 7 to 16 November", cut, table("q10_nov_groups")[0][2], "q10_nov_groups.csv"))

    c, v = table("correlation_matrix"), V["correlation"]
    expect("Figure 6: 100 correlations, as in correlation_matrix", v["r"] == [[float(x) for x in r[2:12]] for r in c], True)
    side.append(("correlation", "Passenger gap and projected shift", v["r"][0][6], c[0][8], "correlation_matrix.csv"))

    v = V["model1"]
    a, p = np.array(v["actual"]), np.array(v["predicted"])
    miss = round(float(np.median(np.abs(a - p))), 2)
    expect("Figures 7 and 8: median miss of the model and of the timetable, from the page's points", (miss, round(float(np.median(np.abs(a))), 2)),
           (measure("model1_fit", "Median miss in either direction, Model 1"), measure("model1_fit", "Median miss in either direction, timetable")))
    expect("Figures 7 and 8: root mean squared errors, from the page's points",
           (round(m7.rmse(a - p), 2), round(m7.rmse(a), 2)),
           (measure("model1_fit", "Root mean squared error, Model 1"), measure("model1_fit", "Root mean squared error, timetable")))
    tenths = m7.errors_by_tenth(pd.Series(p), pd.Series(a - p))
    expect("Figure 8: errors by tenth, from the page's points, as in model1_errors_by_tenth",
           [[float(x) for x in row] for row in tenths.to_numpy()] == [[float(x) for x in r] for r in table("model1_errors_by_tenth")], True)
    side.append(("model1", "Median miss of Model 1", miss, measure("model1_fit", "Median miss in either direction, Model 1"), "model1_fit.csv"))

    v, box = V["model2"], {r[0]: r for r in table("model2_two_by_two")}
    hours = {k: sum(v["bars"][k]) for k in GROUPS}
    expect("Figure 9: hours in the bars and in the ticks", (hours, {k: sum(t["hours"]) for k, t in v["ticks"].items()}),
           ({"none": int(box["Total"][2]), "any": int(box["Total"][1])},) * 2)
    called = {k: sum(n for q, n in zip(t["probability"], t["hours"]) if q >= v["cutoff"]) for k, t in v["ticks"].items()}
    expect("Figure 9: hours at or above the cutoff, as in model2_two_by_two", (called["any"], called["none"]),
           (int(box["Yes (0.5 or more)"][1]), int(box["Yes (0.5 or more)"][2])))
    every = [(q, n) for t in v["ticks"].values() for q, n in zip(t["probability"], t["hours"])]
    expect("Figure 9: predictions below 0 and above 1, as in model2_fit",
           (sum(n for q, n in every if q < 0), sum(n for q, n in every if q > 1)),
           (int(measure("model2_fit", "Predictions below 0")), int(measure("model2_fit", "Predictions above 1"))))
    mean = {k: round(sum(q * n for q, n in zip(t["probability"], t["hours"])) / hours[k], 4) for k, t in v["ticks"].items()}
    expect("Figure 9: average probability in each group, from the ticks, as in model2_fit", (mean["any"], mean["none"]),
           (measure("model2_fit", "Average predicted probability, actual yes"), measure("model2_fit", "Average predicted probability, actual no")))
    side.append(("model2", "Average probability, hours affected", mean["any"],
                 measure("model2_fit", "Average predicted probability, actual yes"), "model2_fit.csv"))

    v = {k: np.array(x).reshape(12, 7, 24) for k, x in V["explorer"].items() if k != "order"}
    for axis, name, rows in ((0, "month", table("q04_by_month")), (1, "weekday", table("q04_by_weekday")), (2, "hour of day", None)):
        other = tuple(i for i in range(3) if i != axis)
        n, total, short = (v[k].sum(axis=other) for k in ("hours", "gap_sum", "short"))
        at = (1, 2, 6) if rows is None else (2, 3, 7)     # q03 has no column with a name
        rows = q3 if rows is None else rows
        expect(f"explorer: hours, mean gap and hours short by {name}, as in output/tables",
               (n.tolist(), r2(total / n), short.tolist()) == (column(rows, at[0], int), column(rows, at[1]), column(rows, at[2], int)), True)
    for axis, name in ((0, "month"), (1, "weekday"), (2, "hour_of_day")):
        other = tuple(i for i in range(3) if i != axis)
        rows = table(f"q06_cxl_by_{name}")
        expect(f"explorer: hours with a cancellation or diversion by {name}, as in q06",
               v["affected"].sum(axis=other).tolist(), column(rows, 2 if name == "hour_of_day" else 3, int))
    side.append(("explorer", "Mean gap, all hours", r2([v["gap_sum"].sum() / v["hours"].sum()])[0], table("q01_gap_summary")[0][1],
                 "q01_gap_summary.csv"))
    return side


# ---------------------------------------------------------------------------
# The page
# ---------------------------------------------------------------------------
def block(V):
    """The data as JSON, one view per line, in a script element a browser stores but does not run."""
    lines = [f'"{name}": ' + json.dumps(v, ensure_ascii=False, separators=(",", ":"), allow_nan=False) for name, v in V.items()]
    text = "{\n" + ",\n".join(lines) + "\n}"
    if "<" in text:
        sys.exit("STOPPED: the data holds a '<', which could end the block early.")
    return f'{START}\n<script type="application/json" id="page-data">\n{text}\n</script>\n{END}'


def loads_from_outside(page):
    """Anything the browser would fetch by itself: links the reader has to click do not count."""
    page = page.split(START)[0] + page.split(END)[-1]
    tags = re.findall(r"<(?:script|img|iframe|source|video|audio|embed|object|track|input|image|use)\b[^>]*?\b(?:src|srcset|data|poster|href)\s*=\s*"
                      r"[\"']?(?!data:|#)([^\"'\s>]+)", page, flags=re.I)
    links = [a for a in re.findall(r"<link\b[^>]*?\bhref\s*=\s*[\"']?([^\"'\s>]+)", page, flags=re.I) if not a.startswith("data:")]
    css = re.findall(r"url\(\s*[\"']?(?!data:|#)([^\"')]+)", page) + re.findall(r"@import\s+[^;]+", page)
    code = re.findall(r"\b(?:fetch|XMLHttpRequest|WebSocket|EventSource|importScripts|sendBeacon)\b", page)
    return tags + links + css + code


def main():
    print(f"Reading {DATA.relative_to(ROOT)}")
    H = pd.read_csv(DATA, float_precision="round_trip")
    ex.expect("rows", len(H), 8760)
    page = PAGE.read_text(encoding="utf-8")
    ex.expect("markers in the page (start, end)", (page.count(START), page.count(END)), (1, 1))
    ex.expect("addresses the page would load from the internet", loads_from_outside(page), [])
    colours = re.findall(r"--[a-z0-9-]+: [^;]+;", (fs.FIGURES / "figure_colours.css").read_text(encoding="utf-8"))
    ex.expect(f"colours and fonts of figure_colours.css ({len(colours)}) missing from the page",
              [c for c in colours if c not in page], [])

    V = {name: build(H) for name, (build, _, _) in VIEWS.items()}
    compare(V)
    m7.stop_on_problems()

    head, rest = page.split(START)
    page = head + block(V) + rest.split(END)[1]
    PAGE.write_text(page, encoding="utf-8")

    # Read it back from the page, so what is reported below is what a reader's browser gets
    saved = PAGE.read_text(encoding="utf-8")
    inside = saved.split(START)[1].split(END)[0]
    W = json.loads(re.search(r'<script type="application/json" id="page-data">(.*)</script>', inside, flags=re.S).group(1))
    if W != json.loads(json.dumps(V)):
        sys.exit("STOPPED: the data read back from the page is not what was written.")

    print("\nThe data in the page, by view:")
    rows = [{"View": FIGURE[k], "Records": f"{count(W[k]):,}", "One record is": what,
             "Size (KB)": f"{len(json.dumps(W[k], ensure_ascii=False, separators=(',', ':')).encode()) / 1000:,.1f}"}
            for k, (_, what, count) in VIEWS.items()]
    print(pd.DataFrame(rows).to_string(index=False))
    print("\nOne number per view: from the page's data, and in output/tables:")
    print(pd.DataFrame([{"View": FIGURE[k], "Number": what, "Page": f"{float(a):,g}" if float(a) == int(a) else f"{a}", "Table": f"{float(b):,g}" if float(b) == int(float(b)) else f"{float(b)}", "Same": "yes" if float(a) == float(b) else "NO",
                         "File": file} for k, what, a, b, file in compare(W)]).to_string(index=False))
    m7.stop_on_problems()
    print(f"\nData block: {len(inside.encode()) / 1000:,.1f} KB. The whole page: {PAGE.stat().st_size / 1000:,.1f} KB.")
    print(f"Saved in {PAGE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
