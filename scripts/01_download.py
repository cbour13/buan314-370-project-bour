"""01_download.py: download the raw data and record where it came from.

Run it from anywhere:   python3 scripts/01_download.py

What it does, in order:
1. Downloads the 13 BTS on-time zip files (December 2024 to December 2025)
   into data/raw/, under BTS's own file names. A zip that is already in
   data/raw/ is never downloaded again and never overwritten. If its checksum
   no longer matches the one recorded the first time, the script stops.
2. Saves copies of the data dictionaries into data/raw/: the two BTS
   field-list pages, the BTS lookup tables (airports, airport IDs,
   cancellation codes, weekdays, airline IDs, unique carrier codes, service
   class) and the OPM federal-holiday page and calendar file. A copy that
   already exists is kept as it is.
3. Measures every data file: size, SHA-256 checksum (a fingerprint that
   changes if the file changes), rows and columns. For each month it compares
   the CSV inside the downloaded zip with the CSV the analyst downloaded
   earlier. It only reports differences and replaces nothing.
4. Writes these facts into documentation/data_provenance.md, between marker
   lines. Everything else in that file is left alone.

The script never edits, renames or deletes a file in data/raw/. It holds no
passwords or keys: every source is public. All paths are relative to the
project folder, found from where this script sits.
"""

import csv
import datetime as dt
import hashlib
import html
import io
import os
import re
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]          # the project folder
RAW = ROOT / "data" / "raw"
PROV = ROOT / "documentation" / "data_provenance.md"
SCRIPT = "scripts/01_download.py"

# A plain, honest name for this program, sent with every request.
HEADERS = {"User-Agent": "ArrivalGap-course-project/1.0 (Python urllib; scripted data download)"}

ONTIME_LANDING = "https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr"
T100_LANDING = "https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45"
ZIP_PATTERN = "https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_{y}_{m}.zip"
MONTHS = [(2024, 12)] + [(2025, m) for m in range(1, 13)]   # 13 months, month without a leading zero

LOOKUP_URL = "https://www.transtats.bts.gov/Download_Lookup.asp?Y11x72={code}"
# (source, field it decodes, code in BTS's link, file name BTS gives the download)
LOOKUPS = [
    ("ontime", "Dest", "Y_NVecbeg", "L_AIRPORT.csv"),
    ("ontime", "DestAirportID", "Y_NVecbeg_VQ", "L_AIRPORT_ID.csv"),
    ("ontime", "CancellationCode", "Y_PNaPRYYNgVba", "L_CANCELLATION.csv"),
    ("ontime", "DayOfWeek", "Y_jRRXQNlf", "L_WEEKDAYS.csv"),
    ("ontime", "DOT_ID_Reporting_Airline", "Y_NVeYVaR_VQ", "L_AIRLINE_ID.csv"),       # added in prompt 12
    ("ontime", "Reporting_Airline", "Y_haVdhR_PNeeVRef", "L_UNIQUE_CARRIERS.csv"),  # added in prompt 12
    ("t100", "Class", "Y_fReiVPR_PYNff", "L_SERVICE_CLASS.csv"),
]
PAGES = [  # (source, address, file name for the saved copy)
    ("ontime", ONTIME_LANDING, "BTS_ontime_field_list_DL_SelectFields_FGJ.html"),
    ("t100", T100_LANDING, "BTS_T100_field_list_DL_SelectFields_FIM.html"),
]
OPM_PAGE = "https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/"
OPM_ICS = "https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/holidays.ics"
OPM_FILES = [("holidays", OPM_PAGE, "OPM_federal_holidays.html"),
             ("holidays", OPM_ICS, "OPM_federal_holidays.ics")]

T100_FILE = "T_T100D_SEGMENT_US_CARRIER_ONLY_20261221_042945.zip"
ANALYST_CSV_DATE = "19 December 2026"   # date the analyst gave for downloading the on-time CSVs
UNUSED_MONTH = (2026, 1)

problems = []   # anything that went wrong; the script exits with an error if not empty


def now():
    return dt.datetime.now().astimezone()


def stamp(t):
    """Local time and UTC, e.g. '2026-12-21 03:40:12 PST (11:40:12 UTC)'."""
    return f"{t:%Y-%m-%d %H:%M:%S %Z} ({t.astimezone(dt.timezone.utc):%H:%M:%S} UTC)"


