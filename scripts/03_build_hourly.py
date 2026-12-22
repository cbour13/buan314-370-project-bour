"""03_build_hourly.py: build the hourly table for Harry Reid (LAS), 2025.

Run from anywhere:   python3 scripts/03_build_hourly.py

What it does: reads the raw BTS and OPM files in data/raw (it never changes them), carries out the
cleaning steps the analyst approved in the prompt 15 plan, plus step 36 (projected_shift, defined in
prompt 17), in the order the build needs them, and writes data/processed/las_hourly_2025.csv: one row
per local clock hour of 2025 (8,760 rows, 14 columns).

Step numbers are the plan's. R1 to R4 are the row restrictions that define the project's rows
(Dest = LAS; the December 2024 rule; T-100 class F into LAS), restated in prompt 15.

After each step the script prints the rows before and after. Where the plan predicted how many rows
or values a step affects, the script compares; if a number differs, it stops before anything is
saved.

Nothing here is random, so no seed is needed. Every path is relative to the project folder, found
from where this script sits.
"""
import csv
import io
import re
import sys
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pv

sys.path.insert(0, str(Path(__file__).resolve().parent))  # scripts/
import raw_files  # noqa: E402  finds the T-100 zip, whatever BTS named it, and checks its data file

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]          # the project folder
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed" / "las_hourly_2025.csv"
ONTIME_FILES = "On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_*.csv"
HOLIDAYS = RAW / "OPM_federal_holidays.ics"
LAS_ID = "12889"                                     # DOT airport ID of LAS
YEAR_START = pd.Timestamp("2025-01-01 00:00")
LAST_HOUR = pd.Timestamp("2025-12-31 23:00")
YEAR_END = pd.Timestamp("2026-01-01 00:00")
COUNT = {}                                           # row counts for the accounting printed at the end

# Step 18: the only on-time columns the build reads. The other 91, including the empty 110th
# column ("Unnamed: 109"), are never loaded. DepTime is read only for the step 4 check.
USE = ["FlightDate", "Year", "Month", "Reporting_Airline", "DOT_ID_Reporting_Airline",
       "Flight_Number_Reporting_Airline", "Origin", "OriginAirportID", "Dest",
       "CRSDepTime", "DepTime", "DepDelay", "CRSArrTime", "ArrDelay", "Cancelled", "Diverted",
       "CRSElapsedTime", "DivReachedDest", "DivArrDelay"]

# Step 13: the on-time columns the build uses as numbers. All are written with ".00".
WHOLE = ["DepDelay", "ArrDelay", "Cancelled", "Diverted", "DivReachedDest", "DivArrDelay", "CRSElapsedTime"]

# Step 32: the earlier short names, and the names in the saved file
RENAME = {"hour": "hour_of_day", "weekday": "day_of_week", "scheduled": "scheduled_flights",
          "landed": "landed_flights", "departed": "departed_by_decision", "overdue": "overdue_at_decision"}
FINAL = ["hour_start", "hour_of_day", "day_of_week", "month", "holiday", "scheduled_flights",
         "est_sched_pax", "landed_flights", "est_landed_pax", "pax_gap", "any_cxl_div",
         "departed_by_decision", "overdue_at_decision", "projected_shift"]


# ---------------------------------------------------------------------------
# Reporting: rows before and after each step, and the plan's predictions
# ---------------------------------------------------------------------------
def report(step, what, before, after, values=None):
    line = f"\nStep {step}: {what}\n    rows before {before:,} -> rows after {after:,}"
    if values is not None:
        line += f"; values affected {values:,}"
    print(line)


def expect(what, actual, planned):
    """Stop, before anything is saved, if a count differs from what the plan predicted."""
    if actual != planned:
        sys.exit(f"\nSTOPPED: {what} is {actual:,}, but the plan predicted {planned:,}. Nothing was saved.")
    print(f"    check: {what} = {actual:,}, as the plan predicted")


def stop(message):
    sys.exit(f"\nSTOPPED: {message} Nothing was saved.")


