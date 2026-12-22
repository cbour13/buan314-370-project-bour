"""07_models.py: the project's models, as planned in documentation/model_plan.md.

Run from anywhere:   python3 scripts/07_models.py

Reads data/processed/las_hourly_2025.csv, and the row of any_cxl_div in
documentation/codebook.md to confirm its coding. Fits ordinary linear
regressions on all rows: nothing is split off, transformed, or chosen
automatically.

Model 1. Target: pax_gap. Predictors: projected_shift, scheduled_flights,
overdue_at_decision and hour_of_day (24 categories; noon is the comparison
hour, so each other hour's estimate is its difference from noon).

Model 2. Target: any_cxl_div (1 = at least one flight scheduled in the hour
cancelled or diverted, 0 = none). Predictors: overdue_at_decision,
scheduled_flights and hour_of_day, noon again the comparison hour. It is a
linear probability model: an ordinary linear regression of a 0/1 target, so
its predictions are read as probabilities. They are kept as they come out,
below 0 or above 1 included. A prediction of 0.5 or more is called a yes.

Writes to output/tables/, for Model 1:
- model1_estimates.csv: every estimate with its ordinary standard error,
  t value, p value and 95% interval. These treat the hours as independent of
  each other with the same spread, which this script does not check.
- model1_fit.csv: rows used and left out, R-squared, and the root mean
  squared error of the model and of the timetable (a gap of 0 every hour).
  Both errors are taken over the same rows the model was fitted on.
- model1_equation.txt: the fitted equation in plain labels.
- model1_errors_by_tenth.csv: the errors in ten groups of hours, from the
  lowest to the highest predicted value.
and for Model 2: model2_estimates.csv and model2_equation.txt as above;
model2_fit.csv, which adds the predicted probabilities' range, the number
below 0 and above 1, their average against the share of yes hours, and the
share classified correctly; and model2_two_by_two.csv, predicted against
actual. From both models: model_cases.csv, the predictions for the
dispatcher's three cases, with how many hours come close to each; and
model_hour_breakdown.csv, which splits the difference between an hour's plain
average and noon's into the part each predictor accounts for and the hour's
own estimate. That split is exact arithmetic on the fitted equation: with a
column for each hour, the errors average 0 within every hour.
Writes to output/figures/, as PNG and PDF, 6.5 inches wide:
- model1_predicted_vs_actual: predicted against actual, with a 45-degree line.
- model1_errors_vs_predicted: prediction errors against predicted values.
- model2_predicted_probability: the predicted probabilities of the actual yes
  hours and of the actual no hours.
"""

import importlib
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, str(Path(__file__).resolve().parent))  # scripts/
import figure_style as fs  # noqa: E402  the project's figure style and short labels
import matplotlib.pyplot as plt  # noqa: E402  (after figure_style, which selects the file-only backend)
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import FuncFormatter, MultipleLocator  # noqa: E402
from matplotlib.transforms import blended_transform_factory  # noqa: E402

f6 = importlib.import_module("06_figures")  # clock_word() and the source line
ex = f6.ex                                  # 05_explore.py: paths, codebook labels and checks

ROOT, DATA, OUT, FIG = ex.ROOT, ex.DATA, ex.OUT, fs.FIGURES
CODEBOOK = ROOT / "documentation" / "codebook.md"
NOON = 12  # the comparison hour of hour_of_day
M1_TARGET = "pax_gap"
M1_NUMERIC = ["projected_shift", "scheduled_flights", "overdue_at_decision"]
# Titles in the analyst's words; the script checks the numbers and claims in them before saving.
M1_TITLE = "In a typical hour Model 1 misses by 244 passengers, against 331 for the timetable"
M1_ERRORS_TITLE = ("Model 1's errors average close to zero in every tenth of its predictions, but single hours "
                   "still miss by several hundred passengers either way")
M2_TITLE = ("Model 2 gives hours with a cancellation or diversion a higher probability, but rarely reaches the "
            "0.5 needed to call one")
