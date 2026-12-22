"""05_explore.py: summary tables for the 12 sub-questions in documentation/eda_plan.md.

Run from anywhere:   python3 scripts/05_explore.py

Reads data/processed/las_hourly_2025.csv. Writes the tables that answer
each sub-question to output/tables/ as CSV files whose names start with the
sub-question number (q01_..., q02_..., ... q12_...). It also writes the
correlation matrix of the numeric variables, and the pairs with |r| of 0.2
or more, to output/tables/. The figures, the heat map of that matrix
included, are drawn by scripts/06_figures.py, which takes its labels from
this script. No models, nothing written anywhere else.

One more table, predictor_evidence.csv, holds the evidence for the candidate
predictors that is in no other table. One part of it, how many overdue flights
were cancelled, needs single flights, so it reads data/raw/ through the
functions of scripts/03_build_hourly.py, which save nothing here.

Rules followed in every table:
- "Hours (n)" gives the number of hours behind every mean, median,
  percentile, correlation and percentage in that row. Each percentage also
  has its count beside it.
- "Fewer than 30 hours" is "yes" for any group with fewer than 30 hours.
- Headings use the codebook labels, followed by the variable name. The labels
  of hour_start, hour_of_day and holiday were written by the analyst.
- Percentiles use linear interpolation between the two nearest hours, the
  same method as PERCENTILE.INC in Excel and PERCENTILE in Google Sheets.
  The standard deviation is the sample one (STDEV.S).
- Passenger figures are rounded to 2 decimals, percentages to 1, and
  correlations to 4.
- landed_flights and est_landed_pax are not used, other than through pax_gap
  itself and in the correlation matrix, where a column marks them as known
  only after the hour.

Before saving, the script checks its group sizes against the counts already
documented in the codebook, the wrangling log and the EDA plan. If one
differs, it stops and saves nothing.
"""

import contextlib
import datetime
import importlib
import io
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed" / "las_hourly_2025.csv"
OUT = ROOT / "output" / "tables"
SMALL = 30  # groups with fewer hours than this are flagged

# Labels copied from documentation/codebook.md ("Label" column).
LABEL = {
    "hour_start": "Start of the local clock hour at Harry Reid (Las Vegas time)",
    "hour_of_day": "Hour of the day the row covers, 0 = midnight to 23 = 11 p.m.",
    "day_of_week": "Day of week",
    "month": "Month",
    "holiday": "Whether the date is a 2025 federal holiday listed by OPM (1 = yes)",
    "scheduled_flights": "Flights scheduled to land in the hour",
    "est_sched_pax": "Estimated passengers on flights scheduled to land in the hour",
    "landed_flights": "Flights that landed in the hour",
    "est_landed_pax": "Estimated passengers on flights that landed in the hour",
    "pax_gap": "Estimated passengers landed minus scheduled in the hour",
    "any_cxl_div": "Any flight scheduled in the hour cancelled or diverted",
    "departed_by_decision": "Flights scheduled in the hour that had departed by the decision time",
    "overdue_at_decision": "Flights scheduled in the hour that were overdue at the decision time",
    "projected_shift": ("Estimated passengers projected to shift into the hour minus out of it, "
                        "from flights departed by the decision time"),
}
DAY_NAME = {1: "Monday", 2: "Tuesday", 3: "Wednesday", 4: "Thursday", 5: "Friday",
            6: "Saturday", 7: "Sunday"}  # codebook: 1 = Monday
MONTH_NAME = {1: "January", 2: "February", 3: "March", 4: "April", 5: "May", 6: "June",
              7: "July", 8: "August", 9: "September", 10: "October", 11: "November",
              12: "December"}

# Correlation matrix: every numeric variable, the two 0/1 variables included.
# Left out: hour_start (a date-time) and hour_of_day, day_of_week and month
# (categories stored as numbers). Targets first, known-after-the-hour last.
CORR_VARS = ["pax_gap", "any_cxl_div", "scheduled_flights", "est_sched_pax",
             "departed_by_decision", "overdue_at_decision", "projected_shift", "holiday",
             "landed_flights", "est_landed_pax"]