# ---------------------------------------------------------------------------
# Turning text into numbers and times, with checks
# ---------------------------------------------------------------------------
def whole_numbers(s, name):
    """Steps 13 and 15: a value written like "-5.00" becomes the whole number -5; an empty field
    stays missing. Stops if any value present is not a whole number written with ".00"."""
    present = s != ""
    bad = present & ~s.str.fullmatch(r"-?\d+\.00")
    if bad.any():
        stop(f"{name} has {int(bad.sum()):,} values that are not whole numbers written with .00, "
             f"for example {s[bad].iloc[0]!r}.")
    return pd.to_numeric(s.where(present).str[:-3]).astype("Int64"), int(present.sum())


def hhmm_minutes(s, name):
    """Step 12: a 4-digit local time hhmm becomes minutes after midnight (0930 -> 570).
    Stops if any value is not a valid time from 0000 to 2359."""
    ok = s.str.fullmatch(r"\d{4}")
    hh = pd.to_numeric(s.str[:2].where(ok))
    mm = pd.to_numeric(s.str[2:].where(ok))
    bad = ~(ok & (hh <= 23) & (mm <= 59))
    if bad.any():
        stop(f"{name} has {int(bad.sum()):,} values that are not valid hhmm times, for example {s[bad].iloc[0]!r}.")
    return (hh * 60 + mm).astype("int64")


def is_one(s):
    """1 = Yes in the BTS indicator fields. A missing value counts as not 1."""
    return s.eq(1).fillna(False).astype(bool)


def landing_times(fdate, crs_dep, crs_arr, arr_delay, div_arr_delay, cancelled, diverted, div_reached):
    """Rules of prompts 4 and 6 (plan steps 21 and 22). crs_dep and crs_arr are minutes after
    midnight; delays are minutes.
    Scheduled arrival = FlightDate + CRSArrTime, plus one day when CRSArrTime is earlier than CRSDepTime.
    Actual arrival = scheduled arrival + ArrDelay (neither cancelled nor diverted), or + DivArrDelay
    (diverted with DivReachedDest = 1). Other flights do not land at LAS."""
    next_day = crs_arr < crs_dep
    sched_arr = fdate + pd.to_timedelta(crs_arr + 1440 * next_day.astype("int64"), unit="m")
    normal = ~is_one(cancelled) & ~is_one(diverted)
    div_ok = is_one(diverted) & is_one(div_reached)
    delay = arr_delay.astype("float64").where(normal, div_arr_delay.astype("float64").where(div_ok))
    act_arr = sched_arr + pd.to_timedelta(delay, unit="m")
    return sched_arr, act_arr, normal, div_ok, next_day


# ---------------------------------------------------------------------------
# On-time flights
# ---------------------------------------------------------------------------
def file_month(path):
    m = re.search(r"_(\d{4})_(\d{1,2})\.csv$", path.name)
    return int(m.group(1)), int(m.group(2))


def read_ontime():
    files = sorted((p for p in RAW.glob(ONTIME_FILES) if (2024, 12) <= file_month(p) <= (2025, 12)), key=file_month)
    if len(files) != 13:
        stop(f"expected the 13 on-time files for December 2024 to December 2025, found {len(files)}.")
    with open(files[0], encoding="utf-8") as fh:
        header = next(csv.reader(fh))
    names = header[:-1] + ["Unnamed: 109"]          # every line ends in a comma: a 110th column with no name
    parts, total = [], 0
    print("On-time files (rows in file -> rows with Dest = LAS):")
    for f in files:
        with open(f, encoding="utf-8") as fh:
            if next(csv.reader(fh)) != header:
                stop(f"{f.name} has a different header.")
        t = pv.read_csv(f, read_options=pv.ReadOptions(column_names=names, skip_rows=1, block_size=1 << 26),
                        convert_options=pv.ConvertOptions(column_types={c: pa.string() for c in USE},
                                                          include_columns=USE, strings_can_be_null=False,
                                                          quoted_strings_can_be_null=False))
        las = t.filter(pc.equal(t["Dest"], "LAS")).to_pandas()
        las["source_month"] = "%d-%02d" % file_month(f)
        print(f"    {las.source_month.iloc[0]}: {t.num_rows:>9,} -> {len(las):>7,}")
        total += t.num_rows
        parts.append(las)
    A = pd.concat(parts, ignore_index=True)

    report("12 (P12)", "read every value as text, exactly as written, so times and codes keep their "
           "leading zeros (times become minutes only in steps 21 and 23)", total, total, values=0)
    report("18 (P18)", f"read only the {len(USE)} columns the build uses, of {len(names)}; "
           "Unnamed: 109 is never loaded", total, total, values=0)
    expect("on-time rows read", total, 7_592_200)
    COUNT["on-time rows read"] = total
    report("R1", "keep rows with Dest = LAS", total, len(A))
    expect("rows with Dest = LAS", len(A), 199_363)
    COUNT["Dest = LAS"] = len(A)
    return A


