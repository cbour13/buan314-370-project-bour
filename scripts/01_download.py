"""01_download.py: get the raw data, and check every file against its recorded checksum.

Run it from anywhere:   python3 scripts/01_download.py

What it does, in order:
1. Creates data/raw/ if it is missing.
2. Downloads the 13 BTS on-time zip files (December 2024 to December 2025),
   under BTS's own file names, and unzips the CSV in each one, which is what
   the later steps read.
3. Saves copies of the data dictionaries: the two BTS field-list pages, the BTS
   lookup tables (airports, airport IDs, cancellation codes, weekdays, airline
   IDs, unique carrier codes, service class) and the OPM federal-holiday page
   and calendar file.
4. Looks for the T-100 zip in data/raw/ (any name that fits BTS's pattern). If
   there is none, it fills in the BTS form with the project's field choices.
   The file is kept only if its data file has the recorded number of rows and
   the recorded checksum; BTS sometimes sends an incomplete file. Otherwise the
   script stops and prints the steps for downloading it by hand.
5. Checks. Each data file is compared with the SHA-256 checksum recorded in
   documentation/data_provenance.md, and the script stops at the first one that
   differs. The two field-list pages and the holiday calendar change with every
   download, so they are not compared as a whole; the 11 holiday dates are
   checked instead.

A file that is already in data/raw/ is never downloaded again, overwritten,
edited, renamed or deleted. A download that fails its check is not kept.

A recorded checksum is never changed by a normal run, and a normal run does not
write to documentation/data_provenance.md once it holds the checksums.

Options
  --verify-only            check the files that are there; no internet, nothing written
  --raw FOLDER             with --verify-only: check another folder instead of data/raw
  --update-record          rewrite the "Download facts" in data_provenance.md from the
                           files in data/raw, after they have all passed their checks;
                           refused if any recorded checksum would change or be lost
  --replace-checksum FILE  the only way to change a recorded checksum: record the
                           checksum FILE has now. It changes that one entry only

It holds no passwords or keys: every source is public. All paths are relative
to the project folder, found from where this script sits.
"""

import argparse
import datetime as dt
import html
import http.cookiejar
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import raw_files as rf  # the raw files' names, recorded checksums and checks
from raw_files import holidays_from_ics, measure_csv_stream, sha256_file

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
ROOT, RAW, PROV, MONTHS, UNUSED_MONTH = rf.ROOT, rf.RAW, rf.PROV, rf.MONTHS, rf.UNUSED_MONTH
SCRIPT = "scripts/01_download.py"

# A plain, honest name for this program, sent with every request.
HEADERS = {"User-Agent": "ArrivalGap-course-project/1.0 (Python urllib; scripted data download)"}

ONTIME_LANDING = "https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr"
T100_LANDING = "https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45"
ZIP_URL = "https://transtats.bts.gov/PREZIP/{name}"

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

ANALYST_T100_FILE = "T_T100D_SEGMENT_US_CARRIER_ONLY_20261221_042945.zip"   # the analyst's own download
ANALYST_CSV_DATE = "19 December 2026"   # date the analyst gave for downloading the on-time CSVs

# The analyst's choices on the T-100 form: the names of the boxes on BTS's page
T100_FORM = {"cboGeography": "All", "cboYear": "2025", "cboPeriod": "All"}
T100_FIELDS = ["DEPARTURES_SCHEDULED", "DEPARTURES_PERFORMED", "SEATS", "PASSENGERS", "UNIQUE_CARRIER", "AIRLINE_ID",
               "ORIGIN_AIRPORT_ID", "ORIGIN", "DEST_AIRPORT_ID", "DEST", "YEAR", "MONTH", "CLASS"]