AFTER_HOUR = {"landed_flights", "est_landed_pax"}  # known only after the hour
CORR_MIN = 0.2  # pairs listed when |r| is at least this


def head(var):
    """Table heading for a variable: its codebook label and its name."""
    return f"{LABEL[var]} ({var})" if LABEL[var] else var


GAP, CXL = head("pax_gap"), head("any_cxl_div")
N, FLAG = "Hours (n)", "Fewer than 30 hours"

PROBLEMS = []


def expect(what, actual, planned):
    """Record a check; the script stops before saving if any check fails."""
    ok = actual == planned
    print(f"  check  {what}: {actual}  (planned {planned})  {'OK' if ok else 'DIFFERENT'}")
    if not ok:
        PROBLEMS.append(f"{what}: got {actual}, planned {planned}")


def stats(D, parts):
    """One row of summary numbers for the hours in D."""
    n, g = len(D), D.pax_gap
    row = {N: n}
    if "mean" in parts:
        row[f"Mean of {GAP}"] = round(g.mean(), 2)
    if "median" in parts:
        row[f"Median of {GAP}"] = round(g.median(), 2)
    if "pct" in parts:
        row[f"10th percentile of {GAP}"] = round(g.quantile(0.10), 2)
        row[f"90th percentile of {GAP}"] = round(g.quantile(0.90), 2)
    if "spread" in parts:
        row[f"Standard deviation of {GAP}"] = round(g.std(), 2)
        row[f"Minimum of {GAP}"] = round(g.min(), 2)
        row[f"Maximum of {GAP}"] = round(g.max(), 2)
    if "below0" in parts:
        k = int((g < 0).sum())
        row[f"Hours with {GAP} below 0"] = k
        row[f"% of hours with {GAP} below 0"] = round(100 * k / n, 1)
    if "cxl" in parts:
        k = int(D.any_cxl_div.sum())
        row[f"Hours with {CXL} = 1"] = k
        row[f"% of hours with {CXL} = 1"] = round(100 * k / n, 1)
    row[FLAG] = "yes" if n < SMALL else "no"
    return row


def by_group(D, key, parts, names=None):
    """stats() for each value of the column `key`, in sorted order."""
    rows = []
    for value, G in D.groupby(key, sort=True):
        r = {head(key) if key in LABEL else key: value}
        if names:
            r["Name"] = names[value]
        r.update(stats(G, parts))
        rows.append(r)
    return pd.DataFrame(rows)


def correlation(D, var):
    return pd.DataFrame([{
        "Pair": f"{GAP} with {head(var)}",
        N: len(D),
        "Pearson correlation (r)": round(D.pax_gap.corr(D[var]), 4),
        FLAG: "yes" if len(D) < SMALL else "no",
    }])


def bands(D, var, band_col, parts):
    """stats() for each band of `var`, with the band's lowest, highest and median value."""
    rows = []
    for b, G in D.groupby(band_col, sort=False):
        r = {"Band": b,
             f"Lowest {head(var)} in band": round(G[var].min(), 2),
             f"Highest {head(var)} in band": round(G[var].max(), 2),
             f"Median {head(var)} in band": round(G[var].median(), 2)}
        r.update(stats(G, parts))
        rows.append(r)
    order = {b: i for i, b in enumerate(D[band_col].cat.categories)}
    return pd.DataFrame(rows).sort_values("Band", key=lambda s: s.map(order)).reset_index(drop=True)


def make_bands(x, zero_label):
    """Hours where x is exactly 0 form one band; the rest are cut into 10 bands of equal size."""
    labels = [zero_label] + [str(i) for i in range(1, 11)]
    out = pd.Series(zero_label, index=x.index)
    nz = x != 0
    out[nz] = pd.qcut(x[nz], 10, labels=[str(i) for i in range(1, 11)]).astype(str)
    return pd.Categorical(out, categories=labels, ordered=True)


