"""04_validate.py: check the processed hourly table against the codebook and the wrangling log.

Run from anywhere:   python3 scripts/04_validate.py

Reads data/processed/las_hourly_2025.csv, documentation/codebook.md and
documentation/wrangling_log.md. It only checks: it changes no file. It prints every test with PASS
or FAIL. If any test fails, it ends with a message naming each failure and exits with an error status.

Ranges and allowed values are read from the codebook itself, so a test fails if the codebook and the
data disagree. Nothing here is random. Every path is relative to the project folder, found from where
this script sits.
"""
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]          # the project folder
DATA = ROOT / "data" / "processed" / "las_hourly_2025.csv"
CODEBOOK = ROOT / "documentation" / "codebook.md"
WRANGLING_LOG = ROOT / "documentation" / "wrangling_log.md"

ROWS = 8_760
# The row accounting the wrangling log must show
ONTIME = {"read": 7_592_200, "R1": 199_363, "R2": 183_793}
T100 = {"read": 455_832, "R3": 358_904, "R4": 7_333, "2 (P1)": 3_136}
# Which table each wrangling-log step works on. Step 1 (the audit) reads both raw tables;
# step 35 (the script itself) has no rows.
ONTIME_STEPS = {"12 (P12)", "18 (P18)", "R1", "R2", "17 (P17)", "13 (P13)", "14 (P14)", "4 (P3)", "3 (P2)",
                "5 (P4)", "6 (P5)", "7 (P6)", "9 (P8)", "10 (P9)", "21", "22", "23", "19", "11 (P10 + P11)"}
T100_STEPS = {"16 (P16)", "R3", "R4", "15 (P15)", "8 (P7)", "2 (P1)"}
HOUR_STEPS = {"20", "25", "26", "24", "27", "28", "29", "30", "31", "36", "32", "33", "34"}
OTHER_STEPS = {"1", "35"}

RESULTS = []


def test(name, ok, detail):
    RESULTS.append((name, bool(ok), detail))


# ---------------------------------------------------------------------------
# Reading the codebook and the wrangling log (markdown tables)
# ---------------------------------------------------------------------------
def md_table(path, first_header):
    """The rows of the markdown table whose header starts with first_header, as dictionaries."""
    lines = path.read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(f"| {first_header} |"))
    header = [c.strip() for c in lines[start].strip().strip("|").split("|")]
    rows = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        rows.append(dict(zip(header, [c.strip() for c in line.strip().strip("|").split("|")])))
    return rows


def number(text):
    return float(text.replace("−", "-").replace(",", ""))


NUM = r"[−-]?[\d,]+(?:\.\d+)?"
STAMP = r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}"


def allowed(cell, kind):
    """What a codebook "Allowed values or range" cell permits. Text in brackets is explanation."""
    head = cell.split("(")[0].strip()
    if kind == "date-time":
        m = re.fullmatch(f"({STAMP}) to ({STAMP})", head)
        return (pd.Timestamp(m.group(1)), pd.Timestamp(m.group(2))) if m else None
    m = re.fullmatch(f"({NUM}) to ({NUM})", head)
    if kind == "numeric":
        return (number(m.group(1)), number(m.group(2))) if m else None
    if m:                                            # categorical "a to b": every whole number from a to b
        return set(range(int(number(m.group(1))), int(number(m.group(2))) + 1))
    if re.fullmatch(r"\d+(, \d+)*", head):           # categorical list "0, 1"
        return {int(x) for x in head.split(", ")}
    return None


def kind_of(type_cell):
    if "date-time" in type_cell:
        return "date-time"
    if "categorical" in type_cell:
        return "categorical"
    if "numeric" in type_cell:
        return "numeric"
    return None


def plain(v):
    """A number as plain text: 7,320.77 or 54."""
    v = float(v)
    return f"{int(v):,}" if v.is_integer() else f"{v:,.4f}"