T100_BY_HAND = f"""HOW TO DOWNLOAD THE T-100 FILE BY HAND
  1. Open {T100_LANDING}
  2. At the top of the page set Filter Geography = All, Filter Year = 2025, Filter Period = All Months.
  3. BTS has already ticked 8 boxes. UNTICK these two:  UniqueCarrierName  and  AircraftType.
     Leave the other six ticked:  UniqueCarrier, OriginAirportID, Origin, DestAirportID, Dest, Month.
  4. TICK these seven:  DepScheduled, DepPerformed, Seats, Passengers, AirlineID, Year, Class.
     13 boxes are now ticked in the table. Leave the boxes above it (Prezipped File, % Missing in table,
     Documentation, Terms) unticked.
  5. Click Download. BTS sends one zip, named T_T100D_SEGMENT_US_CARRIER_ONLY_ and the date and time.
  6. Move the zip into data/raw/. Do not unzip it; its name does not matter.
  7. Run {SCRIPT} again. It checks that the file is complete ({rf.T100_ROWS:,} rows, about 4 MB) and stops if
     it is not. If it is not, delete that zip and download it again: BTS sometimes sends an incomplete file."""


class Stop(Exception):
    """Something is wrong; the message says what, and nothing more is done."""


def now():
    return dt.datetime.now().astimezone()


def stamp(t):
    """Local time and UTC, e.g. '2026-12-21 03:40:12 PST (11:40:12 UTC)'."""
    return f"{t:%Y-%m-%d %H:%M:%S %Z} ({t.astimezone(dt.timezone.utc):%H:%M:%S} UTC)"


# ---------------------------------------------------------------------------
# Measuring and checking files
# ---------------------------------------------------------------------------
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


def check(name, sha, rec, where="data/raw", fresh=False):
    """Compare a file's checksum with the recorded one. Stops if they differ."""
    if name in rf.CHANGING or name not in rec or rec[name] == sha:
        return
    if fresh:
        advice = ("The download was not kept. Run the script again; if it differs again, the publisher has changed the file.\n"
                  f"Only if you mean to accept the new version: first save it yourself as data/raw/{name}\n"
                  "(its address is in documentation/data_provenance.md) and check it. Then run:")
    else:
        advice = ("The file is damaged, was changed, or is a different version. It was left as it is, and so was the record.\n"
                  "To get a clean copy, move the file out of the folder and run the script again.\n"
                  "Only if you mean to accept the new version, after checking it:")
    raise Stop(f"{name} in {where} does not match its recorded checksum.\n"
               f"  recorded in documentation/data_provenance.md: {rec[name]}\n"
               f"  this file:                                    {sha}\n"
               f"{advice}\n  python3 {SCRIPT} --replace-checksum \"{name}\"\n"
               'The README explains more under "If step 3 stops with a checksum message".')


def check_holidays(raw):
    """The holiday calendar changes with every download, so its 11 dates are checked, not its checksum."""
    want = rf.recorded_holidays()
    have = {d for d, _name in holidays_from_ics(raw / rf.HOLIDAY_FILE)}
    if want and have != want:
        raise Stop(f"{rf.HOLIDAY_FILE}: its 2025 holiday dates differ from the {len(want)} recorded in "
                   f"documentation/data_provenance.md.\n  missing: {sorted(map(str, want - have)) or 'none'}\n"
                   f"  extra:   {sorted(map(str, have - want)) or 'none'}")
    return len(have)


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


def download_t100(dest_folder):
    """Fill in the T-100 form as the analyst did and save what BTS sends, as a .part file.
    Returns (path of the .part file, the name BTS gave the zip)."""
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    page = opener.open(urllib.request.Request(T100_LANDING, headers=HEADERS), timeout=120).read().decode("utf-8", "replace")
    form = {}
    for tag in re.findall(r'<input[^>]*type="hidden"[^>]*>', page):   # BTS's own hidden fields, sent back as they came
        name, value = re.search(r'name="(__[^"]+)"', tag), re.search(r'value="([^"]*)"', tag)
        if name:
            form[name.group(1)] = html.unescape(value.group(1)) if value else ""
    missing = [f for f in [*T100_FORM, *T100_FIELDS] if f'name="{f}"' not in page]
    if missing or not form:
        raise RuntimeError("BTS's form page is not as expected" + (f" (no {', '.join(missing)})" if missing else ""))
    form.update(T100_FORM, **{f: "on" for f in T100_FIELDS}, btnDownload="Download")
    req = urllib.request.Request(T100_LANDING, data=urllib.parse.urlencode(form).encode(),
                                 headers={**HEADERS, "Referer": T100_LANDING})
    with opener.open(req, timeout=600) as r:
        m = re.search(r'filename="?([^";]+)', r.headers.get("Content-Disposition") or "")
        if not m or not Path(m.group(1)).match(rf.T100_PATTERN):
            raise RuntimeError("BTS did not send a T-100 zip")
        name = Path(m.group(1)).name
        part = dest_folder / (name + ".part")
        part.write_bytes(r.read())
    return part, name