def overdue_groups(x):
    """Each overdue count is its own group while it, and everything above it, has 30 hours or more;
    from the first count where that fails, the rest are one group, 'k or more'."""
    counts = x.value_counts().sort_index()
    labels, mapping = [], {}
    for v in counts.index:
        if counts[v] >= SMALL and counts[counts.index > v].sum() >= SMALL:
            labels.append(str(v))
            mapping[v] = str(v)
        else:
            lab = f"{v} or more"
            labels.append(lab)
            for w in counts.index[counts.index >= v]:
                mapping[w] = lab
            break
    return pd.Categorical(x.map(mapping), categories=labels, ordered=True)


def core_tables(D):
    """The Q1 and Q3 to Q9 tables for the hours in D (Q11 reruns these on a subset)."""
    T = {}
    T["q01_gap_summary"] = pd.DataFrame([stats(D, ["mean", "median", "spread", "pct"])])
    n = len(D)
    sign = []
    for name, mask in [("below 0", D.pax_gap < 0), ("exactly 0", D.pax_gap == 0), ("above 0", D.pax_gap > 0)]:
        k = int(mask.sum())
        sign.append({GAP: name, "Hours": k, N: n, "% of hours": round(100 * k / n, 1),
                     FLAG: "yes" if n < SMALL else "no"})
    T["q01_gap_sign"] = pd.DataFrame(sign)
    T["q03_by_hour_of_day"] = by_group(D, "hour_of_day", ["mean", "median", "pct", "below0"])
    T["q04_by_weekday"] = by_group(D, "day_of_week", ["mean", "median", "pct", "below0"], DAY_NAME)
    T["q04_by_month"] = by_group(D, "month", ["mean", "median", "pct", "below0"], MONTH_NAME)
    rows = []
    for (d, h), G in D.groupby(["day_of_week", "hour_of_day"], sort=True):
        r = {head("day_of_week"): d, "Name": DAY_NAME[d], head("hour_of_day"): h}
        r.update(stats(G, ["median", "pct"]))
        rows.append(r)
    T["q05_week_168"] = pd.DataFrame(rows)
    T["q06_cxl_overall"] = pd.DataFrame([stats(D, ["cxl"])])
    T["q06_cxl_by_hour_of_day"] = by_group(D, "hour_of_day", ["cxl"])
    T["q06_cxl_by_weekday"] = by_group(D, "day_of_week", ["cxl"], DAY_NAME)
    T["q06_cxl_by_month"] = by_group(D, "month", ["cxl"], MONTH_NAME)
    T["q06_gap_by_cxl"] = by_group(D, "any_cxl_div", ["median", "pct"])
    T["q07_correlation"] = correlation(D, "est_sched_pax")
    T["q07_by_sched_pax_band"] = bands(D, "est_sched_pax", "sched_band", ["median", "pct", "cxl"])
    T["q08_correlation"] = correlation(D, "overdue_at_decision")
    rows = []
    for g, G in D.groupby("overdue_group", sort=True, observed=True):
        r = {head("overdue_at_decision"): g}
        r.update(stats(G, ["median", "pct", "cxl"]))
        rows.append(r)
    T["q08_by_overdue"] = pd.DataFrame(rows)
    T["q09_correlation"] = correlation(D, "projected_shift")
    T["q09_by_shift_band"] = bands(D, "projected_shift", "shift_band", ["median", "cxl"])
    return T