def keep_rows(A):
    """R2: keep every row dated 2025, and the December 2024 rows scheduled to land, or landing,
    on or after 1 January 2025 00:00 (prompt 14)."""
    dec = A.source_month == "2024-12"
    D = A[dec]
    n = {c: whole_numbers(D[c], c)[0] for c in ["ArrDelay", "DivArrDelay", "Cancelled", "Diverted", "DivReachedDest"]}
    sched, act, normal, div_ok, _ = landing_times(
        pd.to_datetime(D.FlightDate, format="%Y-%m-%d"), hhmm_minutes(D.CRSDepTime, "CRSDepTime"),
        hhmm_minutes(D.CRSArrTime, "CRSArrTime"), n["ArrDelay"], n["DivArrDelay"], n["Cancelled"],
        n["Diverted"], n["DivReachedDest"])
    keep_dec = (sched >= YEAR_START) | ((normal | div_ok) & (act >= YEAR_START))
    keep = ~dec
    keep.loc[D.index] = keep_dec
    K = A[keep].reset_index(drop=True)
    report("R2", "keep every row dated 2025, and the December 2024 rows scheduled to land, or landing, "
           "in 2025", len(A), len(K))
    expect("December 2024 rows kept", int(keep_dec.sum()), 6)
    expect("rows kept", len(K), 183_793)
    COUNT["kept flights"] = len(K)
    show = K.loc[K.source_month == "2024-12", ["FlightDate", "Reporting_Airline", "Flight_Number_Reporting_Airline", "Origin"]]
    print("    December 2024 rows kept: " + "; ".join(" ".join(r) for r in show.astype(str).values.tolist()))
    return K


def clean_ontime(K):
    n = len(K)
    # Step 17 (P17): FlightDate as a date, exact format
    fd = pd.to_datetime(K.FlightDate, format="%Y-%m-%d", errors="coerce")
    report("17 (P17)", "read FlightDate as a date with the exact format yyyy-mm-dd "
           "(the dictionary says yyyymmdd)", n, n, values=int(fd.notna().sum()))
    expect("FlightDate values that fail the format", int(fd.isna().sum()), 0)
    expect("FlightDate values converted", int(fd.notna().sum()), 183_793)
    K["FlightDate"] = fd

    # Step 13 (P13): the 7 used columns from ".00" text to whole numbers
    total, per = 0, []
    for c in WHOLE:
        K[c], k = whole_numbers(K[c], c)
        total += k
        per.append(f"{c} {k:,}")
    for c in ["Cancelled", "Diverted"]:
        if K[c].isna().any() or not K[c].isin([0, 1]).all():
            stop(f"{c} holds a value other than 0 or 1.")
    if not K.DivReachedDest.dropna().isin([0, 1]).all():
        stop("DivReachedDest holds a value other than 0 or 1.")
    report("13 (P13)", "check every value of the 7 used number columns ends in .00, then store them as "
           "whole numbers (Cancelled, Diverted and DivReachedDest as 0/1)", n, n, values=total)
    print("    by column: " + "; ".join(per))
    expect("values stored as whole numbers", total, 916_441)

    # Step 14 (P14): identifiers stay text
    report("14 (P14)", "DOT_ID_Reporting_Airline, OriginAirportID and Flight_Number_Reporting_Airline "
           "stay text", n, n, values=0)

    # Step 4 (P3): cancelled flights keep DepDelay as recorded
    canc = K.Cancelled == 1
    odd = K[canc & (K.DepTime != "") & K.DepDelay.isna()]
    report("4 (P3)", "cancelled flights keep DepDelay as recorded", n, n, values=0)
    expect("cancelled flights with a DepTime", int((canc & (K.DepTime != "")).sum()), 63)
    expect("cancelled flights with a DepDelay", int((canc & K.DepDelay.notna()).sum()), 62)
    for _, r in odd.iterrows():
        print(f"    with a DepTime but no DepDelay: {r.Reporting_Airline} {r.Flight_Number_Reporting_Airline} "
              f"from {r.Origin} on {r.FlightDate:%Y-%m-%d}")

    # Steps 3, 5, 6, 7, 9, 10: option (a), no change; none of these values feeds the table
    for step, what in [("3 (P2)", "2400 in DepTime, WheelsOff, WheelsOn and ArrTime left as written (none is used)"),
                       ("5 (P4)", "routes with two distances left as written (Distance is not read)"),
                       ("6 (P5)", "ArrDel15 left missing where empty (not read)"),
                       ("7 (P6)", "DepDel15 left missing where empty (not read)"),
                       ("9 (P8)", "the 655 mph row left as written (Distance and AirTime are not read)"),
                       ("10 (P9)", "DivAirportLandings = 9 left as written, UNDOCUMENTED (not read)")]:
        report(step, what, n, n, values=0)
    return K