def get_t100(rec):
    """The T-100 zip in data/raw, or a new download of it. Stops, with the steps by hand, if neither is good."""
    for p in sorted(RAW.glob(rf.T100_PATTERN)):
        problem = rf.t100_problem(p, rec.get(rf.T100_MEMBER, ""))
        if problem is None:
            check(p.name, sha256_file(p), rec)      # the analyst's own zip has a recorded checksum too
            return p, "already present; not downloaded again"
        raise Stop(f"{p.name} in data/raw cannot be used: {problem}.\nMove it out of the folder, then run the script "
                   f"again or follow these steps.\n\n{T100_BY_HAND}")
    print("  T-100: filling in BTS's form (about half a minute)", flush=True)
    try:
        part, name = download_t100(RAW)
    except Exception as e:
        raise Stop(f"the T-100 file could not be downloaded by the script: {e}.\n\n{T100_BY_HAND}") from None
    problem = rf.t100_problem(part, rec.get(rf.T100_MEMBER, ""))
    if problem:
        part.unlink()   # our own rejected temporary file, not a raw file
        raise Stop(f"BTS sent a T-100 file, but {problem}. It was not kept.\n\n{T100_BY_HAND}")
    os.replace(part, RAW / name)
    return RAW / name, "downloaded by this run"


# ---------------------------------------------------------------------------
# The provenance file: write new blocks (only when asked, or when it holds no checksums yet)
# ---------------------------------------------------------------------------
BEGIN = "<!-- BEGIN {key}: written by scripts/01_download.py; edit the script, not this block -->"
END = "<!-- END {key} -->"
KEYS = ["ontime", "t100", "holidays"]

SKELETON = """# Data Provenance

Where each source came from and how it was obtained, one section per source.
The parts between the marker lines are written by `scripts/01_download.py`, but
only when it is run with `--update-record` or `--replace-checksum`; a normal run
reads the checksums here and changes nothing. Everything else is written by hand
from the publishers' pages.

## 1. On-time data: Reporting Carrier On-Time Performance (1987-present)

{ontime}

## 2. Passenger data: T-100 Domestic Segment (U.S. Carriers)

{t100}

## 3. Holidays: U.S. federal holidays, 2025

{holidays}
"""


def provenance_text(blocks):
    """The provenance file with new blocks between its marker lines. Nothing is written here."""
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
    return text


def replace_checksum(name, rec):
    """Record the checksum (and size) a file has now, in its own row of the provenance file and nowhere else."""
    if name not in rec or name == rf.T100_MEMBER:
        raise Stop(f"{name} has no recorded checksum of its own to replace.")
    path = RAW / name
    if not path.exists():
        raise Stop(f"{name} is not in data/raw, so there is no new checksum to record.")
    new = sha256_file(path)
    if new == rec[name]:
        print(f"{name} already matches its recorded checksum; nothing was changed.")
        return
    lines = PROV.read_text(encoding="utf-8").splitlines(keepends=True)
    rows = [i for i, line in enumerate(lines) if line.startswith(f"| `{name}` |") and f"`{rec[name]}`" in line]
    if len(rows) != 1:
        raise Stop(f"{name} should have one row with its checksum in {PROV.relative_to(ROOT)}, but has {len(rows)}. Nothing was changed.")
    row = lines[rows[0]].replace(f"`{rec[name]}`", f"`{new}`")
    lines[rows[0]] = re.sub(r"\| [\d,]+ \| `" + new, f"| {path.stat().st_size:,} | `{new}", row)
    PROV.write_text("".join(lines), encoding="utf-8")
    print(f"Replaced one recorded checksum, as asked: {name}\n  recorded: {rec[name]}\n  now:      {new}\n"
          "No other entry was changed. The other facts in its row (when it was saved, its rows) are as before.")


def fmt_cols(m):
    extra = f" ({m['columns'] - m['unnamed']} named + {m['unnamed']} unnamed)" if m["unnamed"] else ""
    return f"{m['columns']}{extra}"