M2_TARGET = "any_cxl_div"
M2_NUMERIC = ["overdue_at_decision", "scheduled_flights"]
CUTOFF = 0.5  # a predicted probability of this or more is called a yes
# A prediction this close to 0 is counted as exactly 0. For every 4 a.m. hour the starting value and the
# hour's amount cancel out, and the computer's arithmetic leaves about 0.000000000000002 below 0.
TINY = 1e-9
# Three cases a dispatcher would ask about: name, hour of day, scheduled flights, overdue flights,
# projected shift.
CASES = [("Case 1: a calm weekday lunchtime", 12, 28, 0, 0),
         ("Case 2: a bad evening", 21, 34, 4, 650),
         ("Case 3: just after midnight following a night of delays", 0, 8, 0, 750)]
# An hour is close to a case when it is within all three of these of the case's values. A combination
# with fewer close hours than ex.SMALL (30, the project's cutoff for small groups) is flagged as rare.
CLOSE = {"scheduled_flights": 5, "overdue_at_decision": 1, "projected_shift": 100}
# Hours whose difference from noon is broken down, for each model.
BREAKDOWN = {1: [0, 6, 23], 2: [20, 21, 22, 23]}
CODING = ("0, 1 (1 = yes)",  # what the codebook's row for any_cxl_div has to say
          "1 if any flight scheduled in the hour has Cancelled = 1 or Diverted = 1")


def missing_rows(H, cols):
    """How many rows have a blank in any of the columns, and how many blanks each column has."""
    return int(H[cols].isna().any(axis=1).sum()), {c: int(H[c].isna().sum()) for c in cols}


def design(H, numeric):
    """The model's columns: a constant, the numeric predictors as they are, and one 0/1 column for each
    hour of the day except noon."""
    X = pd.DataFrame({"const": 1.0}, index=H.index)
    for v in numeric:
        X[v] = H[v].astype(float)
    for h in range(24):
        if h != NOON:
            X[f"hour_{h}"] = (H["hour_of_day"] == h).astype(float)
    return X


def term_label(term, k):
    """Plain label of a term, in a model with k numeric predictors."""
    if term == "const":
        return f"Starting value (noon, with the {({2: 'two', 3: 'three'})[k]} numeric predictors at 0)"
    if term.startswith("hour_"):
        return f"Hour of day: {f6.clock_word(int(term[5:]))}"
    return fs.short_label(term)


def p_text(p):
    return "<0.0001" if p < 0.0001 else f"{p:.4f}"


def estimates_table(fit, H, numeric, dp=4):
    """One row per term, in the order of the equation; noon is listed with an estimate of 0."""
    ci = fit.conf_int(alpha=0.05)
    rows = []
    for t in ["const"] + numeric + [f"hour_{h}" for h in range(24)]:
        hour = int(t[5:]) if t.startswith("hour_") else None
        row = {"Term": term_label(t, len(numeric)), "Variable": "hour_of_day" if hour is not None else "" if t == "const" else t,
               "Rows behind it (n)": len(H) if hour is None else int((H["hour_of_day"] == hour).sum())}
        if hour == NOON:
            row.update({"Term": row["Term"] + " (comparison hour)", "Estimate": 0.0})
        else:
            row.update({"Estimate": round(fit.params[t], dp), "Standard error": round(fit.bse[t], dp),
                        "t value": round(fit.tvalues[t], 2), "p value": p_text(fit.pvalues[t]),
                        "95% interval, low": round(ci.loc[t, 0], dp),
                        "95% interval, high": round(ci.loc[t, 1], dp)})
        rows.append(row)
    return pd.DataFrame(rows)


def signed(x, fmt):
    return ("\u2212 " if x < 0 else "+ ") + format(abs(x), fmt)


def equation(fit, numeric, left, slope=".4f", amount_fmt=",.2f"):
    """The fitted equation in plain labels. `left` names what it predicts; the formats set the decimals."""
    b = fit.params
    first = fs.minus(b["const"], amount_fmt) if b["const"] >= 0 else "\u2212 " + format(-b["const"], amount_fmt)
    lines = [f"{left} =", f"      {first}"]
    for v in numeric:
        lines.append(f"    {signed(b[v], slope)} \u00d7 {fs.short_label(v)}")
    lines += ["    + the amount for the hour of day:", ""]
    for h in range(24):
        amount = "0 (comparison hour)" if h == NOON else signed(b[f"hour_{h}"], amount_fmt)
        lines.append(f"        {f6.clock_word(h):<10}{amount}")
    return "\n".join(lines) + "\n"