def first_number(cell):
    m = re.search(r"\d[\d,]*", cell)
    return int(m.group(0).replace(",", "")) if m else None


# ---------------------------------------------------------------------------
# The tests
# ---------------------------------------------------------------------------
def main():
    H = pd.read_csv(DATA, float_precision="round_trip")      # decimals read back exactly as written
    H["hour_start"] = pd.to_datetime(H.hour_start, format="%Y-%m-%d %H:%M", errors="coerce")
    book = md_table(CODEBOOK, "Name")
    spec = {r["Name"]: (kind_of(r["Type"]), r["Allowed values or range"]) for r in book}

    # 0. The codebook describes exactly the file's columns
    names = [r["Name"] for r in book]
    test("The codebook has one row per column of the file",
         names == list(H.columns),
         f"{len(names)} codebook rows, {H.shape[1]} columns"
         + ("" if names == list(H.columns) else
            f"; only in the codebook: {sorted(set(names) - set(H.columns))}; only in the file: {sorted(set(H.columns) - set(names))}"))
    unreadable = [n for n, (k, cell) in spec.items() if k is None or allowed(cell, k) is None]
    test("Every codebook type and range can be read", not unreadable,
         "all readable" if not unreadable else f"cannot read: {unreadable}")

    # 1-2. hour_start unique; 8,760 rows
    dup = int(H.hour_start.duplicated(keep=False).sum())
    test("hour_start is unique", dup == 0, f"{H.hour_start.nunique():,} distinct values in {len(H):,} rows; {dup:,} rows share a value")
    test("The row count equals 8,760", len(H) == ROWS, f"{len(H):,} rows")

    # 3. Ranges, from the codebook
    out = []
    for n, (k, cell) in spec.items():
        if k != "numeric" or n not in H or n in unreadable:
            continue
        lo, hi = allowed(cell, k)
        x = pd.to_numeric(H[n], errors="coerce")
        bad = ~x.between(lo, hi)
        if bad.any():
            out.append(f"{n}: {int(bad.sum()):,} value(s) outside {cell} or not a number "
                       f"(observed {plain(x.min())} to {plain(x.max())})")
    nums = [n for n, (k, _) in spec.items() if k == "numeric"]
    test("Every numeric variable lies inside its codebook range", not out,
         f"{len(nums)} numeric variables checked" + ("" if not out else "; " + "; ".join(out)))
    lo, hi = allowed(spec["hour_start"][1], "date-time")
    bad = ~H.hour_start.between(lo, hi)
    test("hour_start lies inside its codebook range", not bad.any(),
         f"{H.hour_start.min():%Y-%m-%d %H:%M} to {H.hour_start.max():%Y-%m-%d %H:%M}; {int(bad.sum()):,} outside")

    # 4. Categorical values, from the codebook
    out = []
    cats = [n for n, (k, _) in spec.items() if k == "categorical"]
    for n in cats:
        if n not in H or n in unreadable:
            continue
        ok = allowed(spec[n][1], "categorical")
        extra = sorted(plain(v) for v in set(H[n].dropna().unique()) - ok)
        if extra or H[n].isna().any():
            out.append(f"{n}: values not in the codebook {extra}")
    test("Every categorical variable takes only its codebook values", not out,
         f"{len(cats)} categorical variables checked" + ("" if not out else "; " + "; ".join(out)))

    # 5. No missing values
    miss = {c: int(H[c].isna().sum()) for c in H.columns if H[c].isna().any()}
    test("No variable has a missing value", not miss,
         f"{H.shape[1]} columns checked" + ("" if not miss else f"; missing: {miss}"))

    # 6. 0/1 flags
    out = {c: sorted(plain(v) for v in set(H[c].dropna().unique()) - {0, 1}) for c in ["any_cxl_div", "holiday"]}
    out = {c: v for c, v in out.items() if v}
    test("any_cxl_div and holiday hold only 0 and 1", not out, "both hold only 0 and 1" if not out else f"other values: {out}")

    # 7. pax_gap, exactly as written
    diff = H.pax_gap != (H.est_landed_pax - H.est_sched_pax)
    test("pax_gap equals est_landed_pax minus est_sched_pax in every row", not diff.any(),
         f"{int(diff.sum()):,} of {len(H):,} rows differ (exact comparison)")

    # 8. departed + overdue never above scheduled
    over = (H.departed_by_decision + H.overdue_at_decision) > H.scheduled_flights
    test("departed_by_decision + overdue_at_decision never exceeds scheduled_flights", not over.any(),
         f"{int(over.sum()):,} of {len(H):,} rows exceed")

    # 9. The wrangling log's row accounting
    log = md_table(WRANGLING_LOG, "Step")
    problems = []
    steps = [r["Step"] for r in log]
    for name, group in [("on-time", ONTIME_STEPS), ("T-100", T100_STEPS), ("hourly", HOUR_STEPS), ("other", OTHER_STEPS)]:
        missing = group - set(steps)
        if missing:
            problems.append(f"{name} steps missing from the log: {sorted(missing)}")
    unknown = [s for s in steps if s not in ONTIME_STEPS | T100_STEPS | HOUR_STEPS | OTHER_STEPS]
    if unknown:
        problems.append(f"log rows not assigned to a table: {unknown}")
    by = {r["Step"]: r for r in log}
    if "1" in by:
        m = re.search(r"([\d,]+) on-time; ([\d,]+) T-100", by["1"]["Rows before"])
        if not m or (int(m.group(1).replace(",", "")), int(m.group(2).replace(",", ""))) != (ONTIME["read"], T100["read"]):
            problems.append("step 1 does not read 7,592,200 on-time and 455,832 T-100 rows")
    chains = {}
    for name, group, start in [("on-time", ONTIME_STEPS, ONTIME["read"]), ("T-100", T100_STEPS, T100["read"]),
                               ("hourly", HOUR_STEPS, 0)]:
        prev, chain = start, [start]
        for r in log:                                  # in log order
            if r["Step"] not in group:
                continue
            before, after = first_number(r["Rows before"]), first_number(r["Rows after"])
            if before != prev:
                problems.append(f"{name} step {r['Step']}: rows before {before:,} but the previous step left {prev:,}")
            if after != prev:
                chain.append(after)
            prev = after
        chains[name] = chain
    for step, want in [("R1", ONTIME["R1"]), ("R2", ONTIME["R2"]), ("R3", T100["R3"]), ("R4", T100["R4"]),
                       ("2 (P1)", T100["2 (P1)"]), ("20", ROWS), ("34", ROWS)]:
        if step in by and first_number(by[step]["Rows after"]) != want:
            problems.append(f"step {step}: rows after {by[step]['Rows after']}, expected {want:,}")
    if chains.get("hourly", [None])[-1] != len(H):
        problems.append(f"the log ends with {chains['hourly'][-1]:,} hours, the file has {len(H):,} rows")
    shown = (" → ".join(f"{x:,}" for x in chains["on-time"]) + f" → {chains['hourly'][-1]:,} hours; "
             + " → ".join(f"{x:,}" for x in chains["T-100"]))
    test("The row accounting in the wrangling log adds up", not problems,
         shown + ("" if not problems else "; " + "; ".join(problems)))

    # Report
    width = max(len(n) for n, _, _ in RESULTS)
    for i, (n, ok, d) in enumerate(RESULTS, 1):
        print(f"{i:>2}. {'PASS' if ok else 'FAIL'}  {n:<{width}}  {d}")
    failed = [n for n, ok, _ in RESULTS if not ok]
    if failed:
        sys.exit(f"\nVALIDATION FAILED: {len(failed)} of {len(RESULTS)} tests failed:\n  - " + "\n  - ".join(failed))
    print(f"\nAll {len(RESULTS)} tests passed. No file was changed.")


if __name__ == "__main__":
    main()