def fmt_rc(m):
    s = f"{m['rows']:,} × {fmt_cols(m)}"
    return s + (f"; {m['ragged']:,} rows with a different field count" if m["ragged"] else "")


# ---------------------------------------------------------------------------
# Holidays: the 2025 table on the saved OPM page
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


# ---------------------------------------------------------------------------
# Getting each file
# ---------------------------------------------------------------------------
def fetch(url, name, rec, expected_name=None):
    """data/raw/name: checked if it is there, downloaded and then checked if it is not."""
    dest = RAW / name
    st = {"name": name, "url": url}
    if dest.exists():
        st["status"] = "already present; not downloaded again"
        st["sha256"] = sha256_file(dest)
        check(name, st["sha256"], rec)
    else:
        try:
            part, st["headers"] = download(url, dest, expected_name)
        except Exception as e:
            raise Stop(f"{name} could not be downloaded: {e}\nThe files already saved are kept; run the script again "
                       "to continue.") from None
        st["sha256"] = sha256_file(part)
        try:
            check(name, st["sha256"], rec, "the new download", fresh=True)
        except Stop:
            part.unlink()   # our own rejected temporary file, not a raw file
            raise
        os.replace(part, dest)
        st["status"] = "downloaded by this run"
    st["bytes"] = dest.stat().st_size
    st["saved"] = dt.datetime.fromtimestamp(dest.stat().st_mtime).astimezone()
    print(f"  {name}: {st['status']}", flush=True)
    return st


def unzip_csv(y, m, rec):
    """The month's CSV in data/raw: checked if it is there, taken out of the zip if it is not."""
    name = rf.csv_name(y, m)
    dest = RAW / name
    if dest.exists():
        check(name, sha256_file(dest), rec)
        return
    part = dest.with_name(name + ".part")
    with zipfile.ZipFile(RAW / rf.zip_name(y, m)) as z, z.open(name) as src, open(part, "wb") as out:
        for chunk in iter(lambda: src.read(1 << 20), b""):
            out.write(chunk)
    try:
        check(name, sha256_file(part), rec, "the zip", fresh=True)
    except Stop:
        part.unlink()       # our own rejected temporary file, not a raw file
        raise
    os.replace(part, dest)
    print(f"  {name}: unzipped", flush=True)


def verify(raw, rec):
    """Check the files in a folder: no internet, nothing written. Stops at the first file that differs."""
    if not rec:
        raise Stop("documentation/data_provenance.md holds no checksums to compare with.")
    needed = [rf.zip_name(y, m) for y, m in MONTHS] + [rf.csv_name(y, m) for y, m in MONTHS] \
        + [name for *_x, name in PAGES] + [name for *_x, name in LOOKUPS] + [name for *_x, name in OPM_FILES]
    missing, checked = [], 0
    for name in needed + [rf.csv_name(*UNUSED_MONTH)]:
        path = raw / name
        if not path.exists():
            missing += [name] if name in needed else []      # January 2026 may be absent: no step needs it
        elif name not in rf.CHANGING:
            if name not in rec:
                raise Stop(f"{name} has no recorded checksum in documentation/data_provenance.md.")
            check(name, sha256_file(path), rec, str(raw))
            checked += 1
    zips = sorted(raw.glob(rf.T100_PATTERN))
    for p in zips:
        check(p.name, sha256_file(p), rec, str(raw))    # only the analyst's own zip has a recorded checksum
        problem = rf.t100_problem(p)
        if problem:
            raise Stop(f"{p.name} in {raw} cannot be used: {problem}.\n\n{T100_BY_HAND}")
    if not zips:
        missing.append(f"the T-100 zip ({rf.T100_PATTERN})")
    if missing:
        raise Stop(f"missing from the raw files ({len(missing)}):\n  " + "\n  ".join(missing)
                   + f"\nRun  python3 {SCRIPT}  to get them.")
    n = check_holidays(raw)
    print(f"Raw files verified: {checked} match their recorded checksums, the T-100 data file has {rf.T100_ROWS:,} rows and "
          f"the recorded checksum, and the holiday calendar has the {n} recorded dates.")


def server_facts(url, old):
    """The date BTS gives for its copy of a zip; the date recorded before, if BTS does not answer."""
    try:
        with request(url, "HEAD") as r:
            return r.headers.get("Last-Modified") or old
    except Exception:
        return old