def rmse(errors):
    """Root mean squared error: the square root of the average squared error over the rows."""
    return math.sqrt(float(np.mean(np.square(errors))))


def scatter(x, y, name, title, line, line_label, xlabel, ylabel, n, height, equal=False, more=""):
    """One point per hour, every point shown, with one reference line drawn over them."""
    fs.apply("report")
    lab = fs.SIZE["report"].label
    w, h = fs.REPORT_WIDTH, height
    fig = plt.figure(figsize=(w, h))
    top = fs.title(fig, title)
    bottom = fs.note(fig, f"{f6.SOURCE} {n:,} hours, the same hours the model was fitted on.{more}")
    pad = 0.1 / h
    ref = dict(color=fs.TEXT, linewidth=1.0, linestyle=(0, (4, 2)))
    handles = [Line2D([], [], linestyle="none", marker="o", markersize=5, markeredgewidth=0,
                      color=fs.TEXT_SECONDARY, label="One hour"), Line2D([], [], label=line_label, **ref)]
    leg = fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(fs.MARGIN / w, top - pad), ncol=2,
                     borderaxespad=0, borderpad=0, handlelength=2.2, handletextpad=0.5, columnspacing=1.4)
    ylab = fig.text(fs.MARGIN / w, fs.edges(fig, leg)[0] - pad, ylabel, ha="left", va="top", fontsize=lab)
    ax_top = fs.edges(fig, ylab)[0] - 0.1 / h
    ax_bottom = bottom + 0.62 / h
    left, right = fs.MARGIN + 0.5, w - fs.MARGIN
    ax = fig.add_axes([left / w, ax_bottom, (right - left) / w, ax_top - ax_bottom])

    # Smaller points than in Q9: at its size the middle of these two clouds merged into solid grey
    ax.scatter(x, y, s=1.5, color=fs.TEXT_SECONDARY, alpha=0.4, linewidths=0, zorder=2, clip_on=False)
    mx, my = 0.02 * (x.max() - x.min()), 0.03 * (y.max() - y.min())
    xlim = (x.min() - mx, x.max() + mx)
    if equal:  # one passenger is as long across as up, so the line is at a true 45 degrees
        per_inch = (xlim[1] - xlim[0]) / (right - left)
        span = per_inch * (ax_top - ax_bottom) * h
        mid = (y.min() + y.max()) / 2
        ylim = (mid - span / 2, mid + span / 2)
        if ylim[0] > y.min() - my / 2 or ylim[1] < y.max() + my / 2:
            sys.exit(f"STOPPED: {name} is not tall enough to show every point.")
    else:
        ylim = (y.min() - my, y.max() + my)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    lx = np.array(xlim)
    if line == "diagonal":
        lx = np.array([max(xlim[0], ylim[0]), min(xlim[1], ylim[1])])
    ax.plot(lx, lx if line == "diagonal" else [0, 0], zorder=3, **ref)
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_locator(MultipleLocator(1000))
        axis.set_major_formatter(FuncFormatter(lambda v, _: fs.minus(v, ",.0f")))
    ax.spines["left"].set_visible(False)
    ax.set_xlabel(xlabel, labelpad=6)
    fs.save(fig, FIG / name)
    return fig


def fit_ols(H, target, numeric):
    """An ordinary linear regression of the target on the numeric predictors and hour_of_day. Returns the
    fit, the rows used, and what was left out."""
    cols = [target] + numeric + ["hour_of_day"]
    n_missing, blanks = missing_rows(H, cols)
    U = H.dropna(subset=cols)
    fit = sm.OLS(U[target].astype(float), design(U, numeric)).fit()
    return fit, U, n_missing, blanks


def fit_model1(H):
    return fit_ols(H, M1_TARGET, M1_NUMERIC)


def fit_model2(H):
    return fit_ols(H, M2_TARGET, M2_NUMERIC)


