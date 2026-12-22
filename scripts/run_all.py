"""run_all.py: the master script. Runs the whole project, from the raw data to the figures, the models and
the data inside the interactive report.

Run from anywhere:
    python3 scripts/run_all.py                    everything, downloads included (about 10 minutes)
    python3 scripts/run_all.py --skip-download    when the raw files are already in data/raw (about 1 minute)

It runs figure_style.py and then the numbered scripts, in order. Each one
starts in a new Python process, from the project folder, with nothing left
over from the one before. It reports each step and its time, and stops at the
first step that fails.

With --skip-download, step 1 downloads nothing. It checks that every raw file
is there and matches the checksum recorded in documentation/data_provenance.md,
and the run stops if one is missing or different.

At the end it lists every file the run wrote in data/processed, output,
documentation and docs, and says whether its content is the same as before the run. It
writes no file of its own.
"""

import argparse
import hashlib
import importlib.metadata
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # the project folder
STEPS = ["figure_style.py", "01_download.py", "02_audit.py", "03_build_hourly.py", "04_validate.py", "05_explore.py",
         "06_figures.py", "07_models.py", "08_page_data.py"]
WATCHED = ["data/processed", "output", "documentation", "docs"]


def versions():
    """Say which Python and packages this run uses, and where they differ from requirements.txt."""
    text = (ROOT / "requirements.txt").read_text(encoding="utf-8")
    python = re.search(r"^# Python (\S+)", text, flags=re.M).group(1)
    here = ".".join(map(str, sys.version_info[:3]))
    notes = [] if here == python else [f"Python {here} (the project used {python})"]
    pins = re.findall(r"^([A-Za-z0-9_.-]+)==(\S+)", text, flags=re.M)
    for name, pin in pins:
        try:
            have = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            have = "not installed"
        if have != pin:
            notes.append(f"{name} {have} (the project used {pin})")
    if notes:
        print("Versions that differ from requirements.txt; the results may not be byte-identical:\n  " + "\n  ".join(notes))
    else:
        print(f"Python {here} and all {len(pins)} packages have the versions in requirements.txt.")


def snapshot():
    """Every file the scripts may write: time last written, and a fingerprint of its content."""
    files = {}
    for folder in WATCHED:
        for p in sorted((ROOT / folder).rglob("*")):
            if p.is_file() and p.name not in (".gitkeep", ".DS_Store"):
                files[p.relative_to(ROOT).as_posix()] = (p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest())
    return files


def run(script, *options, live=False):
    """One script in a new Python process that ignores Python settings left in the environment (-E)."""
    command = [sys.executable, "-E", f"scripts/{script}", *options]
    if live:
        done, text = subprocess.run(command, cwd=ROOT), ""
    else:
        done = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                              errors="replace")
        text = done.stdout
    return done.returncode, text


def main():
    ap = argparse.ArgumentParser(description="Run the whole project, in order.")
    ap.add_argument("--skip-download", action="store_true",
                    help="download nothing; check that the raw files are present and match their recorded checksums")
    a = ap.parse_args()

    versions()
    before = snapshot()
    start = time.perf_counter()
    times = []
    for i, script in enumerate(STEPS, 1):
        download = script == "01_download.py"
        options = ["--verify-only"] if download and a.skip_download else []
        print(f"\n[{i} of {len(STEPS)}] {' '.join([script, *options])}", flush=True)
        t = time.perf_counter()
        code, text = run(script, *options, live=download)   # the download shows its progress as it goes
        times.append((script, time.perf_counter() - t))
        warnings = [line for line in text.splitlines() if re.search(r"\w*Warning: ", line)]
        if code:
            print("\n".join(text.splitlines()[-30:]))
            sys.exit(f"\nSTOPPED: {script} failed after {times[-1][1]:.1f} seconds. The steps after it were not run.")
        print(f"    done in {times[-1][1]:.1f} seconds" + (f", with {len(warnings)} warnings:" if warnings else ""))
        for line in warnings:
            print("    " + line[:200])
    total = time.perf_counter() - start

    after = snapshot()
    written = [f for f in after if f not in before or after[f][0] != before[f][0]]
    kinds = {f: "new" if f not in before else "same content" if after[f][1] == before[f][1] else "CONTENT CHANGED"
             for f in written}
    print(f"\nFiles written: {len(written)}")
    for f in written:
        print(f"  {f}  ({kinds[f]})")
    print("\nTime of each step")
    for script, seconds in times:
        print(f"  {script:<20}{seconds:8.1f} s")
    print(f"  {'total':<20}{total:8.1f} s  ({int(total // 60)} min {total % 60:.0f} s)")
    counts = {k: list(kinds.values()).count(k) for k in ("same content", "new", "CONTENT CHANGED")}
    print(f"\nAll {len(STEPS)} steps finished. {len(written)} files written: "
          + ", ".join(f"{n} {k.lower()}" for k, n in counts.items() if n) + ".")


if __name__ == "__main__":
    main()