def ontime_csv_name(y, m):
    return f"On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_{y}_{m}.csv"


# ---------------------------------------------------------------------------
# Measuring files
# ---------------------------------------------------------------------------
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def measure_csv_stream(binary):
    """Read a CSV once: SHA-256 of its bytes, data rows (header not counted),
    columns in the header, unnamed header columns, rows with a different
    number of fields from the header."""
    h = hashlib.sha256()

    class Tee(io.RawIOBase):
        def readable(self):
            return True

        def readinto(self, b):
            data = binary.read(len(b))
            h.update(data)
            b[:len(data)] = data
            return len(data)

    text = io.TextIOWrapper(io.BufferedReader(Tee(), 1 << 20), encoding="latin-1", newline="")
    reader = csv.reader(text)
    header = next(reader)
    rows = ragged = 0
    for row in reader:
        rows += 1
        if len(row) != len(header):
            ragged += 1
    return {"sha256": h.hexdigest(), "rows": rows, "columns": len(header),
            "unnamed": sum(1 for c in header if not c.strip()), "ragged": ragged}


def measure_zip(path):
    """Checksum of the zip, and the measurements of each CSV inside it."""
    out = {"bytes": path.stat().st_size, "sha256": sha256_file(path), "members": []}
    with zipfile.ZipFile(path) as z:
        for info in z.infolist():
            entry = {"name": info.filename, "bytes": info.file_size}
            if info.filename.lower().endswith(".csv"):
                with z.open(info) as f:          # reading to the end also checks the zip's CRC
                    entry.update(measure_csv_stream(f))
            out["members"].append(entry)
    return out


def measure_csv_file(path):
    with open(path, "rb") as f:
        m = measure_csv_stream(f)
    m["bytes"] = path.stat().st_size
    return m


# ---------------------------------------------------------------------------
# Downloading
# ---------------------------------------------------------------------------
def request(url, method="GET"):
    last = None
    for attempt in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS, method=method), timeout=120)
        except Exception as e:           # network trouble: wait and try again, at most 3 times
            last = e
            time.sleep(5 * (attempt + 1))
    raise last


def download(url, dest, expected_name=None):
    """Download url into dest (via a temporary .part file in the same folder,
    renamed only when complete). Returns the server's headers."""
    part = dest.with_name(dest.name + ".part")
    with request(url) as r:
        headers = {k: r.headers.get(k) for k in ("Content-Length", "Last-Modified", "ETag", "Content-Disposition")}
        if expected_name:
            disp = headers["Content-Disposition"] or ""
            if f"filename={expected_name}" not in disp:
                raise RuntimeError(f"BTS named the file differently: {disp!r}, expected {expected_name}")
        with open(part, "wb") as f:
            for chunk in iter(lambda: r.read(1 << 20), b""):
                f.write(chunk)
    size = part.stat().st_size
    if headers["Content-Length"] and int(headers["Content-Length"]) != size:
        part.unlink()   # our own incomplete temporary file, not a raw file
        raise RuntimeError(f"incomplete download: {size} of {headers['Content-Length']} bytes")
    return part, headers


# ---------------------------------------------------------------------------
# The provenance file: read the checksums recorded last time, write new blocks
# ---------------------------------------------------------------------------
BEGIN = "<!-- BEGIN {key}: written by scripts/01_download.py; edit the script, not this block -->"
END = "<!-- END {key} -->"
KEYS = ["ontime", "t100", "holidays"]