def errors_by_tenth(pred, err):
    """The errors in ten groups of hours, lowest to highest prediction. Hours with the same prediction
    stay in the same group, so the groups are not all exactly a tenth."""
    q = pd.qcut(pred, 10, labels=range(1, 11))
    P, E = pred.groupby(q, observed=True), err.groupby(q, observed=True)
    return pd.DataFrame({
        "Tenth of the predicted value (1 = lowest)": [int(i) for i in P.min().index],
        "Lowest predicted gap": P.min().round(2).to_numpy(), "Highest predicted gap": P.max().round(2).to_numpy(),
        "Hours (n)": E.size().to_numpy(), "Mean error (actual minus predicted)": E.mean().round(2).to_numpy(),
        "10th percentile of the error": E.quantile(0.10).round(2).to_numpy(),
        "90th percentile of the error": E.quantile(0.90).round(2).to_numpy()})


def confirm_coding(H):
    """The 0/1 target: only the values 0 and 1, coded in the codebook as Model 2 needs."""
    row = [line for line in CODEBOOK.read_text(encoding="utf-8").splitlines() if line.startswith(f"| {M2_TARGET} |")]
    ex.expect("codebook rows for any_cxl_div", len(row), 1)
    for text in CODING:
        ex.expect(f"codebook codes any_cxl_div as: {text}", bool(row) and text in row[0], True)
    ex.expect("values of any_cxl_div and their hours",
              {int(k): int(v) for k, v in H[M2_TARGET].value_counts().sort_index().items()}, {0: 7647, 1: 1113})


def probability_figure(y, prob, name, title, more=""):
    """Two panels on the same scales: the predicted probabilities of the actual yes hours and of the actual
    no hours, as the share of each group's hours in steps of 0.05, with a tick for every hour under the bars
    (a bar for a few hours is too short to see). None is trimmed."""
    fs.apply("report")
    pt, lab = fs.SIZE["report"].text, fs.SIZE["report"].label
    cats = fs.CATEGORY[M2_TARGET]
    step = 0.05
    edges = np.arange(math.floor(round(prob.min() / step, 6)), math.ceil(round(prob.max() / step, 6)) + 1) * step
    w, h = fs.REPORT_WIDTH, 5.2
    fig = plt.figure(figsize=(w, h))
    top = fs.title(fig, title)
    bottom = fs.note(fig, f"Source: BTS on-time data, 2025. {len(y):,} hours, the same hours the model was "
                          "fitted on.\nEach bar covers a step of 0.05 in predicted probability. Each tick "
                          f"under the bars is one hour.{more}")
    pad = 0.1 / h
    ref = dict(color=fs.TEXT, linewidth=1.0, linestyle=(0, (4, 2)))
    ylab = fig.text(fs.MARGIN / w, top - pad, "Share of the hours in each group (%)", ha="left", va="top",
                    fontsize=lab)
    y1 = fs.edges(fig, ylab)[0] - 0.02 / h
    ticks = 0.16 / h                      # height of the row of ticks under each panel
    y0 = bottom + 0.62 / h + ticks
    head_room, gap = 0.30 / h, 0.12 / h + ticks  # room for each panel's heading, and between the panels
    ph = (y1 - y0 - 2 * head_room - gap) / 2
    left, right = fs.MARGIN + 0.35, w - fs.MARGIN
    at = prob.where(prob.abs() >= TINY, 0.0)  # which bar an hour that is exactly 0 falls in
    shares = {k: 100 * np.histogram(at[y == k], bins=edges)[0] / int((y == k).sum()) for k in (1, 0)}
    for k in (1, 0):
        if round(shares[k].sum(), 8) != 100:
            sys.exit("STOPPED: a predicted probability falls outside the bars.")
    ymax = 10 * math.ceil(max(v.max() for v in shares.values()) / 10)
    for i, k in enumerate((1, 0)):
        base = y0 + (1 - i) * (ph + head_room + gap)
        ax = fig.add_axes([left / w, base, (right - left) / w, ph])
        ax.bar(edges[:-1] + step / 2, shares[k], width=step * 0.86, color=cats[k].colour, zorder=2)
        ax.axvline(CUTOFF, zorder=3, **ref)
        ax.set_xlim(edges[0] - step / 2, edges[-1] + step / 2)
        ax.set_ylim(0, ymax)
        ax.yaxis.set_major_locator(MultipleLocator(10))
        ax.xaxis.set_major_locator(MultipleLocator(0.1))
        low = blended_transform_factory(ax.transData, ax.transAxes)
        ax.vlines(prob[y == k], -0.92 * ticks / ph, -0.2 * ticks / ph, transform=low, color=cats[k].colour,
                  linewidth=0.5, alpha=0.6, clip_on=False, zorder=2)
        ax.tick_params(axis="x", pad=3 + 72 * 0.16)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: fs.minus(round(v, 1) + 0.0, ".1f")))
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="x", labelbottom=i == 1)
        fig.text(left / w, base + ph + 0.08 / h, f"Actual {'yes' if k else 'no'} hours ({cats[k].label[0].lower() + cats[k].label[1:]}): "
                 f"{int((y == k).sum()):,}", ha="left", va="bottom", weight="bold", fontsize=pt)
        if i == 0:
            ax.annotate(f"Cutoff, {CUTOFF}", (CUTOFF, ymax), xytext=(4, -2), textcoords="offset points",
                        ha="left", va="top")
        else:
            ax.set_xlabel("Predicted probability of a cancellation or diversion", labelpad=6)
    fs.save(fig, FIG / name)
    return fig