def flight_times(K):
    n = len(K)
    sched_arr, act_arr, normal, div_ok, next_day = landing_times(
        K.FlightDate, hhmm_minutes(K.CRSDepTime, "CRSDepTime"), hhmm_minutes(K.CRSArrTime, "CRSArrTime"),
        K.ArrDelay, K.DivArrDelay, K.Cancelled, K.Diverted, K.DivReachedDest)
    K["sched_arr"], K["act_arr"] = sched_arr, act_arr
    K["lands"], K["div_ok"] = normal | div_ok, div_ok

    # Step 21: scheduled arrival
    report("21", "scheduled arrival = FlightDate + CRSArrTime, plus one day when CRSArrTime is earlier "
           "than CRSDepTime", n, n, values=n)
    expect("flights moved to the next day", int(next_day.sum()), 3_449)

    # Step 22: landing
    report("22", "landing = scheduled arrival + ArrDelay, or + DivArrDelay for diverted flights that "
           "reached LAS", n, n, values=int(K.lands.sum()))
    if K.loc[K.lands, "act_arr"].isna().any():
        stop("a landing flight has no landing time.")
    expect("landings of flights neither cancelled nor diverted", int(normal.sum()), 182_173)
    expect("landings of diverted flights that reached LAS", int(div_ok.sum()), 210)
    expect("cancelled flights (do not land)", int((K.Cancelled == 1).sum()), 1_398)
    expect("other diverted flights (do not land)", int(((K.Diverted == 1) & ~div_ok).sum()), 12)

    # Step 23: departure times, on the LAS clock
    K["sched_dep"] = K.sched_arr - pd.to_timedelta(K.CRSElapsedTime.astype("float64"), unit="m")
    K["act_dep"] = K.sched_dep + pd.to_timedelta(K.DepDelay.astype("float64"), unit="m")
    report("23", "scheduled departure = scheduled arrival − CRSElapsedTime; actual departure = scheduled "
           "departure + DepDelay (both on the LAS clock)", n, n, values=n)
    expect("flights with CRSElapsedTime missing, zero or negative",
           int((K.CRSElapsedTime.isna() | (K.CRSElapsedTime <= 0)).sum()), 0)
    return K


