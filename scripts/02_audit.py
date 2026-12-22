"""02_audit.py: data audit of the raw data, report only (cleaning plan step 1).

Run from the project folder:   python3 scripts/02_audit.py

Reads data/raw as text (values exactly as written), keeps the rows the project uses, profiles every
column, checks for problems, and writes documentation/data_audit.md. Changes nothing in data/raw and
saves no data file. Nothing here is random.
"""
import codecs, csv, glob, io, os, re, sys, time
from html.parser import HTMLParser
import numpy as np
import pandas as pd
import pyarrow as pa, pyarrow.csv as pv, pyarrow.compute as pc

import raw_files  # finds the T-100 zip, whatever BTS named it, and checks its data file

RAW = "data/raw"
OUT = sys.argv[1] if len(sys.argv) > 1 else "documentation/data_audit.md"
ON_FL = f"{RAW}/BTS_ontime_field_list_DL_SelectFields_FGJ.html"
T_FL = f"{RAW}/BTS_T100_field_list_DL_SelectFields_FIM.html"
LAS_ID = "12889"
ID = ["FlightDate", "Reporting_Airline", "Flight_Number_Reporting_Airline", "Origin", "Dest"]
TID = ["UNIQUE_CARRIER", "AIRLINE_ID", "ORIGIN_AIRPORT_ID", "ORIGIN", "DEST_AIRPORT_ID", "DEST", "YEAR", "MONTH", "CLASS"]
# Prompt 2 (first inspection): rows in file, rows with Dest = LAS
FIRST = {(2024, 12): (590581, 15576), (2025, 1): (539747, 15004), (2025, 2): (504884, 14180), (2025, 3): (600872, 16447),
         (2025, 4): (583950, 16033), (2025, 5): (605648, 16708), (2025, 6): (611575, 15785), (2025, 7): (631428, 15724),
         (2025, 8): (602378, 14921), (2025, 9): (562439, 14405), (2025, 10): (605844, 15606), (2025, 11): (570550, 14437),
         (2025, 12): (582304, 14537)}
T100_JOIN_CHECK = 7333           # prompt 5: class F rows into LAS
SPEED_HI, SPEED_LO = 650, 100    # mph; the assistant's thresholds for "implausible" implied speed
t0 = time.time()

# ---------------------------------------------------------------- 1. Dictionary (saved field-list pages)
class FieldList(HTMLParser):
    def __init__(self):
        super().__init__(); self.rows = []; self.cur = None; self.cell = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "tr":
            self.cur = {"cells": [], "id": None, "lookup": None}
        elif self.cur is not None:
            if tag == "td": self.cell = []
            elif tag == "input" and a.get("type") == "checkbox": self.cur["id"] = a.get("id")
            elif tag == "a" and "Download_Lookup" in (a.get("href") or ""): self.cur["lookup"] = a["href"].split("Y11x72=")[-1]
    def handle_endtag(self, tag):
        if self.cur is None: return
        if tag == "td" and self.cell is not None:
            self.cur["cells"].append(re.sub(r"\s+", " ", "".join(self.cell)).strip()); self.cell = None
        elif tag == "tr":
            if self.cur["id"] and len(self.cur["cells"]) >= 2: self.rows.append(self.cur)
            self.cur = None
    def handle_data(self, d):
        if self.cell is not None: self.cell.append(d)

def field_list(path, key):
    p = FieldList(); p.feed(open(path, encoding="utf-8", errors="replace").read())
    out = {}
    for r in p.rows:
        name = r["cells"][0] if key == "label" else r["id"]
        # BTS writes lookup table names in ROT13 in its links (Y_NVecbeg_VQ = L_AIRPORT_ID)
        lk = codecs.decode(r["lookup"], "rot13").upper() if r["lookup"] else None
        out[name] = {"desc": r["cells"][1], "lookup": lk, "raw": r["lookup"]}
    return out

DICT_ON, DICT_T = field_list(ON_FL, "label"), field_list(T_FL, "id")
LOOK = {}
def codes(name):
    if name not in LOOK:
        p = f"{RAW}/{name}.csv"
        # codes are plain ASCII; a few descriptions are not UTF-8, so unreadable bytes are replaced (descriptions are not used)
        LOOK[name] = set(pd.read_csv(p, dtype=str, keep_default_na=False, encoding="utf-8", encoding_errors="replace")["Code"]) if os.path.exists(p) else None
    return LOOK[name]

# ---------------------------------------------------------------- 2. On-time: read as text, keep Dest = LAS
def ym(p):
    m = re.search(r"_(\d{4})_(\d{1,2})\.csv$", p); return (int(m.group(1)), int(m.group(2)))
files = sorted((f for f in glob.glob(f"{RAW}/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_*.csv")
                if (2024, 12) <= ym(f) <= (2025, 12)), key=ym)
assert len(files) == 13, files
hdr = next(csv.reader(open(files[0], encoding="utf-8")))
assert hdr[-1] == ""                       # every line ends in a comma: a 110th, unnamed column
NAMES = hdr[:-1] + ["Unnamed: 109"]

def quoted_flags(line):
    """For one CSV line, whether each field is written inside double quotes."""
    line = line.rstrip("\r\n"); flags = []; i = 0; n = len(line)
    while True:
        if i < n and line[i] == '"':
            i += 1
            while True:
                j = line.index('"', i)
                if j + 1 < n and line[j + 1] == '"': i = j + 2
                else: i = j + 1; break
            flags.append(True)
        else:
            j = line.find(",", i); j = n if j == -1 else j
            flags.append(False); i = j
        if i >= n: break
        i += 1
        if i == n: flags.append(False); break
    return flags

QSAMPLE = 2000
qn = np.zeros(len(NAMES), int); qlines = 0
parts, per_file = [], []
for f in files:
    h = next(csv.reader(open(f, encoding="utf-8")))
    assert h == hdr, f"header differs: {f}"
    with open(f, encoding="utf-8") as fh:
        next(fh)
        for i, line in enumerate(fh):
            if i >= QSAMPLE: break
            fl = quoted_flags(line); assert len(fl) == len(NAMES), (f, i, len(fl))
            qn += np.array(fl, int); qlines += 1
    t = pv.read_csv(f, read_options=pv.ReadOptions(column_names=NAMES, skip_rows=1, block_size=1 << 26),
                    convert_options=pv.ConvertOptions(column_types={n: pa.string() for n in NAMES},
                                                      strings_can_be_null=False, quoted_strings_can_be_null=False))
    d = t.filter(pc.equal(t["Dest"], "LAS")).to_pandas()
    d["_src"] = "%d-%02d" % ym(f)
    per_file.append((ym(f), t.num_rows, len(d))); parts.append(d)
QUOTE_ON = {c: ("quoted" if qn[i] == qlines else "unquoted" if qn[i] == 0 else "mixed") for i, c in enumerate(NAMES)}
A = pd.concat(parts, ignore_index=True)
print(f"on-time read: {sum(r for _, r, _ in per_file):,} rows, LAS {len(A):,} ({time.time()-t0:.0f}s)")