def second_solution(fit, U, target, numeric, columns):
    """Checks on any fit: the size of the model, no repeated column, the estimates solved a second way,
    and R-squared by hand."""
    X, y = design(U, numeric), U[target].astype(float)
    err = y - fit.fittedvalues
    ex.expect(f"columns in the model (constant, {len(numeric)} numeric, 23 hours)", X.shape[1], columns)
    ex.expect("no column repeats the others", int(np.linalg.matrix_rank(X.to_numpy())), columns)
    second = np.linalg.lstsq(X.to_numpy(), y.to_numpy(), rcond=None)[0]
    ex.expect("estimates equal a second solution of the same least squares",
              bool(np.allclose(second, fit.params.to_numpy(), rtol=1e-6, atol=1e-6)), True)
    r2 = 1 - float((err ** 2).sum()) / float(((y - y.mean()) ** 2).sum())
    ex.expect("R-squared worked out by hand equals the fit's", round(r2, 10), round(float(fit.rsquared), 10))


def main():
    print(f"Reading {DATA.relative_to(ROOT)}")
    H = pd.read_csv(DATA, float_precision="round_trip")
    ex.expect("rows", len(H), 8760)
    confirm_coding(H)
    fit1 = model1(H)
    fit2 = model2(H)
    cases(H, fit1, fit2)
    hour_breakdown(H, fit1, fit2)


def stop_on_problems():
    if ex.PROBLEMS:
        sys.exit("STOPPED: " + "; ".join(ex.PROBLEMS) + ". Nothing more was saved.")