# ---------------------------------------------------------------------------
# T-100 passengers per flight
# ---------------------------------------------------------------------------
def read_t100():
    T = pd.read_csv(io.BytesIO(raw_files.read_t100()), dtype=str, keep_default_na=False)
    n0 = len(T)
    report("16 (P16)", "read the T-100 file with every value as text; AIRLINE_ID, ORIGIN_AIRPORT_ID and "
           "DEST_AIRPORT_ID stay text", n0, n0, values=0)
    expect("T-100 rows read", n0, 455_832)
    COUNT["T-100 rows read"] = n0
    TF = T[T.CLASS == "F"]
    report("R3", "keep T-100 rows with CLASS = F (Scheduled Passenger/ Cargo Service)", n0, len(TF))
    expect("class F rows", len(TF), 358_904)
    COUNT["class F"] = len(TF)
    TT = TF[TF.DEST_AIRPORT_ID == LAS_ID].copy()
    report("R4", "keep class F rows into LAS (DEST_AIRPORT_ID = 12889)", len(TF), len(TT))
    expect("class F rows into LAS", len(TT), 7_333)
    COUNT["class F into LAS"] = len(TT)

    # Step 15 (P15)
    total = 0
    for c in ["PASSENGERS", "DEPARTURES_PERFORMED"]:
        TT[c], k = whole_numbers(TT[c], c)
        total += k
    report("15 (P15)", "check PASSENGERS and DEPARTURES_PERFORMED end in .00, then store them as whole numbers",
           len(TT), len(TT), values=total)
    expect("T-100 values stored as whole numbers", total, 14_666)

    # Step 8 (P7)
    same = TT.ORIGIN_AIRPORT_ID == TT.DEST_AIRPORT_ID
    report("8 (P7)", "keep the LAS-to-LAS rows in the sums", len(TT), len(TT), values=0)
    expect("LAS-to-LAS rows", int(same.sum()), 14)
    expect("LAS-to-LAS passengers", int(TT.loc[same, "PASSENGERS"].sum()), 121)

    # Step 2 (P1)
    S = TT.groupby(["AIRLINE_ID", "ORIGIN_AIRPORT_ID", "YEAR", "MONTH"], as_index=False)[
        ["PASSENGERS", "DEPARTURES_PERFORMED"]].sum()
    zero = S.DEPARTURES_PERFORMED == 0
    S["est_pax"] = (S.PASSENGERS / S.DEPARTURES_PERFORMED.where(~zero)).astype("float64")
    report("2 (P1)", "sum PASSENGERS and DEPARTURES_PERFORMED by AIRLINE_ID, ORIGIN_AIRPORT_ID, YEAR and "
           "MONTH; passengers per flight = PASSENGERS ÷ DEPARTURES_PERFORMED", len(TT), len(S))
    expect("route-months", len(S), 3_136)
    COUNT["route-months"] = len(S)
    print(f"    route-months with 0 departures performed (no rate): {int(zero.sum()):,}")
    return S


def join(F, S):
    """Step 19: one many-to-one join. The 6 December 2024 flights use their route's January 2025 rate."""
    n = len(F)
    dec = F.source_month == "2024-12"
    F["t100_year"] = F.Year.where(~dec, "2025")
    F["t100_month"] = F.Month.where(~dec, "1")
    J = F.merge(S, how="left", left_on=["DOT_ID_Reporting_Airline", "OriginAirportID", "t100_year", "t100_month"],
                right_on=["AIRLINE_ID", "ORIGIN_AIRPORT_ID", "YEAR", "MONTH"], validate="many_to_one",
                indicator=True)
    report("19", "join each flight to its route-month's passengers per flight (December 2024 flights: "
           "January 2025)", n, len(J))
    expect("flights joined (rows out)", len(J), 183_793)
    expect("flights without a passenger estimate", int(J.est_pax.isna().sum()), 0)
    subset = (J.source_month != "2024-12") | (J.sched_arr >= YEAR_START)
    expect("the prompt 6 subset (dated 2025, or December 2024 scheduled to land in 2025)", int(subset.sum()), 183_788)
    expect("flights in that subset with a passenger estimate", int((subset & J.est_pax.notna()).sum()), 183_788)
    used = set(zip(J.AIRLINE_ID, J.ORIGIN_AIRPORT_ID, J.YEAR, J.MONTH))
    unl = S[[k not in used for k in zip(S.AIRLINE_ID, S.ORIGIN_AIRPORT_ID, S.YEAR, S.MONTH)]]
    expect("route-months linked to no kept flight", len(unl), 359)
    expect("passengers on those route-months", int(unl.PASSENGERS.sum()), 461_861)
    expect("class F passengers into LAS, all route-months", int(S.PASSENGERS.sum()), 24_762_353)
    return J.drop(columns=["_merge"])