def side_by_side(name, a, b, label_a, label_b):
    """Rows of a and b in one table, each group's two rows next to each other."""
    a, b = a.copy(), b.copy()
    a.insert(0, "Hours included", label_a)
    b.insert(0, "Hours included", label_b)
    out = pd.concat([a, b], ignore_index=True)
    if a.columns[1] == N:  # a one-row table: no group column
        return out
    keys = [a.columns[1]] + ([head("hour_of_day")] if name == "q05_week_168" else [])
    order = {k: i for i, k in enumerate(a[keys].itertuples(index=False, name=None))}
    # A group with no hours in b still gets a row in b, showing 0 hours and flagged
    in_b = set(b[keys].itertuples(index=False, name=None))
    empty = []
    for _, r in a.iterrows():
        if tuple(r[keys]) not in in_b:
            e = {c: (r[c] if c in keys or c == "Name" else pd.NA) for c in a.columns}
            e.update({"Hours included": label_b, N: 0, FLAG: "yes"})
            empty.append(e)
    if empty:
        out = pd.concat([out, pd.DataFrame(empty, columns=a.columns)], ignore_index=True)
        for c in a.columns:  # counts stay whole numbers next to the empty cells
            if pd.api.types.is_integer_dtype(a[c]):
                out[c] = out[c].astype("Int64")
    out["_o"] = [order[k] for k in out[keys].itertuples(index=False, name=None)]
    return out.sort_values("_o", kind="stable").drop(columns="_o").reset_index(drop=True)


def correlation_tables(H):
    """Pearson correlation matrix of CORR_VARS, and the pairs with |r| >= CORR_MIN, strongest first."""
    D = H[CORR_VARS]
    n = len(D.dropna())
    C = D.corr()
    after = lambda v: "yes" if v in AFTER_HOUR else "no"
    matrix = pd.DataFrame({"Variable": [head(v) for v in CORR_VARS],
                           "Known only after the hour": [after(v) for v in CORR_VARS]})
    for v in CORR_VARS:
        matrix[head(v)] = C[v].round(4).to_numpy()
    matrix[N] = n
    pairs = []
    for i, a in enumerate(CORR_VARS):
        for b in CORR_VARS[i + 1:]:
            r = C.loc[a, b]
            if abs(r) >= CORR_MIN:
                late = [v for v in (a, b) if v in AFTER_HOUR]
                pairs.append({"Variable 1": head(a), "Variable 2": head(b), N: n,
                              "Pearson correlation (r)": round(r, 4), "|r|": round(abs(r), 4),
                              "Known only after the hour": ", ".join(late) if late else "neither"})
    pairs = pd.DataFrame(pairs).sort_values("|r|", ascending=False, kind="stable").reset_index(drop=True)
    pairs.insert(0, "Rank", range(1, len(pairs) + 1))
    return C, n, matrix, pairs