def model1(H):
    expect = ex.expect
    print("\nMODEL 1")
    fit, U, n_missing, blanks = fit_model1(H)
    y, pred = U[M1_TARGET], fit.fittedvalues
    err = y - pred
    expect("rows used plus rows left out", len(U) + n_missing, 8760)
    second_solution(fit, U, M1_TARGET, M1_NUMERIC, 27)
    typical = (float(err.abs().median()), float(y.abs().median()))
    planeload = float(U["est_sched_pax"].sum() / U["scheduled_flights"].sum())
    expect("title: median misses 244 and 331", (round(typical[0]), round(typical[1])), (244, 331))
    expect("note: root mean squared errors 456 and 603", (round(rmse(err)), round(rmse(y))), (456, 603))
    D = errors_by_tenth(pred, err)
    expect("title: mean error within 50 passengers of 0 in every tenth", bool((D.iloc[:, 4].abs() < 50).all()), True)
    expect("title: 1 hour in 10 misses by 300 or more each way in every tenth",
           bool((D.iloc[:, 5] <= -300).all() and (D.iloc[:, 6] >= 300).all()), True)
    high = err[pred > 1000]
    expect("note: 47 hours predicted above 1,000, on average 498 too low", (len(high), round(high.mean())), (47, 498))
    expect("hours in the ten error groups", int(D["Hours (n)"].sum()), len(U))
    stop_on_problems()

    T = estimates_table(fit, U, M1_NUMERIC)
    F = pd.DataFrame([
        ("Rows in the processed data", len(H), "hours"),
        ("Rows left out for missing values", n_missing, "hours"),
        *[(f"Missing values in {c}", k, "hours") for c, k in blanks.items()],
        ("Rows used", len(U), "hours"),
        ("Estimates (starting value, 3 numeric, 23 hours)", len(fit.params), "estimates"),
        ("R-squared", round(float(fit.rsquared), 4), "share of the variation, 0 to 1"),
        ("Root mean squared error, Model 1", round(rmse(err), 2), "estimated passengers"),
        ("Root mean squared error, timetable (gap of 0 every hour)", round(rmse(y), 2), "estimated passengers"),
        ("Median miss in either direction, Model 1", round(typical[0], 2), "estimated passengers"),
        ("Median miss in either direction, timetable (gap of 0 every hour)", round(typical[1], 2),
         "estimated passengers"),
        ("Average planeload (all scheduled passengers over all scheduled flights)", round(planeload, 1),
         "estimated passengers per scheduled flight"),
    ], columns=["Measure", "Value", "Unit"], dtype=object)  # object: counts stay whole numbers
    E = equation(fit, M1_NUMERIC, f"{fs.short_label(M1_TARGET)} (estimated passengers per hour)")

    T.to_csv(OUT / "model1_estimates.csv", index=False)
    F.to_csv(OUT / "model1_fit.csv", index=False)
    D.to_csv(OUT / "model1_errors_by_tenth.csv", index=False)
    (OUT / "model1_equation.txt").write_text(E, encoding="utf-8")
    print("\nModel 1 estimates:")
    print(T.drop(columns=["Variable"]).to_string(index=False))
    print("\nModel 1 fit:")
    print(F.to_string(index=False))
    print("\nModel 1 errors (actual minus predicted, estimated passengers) by tenths of the predicted value:")
    print(D.to_string(index=False))
    print("\nFitted equation:")
    print(E)

    scatter(y, pred, "model1_predicted_vs_actual", M1_TITLE, "diagonal",
            "Predicted equals actual (45-degree line)", "Actual passenger gap (estimated passengers per hour)",
            "Predicted passenger gap (estimated passengers per hour)", len(U), 5.2, equal=True,
            more="\nRoot mean squared error: 456 against 603.")
    scatter(pred, err, "model1_errors_vs_predicted", M1_ERRORS_TITLE,
            "zero", "No error", "Predicted passenger gap (estimated passengers per hour)",
            "Prediction error, actual minus predicted (estimated passengers)", len(U), 5.2,
            more=f"\nIn the {len(high)} hours predicted above 1,000 passengers, the model comes in "
                 f"{high.mean():.0f} too low on average.")
    print(f"Saved to {OUT.relative_to(ROOT)}/: model1_estimates.csv, model1_fit.csv, "
          "model1_errors_by_tenth.csv and model1_equation.txt")
    print(f"Saved to {FIG.relative_to(ROOT)}/: model1_predicted_vs_actual and model1_errors_vs_predicted "
          "(each .png and .pdf)")
    return fit