def update_record(started, rec, zips, dicts, opm, t100_path):
    """Measure every file and rewrite the Download facts in the provenance file."""
    text = PROV.read_text(encoding="utf-8") if PROV.exists() else ""
    for z in zips:
        z["measure"] = measure_zip(RAW / z["name"])
        old = re.search(re.escape(z["url"]) + r" \| ([^|]+?) \|", text)
        z["server"] = {"Last-Modified": server_facts(z["url"], old.group(1) if old else None)}
    for _src, _what, st in dicts:
        if st["name"].endswith(".csv"):
            st["measure"] = measure_csv_file(RAW / st["name"])
    analyst = [{"y": y, "m": m, "name": rf.csv_name(y, m),
                "measure": measure_csv_file(RAW / rf.csv_name(y, m)) if (RAW / rf.csv_name(y, m)).exists() else None}
               for y, m in MONTHS + [UNUSED_MONTH]]
    t100 = dict(measure_zip(t100_path), name=t100_path.name)
    page_h = holidays_from_page(RAW / "OPM_federal_holidays.html")
    ics_h = holidays_from_ics(RAW / rf.HOLIDAY_FILE)
    known = {z["name"] for z in zips} | {a["name"] for a in analyst} | {t100_path.name} \
        | {st["name"] for _s, _w, st in dicts} | {st["name"] for st in opm}
    others = sorted(p.name for p in RAW.iterdir() if p.is_file() and p.name not in known
                    and p.name not in (".DS_Store", ".gitkeep"))
    new = provenance_text(build_blocks(started, now(), zips, dicts, analyst, t100, opm, page_h, ics_h, others))
    after = rf.checksums_in(new)
    lost = [name for name, sha in rec.items() if after.get(name) != sha]
    if lost:
        raise Stop("the record was not updated, because these recorded checksums would change or be lost:\n  "
                   + "\n  ".join(lost) + "\nThe record describes the analyst's own files. A new copy of the project does not need to update it.")
    PROV.write_text(new, encoding="utf-8")
    print(f"Updated {PROV.relative_to(ROOT)}: {len(after)} checksums recorded, none of the earlier {len(rec)} changed.")


def main():
    ap = argparse.ArgumentParser(description="Download the raw data and check it against the recorded checksums.")
    ap.add_argument("--verify-only", action="store_true", help="check the files that are there; no internet, nothing written")
    ap.add_argument("--raw", type=Path, metavar="FOLDER", help="with --verify-only: the folder to check (default data/raw)")
    ap.add_argument("--update-record", action="store_true", help="rewrite the Download facts in data_provenance.md")
    ap.add_argument("--replace-checksum", metavar="FILE", help="record the checksum FILE has now, in place of the recorded one")
    a = ap.parse_args()
    if a.raw and not a.verify_only:
        ap.error("--raw can only be used with --verify-only")
    if a.verify_only + a.update_record + bool(a.replace_checksum) > 1:
        ap.error("use only one of --verify-only, --update-record and --replace-checksum")

    started = now()
    rec = rf.recorded_checksums()
    if a.verify_only:
        return verify((a.raw or RAW).resolve(), rec)
    if a.replace_checksum:
        return replace_checksum(Path(a.replace_checksum).name, rec)
    print(f"Run started {stamp(started)}; {len(rec)} checksums are recorded")
    RAW.mkdir(parents=True, exist_ok=True)
    zips = []
    for y, m in MONTHS:
        name = rf.zip_name(y, m)
        zips.append(dict(fetch(ZIP_URL.format(name=name), name, rec), y=y, m=m))
        unzip_csv(y, m, rec)
    unused = RAW / rf.csv_name(*UNUSED_MONTH)
    if unused.exists():
        check(unused.name, sha256_file(unused), rec)
    dicts = [(src, "field list", fetch(url, name, rec)) for src, url, name in PAGES]
    dicts += [(src, f"lookup table for `{field}`", fetch(LOOKUP_URL.format(code=code), name, rec, name))
              for src, field, code, name in LOOKUPS]
    opm = [fetch(url, name, rec) for _src, url, name in OPM_FILES]
    n = check_holidays(RAW)
    t100_path, status = get_t100(rec)
    print(f"  {t100_path.name}: {status}")
    print(f"Every file matches its recorded checksum; the holiday calendar has the {n} recorded dates."
          if rec else "No checksums were recorded yet; recording them now.")
    if a.update_record or not rec:
        update_record(started, rec, zips, dicts, opm, t100_path)