def build_flights():
    """Every flight-level step, from the raw files to one row per kept flight with its times and
    passenger estimate. Nothing is saved here."""
    K = clean_ontime(keep_rows(read_ontime()))
    K = flight_times(K)
    S = read_t100()
    return join(K, S)


# ---------------------------------------------------------------------------
# The hourly table
# ---------------------------------------------------------------------------
def holiday_dates():
    """2025 dates in the OPM federal-holiday calendar file."""
    entries = []
    with open(HOLIDAYS, encoding="utf-8") as fh:
        for line in fh:
            m = re.match(r"DTSTART;VALUE=DATE:(2025\d{4})", line.strip())
            if m:
                entries.append(pd.Timestamp(m.group(1)).date())
    return entries


def build_hours(F):
    hours = pd.date_range(YEAR_START, LAST_HOUR, freq="h")
    H = pd.DataFrame({"hour_start": hours})
    report("20", "make the 8,760 local clock hours of 2025 (naive clock time, as in prompts 4 to 7)", 0, len(H))
    expect("hours", len(H), 8_760)

    # Step 11 (P10 + P11): each side counts only in the 2025 hours it falls in; no row is dropped
    F["sched_hour"] = F.sched_arr.dt.floor("h")
    F["land_hour"] = F.act_arr.dt.floor("h").where(F.lands)
    in_s = F.sched_hour.between(hours[0], hours[-1])
    in_l = F.lands & F.land_hour.between(hours[0], hours[-1])
    report("11 (P10 + P11)", "count each flight only in the 2025 hours it falls in, scheduled and landing "
           "sides separately", len(F), len(F), values=0)
    expect("flights scheduled to land before 2025", int((F.sched_arr < YEAR_START).sum()), 5)
    expect("flights scheduled to land in 2026 (P10)", int((F.sched_arr >= YEAR_END).sum()), 8)
    expect("flights landing in 2026 (P11)", int((F.lands & (F.act_arr >= YEAR_END)).sum()), 10)
    expect("flights scheduled in 2025 that landed in 2024", int((in_s & F.lands & (F.act_arr < YEAR_START)).sum()), 1)

    # Step 25: scheduled flights and their estimated passengers, cancelled and diverted included
    g = F[in_s].groupby("sched_hour")
    H["scheduled"] = g.size().reindex(hours, fill_value=0).to_numpy()
    H["est_sched_pax"] = g.est_pax.sum().reindex(hours, fill_value=0.0).to_numpy()
    report("25", "scheduled = flights scheduled to land in the hour (cancelled and diverted included); "
           "est_sched_pax = their estimated passengers", len(H), len(H), values=len(H) * 2)
    expect("flights scheduled in 2025 hours", int(H.scheduled.sum()), 183_780)
    expect("hours with no scheduled arrival", int((H.scheduled == 0).sum()), 1_508)
    expect("est_sched_pax over the year (rounded)", round(H.est_sched_pax.sum()), 24_460_458)

    # Step 26: landings, diverted flights that reached LAS included
    lg = F[in_l].groupby("land_hour")
    H["landed"] = lg.size().reindex(hours, fill_value=0).to_numpy()
    H["est_landed_pax"] = lg.est_pax.sum().reindex(hours, fill_value=0.0).to_numpy()
    report("26", "landed = flights landing in the hour (diverted flights that reached LAS included); "
           "est_landed_pax = their estimated passengers", len(H), len(H), values=len(H) * 2)
    expect("landings in 2025 hours", int(H.landed.sum()), 182_372)
    expect("est_landed_pax over the year (rounded)", round(H.est_landed_pax.sum()), 24_272_280)

    # Step 24: status at the decision time, two hours before the hour, strictly before
    F["decision"] = F.sched_hour - pd.Timedelta(hours=2)
    F["departed"] = F.act_dep < F.decision                       # no DepDelay: never departed
    F["overdue"] = (F.sched_dep < F.decision) & ~F.departed
    g = F[in_s].groupby("sched_hour")
    H["departed"] = g.departed.sum().reindex(hours, fill_value=0).to_numpy()
    H["overdue"] = g.overdue.sum().reindex(hours, fill_value=0).to_numpy()
    report("24", "of the flights scheduled in the hour: departed = actual departure strictly before the "
           "decision time; overdue = scheduled departure strictly before it, not departed", len(H), len(H),
           values=len(H) * 2)
    expect("departed by the decision time, over the year", int(H.departed.sum()), 86_639)
    expect("overdue at the decision time, over the year", int(H.overdue.sum()), 8_135)

    # Step 27
    H["pax_gap"] = H.est_landed_pax - H.est_sched_pax
    report("27", "pax_gap = est_landed_pax − est_sched_pax", len(H), len(H), values=len(H))
    expect("hours with pax_gap missing", int(H.pax_gap.isna().sum()), 0)
    expect("mean pax_gap (2 decimals)", round(H.pax_gap.mean(), 2), -21.48)

    # Step 28
    F["cxl_div"] = ((F.Cancelled == 1) | (F.Diverted == 1)).astype("int64")
    H["any_cxl_div"] = F[in_s].groupby("sched_hour").cxl_div.max().reindex(hours, fill_value=0).to_numpy()
    report("28", "any_cxl_div = 1 if any flight scheduled in the hour was cancelled or diverted", len(H), len(H),
           values=len(H))
    expect("hours with any_cxl_div = 1", int(H.any_cxl_div.sum()), 1_113)

    # Step 29
    entries = holiday_dates()
    H["holiday"] = H.hour_start.dt.date.isin(set(entries)).astype("int64")
    report("29", "holiday = 1 in every hour of a 2025 date in the OPM federal-holiday calendar", len(H), len(H),
           values=len(H))
    expect("OPM entries in 2025", len(entries), 12)
    expect("OPM dates in 2025", len(set(entries)), 11)
    expect("holiday hours", int(H.holiday.sum()), 264)

    # Step 30
    H["hour"] = H.hour_start.dt.hour
    H["weekday"] = H.hour_start.dt.day_of_week + 1        # 1 = Monday ... 7 = Sunday, as in BTS L_WEEKDAYS
    H["month"] = H.hour_start.dt.month
    report("30", "hour of day (0-23), weekday (1 = Monday ... 7 = Sunday) and month (1-12) from the start "
           "of each hour", len(H), len(H), values=len(H) * 3)

    # Step 31
    report("31", "avg_depdelay_departed and avg_arrdelay_landed_prev60 are not made", len(H), len(H), values=0)

    # Step 36 (prompt 17): projected_shift. Only flights that departed strictly before the hour's
    # decision time count. A departed flight's projected arrival = scheduled arrival + DepDelay.
    # Shifting in: departed flights scheduled for another hour whose projected arrival is in this hour.
    # Shifting out: departed flights scheduled for this hour whose projected arrival is in another hour.
    # Flights with no DepDelay never count as departed, so they are never part of it.
    two_hours = pd.Timedelta(hours=2)
    F["proj_arr"] = F.sched_arr + pd.to_timedelta(F.DepDelay.astype("float64"), unit="m")
    F["proj_hour"] = F.proj_arr.dt.floor("h")
    moved = F.proj_arr.notna() & (F.proj_hour != F.sched_hour)
    shift_in = moved & (F.act_dep < F.proj_hour - two_hours) & F.proj_hour.between(hours[0], hours[-1])
    shift_out = moved & (F.act_dep < F.decision) & in_s
    pax_in = F[shift_in].groupby("proj_hour").est_pax.sum().reindex(hours, fill_value=0.0)
    pax_out = F[shift_out].groupby("sched_hour").est_pax.sum().reindex(hours, fill_value=0.0)
    H["projected_shift"] = (pax_in - pax_out).to_numpy()
    report("36", "projected_shift = estimated passengers shifting into the hour − shifting out, from flights "
           "departed strictly before the decision time (projected arrival = scheduled arrival + DepDelay)",
           len(H), len(H), values=len(H))
    expect("flights shifting in", int(shift_in.sum()), 21_293)
    expect("flights shifting out", int(shift_out.sum()), 15_665)
    expect("passengers shifting in over the year (1 decimal)", round(pax_in.sum(), 1), 3_117_724.9)
    expect("passengers shifting out over the year (1 decimal)", round(pax_out.sum(), 1), 2_296_284.7)
    expect("hours with projected_shift exactly 0", int((H.projected_shift == 0).sum()), 1_221)
    expect("hours with projected_shift missing", int(H.projected_shift.isna().sum()), 0)
    expect("mean projected_shift (2 decimals)", round(H.projected_shift.mean(), 2), 93.77)
    expect("smallest projected_shift (2 decimals)", round(H.projected_shift.min(), 2), -1_279.61)
    expect("largest projected_shift (2 decimals)", round(H.projected_shift.max(), 2), 3_397.93)
    expect("projected_shift at 2025-07-11 21:00 (1 decimal)",
           round(H.loc[H.hour_start == pd.Timestamp("2025-07-11 21:00"), "projected_shift"].iloc[0], 1), 656.0)
    COUNT["shift in"], COUNT["shift out"] = (int(shift_in.sum()), pax_in.sum()), (int(shift_out.sum()), pax_out.sum())
    return H