def model2(H):
    expect = ex.expect
    print("\nMODEL 2")
    fit, U, n_missing, blanks = fit_model2(H)
    y, prob = U[M2_TARGET], fit.fittedvalues
    expect("rows used plus rows left out", len(U) + n_missing, 8760)
    second_solution(fit, U, M2_TARGET, M2_NUMERIC, 26)
    expect("average predicted probability equals the share of yes hours", round(float(prob.mean()), 10),
           round(float(y.mean()), 10))
    call = (prob >= CUTOFF).astype(int)
    cells = {(c, a): int(((call == c) & (y == a)).sum()) for c in (1, 0) for a in (1, 0)}
    expect("hours in the two-by-two table", sum(cells.values()), len(U))
    stop_on_problems()

    n, below, above = len(U), int((prob < -TINY).sum()), int((prob > 1).sum())
    zero = int((prob.abs() < TINY).sum())
    right, no = cells[1, 1] + cells[0, 0], int((y == 0).sum())
    average = {k: float(prob[y == k].mean()) for k in (1, 0)}
    expect("title: a higher average probability in the actual yes hours", average[1] > average[0], True)
    expect("title: under 1 in 10 of the actual yes hours reach the cutoff", cells[1, 1] / int(y.sum()) < 0.10, True)
    stop_on_problems()

    def pct(k):
        return f"{100 * k / n:.2f}%"

    T = estimates_table(fit, U, M2_NUMERIC, dp=6)
    F = pd.DataFrame([
        ("Rows in the processed data", len(H), "", "hours"),
        ("Rows left out for missing values", n_missing, "", "hours"),
        *[(f"Missing values in {c}", k, "", "hours") for c, k in blanks.items()],
        ("Rows used", n, "", "hours"),
        ("Estimates (starting value, 2 numeric, 23 hours)", len(fit.params), "", "estimates"),
        ("R-squared", round(float(fit.rsquared), 4), "", "share of the variation, 0 to 1"),
        ("Smallest predicted probability", round(float(prob.min()), 4), "", "probability"),
        ("Largest predicted probability", round(float(prob.max()), 4), "", "probability"),
        ("Predictions below 0", below, pct(below), "hours"),
        ("Predictions above 1", above, pct(above), "hours"),
        ("Predictions below 0 or above 1", below + above, pct(below + above), "hours"),
        ("Predictions of exactly 0 (not counted as below 0)", zero, pct(zero), "hours"),
        ("Hours with a cancellation or diversion", int(y.sum()), pct(int(y.sum())), "hours"),
        ("Average predicted probability", round(float(prob.mean()), 6), f"{100 * prob.mean():.2f}%", "probability"),
        ("Average predicted probability, actual yes hours", round(average[1], 4), f"{100 * average[1]:.2f}%",
         "probability"),
        ("Average predicted probability, actual no hours", round(average[0], 4), f"{100 * average[0]:.2f}%",
         "probability"),
        (f"Classified correctly, Model 2 (yes at {CUTOFF} or more)", right, pct(right), "hours"),
        ('Classified correctly, always guessing "no"', no, pct(no), "hours"),
    ], columns=["Measure", "Value", "Share of the rows used", "Unit"], dtype=object)
    B = pd.DataFrame([{"Model 2 calls it": lab, "Actual yes": cells[c, 1], "Actual no": cells[c, 0],
                       "Total": cells[c, 1] + cells[c, 0]}
                      for c, lab in ((1, f"Yes ({CUTOFF} or more)"), (0, f"No (below {CUTOFF})"))]
                     + [{"Model 2 calls it": "Total", "Actual yes": int(y.sum()), "Actual no": no, "Total": n}])
    E = equation(fit, M2_NUMERIC, "Predicted probability of a cancellation or diversion (0 to 1 scale)", ".6f", ".6f")

    T.to_csv(OUT / "model2_estimates.csv", index=False)
    F.to_csv(OUT / "model2_fit.csv", index=False)
    B.to_csv(OUT / "model2_two_by_two.csv", index=False)
    (OUT / "model2_equation.txt").write_text(E, encoding="utf-8")
    print("\nModel 2 estimates:")
    print(T.drop(columns=["Variable"]).to_string(index=False))
    print("\nModel 2 fit:")
    print(F.to_string(index=False))
    print("\nPredicted against actual:")
    print(B.to_string(index=False))
    print("\nFitted equation:")
    print(E)
    probability_figure(y, prob, "model2_predicted_probability",
                       M2_TITLE, more=f"\nAverage predicted probability: {average[1]:.3f} in the actual yes hours, "
                                      f"{average[0]:.3f} in the actual no hours.")
    print(f"Saved to {OUT.relative_to(ROOT)}/: model2_estimates.csv, model2_fit.csv, model2_two_by_two.csv and "
          "model2_equation.txt")
    print(f"Saved to {FIG.relative_to(ROOT)}/: model2_predicted_probability (.png and .pdf)")
    return fit