def num(s): return pd.to_numeric(s.where(s != ""), errors="coerce")
def hhmm_min(s):
    v = num(s); return (v // 100) * 60 + v % 100

def arrivals(D):
    """Scheduled and actual landing at LAS, by the rules of prompts 4 and 6."""
    fdate = pd.to_datetime(D.FlightDate, format="%Y-%m-%d", errors="coerce")
    ca, cd = num(D.CRSArrTime), num(D.CRSDepTime)
    sched = fdate + pd.to_timedelta(hhmm_min(D.CRSArrTime) + 1440 * (ca < cd), unit="m")
    canc, div, reach = num(D.Cancelled), num(D.Diverted), num(D.DivReachedDest)
    normal = (canc == 0) & (div == 0); divok = (div == 1) & (reach == 1)
    act = sched + pd.to_timedelta(num(D.ArrDelay).where(normal, num(D.DivArrDelay).where(divok)), unit="m")
    return sched, act, normal | divok

sched, act, lands = arrivals(A)
is_dec = A._src == "2024-12"
dec_sched25 = is_dec & (sched >= "2025-01-01")
dec_land25 = is_dec & lands & (act >= "2025-01-01")
keep = ~is_dec | dec_sched25 | dec_land25
DEC_KEPT = A[is_dec & keep].copy()
DEC_KEPT["Scheduled landing"] = sched[is_dec & keep].dt.strftime("%Y-%m-%d %H:%M")
DEC_KEPT["Actual landing"] = act[is_dec & keep].dt.strftime("%Y-%m-%d %H:%M").fillna("")
DEC_KEPT["Why kept"] = np.select([dec_sched25[is_dec & keep] & dec_land25[is_dec & keep], dec_sched25[is_dec & keep]],
                                 ["scheduled and landed in 2025", "scheduled to land in 2025"], "landed in 2025")
K = A[keep].reset_index(drop=True)
SA, AA, LD = sched[keep].reset_index(drop=True), act[keep].reset_index(drop=True), lands[keep].reset_index(drop=True)
NK = len(K)
kept_by_month = K._src.value_counts()

# ---------------------------------------------------------------- 3. T-100: read as text, keep CLASS F into LAS
tname = raw_files.T100_MEMBER; traw = raw_files.read_t100()
T = pd.read_csv(io.BytesIO(traw), dtype=str, keep_default_na=False)
T_HAS_QUOTES = b'"' in traw
TF = T[T.CLASS == "F"]
TT = T[(T.CLASS == "F") & (T.DEST_AIRPORT_ID == LAS_ID)].reset_index(drop=True)
NT = len(TT)
QUOTE_T = {c: ("quoted" if T_HAS_QUOTES else "unquoted") for c in T.columns}
print(f"T-100: {len(T):,} rows, class F {len(TF):,}, class F into {LAS_ID}: {NT:,}")

# ---------------------------------------------------------------- 4. Column profiles
NUM_ON = ["DepDelay", "DepDelayMinutes", "TaxiOut", "TaxiIn", "ArrDelay", "ArrDelayMinutes", "CRSElapsedTime",
          "ActualElapsedTime", "AirTime", "Flights", "Distance", "CarrierDelay", "WeatherDelay", "NASDelay",
          "SecurityDelay", "LateAircraftDelay", "TotalAddGTime", "LongestAddGTime", "DivAirportLandings",
          "DivActualElapsedTime", "DivArrDelay", "DivDistance"] + \
         [f"Div{i}{x}" for i in range(1, 6) for x in ("TotalGTime", "LongestGTime")]
NUM_T = ["DEPARTURES_SCHEDULED", "DEPARTURES_PERFORMED", "SEATS", "PASSENGERS"]
TIME_ON = [c for c in NAMES if c in DICT_ON and "hhmm" in DICT_ON[c]["desc"]]
TIME_CHECK = TIME_ON + ["FirstDepTime"]   # its dictionary entry names a time but gives no format
YESNO = ["Cancelled", "Diverted", "ArrDel15", "DepDel15"]
INDICATOR = [c for c in NAMES if c in DICT_ON and "(1=Yes)" in DICT_ON[c]["desc"]]
INT_RE, DEC_RE = r"-?\d+", r"-?\d+\.\d+"
PD_NA = {"#N/A", "#N/A N/A", "#NA", "-1.#IND", "-1.#QNAN", "-NaN", "-nan", "1.#IND", "1.#QNAN", "<NA>", "N/A", "NA",
         "NULL", "NaN", "None", "n/a", "nan", "null"}

def stored_as(s, q, is_time):
    v = s[s != ""]
    qt = {"quoted": "in quotes", "unquoted": "no quotes", "mixed": "mixed quoting"}[q]
    if v.empty: return f"always empty ({qt})"
    if v.str.fullmatch(r"\d{4}-\d{2}-\d{2}").all(): k = "date text yyyy-mm-dd"
    elif is_time and v.str.fullmatch(r"\d{4}").all(): k = "4-digit hhmm text"
    elif v.str.fullmatch(INT_RE).all(): k = "whole numbers"
    elif v.str.fullmatch(DEC_RE).all():
        dp = sorted(v.str.extract(r"\.(\d+)$")[0].str.len().unique()); k = f"numbers with {', '.join(map(str, dp))} decimals"
    elif v.str.fullmatch(f"{INT_RE}|{DEC_RE}").all(): k = "numbers"
    else: k = "text"
    return f"{k} ({qt})"

def pandas_type(s):
    v = s[s != ""]
    if v.empty: return "float64"
    if v.str.fullmatch(INT_RE).all(): return "int64" if len(v) == len(s) else "float64"
    if v.str.fullmatch(f"{INT_RE}|{DEC_RE}").all(): return "float64"
    return "str"

def fmt_n(x):
    if pd.isna(x): return ""
    x = float(x); return f"{int(x):,}" if x.is_integer() else f"{x:,.2f}"
def pct(a, b):
    a = int(a)
    if b == 0: return "–"
    p = 100 * a / b
    s = "0%" if a == 0 else (f"{p:.1f}%" if p >= 0.1 else f"{p:.3f}%")
    return f"{s} ({a:,} of {b:,})"

def lk_name(d):
    # the ROT13 rule gives L_DISTANCE_GROUP_SVQ for one link, which is not a clear name: show the page's link code instead
    return f"link code {d['raw']} (name not decoded)" if d["lookup"].endswith("_SVQ") else d["lookup"]
def dict_text(dic, c):
    d = dic.get(c)
    if d is None: return "UNDOCUMENTED"
    t = f"\"{d['desc']}\""
    if d["lookup"]:
        t += f" Lookup table: {lk_name(d)}" + (" (saved)" if codes(d["lookup"]) is not None else " (not saved in data/raw)")
    return t

def profile(df, cols, dic, numeric, quoting, times):
    n = len(df); main, nums, cats = [], [], []
    for c in cols:
        s = df[c]; v = s[s != ""]
        main.append([f"`{c}`", dict_text(dic, c), stored_as(s, quoting[c], c in times), pandas_type(s),
                     pct((s == "").sum(), n), f"{v.nunique():,}"])
        if c in numeric:
            x = pd.to_numeric(v, errors="coerce"); k = int(x.notna().sum())
            nums.append([f"`{c}`", f"{k:,}", fmt_n(x.min()), fmt_n(x.median()), f"{x.mean():,.2f}" if k else "",
                         fmt_n(x.max()), f"{len(v) - k:,}"])
        else:
            vc = v.value_counts(); vc = vc.sort_index().sort_values(ascending=False, kind="stable").head(5)
            cats.append([f"`{c}`", "; ".join(f"`{i}` ({k:,})" for i, k in vc.items()) if len(vc) else "(empty in every kept row)"])
    return main, nums, cats

PROF_ON = profile(K, NAMES, DICT_ON, NUM_ON, QUOTE_ON, TIME_ON)
PROF_T = profile(TT, list(T.columns), DICT_T, NUM_T, QUOTE_T, [])

# ---------------------------------------------------------------- 5. Problem checks
PROB, CLEAN = [], []
def problem(sec, table, title, count, unit="rows", ex=None, detail=None, note=None, base=None, rows=None):
    if int(count) == 0:
        CLEAN.append((sec, table, title, base)); return
    PROB.append(dict(sec=sec, table=table, title=title, count=int(count), unit=unit, ex=ex, detail=detail, note=note, base=base,
                     rows=None if rows is None else int(rows)))
def cnt(p):
    u, c = p["unit"], p["count"]
    if c == 1 and u.endswith("s") and " " not in u: u = u[:-1]
    t = f"{c:,} {u}"
    if p["rows"] is not None: t += f" in {p['rows']:,} row" + ("" if p["rows"] == 1 else "s")
    if p["base"]: t += f" ({p['base']})"
    return t
def exo(mask, cols, n=3, frame=None):
    frame = K if frame is None else frame
    return frame.loc[mask, ID + [c for c in cols if c not in ID]].head(n)
def ext(mask, cols, n=3):
    return TT.loc[mask, TID + [c for c in cols if c not in TID]].head(n)
def mdt(header, rows, right=()):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---:" if i in right else "---" for i in range(len(header))) + "|"]
    out += ["| " + " | ".join(str(x).replace("|", "\\|").replace("\n", " ") for x in r) + " |" for r in rows]
    return "\n".join(out)

canc, div = num(K.Cancelled), num(K.Diverted)
normal = (canc == 0) & (div == 0)
ON = f"of {NK:,} kept on-time rows"; TB = f"of {NT:,} kept T-100 rows"

# 3.1 Duplicated identifiers
m = K.duplicated(ID, keep=False)
problem("dup", "On-time", "Rows sharing the flight identifier (FlightDate + Reporting_Airline + Flight_Number_Reporting_Airline + Origin + Dest)",
        m.sum(), ex=K[m].sort_values(ID, kind="stable")[ID + ["CRSDepTime", "DepTime", "CRSArrTime", "Tail_Number", "Cancelled", "Diverted"]].head(3),
        detail=f"{K[m].groupby(ID).ngroups:,} identifier values are each shared by more than one row." if m.any() else None, base=ON)
m = K[NAMES].duplicated(keep=False)
problem("dup", "On-time", "Rows identical in all 110 columns", m.sum(), ex=exo(m, ["CRSDepTime", "Tail_Number"]), base=ON)
m = TT.duplicated(TID, keep=False)
g = TT[m].groupby(TID).size() if m.any() else pd.Series(dtype=int)
problem("dup", "T-100", "Rows sharing carrier + origin + destination + year + month + class (UNIQUE_CARRIER, AIRLINE_ID, ORIGIN_AIRPORT_ID, ORIGIN, DEST_AIRPORT_ID, DEST, YEAR, MONTH, CLASS)",
        m.sum(), ex=(TT.loc[(TT[TID] == pd.Series(g[g >= 3].index[0] if (g >= 3).any() else g.index[0], index=TID)).all(axis=1), TID + NUM_T].head(3)
                     if m.any() else None),
        detail=(f"{len(g):,} identifier values are each shared by 2 to {g.max()} rows "
                f"({', '.join(f'{k} rows: {v:,} values' for k, v in g.value_counts().sort_index().items())})." if m.any() else None),
        note="Your prompt expects this: the file has no aircraft-type column, so several rows can share these values.", base=TB)
m = TT.duplicated(keep=False)
problem("dup", "T-100", "Rows identical in all 13 columns", m.sum(), ex=TT[m].sort_values(list(TT.columns), kind="stable").head(3), base=TB)

# 3.2 Impossible or implausible values
def valid_hhmm(s):
    ok4 = s.str.fullmatch(r"\d{4}")
    hh = pd.to_numeric(s.str[:2].where(ok4), errors="coerce"); mm = pd.to_numeric(s.str[2:].where(ok4), errors="coerce")
    return ok4 & (hh <= 23) & (mm <= 59)
def long_examples(masks, extra=None, n=3):
    pairs = sorted((i, c) for c, mk in masks.items() for i in K.index[mk][:n])[:n]
    rows = []
    for i, c in pairs:
        r = K.loc[i, ID].tolist() + [f"`{c}`", K.at[i, c]]
        rows.append(r)
    return pd.DataFrame(rows, columns=ID + ["Column", "Value"])
m2400 = {c: K[c] == "2400" for c in TIME_CHECK}
mbad = {c: (K[c] != "") & ~valid_hhmm(K[c]) & (K[c] != "2400") for c in TIME_CHECK}
tbl = [[f"`{c}`" + (" (format not stated in the dictionary)" if c not in TIME_ON else ""), f"{(K[c] != '').sum():,}", f"{m2400[c].sum():,}", f"{mbad[c].sum():,}"] for c in TIME_CHECK]
time_tbl = mdt(["Time column", "Values present", "2400", "Not valid hhmm"], tbl, right=(1, 2, 3))
any2400 = np.logical_or.reduce(list(m2400.values())); anybad = np.logical_or.reduce(list(mbad.values()))
problem("imp", "On-time", "Time columns holding 2400", sum(v.sum() for v in m2400.values()), unit="values", rows=any2400.sum(),
        detail="By column:\n\n" + time_tbl, ex=long_examples({c: v for c, v in m2400.items() if v.any()}), base=ON)
problem("imp", "On-time", "Time values that are not valid hhmm (not 4 digits, hour above 23 or minute above 59; 2400 counted above)",
        sum(v.sum() for v in mbad.values()), unit="values", rows=anybad.sum(), detail=("By column:\n\n" + time_tbl) if anybad.any() else None,
        ex=long_examples({c: v for c, v in mbad.items() if v.any()}), base=ON)

mm_ = {c: normal & (K[c] == "") for c in ["ArrDelay", "ArrTime", "DepDelay"]}
m = mm_["ArrDelay"] | mm_["ArrTime"] | mm_["DepDelay"]
problem("imp", "On-time", "Flights neither cancelled nor diverted with no ArrDelay, ArrTime or DepDelay", m.sum(),
        detail="Missing " + ", ".join(f"`{c}`: {v.sum():,}" for c, v in mm_.items()) + f" (of {int(normal.sum()):,} rows neither cancelled nor diverted).",
        ex=exo(m, ["Cancelled", "Diverted", "DepTime", "DepDelay", "ArrTime", "ArrDelay"]), base=ON)
cd_ = {"DepTime": (canc == 1) & (K.DepTime != ""), "ArrTime": (canc == 1) & (K.ArrTime != "")}
m = cd_["DepTime"] | cd_["ArrTime"]
problem("imp", "On-time", "Cancelled flights with a DepTime or ArrTime", m.sum(),
        detail=f"With a DepTime: {cd_['DepTime'].sum():,}; with an ArrTime: {cd_['ArrTime'].sum():,} (of {int((canc == 1).sum()):,} cancelled rows).",
        ex=exo(m, ["Cancelled", "CancellationCode", "CRSDepTime", "DepTime", "DepDelay", "ArrTime"]), base=ON)
m = (div == 1) & (K.DivReachedDest == "")
problem("imp", "On-time", "Diverted flights with DivReachedDest missing", m.sum(),
        detail=f"Of {int((div == 1).sum()):,} diverted rows.", ex=exo(m, ["Diverted", "DivReachedDest", "DivAirportLandings", "Div1Airport", "DivArrDelay"]), base=ON)

crs, ae, at = num(K.CRSElapsedTime), num(K.ActualElapsedTime), num(K.AirTime)
m = (crs <= 0) | (K.CRSElapsedTime == "")
problem("imp", "On-time", "CRSElapsedTime zero, negative or missing", m.sum(),
        detail=f"Zero: {(crs == 0).sum():,}; negative: {(crs < 0).sum():,}; missing: {(K.CRSElapsedTime == '').sum():,}.",
        ex=exo(m, ["CRSDepTime", "CRSArrTime", "CRSElapsedTime"]), base=ON)
m = ae <= 0
problem("imp", "On-time", "ActualElapsedTime zero or negative", m.sum(), detail=f"Zero: {(ae == 0).sum():,}; negative: {(ae < 0).sum():,}.",
        ex=exo(m, ["DepTime", "ArrTime", "ActualElapsedTime", "AirTime"]), base=ON)
m = at <= 0
problem("imp", "On-time", "AirTime zero or negative", m.sum(), detail=f"Zero: {(at == 0).sum():,}; negative: {(at < 0).sum():,}.",
        ex=exo(m, ["WheelsOff", "WheelsOn", "AirTime", "ActualElapsedTime"]), base=ON)

arr, dep = num(K.ArrDelay), num(K.DepDelay)
DCOLS_A = ["CRSArrTime", "ArrTime", "ArrDelay", "CRSDepTime", "DepTime", "DepDelay", "Cancelled", "Diverted"]
m = arr.abs() > 1440
problem("imp", "On-time", "ArrDelay beyond 24 hours (more than 1,440 minutes late or early)", m.sum(),
        detail=f"Late by more than 1,440: {(arr > 1440).sum():,}; early by more than 1,440: {(arr < -1440).sum():,}.", ex=exo(m, DCOLS_A), base=ON)
m = dep.abs() > 1440
problem("imp", "On-time", "DepDelay beyond 24 hours (more than 1,440 minutes late or early)", m.sum(),
        detail=f"Late by more than 1,440: {(dep > 1440).sum():,}; early by more than 1,440: {(dep < -1440).sum():,}.", ex=exo(m, DCOLS_A), base=ON)
TOP_ARR = K.loc[arr.nlargest(10).index, ID + DCOLS_A[:6]]
TOP_DEP = K.loc[dep.nlargest(10).index, ID + DCOLS_A[:6]]

def clock_check(t_col, c_col, d_col):
    t, c, d = K[t_col], K[c_col], num(K[d_col])
    ev = (valid_hhmm(t) | (t == "2400")) & (valid_hhmm(c) | (c == "2400")) & d.notna()
    raw = hhmm_min(t) - hhmm_min(c)
    disc = (d - raw) % 1440
    disc = disc.where(disc <= 720, disc - 1440)
    return ev, ev & (disc != 0), raw, disc
def clock_examples(bad, t_col, c_col, d_col, raw, disc):
    e = exo(bad, [c_col, t_col, d_col]).copy()
    e[f"{t_col} − {c_col} (min)"] = raw[e.index].map(fmt_n); e[f"{d_col} minus that, after allowing for midnight (min)"] = disc[e.index].map(fmt_n)
    return e
ev, bad, raw, disc = clock_check("ArrTime", "CRSArrTime", "ArrDelay")
dv = disc[bad].value_counts().sort_index()
problem("imp", "On-time", "ArrDelay not equal to ArrTime minus CRSArrTime, after allowing for midnight", bad.sum(),
        detail=f"Checked on {int(ev.sum()):,} rows with all three present and valid. Size of the difference, in minutes: "
               + "; ".join(f"{fmt_n(k)}: {v:,} rows" for k, v in dv.head(12).items()) + ("; …" if len(dv) > 12 else "") + ".",
        ex=clock_examples(bad, "ArrTime", "CRSArrTime", "ArrDelay", raw, disc), base=ON)
ev2, bad2, raw2, disc2 = clock_check("DepTime", "CRSDepTime", "DepDelay")
dv2 = disc2[bad2].value_counts().sort_index()
problem("imp", "On-time", "DepDelay not equal to DepTime minus CRSDepTime, after allowing for midnight (same check, for departures)", bad2.sum(),
        detail=f"Checked on {int(ev2.sum()):,} rows. Size of the difference, in minutes: "
               + "; ".join(f"{fmt_n(k)}: {v:,} rows" for k, v in dv2.head(12).items()) + ("; …" if len(dv2) > 12 else "") + ".",
        ex=clock_examples(bad2, "DepTime", "CRSDepTime", "DepDelay", raw2, disc2), base=ON)

def dist_examples(multi):
    if not len(multi): return None
    sub = K[K.Origin == sorted(multi)[0]]
    first = sub.drop_duplicates("Distance").index.tolist()
    rest = [i for i in sub.index if i not in first][:max(0, 3 - len(first))]
    return K.loc[sorted(first + rest)[:3], ID + ["OriginAirportID", "Distance", "DistanceGroup"]]
dist = K.Distance.where(K.Distance != "")
nd = dist.groupby(K.Origin).nunique()
multi = nd[nd > 1].index
m = K.Origin.isin(multi)
dd = [[f"`{o}`", "; ".join(f"{fmt_n(float(x))} miles ({k:,} rows)" for x, k in K.loc[K.Origin == o, "Distance"].value_counts().sort_index().items())]
      for o in multi]
problem("imp", "On-time", "Routes (Origin to LAS) with more than one Distance", len(multi), unit="routes",
        detail=f"{m.sum():,} rows are on these routes.\n\n" + mdt(["Origin", "Distance values (rows)"], dd) if len(multi) else None,
        ex=dist_examples(multi), base=f"of {K.Origin.nunique():,} routes")

yn_rows = []
for c in YESNO:
    s = K[c]; v = num(s)
    other = (s != "") & ~v.isin([0, 1]); empty = s == ""
    yn_rows.append([f"`{c}`", "; ".join(f"`{i}`: {k:,}" for i, k in s.replace("", "(empty)").value_counts().sort_index().items()),
                    f"{other.sum():,}", f"{empty.sum():,}"])
    problem("imp", "On-time", f"`{c}` holding a value other than 0 or 1 (empty excluded)", other.sum(), ex=exo(other, [c]), base=ON)
    if empty.any():
        problem("imp", "On-time", f"`{c}` empty (neither 0 nor 1)", empty.sum(),
                detail=f"Of these, cancelled: {(empty & (canc == 1)).sum():,}; diverted: {(empty & (div == 1)).sum():,}; neither: {(empty & normal).sum():,}.",
                ex=exo(empty, [c, "Cancelled", "Diverted", "ArrDelay", "DepDelay"]), base=ON)
YN_TABLE = mdt(["Field", "Values as written (rows)", "Other than 0 or 1", "Empty"], yn_rows, right=(2, 3))

def nt(c): return num(TT[c])
Tp, Td, Ts, Tds = nt("PASSENGERS"), nt("DEPARTURES_PERFORMED"), nt("SEATS"), nt("DEPARTURES_SCHEDULED")
m = (Tp > 0) & (Td == 0)
problem("imp", "T-100", "Rows with passengers but zero departures performed", m.sum(), ex=ext(m, NUM_T), base=TB)
m = Tp > Ts
problem("imp", "T-100", "Rows with more passengers than seats", m.sum(), ex=ext(m, NUM_T), base=TB)
m = Ts == 0
problem("imp", "T-100", "Rows with zero seats", m.sum(),
        detail=f"Of these, with departures performed above 0: {(m & (Td > 0)).sum():,}; with passengers above 0: {(m & (Tp > 0)).sum():,}; "
               f"with zero in all four counts (departures scheduled, departures performed, seats, passengers): {(m & (Td == 0) & (Tp == 0) & (Tds == 0)).sum():,}.",
        ex=ext(m, NUM_T), base=TB)
m = (TT.ORIGIN == TT.DEST) | (TT.ORIGIN_AIRPORT_ID == TT.DEST_AIRPORT_ID)
problem("imp", "T-100", "Rows with the same airport as origin and destination", m.sum(), ex=ext(m, NUM_T), base=TB)
m = (Tp == 0) & (Td == 0) & (Ts == 0) & (Tds == 0)
problem("imp", "T-100", "Rows with zero in all four counts (departures scheduled, departures performed, seats, passengers)", m.sum(), ex=ext(m, NUM_T), base=TB)
m = (Td > 0) & (Ts == 0)
problem("imp", "T-100", "Rows with departures performed but zero seats", m.sum(), ex=ext(m, NUM_T), base=TB)
m = pd.concat([nt(c) < 0 for c in NUM_T], axis=1).any(axis=1)
problem("imp", "T-100", "Negative counts", m.sum(), ex=ext(m, NUM_T), base=TB)

# further on-time checks, each based on the dictionary's own wording
for c, base_c in [("DepDelayMinutes", "DepDelay"), ("ArrDelayMinutes", "ArrDelay")]:
    a, b = num(K[c]), num(K[base_c]); m = a.notna() & b.notna() & (a != b.clip(lower=0))
    problem("imp", "On-time", f"`{c}` not equal to `{base_c}` with early times set to 0", m.sum(), ex=exo(m, [base_c, c]), base=ON)
for c, base_c in [("DepDel15", "DepDelay"), ("ArrDel15", "ArrDelay")]:
    a, b = num(K[c]), num(K[base_c]); m = a.notna() & b.notna() & (a != (b >= 15).astype(float))
    problem("imp", "On-time", f"`{c}` not matching `{base_c}` of 15 minutes or more", m.sum(), ex=exo(m, [base_c, c]), base=ON)
m = (canc == 1) & (div == 1)
problem("imp", "On-time", "Rows both cancelled and diverted", m.sum(), ex=exo(m, ["Cancelled", "Diverted"]), base=ON)
m = (canc == 1) & (K.CancellationCode == "")
problem("imp", "On-time", "Cancelled flights with no CancellationCode", m.sum(), ex=exo(m, ["Cancelled", "CancellationCode"]), base=ON)
m = (canc == 0) & (K.CancellationCode != "")
problem("imp", "On-time", "Flights not cancelled but with a CancellationCode", m.sum(), ex=exo(m, ["Cancelled", "CancellationCode"]), base=ON)
NONNEG = ["TaxiOut", "TaxiIn", "Distance", "Flights", "DepDelayMinutes", "ArrDelayMinutes", "CarrierDelay", "WeatherDelay", "NASDelay",
          "SecurityDelay", "LateAircraftDelay", "TotalAddGTime", "LongestAddGTime", "DivAirportLandings", "DivActualElapsedTime",
          "DivDistance"] + [f"Div{i}{x}" for i in range(1, 6) for x in ("TotalGTime", "LongestGTime")]
negm = {c: num(K[c]) < 0 for c in NONNEG}
m = np.logical_or.reduce(list(negm.values()))
problem("imp", "On-time", "Negative values in time-span, distance or count columns other than those above (" + ", ".join(f"`{c}`" for c in NONNEG[:4]) + ", the delay-cause columns and the others listed in section 4)",
        sum(v.sum() for v in negm.values()), unit="values", rows=m.sum(),
        detail="By column: " + "; ".join(f"`{c}` {v.sum():,}" for c, v in negm.items() if v.any()) + ".",
        ex=long_examples({c: v for c, v in negm.items() if v.any()}), base=ON)
m = at > ae
problem("imp", "On-time", "AirTime greater than ActualElapsedTime", m.sum(), ex=exo(m, ["DepTime", "ArrTime", "ActualElapsedTime", "AirTime", "TaxiOut", "TaxiIn"]), base=ON)
spd = num(K.Distance) / at.where(at > 0) * 60
m = (spd > SPEED_HI) | (spd < SPEED_LO)
e = exo(m, ["Distance", "AirTime"]).copy(); e["Implied mph"] = spd[e.index].round(0).map(fmt_n)
problem("imp", "On-time", f"Implied speed (Distance ÷ AirTime) above {SPEED_HI} or below {SPEED_LO} miles per hour (thresholds chosen by the assistant)", m.sum(),
        detail=f"Above {SPEED_HI}: {(spd > SPEED_HI).sum():,}; below {SPEED_LO}: {(spd < SPEED_LO).sum():,}. Checked on {int(spd.notna().sum()):,} rows with Distance and a positive AirTime.",
        ex=e, base=ON)
dal = num(K.DivAirportLandings)
m = (div == 1) & ((dal == 0) | (K.DivAirportLandings == ""))
problem("imp", "On-time", "Diverted flights with DivAirportLandings 0 or empty", m.sum(), ex=exo(m, ["Diverted", "DivAirportLandings", "DivReachedDest", "Div1Airport"]), base=ON)
m = (div == 0) & ((dal > 0) | (K.Div1Airport != ""))
problem("imp", "On-time", "Flights not diverted but with DivAirportLandings above 0 or a Div1Airport", m.sum(),
        detail=("DivAirportLandings in these rows: " + "; ".join(f"`{i}`: {k:,}" for i, k in K.loc[m, "DivAirportLandings"].value_counts().sort_index().items())
                + ". In all kept rows: " + "; ".join(f"`{i}`: {k:,}" for i, k in K.DivAirportLandings.replace("", "(empty)").value_counts().sort_index().items()) + "."),
        note="The field list links DivAirportLandings to lookup table L_DIVERSIONS, which is not saved in `data/raw`, so what each value means cannot be checked here.",
        ex=exo(m, ["Cancelled", "Diverted", "DivAirportLandings", "Div1Airport", "Div1AirportID"]), base=ON)
m = K.DestAirportID != LAS_ID
problem("imp", "On-time", "Rows with Dest = LAS but DestAirportID other than 12889", m.sum(), ex=exo(m, ["DestAirportID"]), base=ON)

# 3.3 Categories spelled more than one way
TEXT_ON = [c for c in NAMES if QUOTE_ON[c] == "quoted" and c not in TIME_ON and c != "FlightDate"]
var_rows, var_ex = [], []
for df, cols, tname_ in [(K, TEXT_ON, "On-time"), (TT, [c for c in TT.columns if c not in NUM_T], "T-100")]:
    for c in cols:
        v = df[c][df[c] != ""]
        if v.empty: continue
        vc = v.value_counts()
        key = pd.Series(vc.index, index=vc.index).str.casefold().str.replace(r"[^0-9a-z]", "", regex=True)
        grp = key.groupby(key).size(); dup_keys = grp[grp > 1].index
        if len(dup_keys):
            spellings = key[key.isin(dup_keys)].index
            var_rows.append([tname_, f"`{c}`", len(dup_keys), int(vc[spellings].sum()), "; ".join(f"`{s}`" for s in list(spellings)[:6])])
        ws = (v != v.str.strip()).sum()
        if ws: var_rows.append([tname_, f"`{c}`", "spaces at start or end", int(ws), ""])
n_var = sum(r[3] for r in var_rows)
problem("spell", "Both", "Values in one column that differ only in capital letters, spaces or punctuation", len(var_rows), unit="columns",
        detail=mdt(["Table", "Column", "Groups of variant spellings", "Rows", "Spellings"], var_rows) if var_rows else None,
        base="of all text columns")

ON_PAIRS = [("Origin", "OriginCityName"), ("Origin", "OriginAirportID"), ("OriginAirportID", "Origin"), ("OriginAirportID", "OriginCityName"),
            ("OriginState", "OriginStateName"), ("OriginStateName", "OriginState"), ("OriginStateFips", "OriginState"),
            ("Dest", "DestCityName"), ("Dest", "DestAirportID"),
            ("DOT_ID_Reporting_Airline", "Reporting_Airline"), ("Reporting_Airline", "DOT_ID_Reporting_Airline"),
            ("Reporting_Airline", "IATA_CODE_Reporting_Airline"), ("IATA_CODE_Reporting_Airline", "Reporting_Airline")]
T_PAIRS = [("AIRLINE_ID", "UNIQUE_CARRIER"), ("UNIQUE_CARRIER", "AIRLINE_ID"), ("ORIGIN", "ORIGIN_AIRPORT_ID"),
           ("ORIGIN_AIRPORT_ID", "ORIGIN"), ("DEST", "DEST_AIRPORT_ID")]
for df, pairs, tn, ex_fn, base in [(K, ON_PAIRS, "On-time", None, ON), (TT, T_PAIRS, "T-100", None, TB)]:
    for a, b in pairs:
        sub = df[(df[a] != "") & (df[b] != "")]
        nb = sub.groupby(a)[b].nunique(); multi = nb[nb > 1].index
        m = df[a].isin(multi) & (df[a] != "")
        idc = ID if tn == "On-time" else TID
        exdf = df[m].drop_duplicates([a, b]).sort_values(a, kind="stable")[idc + [c for c in (a, b) if c not in idc]].head(3)
        det = None
        if len(multi):
            lst = [[f"`{x}`", "; ".join(f"`{y}` ({k:,} rows)" for y, k in df.loc[df[a] == x, b].value_counts().sort_index().items())] for x in list(multi)[:10]]
            det = f"{m.sum():,} rows carry these {a} values.\n\n" + mdt([a, f"{b} values (rows)"], lst) + ("\n\n(First 10 shown.)" if len(multi) > 10 else "")
        problem("spell", tn, f"One `{a}` written with more than one `{b}`", len(multi), unit=f"{a} values", detail=det, ex=exdf,
                base=f"of {df[a][df[a] != ''].nunique():,} {a} values")

# 3.4 Dates outside the stated period
fd = pd.to_datetime(K.FlightDate, format="%Y-%m-%d", errors="coerce")
m = fd.isna()
problem("date", "On-time", "FlightDate not a valid yyyy-mm-dd date", m.sum(), ex=exo(m, []), base=ON)
m = (fd < "2024-12-01") | (fd > "2025-12-31")
problem("date", "On-time", "FlightDate outside 1 December 2024 to 31 December 2025", m.sum(), ex=exo(m, []), base=ON)
cal = {"Year": fd.dt.year, "Quarter": fd.dt.quarter, "Month": fd.dt.month, "DayofMonth": fd.dt.day, "DayOfWeek": fd.dt.day_of_week + 1}
for c, v in cal.items():
    m = fd.notna() & (num(K[c]) != v)
    problem("date", "On-time", f"`{c}` not matching FlightDate" + (" (L_WEEKDAYS: 1 = Monday … 7 = Sunday)" if c == "DayOfWeek" else ""),
            m.sum(), ex=exo(m, [c]), base=ON)
m = SA >= "2026-01-01"
e = exo(m, ["CRSDepTime", "CRSArrTime"]).copy(); e["Scheduled landing"] = SA[e.index].dt.strftime("%Y-%m-%d %H:%M")
problem("date", "On-time", "Flights dated in the period but scheduled to land after 31 December 2025 (landing time by the rules of prompts 4 and 6)", m.sum(), ex=e, base=ON)
m = LD & (AA >= "2026-01-01")
e = exo(m, ["CRSArrTime", "ArrTime", "ArrDelay"]).copy(); e["Actual landing"] = AA[e.index].dt.strftime("%Y-%m-%d %H:%M")
problem("date", "On-time", "Flights dated in the period that landed after 31 December 2025 (same rules)", m.sum(), ex=e, base=ON)
m = TT.YEAR != "2025"
problem("date", "T-100", "YEAR other than 2025", m.sum(), ex=ext(m, []), base=TB)
m = ~TT.MONTH.isin([str(i) for i in range(1, 13)])
problem("date", "T-100", "MONTH outside 1 to 12", m.sum(), ex=ext(m, []), base=TB)

# 3.5 Columns stored as the wrong type
def type_checks(df, cols, dic, numeric, quoting, times, tn, idc, base):
    lead, dec_whole, codes_num, nonnum = [], [], [], []
    for c in cols:
        s = df[c]; v = s[s != ""]
        if v.empty: continue
        pt = pandas_type(s)
        if pt != "str":
            lz = v.str.fullmatch(r"-?0\d+(\.\d+)?")
            if lz.any(): lead.append((c, int(lz.sum())))
        if v.str.fullmatch(DEC_RE).all() and v.str.fullmatch(r"-?\d+\.0+").all():
            dec_whole.append((c, len(v)))
        if c in numeric:
            nn = pd.to_numeric(v, errors="coerce").isna().sum()
            if nn: nonnum.append((c, int(nn)))
        elif pt != "str" and c not in times and c not in INDICATOR and c not in ("Year", "Quarter", "Month", "DayofMonth", "DayOfWeek", "YEAR", "MONTH"):
            codes_num.append((c, len(v)))
    if lead:
        names_ = [c for c, _ in lead]
        c1 = "CRSDepTime" if "CRSDepTime" in names_ else max(lead, key=lambda x: x[1])[0]
        others = [c for c, _ in sorted(lead, key=lambda x: -x[1]) if c != c1]
        c2 = others[0] if others else None
        lzm = lambda c: df[c].str.fullmatch(r"-?0\d+(\.\d+)?")
        sel = lzm(c1) & (lzm(c2) if c2 else True)
        if not sel.any(): sel = lzm(c1)
        cols_ = [c1] + ([c2] if c2 else [])
        e = df.loc[sel, idc + cols_].head(3).copy()
        for c in cols_: e[f"{c} as pandas reads it by default"] = pd.to_numeric(e[c]).map(fmt_n)
        e = e[idc + [x for c in cols_ for x in (c, f"{c} as pandas reads it by default")]]
        anyl = np.logical_or.reduce([lzm(c) for c in names_])
        problem("type", tn, "Values with leading zeros that pandas, with its default settings, reads as numbers and so drops the zeros",
                sum(k for _, k in lead), unit="values", rows=anyl.sum(), detail="By column: " + "; ".join(f"`{c}` {k:,}" for c, k in lead) + ".", ex=e, base=base)
    else:
        problem("type", tn, "Values with leading zeros that pandas would read as numbers", 0, base=base)
    if dec_whole:
        cs = [c for c, _ in dec_whole]
        problem("type", tn, "Whole numbers written with decimals (for example `1.00`), so pandas reads them as decimal numbers",
                len(dec_whole), unit="columns",
                detail="Columns: " + ", ".join(f"`{c}`" for c in cs) + ". In every one, all values present end in `.00`."
                       + (" The yes/no indicators among them (dictionary \"(1=Yes)\"): " + ", ".join(f"`{c}`" for c in cs if c in INDICATOR) + "." if any(c in INDICATOR for c in cs) else ""),
                ex=df[idc + ([c for c in ("Cancelled", "Diverted", "Flights", "Distance") if c in cs] or [c for c in cs if c not in idc][:4])].head(3),
                base=f"of {len(cols)} columns")
    if codes_num:
        problem("type", tn, "Identifier and code columns written as numbers, which pandas reads as numbers by default", len(codes_num), unit="columns",
                detail="Columns, with their dictionary wording in section " + ("1" if tn == "On-time" else "2") + ": " + ", ".join(f"`{c}`" for c, _ in codes_num) + ".",
                ex=df[idc + [c for c, _ in codes_num if c not in idc][:4]].head(3), base=f"of {len(cols)} columns")
    problem("type", tn, "Amount columns holding text that is not a number", sum(k for _, k in nonnum), unit="values",
            detail=("By column: " + "; ".join(f"`{c}` {k:,}" for c, k in nonnum)) if nonnum else None, base=base)
type_checks(K, NAMES, DICT_ON, NUM_ON, QUOTE_ON, TIME_CHECK, "On-time", ID, ON)
type_checks(TT, list(TT.columns), DICT_T, NUM_T, QUOTE_T, [], "T-100", TID, TB)
problem("type", "On-time", "FlightDate written as yyyy-mm-dd text, while the dictionary says \"Flight Date (yyyymmdd)\"; pandas reads it as text, not as a date, by default", NK,
        ex=exo(pd.Series(True, index=K.index), []), base=ON)
napd = {c: K[c].isin(PD_NA) for c in NAMES}
problem("type", "On-time", "Values pandas treats as missing by default although they are not empty (such as `NA` or `NULL`)",
        sum(v.sum() for v in napd.values()), unit="values", rows=np.logical_or.reduce(list(napd.values())).sum(), detail="By column: " + "; ".join(f"`{c}` {v.sum():,}" for c, v in napd.items() if v.any()),
        ex=long_examples({c: v for c, v in napd.items() if v.any()}), base=ON)
problem("type", "T-100", "Values pandas treats as missing by default although they are not empty", int(TT.isin(PD_NA).sum().sum()), unit="values", base=TB)

# 3.6 Columns the data dictionary does not explain
und_on = [c for c in NAMES if c not in DICT_ON]; und_t = [c for c in T.columns if c not in DICT_T]
problem("undoc", "On-time", "Columns not on the field list (UNDOCUMENTED)", len(und_on), unit="columns",
        detail="Columns: " + ", ".join(f"`{c}` (values present in {(K[c] != '').sum():,} kept rows)" for c in und_on) + "." if und_on else None,
        base=f"of {len(NAMES)} columns")
problem("undoc", "T-100", "Columns not on the field list (UNDOCUMENTED)", len(und_t), unit="columns",
        detail="Columns: " + ", ".join(f"`{c}`" for c in und_t) if und_t else None, base=f"of {len(T.columns)} columns")
LK_ROWS, NOT_SAVED = [], []
for df, cols, dic, tn, idc in [(K, NAMES, DICT_ON, "On-time", ID), (TT, list(TT.columns), DICT_T, "T-100", TID)]:
    for c in cols:
        d = dic.get(c)
        if not d or not d["lookup"]: continue
        cs = codes(d["lookup"])
        if cs is None:
            NOT_SAVED.append((tn, c, lk_name(d))); continue
        v = df[c][df[c] != ""]; miss = ~v.isin(cs)
        LK_ROWS.append([tn, f"`{c}`", d["lookup"], f"{v.nunique():,}", f"{v[miss].nunique():,}", f"{int(miss.sum()):,}",
                        "; ".join(f"`{x}`" for x in sorted(v[miss].unique())[:6])])
        mrow = (df[c] != "") & ~df[c].isin(cs)
        problem("undoc", tn, f"`{c}` values not found in its lookup table {d['lookup']}", mrow.sum(),
                detail=f"{v[miss].nunique():,} distinct values: " + ", ".join(f"`{x}`" for x in sorted(v[miss].unique())[:10]) if mrow.any() else None,
                ex=df.loc[mrow, idc + ([c] if c not in idc else [])].head(3), base=f"of {len(v):,} values present")
LK_TABLE = mdt(["Table", "Column", "Lookup table", "Distinct values", "Distinct values not in lookup", "Rows not in lookup", "Examples"], LK_ROWS, right=(3, 4, 5))
NS_TABLE = mdt(["Table", "Column", "Lookup table named on the field list"], [[a, f"`{b}`", c] for a, b, c in NOT_SAVED])

print(f"checks done ({time.time()-t0:.0f}s): {len(PROB)} problems, {len(CLEAN)} clean checks")

# ---------------------------------------------------------------- 6. Write documentation/data_audit.md
SEC = [("dup", "3.1 Duplicated identifiers"), ("imp", "3.2 Impossible or implausible values"),
       ("spell", "3.3 Categories spelled more than one way"), ("date", "3.4 Dates outside the stated period"),
       ("type", "3.5 Columns stored as the wrong type"), ("undoc", "3.6 Columns the data dictionary does not explain")]
def show(df):
    df = df.copy()
    hdrs = [f"`{c}`" if c in NAMES or c in TT.columns else c for c in df.columns]
    rows = [[("(empty)" if x == "" else x) for x in r] for r in df.astype(str).values.tolist()]
    return mdt(hdrs, rows)

L = []
w = L.append
w("# Data Audit: Raw Data Before Cleaning\n")
w("Profiled on 21 December 2026 from the files in `data/raw`, restricted to the rows the project uses. This is a report only: "
  "nothing in `data/raw` was changed, no row was dropped or fixed, and no data file was saved.\n")
w("**How the files were read.** Every value was read as text, exactly as written in the file, so times and codes keep their leading zeros. "
  "\"Missing\" means an empty field. Minimum, median, mean and maximum are given only for columns whose dictionary entry describes an amount "
  "(minutes, miles, passengers, seats, departures, or a number of flights or landings); every other column is treated as categorical and "
  "gets its five most common values. Dictionary text is quoted from the saved BTS field-list pages "
  "(`BTS_ontime_field_list_DL_SelectFields_FGJ.html`, `BTS_T100_field_list_DL_SelectFields_FIM.html`); a column not on its page is marked UNDOCUMENTED.\n")
w("## Rows kept by each restriction\n")
w("### On-time\n")
tot_rows = sum(r for _, r, _ in per_file); tot_las = sum(l for _, _, l in per_file)
rows = []
for (y, mo), r, l in per_file:
    fr, fl = FIRST[(y, mo)]
    rows.append([f"{y}-{mo:02d}", f"{r:,}", f"{fr:,}", f"{l:,}", f"{fl:,}", "yes" if (r, l) == (fr, fl) else "**no**", f"{int(kept_by_month.get('%d-%02d' % (y, mo), 0)):,}"])
rows.append(["**Total**", f"**{tot_rows:,}**", f"**{sum(FIRST[k][0] for k in FIRST):,}**", f"**{tot_las:,}**", f"**{sum(FIRST[k][1] for k in FIRST):,}**",
             "yes" if (tot_rows, tot_las) == (sum(FIRST[k][0] for k in FIRST), sum(FIRST[k][1] for k in FIRST)) else "**no**", f"**{NK:,}**"])
w(mdt(["File (month)", "Rows in file", "Rows, first inspection (prompt 2)", "Dest = LAS", "Dest = LAS, first inspection", "Same", "Rows kept"], rows, right=(1, 2, 3, 4, 6)) + "\n")
n25 = int((K._src != "2024-12").sum())
w(f"- **Restriction 1, the 13 files for December 2024 to December 2025:** {tot_rows:,} rows. The January 2026 file is not read.")
w(f"- **Restriction 2, Dest = LAS:** keeps {tot_las:,} rows.")
w(f"- **Restriction 3, December 2024 rows that land or feed a predictor in 2025:** keeps {len(DEC_KEPT):,} of the {int(is_dec.sum()):,} December 2024 rows with Dest = LAS; "
  f"all {n25:,} rows dated 2025 stay.")
w(f"  - \"Feed a predictor\" was read as: scheduled to land in a 2025 hour. The kept predictors `scheduled`, `est_sched_pax`, `departed` and `overdue` "
  f"count only flights scheduled to land in the target hour (prompt 6), and `holiday`, hour, weekday and month use no flight rows. "
  f"\"Land in 2025\" means an actual landing on or after 1 January 2025 00:00.")
w(f"  - Landing times follow prompts 4 and 6: scheduled landing = FlightDate + CRSArrTime, plus one day when CRSArrTime is earlier than CRSDepTime; "
  f"actual landing = scheduled landing + ArrDelay, or + DivArrDelay for diverted flights with DivReachedDest = 1.")
w(f"- **Rows kept: {NK:,}** ({n25:,} dated 2025 + {len(DEC_KEPT):,} dated December 2024).\n")
w("The December 2024 rows kept:\n")
w(show(DEC_KEPT[ID + ["CRSDepTime", "CRSArrTime", "ArrTime", "ArrDelay", "Cancelled", "Diverted", "Scheduled landing", "Actual landing", "Why kept"]]) + "\n")
w("### T-100\n")
w(mdt(["Restriction", "Rows kept"], [["All rows in the file", f"{len(T):,}"], ["CLASS = F", f"{len(TF):,}"],
                                     ["CLASS = F and DEST_AIRPORT_ID = 12889", f"**{NT:,}**"]], right=(1,)) + "\n")
w(f"The join check (prompt 5) found {T100_JOIN_CHECK:,} class F rows into LAS: {'the same' if NT == T100_JOIN_CHECK else '**different**'}. "
  f"All {NT:,} kept rows have DEST = `{'`, `'.join(sorted(TT.DEST.unique()))}`.\n")

for title, prof, base in [("1. On-time table: column profile", PROF_ON, NK), ("2. T-100 table: column profile", PROF_T, NT)]:
    w(f"## {title}\n")
    w(f"Over the {base:,} kept rows. \"Stored as\" describes the values as written in the file; \"pandas default\" is the type pandas would give the column "
      f"for these rows if the file were read with its default settings.\n")
    sec = title[0]
    w(f"### {sec}.1 Type, missing values and distinct values\n")
    w(mdt(["Column", "Dictionary (field list)", "Stored as", "pandas default", "Missing", "Distinct values"], prof[0], right=(5,)) + "\n")
    w(f"### {sec}.2 Numeric columns\n")
    w(mdt(["Column", "Values (n)", "Minimum", "Median", "Mean", "Maximum", "Not numbers"], prof[1], right=(1, 2, 3, 4, 5, 6)) + "\n")
    w(f"### {sec}.3 Categorical columns: five most common values\n")
    w(mdt(["Column", "Most common values (rows)"], prof[2]) + "\n")

w("## 3. Problems\n")
w("Counts are of kept rows unless a line says otherwise. Each problem shows up to three example rows, the first in file order "
  "(December 2024, then January to December 2025, each in file line order), with the identifier columns and the columns involved. "
  "Values are shown exactly as written in the file. Checks that found nothing are listed at the end of the section.\n")
w("### Summary\n")
srows = []
for i, p in enumerate(PROB, 1):
    p["n"] = i
    srows.append([f"P{i}", dict(SEC)[p["sec"]][4:], p["table"], p["title"], cnt(p)])
w(mdt(["#", "Kind", "Table", "Problem", "Count"], srows) + "\n")
for key, head in SEC:
    w(f"### {head}\n")
    if not any(p["sec"] == key for p in PROB):
        w("No problem of this kind was found. The checks run are listed under \"Checks that found nothing\" at the end of this section.\n")
    for p in [p for p in PROB if p["sec"] == key]:
        w(f"#### P{p['n']}. {p['table']}: {p['title']}\n")
        w(f"**Count:** {cnt(p)}.\n")
        if p["detail"]: w(p["detail"] + "\n")
        if p["note"]: w(p["note"] + "\n")
        if key == "imp" and p["title"].startswith("Time columns holding 2400"):
            pass
        if p["ex"] is not None and len(p["ex"]):
            w(f"Example rows ({len(p['ex'])} shown):\n")
            w(show(p["ex"]) + "\n")
        if p["title"].startswith("ArrDelay beyond 24 hours"):
            w("The ten largest ArrDelay values:\n"); w(show(TOP_ARR) + "\n")
        if p["title"].startswith("DepDelay beyond 24 hours"):
            w("The ten largest DepDelay values:\n"); w(show(TOP_DEP) + "\n")
    if key == "imp":
        if not any(p["title"].startswith("ArrDelay beyond 24 hours") for p in PROB):
            w("No ArrDelay is beyond 24 hours. The ten largest ArrDelay values:\n"); w(show(TOP_ARR) + "\n")
        if not any(p["title"].startswith("DepDelay beyond 24 hours") for p in PROB):
            w("No DepDelay is beyond 24 hours. The ten largest DepDelay values:\n"); w(show(TOP_DEP) + "\n")
        w("**Yes/no fields, all values as written:**\n"); w(YN_TABLE + "\n")
    if key == "undoc":
        w("**Columns checked against a saved lookup table:**\n"); w(LK_TABLE + "\n")
        w("**Columns whose field-list entry names a lookup table that is not saved in `data/raw`,** so their codes were not checked:\n"); w(NS_TABLE + "\n")
w("### Checks that found nothing\n")
w(mdt(["Kind", "Table", "Check", "Result"], [[dict(SEC)[s][4:], t, ti, "0" + (f" {b}" if b else "")] for s, t, ti, b in CLEAN]) + "\n")
w("## 4. Method notes\n")
w(f"- **Reading.** The 13 on-time CSV files and the CSV inside the T-100 zip were read with every column as text; an empty field is the only value counted as missing. "
  f"Every on-time line ends in a comma, which makes a 110th column with no name; it is listed as `Unnamed: 109`, the name pandas gave it in prompt 2.")
w(f"- **Quoting** (\"Stored as\"): taken from the first {QSAMPLE:,} data lines of each on-time file ({qlines:,} lines). Every column was either always or never in quotes. "
  f"The T-100 file has {'some' if T_HAS_QUOTES else 'no'} quotes.")
w(f"- **Time columns** are those whose dictionary entry says \"hhmm\": " + ", ".join(f"`{c}`" for c in TIME_ON) + ". "
  "`FirstDepTime` (\"First Gate Departure Time at Origin Airport\") was checked the same way, although its entry gives no format. "
  "A valid hhmm value has 4 digits, an hour from 00 to 23 and a minute from 00 to 59; 2400 is counted on its own.")
w("- **Lookup table names** come from the links on the field-list pages, where BTS writes each name with its letters shifted 13 places (ROT13): "
  "`Y_NVecbeg_VQ` reads `L_AIRPORT_ID`. One link, for `DistanceGroup` (`Y_QVfgNaPR_Tebhc_FID`), does not give a clear name this way and is shown as written.")
w("- **Delay against clock times.** ArrDelay was compared with ArrTime − CRSArrTime in minutes, allowing for midnight: the two agree when they differ by a whole number of days "
  "(a multiple of 1,440 minutes). 2400 was read as 24:00. DepDelay was checked the same way.")
w("- **Numeric columns:** " + ", ".join(f"`{c}`" for c in NUM_ON) + " (on-time); " + ", ".join(f"`{c}`" for c in NUM_T) + " (T-100).")
w("- **Negative-value check** covered: " + ", ".join(f"`{c}`" for c in NONNEG) + ". CRSElapsedTime, ActualElapsedTime and AirTime have their own checks.")
w(f"- **Implied speed** = Distance ÷ AirTime × 60. The limits of {SPEED_LO} and {SPEED_HI} miles per hour were chosen by the assistant, not taken from BTS.")
w("- **Variant spellings** compare values in one column after ignoring capital letters, spaces and punctuation. The code-to-name checks count codes that appear with more than one name or ID in the kept rows.")
w("- **Example rows** are the first rows in file order that show the problem; nothing was sampled at random.")
w("- **The audit code** is `scripts/02_audit.py`. It first ran from a temporary folder outside the project (prompt 14) and was saved as a numbered script in prompt 16. Rerunning it rewrites this file.")
open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
print(f"wrote {OUT} ({time.time()-t0:.0f}s)")

# ---------------------------------------------------------------- 7. Console summary for the reply
print("\n=== VERIFY: on-time rows by month ===")
for (y, mo), r, l in per_file:
    print(f"{y}-{mo:02d} rows {r:>9,} (first {FIRST[(y, mo)][0]:>9,})  LAS {l:>7,} (first {FIRST[(y, mo)][1]:>7,})  kept {int(kept_by_month.get('%d-%02d' % (y, mo), 0)):>7,}")
print(f"TOTAL rows {tot_rows:,}  LAS {tot_las:,}  kept {NK:,}")
print("Dec 2024 kept:"); print(DEC_KEPT[ID + ["Scheduled landing", "Actual landing", "Why kept"]].to_string(index=False))
print(f"\n=== VERIFY: T-100 === rows {len(T):,}  class F {len(TF):,}  into 12889 {NT:,}  (join check {T100_JOIN_CHECK:,})")
print("\n=== PROBLEMS ===")
for p in PROB: print(f"P{p['n']:>2} [{p['sec']}] {p['table']}: {p['title']} -> {p['count']:,} {p['unit']}")
print(f"\n=== CLEAN CHECKS ({len(CLEAN)}) ===")
for s, t, ti, b in CLEAN: print(f"[{s}] {t}: {ti}")
print("\nUndocumented on-time:", und_on, "| T-100:", und_t)
print("Lookups not saved:", NOT_SAVED)
print("Numeric-column dictionary text:")
for c in NUM_ON: print(f"  {c}: {DICT_ON.get(c, {}).get('desc')}")
for c in NUM_T: print(f"  {c}: {DICT_T.get(c, {}).get('desc')}")