def recorded_checksums():
    """File name -> SHA-256, from the file tables written on an earlier run."""
    if not PROV.exists():
        return {}
    found = {}
    for line in PROV.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| `([^`]+)` \|.*?`([0-9a-f]{64})`", line)
        if m:
            found.setdefault(m.group(1), m.group(2))
    return found


SKELETON = """# Data Provenance

Where each source came from and how it was obtained, one section per source.
The parts between the marker lines are written by `scripts/01_download.py` and
are rewritten each time it runs. Everything else is written by hand from the
publishers' pages.

## 1. On-time data: Reporting Carrier On-Time Performance (1987-present)

{ontime}

## 2. Passenger data: T-100 Domestic Segment (U.S. Carriers)

{t100}

## 3. Holidays: U.S. federal holidays, 2025

{holidays}
"""


def write_provenance(blocks):
    wrapped = {k: f"{BEGIN.format(key=k)}\n\n{blocks[k].strip()}\n\n{END.format(key=k)}" for k in KEYS}
    text = PROV.read_text(encoding="utf-8") if PROV.exists() else ""
    if all(BEGIN.format(key=k) in text for k in KEYS):
        for k in KEYS:
            text = re.sub(re.escape(BEGIN.format(key=k)) + r".*?" + re.escape(END.format(key=k)),
                          lambda _m, k=k: wrapped[k], text, flags=re.S)
    else:
        # First run: the file may hold only the empty template from prompt 1.
        if any(line.startswith("|") and not re.fullmatch(r"\|[-| :]*\|?", line) and "File in data/raw/" not in line
               for line in text.splitlines()):
            raise RuntimeError("data_provenance.md has content but no marker lines; not overwriting it")
        text = SKELETON.format(**wrapped)
    PROV.write_text(text, encoding="utf-8")


def fmt_cols(m):
    extra = f" ({m['columns'] - m['unnamed']} named + {m['unnamed']} unnamed)" if m["unnamed"] else ""
    return f"{m['columns']}{extra}"


def fmt_rc(m):
    s = f"{m['rows']:,} × {fmt_cols(m)}"
    return s + (f"; {m['ragged']:,} rows with a different field count" if m["ragged"] else "")


# ---------------------------------------------------------------------------
# Holidays: read the 2025 table from the saved OPM page, and the calendar file
# ---------------------------------------------------------------------------
def holidays_from_page(path):
    t = path.read_text(encoding="utf-8", errors="replace")
    sec = re.search(r'<section class="tab-content" title="2025">(.*?)</section>', t, flags=re.S)
    if not sec:
        raise RuntimeError("no 2025 section on the saved OPM page")
    out = []
    for tr in re.findall(r"<tr>(.*?)</tr>", sec.group(1), flags=re.S):
        cells = re.findall(r"<td>(.*?)</td>", tr, flags=re.S)
        if len(cells) != 2:
            continue
        note = "".join(re.findall(r'class="Footnote">([^<]*)<', cells[0]))   # OPM's footnote marks, * or **
        date_txt = re.sub(r'<span class="Footnote">[^<]*</span>', "", cells[0])
        date_txt = html.unescape(re.sub(r"<[^>]+>", "", date_txt)).strip()
        date = dt.datetime.strptime(date_txt + " 2025", "%A, %B %d %Y").date()
        out.append((date, html.unescape(re.sub(r"<[^>]+>", "", cells[1])).strip(), note))
    return out


def holidays_from_ics(path):
    raw = path.read_text(encoding="utf-8", errors="replace").replace("\r\n ", "").replace("\n ", "")
    out = []
    for ev in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", raw, flags=re.S):
        d = re.search(r"DTSTART[^:\n]*:(\d{8})", ev)
        s = re.search(r"SUMMARY[^:\n]*:(.*)", ev)
        if d and d.group(1).startswith("2025"):
            out.append((dt.datetime.strptime(d.group(1), "%Y%m%d").date(), s.group(1).strip() if s else ""))
    return sorted(out)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def fetch_if_missing(url, name, rec, expected_name=None):
    """Save url as data/raw/name unless it is already there. Returns a status dict."""
    dest = RAW / name
    st = {"name": name, "url": url}
    if dest.exists():
        st["status"] = "already present; not downloaded again"
    else:
        try:
            part, headers = download(url, dest, expected_name)
            os.replace(part, dest)
            st.update(status="downloaded by this run", headers=headers)
        except Exception as e:
            problems.append(f"{name}: {e}")
            st["status"] = f"FAILED: {e}"
            return st
    st["bytes"] = dest.stat().st_size
    st["sha256"] = sha256_file(dest)
    st["saved"] = dt.datetime.fromtimestamp(dest.stat().st_mtime).astimezone()
    if name in rec and rec[name] != st["sha256"]:
        problems.append(f"{name}: checksum differs from the one recorded earlier")
        st["status"] += "; CHECKSUM DIFFERS FROM THE RECORDED ONE"
    return st


def main():
    started = now()
    rec = recorded_checksums()
    print(f"Run started {stamp(started)}; {len(rec)} checksums recorded earlier")

    # 1. The 13 on-time zips -------------------------------------------------
    zips = []
    for y, m in MONTHS:
        url = ZIP_PATTERN.format(y=y, m=m)
        name = url.rsplit("/", 1)[1]
        dest = RAW / name
        st = {"y": y, "m": m, "name": name, "url": url}
        try:
            with request(url, "HEAD") as r:   # asks for the file's facts, not the file
                st["server"] = {k: r.headers.get(k) for k in ("Content-Length", "Last-Modified", "ETag")}
        except Exception as e:
            st["server"] = {"error": str(e)}
        if dest.exists():
            st["status"] = "already present; not downloaded again"
            st["measure"] = measure_zip(dest)
            if name in rec and rec[name] != st["measure"]["sha256"]:
                problems.append(f"{name}: checksum differs from the one recorded earlier")
                st["status"] += "; CHECKSUM DIFFERS FROM THE RECORDED ONE"
        else:
            try:
                part, headers = download(url, dest)
                st["measure"] = measure_zip(part)     # checks the zip before it gets its final name
                os.replace(part, dest)
                st["status"] = "downloaded by this run"
            except Exception as e:
                problems.append(f"{name}: {e}")
                st["status"] = f"FAILED: {e}"
                zips.append(st)
                continue
        st["saved"] = dt.datetime.fromtimestamp(dest.stat().st_mtime).astimezone()
        zips.append(st)
        print(f"  {name}: {st['status']}")

    # 2. Dictionary copies and the holiday files ----------------------------
    dicts = []
    for src, url, name in PAGES:
        dicts.append((src, "field list", fetch_if_missing(url, name, rec)))
    for src, field, code, name in LOOKUPS:
        dicts.append((src, f"lookup table for `{field}`", fetch_if_missing(LOOKUP_URL.format(code=code), name, rec, name)))
    opm = [fetch_if_missing(url, name, rec) for _src, url, name in OPM_FILES]
    for src, what, st in dicts:
        if st["name"].endswith(".csv") and "sha256" in st:
            st["measure"] = measure_csv_file(RAW / st["name"])
        print(f"  {st['name']}: {st['status']}")
    for st in opm:
        print(f"  {st['name']}: {st['status']}")

    # 3. The analyst's CSVs and the T-100 zip --------------------------------
    analyst = []
    for y, m in MONTHS + [UNUSED_MONTH]:
        p = RAW / ontime_csv_name(y, m)
        if p.exists():
            meas = measure_csv_file(p)
            if p.name in rec and rec[p.name] != meas["sha256"]:
                problems.append(f"{p.name}: checksum differs from the one recorded earlier")
            analyst.append({"y": y, "m": m, "name": p.name, "measure": meas})
        else:
            analyst.append({"y": y, "m": m, "name": p.name, "measure": None})
    t100 = None
    tp = RAW / T100_FILE
    if tp.exists():
        t100 = measure_zip(tp)
        if T100_FILE in rec and rec[T100_FILE] != t100["sha256"]:
            problems.append(f"{T100_FILE}: checksum differs from the one recorded earlier")
    else:
        problems.append(f"{T100_FILE}: not found in data/raw")

    # Anything else in data/raw that this script does not account for
    known = {z["name"] for z in zips} | {a["name"] for a in analyst} | {T100_FILE} \
        | {st["name"] for _s, _w, st in dicts} | {st["name"] for st in opm}
    others = sorted(p.name for p in RAW.iterdir() if p.is_file() and p.name not in known
                    and p.name not in (".DS_Store", ".gitkeep"))

    # 4. Holidays ------------------------------------------------------------
    page_h, ics_h = [], []
    try:
        page_h = holidays_from_page(RAW / "OPM_federal_holidays.html")
        ics_h = holidays_from_ics(RAW / "OPM_federal_holidays.ics")
    except Exception as e:
        problems.append(f"holidays: {e}")

    finished = now()
    write_provenance(build_blocks(started, finished, zips, dicts, analyst, t100, opm, page_h, ics_h, others))
    print(f"Run finished {stamp(finished)}; wrote {PROV.relative_to(ROOT)}")
    if others:
        print("Files in data/raw that the script does not account for:", ", ".join(others))
    if problems:
        print("PROBLEMS:\n  " + "\n  ".join(problems))
        sys.exit(1)


def file_row(st, extra=""):
    return (f"| `{st['name']}` | {st.get('bytes', 0):,} | `{st.get('sha256', '')}` | "
            f"{stamp(st['saved']) if 'saved' in st else ''} | {st['status']}{extra} |")


def build_blocks(started, finished, zips, dicts, analyst, t100, opm, page_h, ics_h, others):
    run = f"Last run of `{SCRIPT}`: started {stamp(started)}, finished {stamp(finished)}."
    by_month = {(a["y"], a["m"]): a for a in analyst}

    # ---- on-time ----
    L = ["### Download facts", "", run, "",
         f"- **Landing page and field list:** {ONTIME_LANDING}",
         f"- **Address of each monthly zip:** `{ZIP_PATTERN.format(y='YYYY', m='M')}`, with the month written without a leading zero.",
         "- **How obtained:** the 13 zips, December 2024 to December 2025, were downloaded by the script. "
         f"The 14 unzipped CSVs were downloaded by the analyst on {ANALYST_CSV_DATE} (the date the analyst gives; no time was recorded).",
         "", "#### Zip files downloaded by the script", "",
         "Saved = when the file was written to `data/raw`. BTS Last-Modified = the date BTS's server gives for its copy.",
         "", "| Month | Address | BTS Last-Modified | Rows × columns of the CSV inside |", "|---|---|---|---|"]
    for z in zips:
        mem = [x for x in z.get("measure", {}).get("members", []) if "rows" in x]
        rc = "; ".join(fmt_rc(x) for x in mem) or "–"
        L.append(f"| {z['y']}-{z['m']:02d} | {z['url']} | {z.get('server', {}).get('Last-Modified') or 'not given'} | {rc} |")
    L += ["", "| File | Bytes | SHA-256 | Saved | This run |", "|---|---:|---|---|---|"]
    for z in zips:
        z2 = dict(z, bytes=z.get("measure", {}).get("bytes", 0), sha256=z.get("measure", {}).get("sha256", ""))
        L.append(file_row(z2))
    L += ["", "Files inside each zip:", ""]
    for z in zips:
        names = ", ".join(f"`{x['name']}` ({x['bytes']:,} bytes)" for x in z.get("measure", {}).get("members", []))
        L.append(f"- {z['name']}: {names}")
    L += ["", "#### The CSV inside each zip compared with the analyst's CSV", "",
          "Compared by SHA-256 checksum. Nothing was replaced.", "",
          "| Month | Rows in the zip's CSV | Rows in the analyst's CSV | Checksums |", "|---|---:|---:|---|"]
    for z in zips:
        mem = [x for x in z.get("measure", {}).get("members", []) if "rows" in x]
        a = by_month.get((z["y"], z["m"]), {}).get("measure")
        if not mem or not a:
            L.append(f"| {z['y']}-{z['m']:02d} | {mem[0]['rows'] if mem else '–'} | {a['rows'] if a else 'no CSV'} | not compared |")
            continue
        same = "same" if mem[0]["sha256"] == a["sha256"] else "**DIFFERENT**"
        L.append(f"| {z['y']}-{z['m']:02d} | {mem[0]['rows']:,} | {a['rows']:,} | {same} |")
    L += ["", f"#### CSV files downloaded by the analyst ({ANALYST_CSV_DATE})", "",
          "| File | Bytes | SHA-256 | Rows × columns | Used |", "|---|---:|---|---|---|"]
    for a in analyst:
        m = a["measure"]
        if m is None:
            L.append(f"| `{a['name']}` | – | – | – | not in data/raw |")
            continue
        used = ("no: present but unused (see below)" if (a["y"], a["m"]) == UNUSED_MONTH else "yes")
        L.append(f"| `{a['name']}` | {m['bytes']:,} | `{m['sha256']}` | {fmt_rc(m)} | {used} |")
    L += ["", "- **January 2026 is present but unused.** The study covers the 8,760 hours of 2025 "
          "(proposal, Analysis design), and prompt 4 found that no flight dated January 2026 is scheduled to land in 2025. "
          "The file stays in `data/raw` unchanged, because raw files are never edited, renamed or deleted.",
          "- **Columns:** 110 = the 109 fields BTS documents plus one unnamed, empty column, because every line ends with a comma.",
          "", "#### Data dictionary copies", "", "| File | What it is | Address | Bytes | SHA-256 | Saved | Rows × columns |",
          "|---|---|---|---:|---|---|---|"]
    for src, what, st in dicts:
        if src != "ontime":
            continue
        rc = fmt_rc(st["measure"]) if "measure" in st else "–"
        L.append(f"| `{st['name']}` | {what} | {st['url']} | {st.get('bytes', 0):,} | `{st.get('sha256', '')}` | "
                 f"{stamp(st['saved']) if 'saved' in st else st['status']} | {rc} |")
    ontime = "\n".join(L)

    # ---- T-100 ----
    L = ["### Download facts", "", run, "",
         f"- **Landing page and field list:** {T100_LANDING}",
         "- **How obtained:** by hand, through the form on the landing page; BTS builds the file on request, so the script cannot download it. "
         "The analyst's steps, on 21 December 2026: Geography = All, Year = 2025, Period = All Months; fields Passengers, DepPerformed, "
         "DepScheduled, Seats, AirlineID, UniqueCarrier, OriginAirportID, Origin, DestAirportID, Dest, Year, Month, Class; then download. "
         f"BTS named the file `{T100_FILE}`; the script only measures it.", ""]
    if t100:
        L += ["| File | Bytes | SHA-256 |", "|---|---:|---|", f"| `{T100_FILE}` | {t100['bytes']:,} | `{t100['sha256']}` |", "",
              "| File inside the zip | Bytes | SHA-256 | Rows × columns |", "|---|---:|---|---|"]
        for x in t100["members"]:
            if "rows" in x:
                L.append(f"| {x['name']} | {x['bytes']:,} | {x['sha256']} | {fmt_rc(x)} |")
            else:
                L.append(f"| {x['name']} | {x['bytes']:,} | – | – |")
    else:
        L.append(f"**`{T100_FILE}` was not found in data/raw.**")
    L += ["", "#### Data dictionary copies", "", "| File | What it is | Address | Bytes | SHA-256 | Saved | Rows × columns |",
          "|---|---|---|---:|---|---|---|"]
    for src, what, st in dicts:
        if src != "t100":
            continue
        rc = fmt_rc(st["measure"]) if "measure" in st else "–"
        L.append(f"| `{st['name']}` | {what} | {st['url']} | {st.get('bytes', 0):,} | `{st.get('sha256', '')}` | "
                 f"{stamp(st['saved']) if 'saved' in st else st['status']} | {rc} |")
    L.append("")
    L.append("Four lookups saved under section 1 also decode T-100 columns, because the T-100 field list links them to the "
             "same tables. Column names are as in the T-100 file, with the field list's names in brackets: "
             "`L_AIRPORT.csv` decodes `ORIGIN` and `DEST` (Origin, Dest); `L_AIRPORT_ID.csv` decodes `ORIGIN_AIRPORT_ID` "
             "and `DEST_AIRPORT_ID` (OriginAirportID, DestAirportID); `L_AIRLINE_ID.csv` decodes `AIRLINE_ID` (AirlineID); "
             "`L_UNIQUE_CARRIERS.csv` decodes `UNIQUE_CARRIER` (UniqueCarrier).")
    t100_block = "\n".join(L)

    # ---- holidays ----
    L = ["### Download facts", "", run, "",
         f"- **Page:** {OPM_PAGE}", f"- **Calendar file linked from the page:** {OPM_ICS}",
         "- **How obtained:** downloaded by the script.", "",
         "| File | Bytes | SHA-256 | Saved | This run |", "|---|---:|---|---|---|"]
    for st in opm:
        L.append(file_row(st))
    ics_dates = {d for d, _ in ics_h}
    L += ["", "#### The 2025 holiday table on the page", "",
          "| Date | Holiday, as OPM names it | In the calendar file |", "|---|---|---|"]
    for d, name, note in page_h:
        L.append(f"| {d:%Y-%m-%d} ({d:%A}) | {name}{(' ' + note) if note else ''} | {'yes' if d in ics_dates else 'no'} |")
    distinct = sorted({d for d, _, _ in page_h})
    L += ["", f"{len(page_h)} rows on {len(distinct)} distinct dates. "
          "Inauguration Day (marked *) shares 20 January with the Birthday of Martin Luther King, Jr.; "
          "the page's note says it applies to Federal employees in the Washington, DC, area.",
          f"The calendar file lists {len(ics_h)} events dated 2025."]
    holidays = "\n".join(L)

    if others:
        ontime += "\n\n**Other files in `data/raw` not covered by this script:** " + ", ".join(f"`{o}`" for o in others)
    if problems:
        ontime += "\n\n**Problems on the last run:** " + "; ".join(problems)
    return {"ontime": ontime, "t100": t100_block, "holidays": holidays}


if __name__ == "__main__":
    main()