def hour_breakdown(H, fit1, fit2):
    """For chosen hours: the plain average minus noon's, split into each predictor's part (its estimate times
    how far the hour's average of it is from noon's) and the hour's own estimate."""
    M = H.groupby("hour_of_day").mean(numeric_only=True)
    n = H.groupby("hour_of_day").size()
    rows = []
    for k, fit, target, numeric, unit, dp in (
            (1, fit1, M1_TARGET, M1_NUMERIC, "estimated passengers", 2),
            (2, fit2, M2_TARGET, M2_NUMERIC, "probability, 0 to 1", 6)):
        for h in BREAKDOWN[k]:
            plain = M.loc[h, target] - M.loc[NOON, target]
            part = {v: fit.params[v] * (M.loc[h, v] - M.loc[NOON, v]) for v in numeric}
            own = fit.params[f"hour_{h}"]
            ex.expect(f"Model {k}, {f6.clock_word(h)}: the parts and the hour's estimate add up to the plain "
                      "difference", round(sum(part.values()) + own, 8), round(plain, 8))
            rows.append({"Model": f"Model {k}", "Target": fs.short_label(target), "Hour of day": f6.clock_word(h),
                         "Hours (n)": int(n[h]), "Hours at noon (n)": int(n[NOON]), "Unit": unit,
                         "Plain average": round(M.loc[h, target], dp), "Plain average at noon": round(M.loc[NOON, target], dp),
                         "Plain average minus noon's": round(plain, dp),
                         **{f"Part from: {fs.short_label(v)}": round(part[v], dp) if v in part else None
                            for v in M1_NUMERIC},
                         "The hour's own estimate (against noon, other predictors equal)": round(own, dp),
                         "Swing: plain difference minus the hour's estimate": round(plain - own, dp)})
    stop_on_problems()
    T = pd.DataFrame(rows)
    T.to_csv(OUT / "model_hour_breakdown.csv", index=False)
    print("\nHOUR AGAINST NOON, BROKEN DOWN")
    print(T.T.to_string(header=False))
    print(f"\nSaved to {OUT.relative_to(ROOT)}/: model_hour_breakdown.csv")


def cases(H, fit1, fit2):
    """Both models' predictions for the three cases, as they come out, with whether each value lies inside
    the range seen in the data and how many hours come close to the whole combination."""
    C = pd.DataFrame(CASES, columns=["case", "hour_of_day", "scheduled_flights", "overdue_at_decision",
                                     "projected_shift"])
    gap = fit1.predict(design(C, M1_NUMERIC))
    prob = fit2.predict(design(C, M2_NUMERIC))

    def outside(c, G):
        bad = [fs.short_label(v) for v in CLOSE if not G[v].min() <= c[v] <= G[v].max()]
        return "; ".join(bad) or "none"

    rows = []
    for i, c in C.iterrows():
        same_hour = H["hour_of_day"] == c["hour_of_day"]
        close = pd.concat([(H[v] - c[v]).abs() <= d for v, d in CLOSE.items()], axis=1).all(axis=1)
        near = int((close & same_hour).sum())
        rows.append({"Case": c["case"], "Hour of day": f6.clock_word(int(c["hour_of_day"])),
                     **{fs.short_label(v): c[v] for v in CLOSE},
                     "Model 1: passenger gap (estimated passengers)": round(float(gap[i]), 2),
                     "Model 2: probability of a cancellation or diversion": round(float(prob[i]), 4),
                     "Values outside the range in all 8,760 hours": outside(c, H),
                     "Values outside the range at that hour of day": outside(c, H[same_hour]),
                     "Close hours, same hour of day (of 365)": near,
                     "Close hours, any hour of day (of 8,760)": int(close.sum()),
                     f"Rare combination (fewer than {ex.SMALL} close hours at that hour of day)":
                         "yes" if near < ex.SMALL else "no"})
    T = pd.DataFrame(rows)
    T.to_csv(OUT / "model_cases.csv", index=False)
    print("\nTHE DISPATCHER'S THREE CASES (close = within " +
          ", ".join(f"{d} on {fs.short_label(v)}" for v, d in CLOSE.items()) + ")")
    print(T.T.to_string(header=False))
    print(f"\nSaved to {OUT.relative_to(ROOT)}/: model_cases.csv")


if __name__ == "__main__":
    main()