def overdue_cancelled(H):
    """How many of the flights in overdue_at_decision were cancelled. Rebuilds the flights in memory with
    the functions of 03_build_hourly.py, checks them against H, and saves nothing."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))  # scripts/
    build = importlib.import_module("03_build_hourly")
    with contextlib.redirect_stdout(io.StringIO()):  # its own step-by-step report is not repeated here
        F = build.build_flights()
        build.build_hours(F)                         # adds sched_hour, departed and overdue to F
    F = F[F.sched_hour.isin(H.ts)]
    cancelled = F.Cancelled.astype(float) == 1
    diverted = F.Diverted.astype(float) == 1
    od = F[F.overdue]
    expect("overdue flights rebuilt, by hour, equal overdue_at_decision",
           bool((H.ts.map(od.sched_hour.value_counts()).fillna(0) == H.overdue_at_decision).all()), True)
    expect("yes hours rebuilt from the flights equal any_cxl_div",
           set(F.sched_hour[cancelled | diverted]) == set(H.ts[H.any_cxl_div == 1]), True)
    odc = F[F.overdue & cancelled]
    per_hour = H.ts.map(odc.sched_hour.value_counts()).fillna(0)
    return {"overdue": len(od), "overdue_cancelled": len(odc), "yes_hours": int((per_hour > 0).sum()),
            "r_rest": H.any_cxl_div.corr(H.overdue_at_decision - per_hour)}


def predictor_evidence(H):
    """The evidence for the candidate predictors that no other table holds."""
    rows = []

    def add(target, candidate, measure, group, value, n, unit="hours", count=None):
        rows.append({"Target": target, "Candidate predictor": candidate, "Measure": measure, "Group": group,
                     "Value": value, "Rows behind it (n)": n, "Unit of the rows": unit,
                     "Count behind a percentage": count})

    for v, name in ((1, "Federal holiday"), (0, "Other days")):
        G = H[H.holiday == v]
        add(GAP, head("holiday"), "Mean of the target", name, round(G.pax_gap.mean(), 2), len(G))
    for var in ("overdue_at_decision", "scheduled_flights"):
        for v, name in ((1, "Hours with a cancellation or diversion"), (0, "Hours without one")):
            G = H[H.any_cxl_div == v]
            add(CXL, head(var), "Mean of the candidate", name, round(G[var].mean(), 2), len(G))
    by_hour = H.groupby("hour_of_day").scheduled_flights.transform("mean")
    add("Both", f"{head('scheduled_flights')} and {head('hour_of_day')}",
        "Pearson correlation (r) of the hour's scheduled flights with the average for its hour of the day",
        "All hours", round(H.scheduled_flights.corr(by_hour), 4), len(H))
    c = overdue_cancelled(H)
    yes = int(H.any_cxl_div.sum())
    od = head("overdue_at_decision")
    add(CXL, od, "% of overdue flights that were cancelled", "All overdue flights",
        round(100 * c["overdue_cancelled"] / c["overdue"], 1), c["overdue"], "flights", c["overdue_cancelled"])
    add(CXL, od, "% of hours with a cancelled flight already counted as overdue",
        "Hours with a cancellation or diversion", round(100 * c["yes_hours"] / yes, 1), yes, "hours",
        c["yes_hours"])
    add(CXL, od, "Pearson correlation (r) of the target with the overdue flights that were not cancelled",
        "All hours", round(c["r_rest"], 4), len(H))
    T = pd.DataFrame(rows)
    T["Count behind a percentage"] = T["Count behind a percentage"].astype("Int64")
    return T


def main():
    print(f"Reading {DATA.relative_to(ROOT)}")
    H = pd.read_csv(DATA, float_precision="round_trip")
    H["ts"] = pd.to_datetime(H.hour_start, format="%Y-%m-%d %H:%M")
    H["date"] = H.ts.dt.date

    print("Checks against documented counts:")
    expect("rows", len(H), 8760)
    expect("unique hour_start", H.hour_start.nunique(), 8760)
    expect("hours with nothing scheduled", int((H.scheduled_flights == 0).sum()), 1508)
    expect("hours with any_cxl_div = 1", int(H.any_cxl_div.sum()), 1113)
    expect("mean pax_gap (2 decimals)", round(H.pax_gap.mean(), 2), -21.48)
    expect("hours with projected_shift exactly 0", int((H.projected_shift == 0).sum()), 1221)

    # Bands and groups, fixed on all 8,760 hours (Q11 keeps the same ones)
    H["sched_band"] = make_bands(H.est_sched_pax, "0 (est_sched_pax = 0)")
    H["shift_band"] = make_bands(H.projected_shift, "0 (projected_shift exactly 0)")
    H["overdue_group"] = overdue_groups(H.overdue_at_decision)

    T = core_tables(H)

    # Q9 again on the hours without a cancellation or diversion, in the same bands (fixed above on all
    # 8,760 hours). The interactive page draws it when the cancellation hours are switched off.
    NC = H[H.any_cxl_div == 0]
    expect("hours with any_cxl_div = 0", len(NC), 7647)
    T["q09_by_shift_band_without_cxl"] = bands(NC, "projected_shift", "shift_band", ["median"])
    every = T["q09_by_shift_band"]
    expect("q09 without cancellations: same bands as the report",
           list(T["q09_by_shift_band_without_cxl"]["Band"]), list(every["Band"]))
    expect("q09 without cancellations: each band's hours = all its hours minus its any_cxl_div = 1 hours",
           [int(n) for n in T["q09_by_shift_band_without_cxl"][N]],
           [int(n) for n in every[N] - every[f"Hours with {CXL} = 1"]])

    # Q2: the gap through 2025, date by date
    daily = H.groupby("date").agg(hours=("pax_gap", "size"), total=("pax_gap", "sum"))
    roll = daily.total.rolling(7, min_periods=7).mean()
    q02 = pd.DataFrame({
        "Date": [str(d) for d in daily.index],
        N: daily.hours.to_numpy(),
        f"Sum of {GAP} over the date": daily.total.round(2).to_numpy(),
        f"7-day mean of the daily sums of {GAP} (this date and the 6 before)": roll.round(2).to_numpy(),
        "Dates in the 7-day mean": pd.array([7 if pd.notna(v) else pd.NA for v in roll], dtype="Int64"),
        FLAG: ["yes" if h < SMALL else "no" for h in daily.hours],
    })
    T["q02_daily"] = q02
    s = q02.columns[2]
    low = q02.nsmallest(10, s).assign(Side="largest shortfall")
    high = q02.nlargest(10, s).assign(Side="largest surplus")
    ext = pd.concat([low, high], ignore_index=True)
    ext.insert(0, "Rank", list(range(1, 11)) * 2)
    T["q02_extremes"] = ext[["Side", "Rank", "Date", N, s, FLAG]]
    expect("dates", len(daily), 365)

    # Q10: November, flight-cut days 7 to 16 November against the other 20 days
    nov = H[H.month == 11]
    cut = (nov.ts >= "2025-11-07") & (nov.ts < "2025-11-17")
    day = nov.hour_of_day.between(6, 21)  # hours starting 06:00 to 21:00, i.e. 6 a.m. to 10 p.m.
    groups = [
        ("7 to 16 November (flight-cut days)", nov[cut]),
        ("Other 20 days of November", nov[~cut]),
        ("7 to 16 November, 6 a.m. to 10 p.m. (hours starting 06:00 to 21:00)", nov[cut & day]),
        ("7 to 16 November, overnight (hours starting 22:00 to 05:00)", nov[cut & ~day]),
    ]
    T["q10_nov_groups"] = pd.DataFrame([{"Group": g, **stats(G, ["cxl"])} for g, G in groups])
    for (g, G), planned in zip(groups, [240, 480, 160, 80]):
        expect(f"Q10 hours: {g}", len(G), planned)
    rows = []
    for d, G in nov.groupby("date"):
        cut_day = datetime.date(2025, 11, 7) <= d <= datetime.date(2025, 11, 16)
        rows.append({"Date": str(d), "Flight-cut day (7 to 16 November)": "yes" if cut_day else "no",
                     **stats(G, ["cxl"])})
    T["q10_nov_daily"] = pd.DataFrame(rows)

    # Q11: Q1 and Q3 to Q9 again on the hours with at least one scheduled flight
    F = H[H.scheduled_flights >= 1]
    expect("hours with at least one scheduled flight", len(F), 7252)
    TF = core_tables(F)
    for name in TF:
        T[f"q11_{name}"] = side_by_side(name, T[name], TF[name], "All hours",
                                        "Hours with at least one scheduled flight")

    # Q12: holidays, and the days next to them
    T["q12_holiday"] = by_group(H, "holiday", ["median", "pct", "cxl"])
    hol_dates = set(H.loc[H.holiday == 1, "date"])
    all_dates = set(H.date)
    near = {d + datetime.timedelta(days=k) for d in hol_dates for k in (-1, 1)}
    near = {d for d in near if d in all_dates and d not in hol_dates}
    is_near = H.date.isin(near)
    rest = (~is_near) & (H.holiday == 0)
    T["q12_next_to_holiday"] = pd.DataFrame([
        {"Group": "Day before or after a holiday (analyst's own window, not from a source)",
         "Dates": len(near), **stats(H[is_near], ["median", "pct", "cxl"])},
        {"Group": "All remaining hours (neither a holiday nor next to one)",
         "Dates": int(H.loc[rest, "date"].nunique()), **stats(H[rest], ["median", "pct", "cxl"])},
    ])
    expect("holiday dates", len(hol_dates), 11)
    expect("holiday hours", int(H.holiday.sum()), 264)
    expect("dates next to a holiday", len(near), 21)
    expect("hours next to a holiday", int(is_near.sum()), 504)
    expect("remaining hours", int(rest.sum()), 7992)

    # Q12, second version: the days next to a holiday without the two that are also
    # FAA flight-cut days (10 and 12 November 2025, either side of Veterans Day).
    # The remaining-hours row is the same as in the first version.
    cut_first, cut_last = datetime.date(2025, 11, 7), datetime.date(2025, 11, 16)
    near_cut = {d for d in near if cut_first <= d <= cut_last}
    near_kept = near - near_cut
    is_kept = H.date.isin(near_kept)
    T["q12_next_to_holiday_without_cut_days"] = pd.DataFrame([
        {"Group": ("Day before or after a holiday, without 10 and 12 November 2025 (FAA flight-cut days) "
                   "(analyst's own window, not from a source)"),
         "Dates": len(near_kept), **stats(H[is_kept], ["median", "pct", "cxl"])},
        {"Group": "All remaining hours (neither a holiday nor next to one)",
         "Dates": int(H.loc[rest, "date"].nunique()), **stats(H[rest], ["median", "pct", "cxl"])},
    ])
    expect("dates next to a holiday that are flight-cut days",
           sorted(str(d) for d in near_cut), ["2025-11-10", "2025-11-12"])
    expect("dates next to a holiday, without the flight-cut days", len(near_kept), 19)
    expect("hours next to a holiday, without the flight-cut days", int(is_kept.sum()), 456)

    # Every group table must account for all of its hours
    for name, base in [("q03_by_hour_of_day", 8760), ("q04_by_weekday", 8760), ("q04_by_month", 8760),
                       ("q05_week_168", 8760), ("q06_cxl_by_hour_of_day", 8760), ("q06_gap_by_cxl", 8760),
                       ("q07_by_sched_pax_band", 8760), ("q08_by_overdue", 8760),
                       ("q09_by_shift_band", 8760), ("q09_by_shift_band_without_cxl", 7647),
                       ("q12_holiday", 8760)]:
        expect(f"{name} hours add up", int(T[name][N].sum()), base)
    expect("q01 hours below, at and above 0 add up", int(T["q01_gap_sign"]["Hours"].sum()), 8760)

    # Correlation matrix of the numeric variables (not tied to one sub-question)
    C, n_corr, T["correlation_matrix"], T["correlation_pairs_abs_0.2_or_more"] = correlation_tables(H)
    expect("hours used in the correlation matrix", n_corr, 8760)
    expect("variables in the correlation matrix", len(CORR_VARS), 10)
    expect("r pax_gap with est_sched_pax, as in q07", round(C.loc["pax_gap", "est_sched_pax"], 4), -0.3679)
    expect("r pax_gap with overdue_at_decision, as in q08",
           round(C.loc["pax_gap", "overdue_at_decision"], 4), -0.2905)
    expect("r pax_gap with projected_shift, as in q09", round(C.loc["pax_gap", "projected_shift"], 4), 0.4411)

    # Evidence for the candidate predictors of the two models that no table above holds
    T["predictor_evidence"] = predictor_evidence(H)
    expect("hours in the holiday and other-day means add up",
           int(T["predictor_evidence"]["Rows behind it (n)"].iloc[:2].sum()), 8760)

    if PROBLEMS:
        sys.exit("STOPPED: " + "; ".join(PROBLEMS) + ". Nothing was saved.")

    OUT.mkdir(parents=True, exist_ok=True)
    print(f"Saved to {OUT.relative_to(ROOT)}/:")
    for name in sorted(T):
        T[name].to_csv(OUT / f"{name}.csv", index=False)
        flagged = int((T[name][FLAG] == "yes").sum()) if FLAG in T[name] else 0
        print(f"  {name}.csv  {len(T[name])} rows, {flagged} flagged (fewer than 30 hours)")
    print(f"{len(T)} tables written.")
    print("No other file was changed.")


if __name__ == "__main__":
    main()