RULE = ("- **How the files are checked:** each run compares every data file with the SHA-256 checksum recorded here and stops if one "
        "differs. A normal run never changes a recorded checksum; that needs the option `--replace-checksum`. {files}")


def file_row(st, extra=""):
    return (f"| `{st['name']}` | {st.get('bytes', 0):,} | `{st.get('sha256', '')}` | "
            f"{stamp(st['saved']) if 'saved' in st else ''} | {st['status']}{extra} |")


def build_blocks(started, finished, zips, dicts, analyst, t100, opm, page_h, ics_h, others):
    run = f"Record last updated by `{SCRIPT}`: started {stamp(started)}, finished {stamp(finished)}."
    by_month = {(a["y"], a["m"]): a for a in analyst}

    # ---- on-time ----
    L = ["### Download facts", "", run, "",
         f"- **Landing page and field list:** {ONTIME_LANDING}",
         f"- **Address of each monthly zip:** `{ZIP_URL.format(name=rf.zip_name('YYYY', 'M'))}`, with the month written without a leading zero.",
         "- **How obtained:** the 13 zips, December 2024 to December 2025, were downloaded by the script. "
         f"The 14 unzipped CSVs were downloaded by the analyst on {ANALYST_CSV_DATE} (the date the analyst gives; no time was recorded). "
         "In a new copy of the project the script unzips the 13 CSVs from the zips; the comparison below shows they are the same files.",
         RULE.format(files="The field-list page `" + rf.CHANGING[0] + "` changes with every download (BTS writes new session codes into it), "
                     "so it is not compared as a whole. The checksum below is that of the analyst's copy."),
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
         "- **How obtained:** by hand, through the form on the landing page; BTS builds the file on request. "
         "The analyst's steps, on 21 December 2026: Geography = All, Year = 2025, Period = All Months; fields Passengers, DepPerformed, "
         "DepScheduled, Seats, AirlineID, UniqueCarrier, OriginAirportID, Origin, DestAirportID, Dest, Year, Month, Class; then download. "
         f"BTS named the file `{ANALYST_T100_FILE}`.",
         "- **In a new copy of the project:** the script fills in the same form with the same choices. BTS puts the date and time in the "
         f"zip's name, so any zip named `{rf.T100_PATTERN}` is accepted, but only if its data file has {rf.T100_ROWS:,} rows and the "
         "checksum recorded below. BTS sometimes sends an incomplete file. If the script stops, it prints the steps by hand; they are in "
         "the README too.",
         RULE.format(files="The field-list page `" + rf.CHANGING[1] + "` changes with every download (BTS writes new session codes into it), "
                     "so it is not compared as a whole. The checksum below is that of the analyst's copy."), ""]
    if t100:
        L += ["| File | Bytes | SHA-256 |", "|---|---:|---|", f"| `{t100['name']}` | {t100['bytes']:,} | `{t100['sha256']}` |", "",
              "| File inside the zip | Bytes | SHA-256 | Rows × columns |", "|---|---:|---|---|"]
        for x in t100["members"]:
            if "rows" in x:
                L.append(f"| {x['name']} | {x['bytes']:,} | {x['sha256']} | {fmt_rc(x)} |")
            else:
                L.append(f"| {x['name']} | {x['bytes']:,} | – | – |")
    else:
        L.append("**No T-100 zip was found in data/raw.**")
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
         "- **How obtained:** downloaded by the script.",
         RULE.format(files="The calendar file `" + rf.HOLIDAY_FILE + "` changes with every download (OPM writes new time stamps and codes into "
                     "it), so it is not compared as a whole. The script checks its 2025 holiday dates against the 11 dates in the table below "
                     "instead. The checksum below is that of the analyst's copy."), "",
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
    return {"ontime": ontime, "t100": t100_block, "holidays": holidays}


if __name__ == "__main__":
    try:
        main()
    except Stop as e:
        sys.exit(f"\nSTOPPED: {e}")
