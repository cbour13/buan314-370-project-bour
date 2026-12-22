"""raw_files.py: what the raw files are and how they are checked. A helper, not a step.

01_download.py, 02_audit.py and 03_build_hourly.py load it, so all of them
find and check the raw files in the same way. It reads data/raw and
documentation/data_provenance.md and never changes either.

The rules
- Every data file is compared with the SHA-256 checksum (a fingerprint that
  changes if the file changes) recorded in documentation/data_provenance.md.
- Three files change with every download, because the web server writes new
  codes or time stamps into them (CHANGING). They are not compared as a whole.
  The 11 holiday dates in the calendar file are checked instead.
- BTS puts the date and time into the name of each T-100 zip, so any zip that
  fits T100_PATTERN is accepted. What counts is the data file inside it: its
  rows and its checksum.
"""

import csv
import datetime as dt
import hashlib
import io
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # the project folder
RAW = ROOT / "data" / "raw"
PROV = ROOT / "documentation" / "data_provenance.md"

MONTHS = [(2024, 12)] + [(2025, m) for m in range(1, 13)]   # 13 months, month without a leading zero
UNUSED_MONTH = (2026, 1)                                     # may be present; no step needs it

T100_PATTERN = "T_T100D_SEGMENT_US_CARRIER_ONLY*.zip"
T100_MEMBER = "T_T100D_SEGMENT_US_CARRIER_ONLY.csv"          # the data file inside the zip
T100_ROWS = 455_832

HOLIDAY_FILE = "OPM_federal_holidays.ics"
CHANGING = ("BTS_ontime_field_list_DL_SelectFields_FGJ.html",
            "BTS_T100_field_list_DL_SelectFields_FIM.html", HOLIDAY_FILE)


def zip_name(y, m):
    return f"On_Time_Reporting_Carrier_On_Time_Performance_1987_present_{y}_{m}.zip"


def csv_name(y, m):
    return f"On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_{y}_{m}.csv"


# ---------------------------------------------------------------------------
# What is recorded in the provenance file
# ---------------------------------------------------------------------------
def recorded_checksums():
    """File name -> SHA-256, as recorded in data_provenance.md."""
    return checksums_in(PROV.read_text(encoding="utf-8")) if PROV.exists() else {}


def checksums_in(text):
    """File name -> SHA-256, from the file tables in the text of the provenance file. The data file inside
    the T-100 zip is listed under its own name (T100_MEMBER)."""
    found = {}
    for line in text.splitlines():
        m = re.match(r"\| `([^`]+)` \|.*?`([0-9a-f]{64})`", line) or \
            re.match(r"\| (" + re.escape(T100_MEMBER) + r") \| [\d,]+ \| ([0-9a-f]{64}) \|", line)
        if m:
            found.setdefault(m.group(1), m.group(2))
    return found


def recorded_holidays():
    """The 2025 holiday dates in the provenance file's table (11 dates; one date holds two holidays)."""
    if not PROV.exists():
        return set()
    return {dt.date.fromisoformat(d) for d in
            re.findall(r"^\| (2025-\d\d-\d\d) \(\w+\) \|", PROV.read_text(encoding="utf-8"), flags=re.M)}


# ---------------------------------------------------------------------------
# Measuring files
# ---------------------------------------------------------------------------
def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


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


def holidays_from_ics(path):
    """(date, name) of each 2025 event in the holiday calendar file."""
    raw = path.read_text(encoding="utf-8", errors="replace").replace("\r\n ", "").replace("\n ", "")
    out = []
    for ev in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", raw, flags=re.S):
        d = re.search(r"DTSTART[^:\n]*:(\d{8})", ev)
        s = re.search(r"SUMMARY[^:\n]*:(.*)", ev)
        if d and d.group(1).startswith("2025"):
            out.append((dt.datetime.strptime(d.group(1), "%Y%m%d").date(), s.group(1).strip() if s else ""))
    return sorted(out)


# ---------------------------------------------------------------------------
# The T-100 zip, whatever BTS named it
# ---------------------------------------------------------------------------
def t100_problem(path, recorded=None):
    """Why a T-100 zip cannot be used, or None if its data file is the recorded one."""
    want = recorded_checksums().get(T100_MEMBER) if recorded is None else recorded
    try:
        with zipfile.ZipFile(path) as z:
            if T100_MEMBER not in z.namelist():
                return f"it holds no file named {T100_MEMBER}"
            with z.open(T100_MEMBER) as f:
                m = measure_csv_stream(f)
    except zipfile.BadZipFile:
        return "it is not a readable zip file"
    if m["rows"] != T100_ROWS:
        return f"its data file has {m['rows']:,} rows, not {T100_ROWS:,}"
    if want and m["sha256"] != want:
        return f"its data file has checksum {m['sha256']}, not the recorded {want}"
    return None


def find_t100(raw=RAW):
    """The T-100 zip in the raw folder whose data file is the recorded one. Stops if there is none."""
    zips = sorted(Path(raw).glob(T100_PATTERN))
    why = []
    for p in zips:
        problem = t100_problem(p)
        if problem is None:
            return p
        why.append(f"  {p.name}: {problem}")
    raise SystemExit("STOPPED: no usable T-100 zip in data/raw"
                     + (":\n" + "\n".join(why) if why else f" (nothing there fits {T100_PATTERN}).")
                     + "\nRun scripts/01_download.py: it tries to download the file, and prints the steps to do it by hand.")


def read_t100(raw=RAW):
    """The bytes of the T-100 data file. Any other file in the zip (BTS may add a description) is left alone."""
    with zipfile.ZipFile(find_t100(raw)) as z:
        return z.read(T100_MEMBER)
