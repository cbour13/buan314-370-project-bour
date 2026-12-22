"""07_models.py: the project's models, as planned in documentation/model_plan.md.

Run from anywhere:   python3 scripts/07_models.py

Reads only data/processed/las_hourly_2025.csv. Fits ordinary linear
regressions on all of its rows: nothing is split off, transformed, or chosen
automatically.

Model 1. Target: pax_gap. Predictors: projected_shift, scheduled_flights,
overdue_at_decision and hour_of_day (24 categories; noon is the comparison
hour, so each other hour's estimate is its difference from noon).

Writes to output/tables/:
- model1_estimates.csv: every estimate with its ordinary standard error,
  t value, p value and 95% interval. These treat the hours as independent of
  each other with the same spread, which this script does not check.
- model1_fit.csv: rows used and left out, R-squared, and the root mean
  squared error of the model and of the timetable (a gap of 0 every hour).
  Both errors are taken over the same rows the model was fitted on.
- model1_equation.txt: the fitted equation in plain labels.
Writes to output/figures/, as PNG and PDF, 6.5 inches wide:
- model1_predicted_vs_actual: predicted against actual, with a 45-degree line.
- model1_errors_vs_predicted: prediction errors against predicted values.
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

f6 = importlib.import_module("06_figures")  # clock_word() and the source line
ex = f6.ex                                  # 05_explore.py: paths, codebook labels and checks

ROOT, DATA, OUT, FIG = ex.ROOT, ex.DATA, ex.OUT, fs.FIGURES
NOON = 12  # the comparison hour of hour_of_day
M1_TARGET = "pax_gap"
M1_NUMERIC = ["projected_shift", "scheduled_flights", "overdue_at_decision"]
CONSTANT = "Starting value (noon, with the three numeric predictors at 0)"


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


def term_label(term):
    if term == "const":
        return CONSTANT
    if term.startswith("hour_"):
        return f"Hour of day: {f6.clock_word(int(term[5:]))}"
    return fs.short_label(term)


def p_text(p):
    return "<0.0001" if p < 0.0001 else f"{p:.4f}"


def estimates_table(fit, H, numeric):
    """One row per term, in the order of the equation; noon is listed with an estimate of 0."""
    ci = fit.conf_int(alpha=0.05)
    rows = []
    for t in ["const"] + numeric + [f"hour_{h}" for h in range(24)]:
        hour = int(t[5:]) if t.startswith("hour_") else None
        row = {"Term": term_label(t), "Variable": "hour_of_day" if hour is not None else "" if t == "const" else t,
               "Rows behind it (n)": len(H) if hour is None else int((H["hour_of_day"] == hour).sum())}
        if hour == NOON:
            row.update({"Term": row["Term"] + " (comparison hour)", "Estimate": 0.0})
        else:
            row.update({"Estimate": round(fit.params[t], 4), "Standard error": round(fit.bse[t], 4),
                        "t value": round(fit.tvalues[t], 2), "p value": p_text(fit.pvalues[t]),
                        "95% interval, low": round(ci.loc[t, 0], 4), "95% interval, high": round(ci.loc[t, 1], 4)})
        rows.append(row)
    return pd.DataFrame(rows)


def signed(x, fmt):
    return ("\u2212 " if x < 0 else "+ ") + format(abs(x), fmt)


def equation(fit, numeric):
    """The fitted equation in plain labels: slopes to 4 decimals, passengers to 2."""
    b = fit.params
    lines = [f"{fs.short_label(M1_TARGET)} (estimated passengers per hour) =",
             f"      {fs.minus(b['const'], ',.2f')}"]
    for v in numeric:
        lines.append(f"    {signed(b[v], '.4f')} \u00d7 {fs.short_label(v)}")
    lines += ["    + the amount for the hour of day:", ""]
    for h in range(24):
        amount = "0 (comparison hour)" if h == NOON else signed(b[f"hour_{h}"], ",.2f")
        lines.append(f"        {f6.clock_word(h):<10}{amount}")
    return "\n".join(lines) + "\n"


def rmse(errors):
    """Root mean squared error: the square root of the average squared error over the rows."""
    return math.sqrt(float(np.mean(np.square(errors))))


def scatter(x, y, name, title, line, line_label, xlabel, ylabel, n, height, equal=False):
    """One point per hour, every point shown, with one reference line drawn over them."""
    fs.apply("report")
    lab = fs.SIZE["report"].label
    w, h = fs.REPORT_WIDTH, height
    fig = plt.figure(figsize=(w, h))
    top = fs.title(fig, title)
    bottom = fs.note(fig, f"{f6.SOURCE} {n:,} hours, the same hours the model was fitted on.")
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


def fit_model1(H):
    """Model 1. Returns the fit, the rows used, and what was left out."""
    cols = [M1_TARGET] + M1_NUMERIC + ["hour_of_day"]
    n_missing, blanks = missing_rows(H, cols)
    U = H.dropna(subset=cols)
    fit = sm.OLS(U[M1_TARGET].astype(float), design(U, M1_NUMERIC)).fit()
    return fit, U, n_missing, blanks


def main():
    print(f"Reading {DATA.relative_to(ROOT)}")
    H = pd.read_csv(DATA, float_precision="round_trip")
    expect = ex.expect
    expect("rows", len(H), 8760)

    fit, U, n_missing, blanks = fit_model1(H)
    y, pred = U[M1_TARGET], fit.fittedvalues
    err = y - pred
    X = design(U, M1_NUMERIC)
    expect("columns in the model (constant, 3 numeric, 23 hours)", X.shape[1], 27)
    expect("no column repeats the others", int(np.linalg.matrix_rank(X.to_numpy())), 27)
    expect("rows used plus rows left out", len(U) + n_missing, 8760)
    second = np.linalg.lstsq(X.to_numpy(), y.to_numpy(), rcond=None)[0]
    expect("estimates equal a second solution of the same least squares",
           bool(np.allclose(second, fit.params.to_numpy(), rtol=1e-6, atol=1e-6)), True)
    r2 = 1 - float((err ** 2).sum()) / float(((y - y.mean()) ** 2).sum())
    expect("R-squared worked out by hand equals the fit's", round(r2, 10), round(float(fit.rsquared), 10))
    if ex.PROBLEMS:
        sys.exit("STOPPED: " + "; ".join(ex.PROBLEMS) + ". Nothing was saved.")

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
    ], columns=["Measure", "Value", "Unit"], dtype=object)  # object: counts stay whole numbers
    E = equation(fit, M1_NUMERIC)

    T.to_csv(OUT / "model1_estimates.csv", index=False)
    F.to_csv(OUT / "model1_fit.csv", index=False)
    (OUT / "model1_equation.txt").write_text(E, encoding="utf-8")
    print("\nModel 1 estimates:")
    print(T.drop(columns=["Variable"]).to_string(index=False))
    print("\nModel 1 fit:")
    print(F.to_string(index=False))
    print("\nFitted equation:")
    print(E)

    scatter(y, pred, "model1_predicted_vs_actual", "Model 1: predicted against actual passenger gap", "diagonal",
            "Predicted equals actual (45-degree line)", "Actual passenger gap (estimated passengers per hour)",
            "Predicted passenger gap (estimated passengers per hour)", len(U), 5.2, equal=True)
    scatter(pred, err, "model1_errors_vs_predicted", "Model 1: prediction errors against predicted values",
            "zero", "No error", "Predicted passenger gap (estimated passengers per hour)",
            "Prediction error, actual minus predicted (estimated passengers)", len(U), 5.0)
    print(f"Saved to {OUT.relative_to(ROOT)}/: model1_estimates.csv, model1_fit.csv and model1_equation.txt")
    print(f"Saved to {FIG.relative_to(ROOT)}/: model1_predicted_vs_actual and model1_errors_vs_predicted "
          "(each .png and .pdf)")


if __name__ == "__main__":
    main()