def finish(H):
    # Step 32
    H = H.rename(columns=RENAME)[FINAL]
    report("32", f"rename {len(RENAME)} columns: " + ", ".join(f"{a} -> {b}" for a, b in RENAME.items()),
           len(H), len(H), values=0)

    # Step 33
    ints = ["hour_of_day", "day_of_week", "month", "holiday", "scheduled_flights", "landed_flights",
            "any_cxl_div", "departed_by_decision", "overdue_at_decision"]
    decs = ["est_sched_pax", "est_landed_pax", "pax_gap", "projected_shift"]
    H[ints] = H[ints].astype("int64")
    H[decs] = H[decs].astype("float64")
    if not pd.api.types.is_datetime64_any_dtype(H.hour_start):
        stop("hour_start is not a date-time.")
    report("33", "set types: hour_start local date-time; counts and 0/1 flags whole numbers; passengers decimals",
           len(H), len(H), values=0)
    print("    " + ", ".join(f"{c} {H[c].dtype}" for c in H.columns))
    return H


def save(H, F):
    # Step 34: the plan's checks, then save
    expect("unique hours", int(H.hour_start.nunique()), 8_760)
    expect("flights joined", int(F.est_pax.notna().sum()), 183_793)
    expect("flights scheduled", int(H.scheduled_flights.sum()), 183_780)
    expect("landings", int(H.landed_flights.sum()), 182_372)
    expect("any_cxl_div hours", int(H.any_cxl_div.sum()), 1_113)
    expect("holiday hours", int(H.holiday.sum()), 264)
    expect("missing pax_gap", int(H.pax_gap.isna().sum()), 0)
    expect("columns", H.shape[1], 14)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    H.to_csv(OUT, index=False, date_format="%Y-%m-%d %H:%M")
    report("34", f"save {OUT.relative_to(ROOT)}", len(H), len(H))
    print(f"    {len(H):,} rows x {H.shape[1]} columns")


def main():
    F = build_flights()
    H = finish(build_hours(F))
    save(H, F)
    c = COUNT
    print("\nAccounting:")
    print(f"    on-time rows {c['on-time rows read']:,} -> {c['Dest = LAS']:,} with Dest = LAS -> "
          f"{c['kept flights']:,} kept flights -> {len(H):,} hours")
    print(f"    T-100 rows {c['T-100 rows read']:,} -> {c['class F']:,} class F -> {c['class F into LAS']:,} "
          f"into LAS -> {c['route-months']:,} route-months")
    print(f"    projected_shift: {c['shift in'][1]:,.1f} passengers shifting in ({c['shift in'][0]:,} flights), "
          f"{c['shift out'][1]:,.1f} shifting out ({c['shift out'][0]:,} flights)")


if __name__ == "__main__":
    main()
