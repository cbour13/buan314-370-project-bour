# 011: Download script (Stage 1) and the completed provenance record (Stage 2)

| | |
|---|---|
| Date | 2026-12-21 |
| Assistant | Claude Code (VS Code extension), model Claude Opus 5.5 (`claude-opus-5-5`) |
| Summary row | [prompt_log.md, row 11](../prompt_log.md) |

## Prompt (verbatim)

The analyst's message began "yes, commit and push,", which answered prompt 10's last question (see step 1), followed by this prompt, the version the assistant acted on:

```text
Context: My project has three sources.
(1) On-time data: "Reporting Carrier On-Time Performance (1987-present)", published by the Bureau of Transportation Statistics (BTS), U.S. Department of Transportation. Landing page: https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr . File addresses, one zip per month, for December 2024 through December 2025 (13 files): https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_YYYY_M.zip , with the month written without a leading zero (2024_12, then 2025_1 to 2025_12). Its data dictionary is the field list on the landing page plus the BTS lookup tables you used in prompt 2.
(2) Passenger data: "T-100 Domestic Segment (U.S. Carriers)", published by BTS. Landing page: https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45 . I downloaded it through the page's form on 21 December 2026 with Geography = All, Year = 2025, Period = All Months, and these fields: Passengers, DepPerformed, DepScheduled, Seats, AirlineID, UniqueCarrier, OriginAirportID, Origin, DestAirportID, Dest, Year, Month, Class. The file is data/raw/T_T100D_SEGMENT_US_CARRIER_ONLY_20261221_042945.zip. Its data dictionary is the field list on that page plus the Class lookup table.
(3) Holidays: the 2025 federal holidays published by the U.S. Office of Personnel Management at https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/ .
data/raw already holds the on-time data as unzipped CSVs that I downloaded on [DATE], including January 2026, which the project no longer uses. My course requires a provenance record with these fields for each source: source and publisher; address and date; version (the release, vintage or "last updated" date the publisher shows); license and citation (terms quoted, plus the citation the publisher asks for); how obtained (scripted, or the manual steps); file facts (name, size, checksum, rows and columns); what it covers (what one row is; period, place and population; how the publisher collected it); known limits (who or what is missing, changes in definitions, publisher warnings).

Ask: Work in two stages and report after each.
Stage 1, download. Write the first numbered script, scripts/01_download.py. It downloads the 13 on-time zips into data/raw under their original names, and saves a copy of each source's data dictionary (the two field-list pages and the lookup tables) and the OPM holiday page or its calendar file into data/raw. It writes to documentation/data_provenance.md, one section per source: the addresses, the date and time, each file's size and checksum, and the rows and columns of each data file. For the T-100 file, which the script cannot download, it records size, checksum, rows, columns and my manual steps. Run it, then show me the Stage 1 checks below.
Stage 2, complete the record. Read each publisher's landing page and documentation and fill in the remaining fields for all three sources. Add a suggested citation for each in the publisher's preferred form. Include these known limits where the pages or our earlier checks support them: the on-time data cover only carriers with at least half of one percent of domestic scheduled passenger revenue; international and charter flights are absent; BTS revised T-100 from October 2025 onward in its November 2026 release; January 2026 is present in data/raw but unused.

Constraints: Never edit, rename or delete a raw file, including the CSVs already there and the January 2026 file. If a zip is already present with the same checksum, do not download it again. For each month, compare the CSV inside the downloaded zip with my existing CSV by checksum and report any that differ; replace nothing. If a download cannot be scripted, or a site refuses automated access, stop, tell me exactly what to click, and record those manual steps after I place the file. If Stage 1 fails for any file, do not start Stage 2 until I say so. In Stage 2, quote or point to the sentence on the publisher's page that supports every field; where you cannot find support, write UNVERIFIED and leave it for me; do not fill gaps from general knowledge. No passwords or keys in the script. Use paths relative to the project folder. Keep everything in data/raw out of Git. When both stages are checked, show me the commit message, then commit and push.

Verify: After Stage 1: each on-time file's row count beside the count BTS states (5,848,765 for January to October 2025 combined; "not found" where BTS shows none); the T-100 row count (455,832 expected); the first five rows of the January 2025 on-time file and of the T-100 file; the 11 holiday dates recorded. After Stage 2: a list of every field marked UNVERIFIED, by source, and where I might look to settle each one.
```

### Earlier versions (verbatim)

**Version 1** arrived while prompt 10 was still running. The assistant deferred it until prompt 10's log commit was approved, and said it would record 19 December 2026 for "[DATE]":

```text
Context: My project has three sources.
(1) On-time data: "Reporting Carrier On-Time Performance (1987-present)", published by the Bureau of Transportation Statistics (BTS), U.S. Department of Transportation. Landing page: https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr . File addresses, one zip per month, for December 2024 through December 2025 (13 files): https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_YYYY_M.zip , with the month written without a leading zero (2024_12, then 2025_1 to 2025_12). Its data dictionary is the field list on the landing page plus the BTS lookup tables you used in prompt 2 (airline ID, airport ID, carrier code, CancellationCode, DayOfWeek).
(2) Passenger data: "T-100 Domestic Segment (U.S. Carriers)", published by BTS. Landing page: https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45 . I downloaded it through the page's form on 21 December 2026 with Geography = All, Year = 2025, Period = All Months, and these fields: Passengers, DepPerformed, DepScheduled, Seats, AirlineID, UniqueCarrier, OriginAirportID, Origin, DestAirportID, Dest, Year, Month, Class. The file is data/raw/T_T100D_SEGMENT_US_CARRIER_ONLY_20261221_042945.zip. Its data dictionary is the field list on that page plus the Class lookup table.
(3) Holidays: the 2025 federal holidays published by the U.S. Office of Personnel Management at https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/ .
data/raw already holds the on-time data as unzipped CSVs that I downloaded on [DATE], including January 2026, which the project no longer uses.

Ask: Write the first numbered script, scripts/01_download.py. It downloads the 13 on-time zips into data/raw under their original names, and saves a copy of each source's data dictionary (the two field-list pages and the lookup tables) and the OPM holiday page or its calendar file into data/raw. It then writes to documentation/data_provenance.md, with one section per source: the addresses, the date and time, each file's size and checksum, and the rows and columns of each data file. For the T-100 file, which the script cannot download, record its size, checksum, rows and columns, and the manual steps above. Run it.

Constraints: Never edit, rename or delete a raw file, including the CSVs already there and the January 2026 file; record in the provenance file that January 2026 is present but unused, and why. If a zip is already present with the same checksum, do not download it again. For each month, compare the CSV inside the downloaded zip with my existing CSV by checksum and report any that differ; do not replace anything. If a download cannot be scripted because a site needs a click-through or a sign-in, or refuses automated access, stop, tell me exactly what to click, and record those manual steps in the provenance file after I place the file in data/raw. No passwords or keys in the script. Use paths relative to the project folder. Confirm that everything in data/raw stays out of Git.

Verify: Show each on-time file's row count beside the count BTS states: 5,848,765 for January to October 2025 combined, and whatever you can find for December 2024, November 2025 and December 2025 (write "not found" if BTS shows none). Show the T-100 row count (455,832 expected). Show the first five rows of the January 2025 on-time file and of the T-100 file so I can compare them with the files opened in a spreadsheet. List the 11 holiday dates the script recorded.
```

**Version 2** was interrupted by the analyst before the assistant acted on it:

```text
Context: documentation/data_provenance.md has the download facts. My course requires these fields as well: [

What the provenance record contains
Field	Example of what to record
Source and publisher	Name of the data set; the organization that collected and published it.
Address and date	The exact page and file address; the date and time you downloaded it.
Version	The release, vintage or "last updated" date shown by the publisher.
License and citation	The terms of use, quoted; the citation the publisher asks for.
How obtained	Scripted download, or the manual steps (which buttons, which filters) if a script was not possible.
File facts	File name, size, a checksum (a fingerprint that changes if the file changes), rows and columns as downloaded.
What it covers	What one row is; the period, place and population covered; how the publisher collected it.
Known limits	Who or what is missing; changes in definitions over time; anything the publisher warns about.

].

Ask: Read the publisher's landing page and documentation and fill in the remaining fields. Add a suggested citation in the publisher's preferred form.

Constraints: For every field, quote or point to the sentence on the publisher's page that supports it. Where you cannot find support, write UNVERIFIED and leave it for me. Do not fill gaps from general knowledge.

Verify: List the fields marked UNVERIFIED and where I might look to settle each one.
```

## What the assistant did

Paths are shortened: `<project>` is the project folder, and `<scratch folder>` is the assistant's temporary folder for this session.

### Step 1. Closed prompt 10: committed and pushed its log

```bash
git add documentation/prompt_log.md documentation/ai_prompt_log/010_git_setup_and_push.md
git commit -q -F <scratch folder>/commit_msg_010_log.txt
git push -q origin main
```

These are the checks after the log commit, which record 010 said would go into the next record:

```text
latest commit: b60b441  2026-12-21 03:23:24 -0800  Log prompt 10: Git setup, first commit and push to GitHub
uncommitted files: 0
computer: b60b441e911c71fba0ec1c796025234783716e25
GitHub:   b60b441e911c71fba0ec1c796025234783716e25
tracked files from data/raw: 0
tracked files: 28
```

### Step 2. Read the earlier records and the raw folder

- **Record 002:** prompt 2 used four BTS lookup tables: airports (`Dest`), airport IDs (`DestAirportID`), `CancellationCode` and `DayOfWeek`. It found no BTS row count for December 2024, November 2025 or December 2025.
- **`data/raw`:** it held the 14 analyst CSVs, the T-100 zip, `.DS_Store` and `.gitkeep`.
- **Records 004–009 and the proposal, searched for "January 2026":** record 004 says "No flight dated January 2026 is scheduled to land in 2025."

### Step 3. Tested that each site answers a script, without saving anything to the project

`<scratch folder>/probe11.py` sent requests with the header `User-Agent: ArrivalGap-course-project/1.0 (Python urllib; scripted data download)` and saved pages to `<scratch folder>/probe11/`:
- **The on-time zips:** HEAD requests for 2024_12, 2025_1 and 2025_12 all returned 200, with `Last-Modified` dates of 14 Mar 2025, 8 May 2025 and 20 Mar 2026.
- **The two field-list pages and the OPM holiday page:** each returned 200.
- **The lookup links:** found in the field-list pages' HTML.
  - On-time: `Dest` → `Y_NVecbeg`, `DestAirportID` → `Y_NVecbeg_VQ`, `CancellationCode` → `Y_PNaPRYYNgVba`, `DayOfWeek` → `Y_jRRXQNlf`.
  - T-100: `Class` → `Y_fReiVPR_PYNff`.
  - BTS names each download in its `Content-Disposition` header, for example `L_WEEKDAYS.csv` and `L_SERVICE_CLASS.csv`.
- **The OPM page:** has a "2025" tab, with a table captioned "2025 Holiday Schedule", and links to `holidays.ics`.

### Step 4. Wrote `scripts/01_download.py`, and ran it

The script's opening comment describes it. In short:
- **Downloads:** each of the 13 zips goes to a temporary `.part` file, is checked by reading every CSV inside it (which also checks the zip's CRC), and then gets its final name.
- **Existing files:** a file already in `data/raw` is never downloaded again or overwritten. Its SHA-256 is compared with the checksum recorded on the last run, read from the provenance file's tables.
- **Dictionaries:** it saves the two field-list pages, five lookup tables and the OPM page and calendar file.
- **Measuring:** it counts the bytes, SHA-256, rows and columns of every file, and compares each zip's CSV with the analyst's CSV.
- **Writing:** it writes three blocks of `documentation/data_provenance.md` between marker lines. On the first run it replaced the empty template from prompt 1.

**Run 1** (`python3 scripts/01_download.py`, in the background; 03:27:56–03:40:46 PST):
- **Files:** all 13 zips, both pages and all 5 lookups were downloaded.
- **Exit code 1:** `holidays: time data 'Monday, January 20 * 2025' does not match format '%A, %B %d %Y'`. OPM marks Inauguration Day with a footnote star that the date reader did not remove.

**Fix:** the reader now removes `<span class="Footnote">…</span>` before reading the date, and the script prints the OPM files' status. The fixed reader was first tested on the saved OPM copies: 12 rows on the page, 11 distinct dates, and 12 calendar-file events in 2025. No page date was missing from the calendar file.

**Run 2** (03:41:10–03:42:05 PST, exit code 0):
- "37 checksums recorded earlier".
- Every file "already present; not downloaded again".
- No checksum differences.

**Run 3** (03:48:17–03:49:11 PST, exit code 0), after Stage 2: the only lines of the provenance file that changed were the three "Last run" lines.

### Step 5. Looked for BTS's own monthly counts

- **A web search** found BTS newsroom pages and DOT Air Travel Consumer Report PDFs for the three months.
- **A web-fetch helper** was sent the five likeliest addresses: two BTS newsroom pages and three DOT ATCR PDFs, for December 2024, November 2025 and December 2025. All five returned HTTP 403, and it reported NOT FOUND for each month. Its brief asked for a total flight count for each month, quoted verbatim with what it counts and its address, and forbade estimates.
- **TranStats "Flight Delays at a Glance", monthly** (`https://www.transtats.bts.gov/HomeDrillChart_Month.asp`): a plain request shows only 2026. Its form `formDest` posts `Airport`, `Carrier`, `xYear` and `Arr_Del`. Posting `Airport=DDD, Carrier=DDD, xYear=2024` (then `2025`) `, Arr_Del=1` returned each year's months.
  - The "Flight Operations" column reads 590,581 for December 2024.
  - For 2025 it reads 539,747, 504,884, 600,872, 583,950, 605,648, 611,575, 631,428, 602,378, 562,439, 605,844, 570,550 and 582,304, with "2025 (Annual) … 7,001,619".

### Step 6. Stage 1 checks

`<scratch folder>/check_stage1.py` printed:
- the row counts from the provenance file beside BTS's counts (all 13 equal, and the January–October 2025 sum is 5,848,765);
- the first five rows of the January 2025 zip's CSV (first 12 columns) and of the T-100 CSV (all 13);
- the holiday table;
- `git check-ignore` for every entry in `data/raw`: 39 of 39 ignored by `.gitignore:100:data/raw/`. `git ls-files data/raw` printed nothing.

Its output was saved to `<scratch folder>/check_stage1_out.txt`, and is reproduced in the last message of the reply below.

### Step 7. Stage 2: read the publishers' pages

- **TranStats pages:** `<scratch folder>/fetch_stage2.py` saved them to `<scratch folder>/stage2/`, all HTTP 200. They were the on-time table profile (TableInfo FGJ), the on-time database profile (DatabaseInfo EFD), the T-100 table profile (TableInfo FIM), the T-100 database profile (DatabaseInfo EED), the TranStats home page and the Data Release History (`releaseinfo.asp`, "Updated: 12/21/2026").
- **Refused:** `https://www.transportation.gov/web-policies` and `https://www.bts.gov/` returned HTTP 403.
- **Text searches:** the pages' text was searched for cite, citation, license, public domain, copyright, terms of use, Latest Available, Updated, Release, revision, charter, international, non-stop, collected, Form, CFR, Coverage and Records. None of the pages contains terms of use or a citation.
- **Read without changing them:** the `readme.html` inside the January 2025 zip, the five lookup tables, and the saved OPM page.
  - The OPM page shows no date, no terms and no citation. Its footer links only to "Privacy Program" and "Accessibility".
- **BTS Open Data Catalog:** a search through its API (`https://data.bts.gov/api/catalog/v1`) returned other publishers' datasets only.
- **T-100 rows by class:** counted from the zip, read-only: F 358,904; G 33,488; L 53,905; P 9,535. Passengers in class L: 3,311,351.
- **T-100 Reporting Guide:** its address is linked from the T-100 database profile.

### Step 8. Stage 2: wrote the course fields

- **Drafting:** the text was drafted in `<scratch folder>/stage2_text.md`, with each quote tagged by the page it comes from.
- **Checking and inserting:** `<scratch folder>/insert_stage2.py` checked all 47 tagged quotes against their pages' text, ignoring differences in spacing. All 47 were found, and only then was the text inserted. It sits after each source's END marker, so the script never rewrites it.
- **Intro:** a sentence was added to the provenance file's introduction explaining the two parts.
- **Result:** 10 entries are marked UNVERIFIED.

### Step 9. Logging

- **Prompt texts:** the prompt and its two earlier versions were read from the session record, with the editor's notes and the paste markers removed.
- **Replies:** ten of the assistant's messages were saved in the session record. The others were copied from the conversation into `<scratch folder>/replies_missing_011.md`.
- **Building the log:** a script assembled this file and added row 11 to `prompt_log.md` above "## Loops".

## Files created or changed

| File | Change |
|---|---|
| `scripts/01_download.py` | New. |
| `documentation/data_provenance.md` | The empty template replaced: one section per source, each with "Download facts" (written by the script) and "Course fields" (written by hand). |
| `documentation/prompt_log.md` | Row 11. |
| `documentation/ai_prompt_log/011_download_script_and_provenance.md` | This record (new). |
| `data/raw/` (ignored by Git; nothing existing was changed) | Added 13 on-time zips, `BTS_ontime_field_list_DL_SelectFields_FGJ.html`, `BTS_T100_field_list_DL_SelectFields_FIM.html`, `L_AIRPORT.csv`, `L_AIRPORT_ID.csv`, `L_CANCELLATION.csv`, `L_WEEKDAYS.csv`, `L_SERVICE_CLASS.csv`, `OPM_federal_holidays.html` and `OPM_federal_holidays.ics`. |

## Assumptions and deviations

- **"[DATE]"** was left blank in the prompt. The provenance file records 19 December 2026, the date in the proposal, which the analyst had insisted on in prompt 10. The assistant said so in its reply to version 1, and the analyst did not object.
- **Lookup tables:** the four used in prompt 2, as the final version says. Version 1 also named airline ID and carrier code; these were not saved.
- **Saved names:** the zips and lookup tables keep BTS's own names. The pages and the OPM files have descriptive names, because a page has no file name of its own.
- **"Already present with the same checksum":** BTS publishes no checksums. So the script compares each existing file with the checksum it recorded on its first run, and it never downloads a file that is already present.
- **Stage 1's first run failed on one step,** reading OPM's dates; no file failed to download. After the fix, run 2 completed with no problems. The assistant then went on to Stage 2, because the prompt holds Stage 2 back only "If Stage 1 fails for any file".
- **The analyst's list of limits:** "international and charter flights are absent" was recorded only where supported.
  - For on-time, international flights are absent (supported); charter flights are UNVERIFIED.
  - For T-100, international flights are absent (supported), but non-scheduled passenger flights (class L) are present in the file, and the project uses class F only.
- **Citations:** no page states a preferred form. Each suggested citation is built only from names, addresses and dates on the publisher's pages, and is labelled that way.
- **"Report after each" stage:** reported in a message between steps. In this editor, those messages are shown to the analyst as they are written.
- **Message 32 says "Nine"** of the assistant's messages were saved in the session record. The count was ten, and message 33 corrects it.
- **The reply after the commit is not in this file.** It reports the commit that adds this file, so it was written afterwards.

## Reply (verbatim; links adjusted to work from this folder)

### Message 1

I'll commit and push the prompt 10 log first, then start the new prompt with Stage 1.

**Git step:** `git add` puts only the two prompt 10 log files into the "about to be saved" area. `git commit` saves them with the message you approved, and `git push` uploads that commit to GitHub.

### Message 2

Prompt 10 is closed. Commit `b60b441` is on GitHub, your computer and GitHub match, nothing is uncommitted, and none of the 28 tracked files comes from data/raw.

Now Stage 1 of your new prompt. First I'll find which BTS lookup tables prompt 2 used and how it fetched them, and list what's in data/raw now.

### Message 3

Prompt 2 used four lookup tables: airports (`Dest`), airport IDs (`DestAirportID`), `CancellationCode` and `DayOfWeek`. It found no BTS count for December 2024, November 2025 or December 2025, because the BTS newsroom refused automated access.

Before writing the script, I'll test that each site answers a plainly labelled script and find the lookup-table links on the two field-list pages. This test saves nothing to the project.

### Message 4

All three sites answer a plainly labelled script, so nothing needs a click yet. Next I'll find the lookup-table links on the two field-list pages and the 2025 holidays on the OPM page.

### Message 5

The lookup links map like this:
- `Dest` → airports, `DestAirportID` → airport IDs, `CancellationCode` → cancellation reasons, `DayOfWeek` → weekdays (all on the on-time page).
- T-100's `Class` → service class.

I'll fetch one lookup table to see its real file name, and check whether the OPM page lists 2025 or links to a calendar file.

### Message 6

Two useful finds:
- Each lookup table comes with its own BTS file name, such as `L_WEEKDAYS.csv` and `L_SERVICE_CLASS.csv`, so the script can save it under that name.
- The OPM page lists 2025 and offers a calendar file, `holidays.ics`. Its 2025 table has 12 entries on 11 distinct dates: Inauguration Day falls on 20 January, the same date as Martin Luther King Jr.'s Birthday.

Next I'll check what earlier records say about why January 2026 isn't used, so the provenance file states only a documented reason.

### Message 7

Earlier work gives a documented reason why January 2026 is unused: prompt 4 found "No flight dated January 2026 is scheduled to land in 2025", and the study covers the hours of 2025. I have what I need, so I'll write `scripts/01_download.py`.

### Message 8

The script is written. I'll run it in the background, because it downloads about 370 MB and reads roughly 7 GB of CSVs to count rows and compute checksums.

### Message 9

While the script runs, I'll look for the counts BTS states for December 2024, November 2025 and December 2025, which prompt 2 couldn't find.

### Message 10

All five BTS and DOT pages refused automated access with HTTP 403. TranStats itself does answer my script, so I'll make one quick check of its "Flight Delays at a Glance" monthly page for a way to choose 2024 or 2025.

### Message 11

The monthly page lists only 2026, but it has a year list. I'll look at how that list picks a year.

### Message 12

The year list sits in a form that sends itself back to the same page. I'll send it once for 2024 and once for 2025, with all airports, all carriers and arrivals, the page's defaults.

### Message 13

The TranStats monthly page answers when the year is chosen through its own form. Its "Flight Operations" column (all airports, all carriers, arrivals) gives a BTS count for every month, including December 2024 (590,581), November 2025 (570,550) and December 2025 (582,304). Prompt 2 had no BTS count for those three months.

While the download script runs, I'll write the Stage 1 check that reads the results back.

### Message 14

I'll show you the Stage 1 checks once the download script finishes. It's running but slow: BTS is sending about 150 KB a second, so the 13 zips (about 375 MB) will take roughly 40 minutes, plus a few minutes to count rows.

So far:
- **Prompt 10 is closed.** Commit `b60b441` is on GitHub, your computer matches it, and nothing is uncommitted.
- **All four sources accept a plainly labelled script:** the BTS zip files, the two BTS field-list pages, the BTS lookup tables and the OPM holiday page with its calendar file. So far nothing needs a click from you.
- **BTS states a monthly count for every month.** The TranStats monthly summary page gives it when you pick the year in its "Filter Year" box: December 2024 is 590,581, November 2025 is 570,550 and December 2025 is 582,304. Prompt 2 didn't find these three. The BTS newsroom and DOT report pages still refuse automated access.
- **The OPM 2025 table has 12 entries on 11 distinct dates.** Inauguration Day shares 20 January with Martin Luther King Jr.'s Birthday.
- **Your "[DATE]" blank:** the script records 19 December 2026 as the day you downloaded the CSVs, as I said I would.

Stage 2 hasn't started, and won't if any Stage 1 file fails.

*The first run finished in the background.*

### Message 15

The downloads all worked: 13 zips, 2 field-list pages and 5 lookup tables, in 13 minutes. One part failed. My script couldn't read OPM's date for Inauguration Day, because the page marks it with a footnote star ("Monday, January 20 *"). That's a bug in my reading code, not a download problem. I'll fix it, make the script also print the OPM files' status, and run it again. This second run also tests that files already present aren't downloaded again.

### Message 16

Before the full rerun, I'll test the fixed holiday reader on the saved OPM files. This only reads them.

### Message 17

Both OPM sources agree: 12 entries on 11 distinct dates, and every date on the page is also in the calendar file. Now the full rerun.

### Message 18

The second run is going. It should take a few minutes, because it only re-measures the files and asks BTS for each zip's date without downloading it again. I'll run the Stage 1 checks when it finishes.

*The second run finished in the background.*

### Message 19

Stage 1 passes every check:
- The second run downloaded nothing again, and all 37 recorded checksums still match.
- Each month's CSV inside the BTS zip is identical to your CSV.
- Every row count equals BTS's stated count.
- Git ignores all 39 entries in data/raw.

I'll look over the provenance file the script wrote.

### Message 20

Stage 1 is complete and checked. The script ran twice:
- **First run:** downloaded every file. It then stopped with an error because my code couldn't read OPM's footnote star on Inauguration Day.
- **Second run, after the fix:** downloaded nothing again, matched all 37 recorded checksums, and finished without errors.

**Stage 1 checks**

| Month | Rows (zip CSV = your CSV, identical checksums) | BTS "Flight Operations" | Match |
|---|---:|---:|---|
| 2024-12 | 590,581 | 590,581 | ✓ |
| 2025-01 to 2025-10 combined | 5,848,765 | 5,848,765 | ✓ |
| 2025-11 | 570,550 | 570,550 | ✓ |
| 2025-12 | 582,304 | 582,304 | ✓ |

- **Every single month of 2025 also matches.** BTS's figures come from its "Flight Delays at a Glance" monthly page, https://www.transtats.bts.gov/HomeDrillChart_Month.asp, with Filter Year = 2024 or 2025, All Airports, All Carriers, Operation = Arrivals.
- **T-100:** 455,832 rows × 13 columns, as expected.
- **Holidays:** 11 dates, from 12 OPM entries.
  - 2025-01-01, 2025-01-20 (Martin Luther King Jr.'s Birthday, and Inauguration Day), 2025-02-17, 2025-05-26, 2025-06-19, 2025-07-04, 2025-09-01, 2025-10-13, 2025-11-11, 2025-11-27, 2025-12-25.
  - The page and the calendar file agree on all of them.
- **Git:** all 39 entries in data/raw are ignored by the `data/raw/` rule, and none is tracked.

I'll show the first five rows in my final report. Now Stage 2. First I'll re-read what the proposal already records about BTS's license.

### Message 21

The proposal already shows that the BTS pages state no license, and that the DOT web-policies page refused automated access. Next I'll fetch the BTS profile pages, the TranStats home page and the policy pages into my scratch folder, not data/raw, and search them for version dates, terms, citation wording, coverage and revision notes.

### Message 22

The BTS main site and DOT's policy page refused my script (HTTP 403), as before. All four TranStats profile pages and the TranStats home page loaded. I'll search their text for the facts Stage 2 needs.

### Message 23

The TranStats pages link to "Data Release History", "Upcoming Releases" and a footer page, "Policies, Rights a…" (cut off). I'll find where those links go and fetch them. The release history may show the November 2026 T-100 revision.

### Message 24

The TranStats release history supports the T-100 revision you named. Its row for "T-100 Domestic Segment (U.S. Carriers)" reads "11/12/2026: 8/2026 added 10/2025 - 7/2026 updated".

Next, three more places to look:
- OPM's footer links, for a "last updated" date and terms of use.
- The full service-class lookup.
- BTS's Open Data Catalog, which usually lists a license and sometimes a citation.

### Message 25

The OPM page shows no "last updated" date, no terms of use and no citation wording. Its footer links only to privacy and accessibility pages. Next I'll pull the page's own wording about what the list covers, and check BTS's Open Data Catalog for a license or citation on these two tables.

### Message 26

TranStats offers no citation wording and no license text. BTS's Open Data Catalog search returned only other publishers' datasets, so it doesn't settle the license either.

Two more read-only checks before I write Stage 2:
- the exact wording on the two saved field-list pages, for "Latest Available Data" and the flight-date format;
- which T-100 service classes your file contains, for the charter question.

### Message 27

Your T-100 file contains four service classes:
- **F, "Scheduled Passenger/ Cargo Service":** 358,904 rows.
- **G, scheduled all-cargo:** 33,488 rows.
- **L, "Non-Scheduled Civilian Passenger/ Cargo Service":** 53,905 rows, carrying 3,311,351 passengers.
- **P, non-scheduled all-cargo:** 9,535 rows.

So non-scheduled passenger flights aren't absent from the T-100 file. The project uses only class F (prompt 6), and I'll record it that way.

Next I'll write the Stage 2 fields into the provenance file. Before inserting, a script checks that every quote appears word for word in the page it cites.

### Message 28

Every source names its publisher on its own pages; on OPM's page, "U.S. Office of Personnel Management" appears in the site header. Now I'll write the Stage 2 text. Each quote is tagged with the page it comes from, so a script can confirm the words appear there before anything goes into the provenance file.

### Message 29

The text is drafted. Next a script checks every tagged quote against the page it names, word for word with spacing ignored, and adds the text only if all of them are found. It goes after each source's script-written block, so rerunning `01_download.py` won't touch it.

### Message 30

All 47 quotes were found word for word on their pages, and the fields are in. To confirm that rerunning the download script keeps this hand-written text, I'll run it a third time and compare the file before and after.

### Message 31

Rerunning the script left the hand-written fields intact; only the three "Last run" times changed. There are 10 UNVERIFIED entries.

Last comes the logging for this prompt. I'll pull your message and the earlier version of it from the session record, word for word, and see which of my messages the record saved.

### Message 32

Nine of my short messages in this prompt were saved in the session record. The others weren't, as in prompt 10, so I'll copy them from this conversation. One last lookup for the "where to look" list: the address of the T-100 Reporting Guide that the database page mentions.

### Message 33

Both stages are done and checked. The report comes first, then the commit message. I'll commit and push straight after this message, as you asked.

**Stage 1 checks**

| Month | Rows in the zip's CSV (the same file as yours) | BTS "Flight Operations" |
|---|---:|---:|
| 2024-12 | 590,581 | 590,581 |
| 2025-01 to 2025-10 combined | 5,848,765 | 5,848,765 |
| 2025-11 | 570,550 | 570,550 |
| 2025-12 | 582,304 | 582,304 |

- **Each month of 2025 matches on its own too.** BTS's counts are on https://www.transtats.bts.gov/HomeDrillChart_Month.asp. Pick Filter Year 2024 or 2025, with All Airports, All Carriers and Operation = Arrivals.
- **The CSV inside each of the 13 zips is byte-for-byte your CSV:** the SHA-256 checksum matches for every month. Nothing was replaced.
- **T-100:** 455,832 rows × 13 columns, as expected.

First five rows of the January 2025 on-time file. It has 110 columns; these are the first 12, columns A–L in a spreadsheet:

| Year | Quarter | Month | DayofMonth | DayOfWeek | FlightDate | Reporting_Airline | DOT_ID_Reporting_Airline | IATA_CODE_Reporting_Airline | Tail_Number | Flight_Number_Reporting_Airline | OriginAirportID |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2025 | 1 | 1 | 1 | 3 | 2025-01-01 | AA | 19805 | AA | N104NN | 1 | 12478 |
| 2025 | 1 | 1 | 2 | 4 | 2025-01-02 | AA | 19805 | AA | N110AN | 1 | 12478 |
| 2025 | 1 | 1 | 3 | 5 | 2025-01-03 | AA | 19805 | AA | N106NN | 1 | 12478 |
| 2025 | 1 | 1 | 4 | 6 | 2025-01-04 | AA | 19805 | AA | N117AN | 1 | 12478 |
| 2025 | 1 | 1 | 5 | 7 | 2025-01-05 | AA | 19805 | AA | N104NN | 1 | 12478 |

First five rows of the T-100 file, all 13 columns:

| DEPARTURES_SCHEDULED | DEPARTURES_PERFORMED | SEATS | PASSENGERS | UNIQUE_CARRIER | AIRLINE_ID | ORIGIN_AIRPORT_ID | ORIGIN | DEST_AIRPORT_ID | DEST | YEAR | MONTH | CLASS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.00 | 0.00 | 0.00 | 0.00 | 4W | 20323 | 11630 | FAI | 11630 | FAI | 2025 | 3 | F |
| 0.00 | 0.00 | 0.00 | 0.00 | 9K | 20253 | 10154 | ACK | 12197 | HPN | 2025 | 6 | F |
| 0.00 | 0.00 | 0.00 | 0.00 | 9K | 20253 | 10154 | ACK | 12197 | HPN | 2025 | 7 | F |
| 0.00 | 0.00 | 0.00 | 0.00 | 9K | 20253 | 10154 | ACK | 12197 | HPN | 2025 | 8 | F |
| 0.00 | 0.00 | 0.00 | 0.00 | 9K | 20253 | 10154 | ACK | 12197 | HPN | 2025 | 10 | F |

A spreadsheet may show 0.00 as 0, and may reformat FlightDate.

**The 11 holiday dates recorded:** 2025-01-01, 2025-01-20, 2025-02-17, 2025-05-26, 2025-06-19, 2025-07-04, 2025-09-01, 2025-10-13, 2025-11-11, 2025-11-27 and 2025-12-25. OPM's table has 12 entries, because Inauguration Day shares 20 January with the Birthday of Martin Luther King, Jr.

**Stage 2: fields marked UNVERIFIED, and where to look**

On-time data:
1. **Terms of use.** Open DOT's "Web Policies and Notices" page, https://www.transportation.gov/web-policies, in a browser. Every TranStats page links to it, but it refuses scripts. Or ask TranStats Customer Support, the contact the BTS pages give: answers@dot.gov or (800) 853-1351.
2. **The citation BTS asks for.** Look on BTS's own site in a browser, for example its "Statistical Policies and Methods" page, https://www.bts.gov/statistical-policy, which TranStats links to. Or ask the same contact.
3. **Whether charter flights are excluded.** Look at the reporting rule the data rest on, 14 CFR Part 234, and at BTS's "Number 39: Technical Directive Reporting On Time Performance 2025", https://www.bts.gov/explore-topics-and-geography/modes/aviation/number-39-technical-directive-reporting-time. That page turned up in a web search but wasn't opened.

T-100:

4. **Terms of use.** The same places as item 1.
5. **The citation BTS asks for.** The same places as item 2.
6. **What one row is.** The database page links to the "T-100 Reporting Guide", http://www.bts.gov/programs/airline_information/traffic_reporting_guide/2010/, and to the rule, 14 CFR 241.
7. **Which carriers are missing.** The same two documents. The page's "Coverage" sentence describes only large certificated carriers with $20 million or more in annual operating revenue.

Holidays:

8. **Version.** The page shows no "last updated" date. Look at it in a browser; its "Contact Us" link reaches OPM.
9. **Terms of use.** The page's footer links only to privacy and accessibility pages. Look for OPM's website-policy page in a browser, or ask OPM through "Contact Us".
10. **The citation OPM asks for.** The same places as item 9.

**Things to check**
- **Charter flights in T-100.** You listed "international and charter flights are absent" as a limit, but the T-100 file says otherwise. It holds 53,905 rows of class L, "Non-Scheduled Civilian Passenger/ Cargo Service", carrying 3,311,351 passengers. The project uses class F only, so I recorded the limit that way. For the on-time data, only "international flights are absent" is supported: the table covers "non-stop domestic flights".
- **The T-100 revision is supported.** The TranStats release history reads "11/12/2026: 8/2026 added 10/2025 - 7/2026 updated". Your file was downloaded on 21 December 2026, after that release, so it holds the updated figures for October–December 2025.
- **Your "[DATE]".** The provenance file says you downloaded the CSVs on 19 December 2026, as the proposal does.
- **Lookup tables.** The script saved the four used in prompt 2: airports, airport IDs, CancellationCode and DayOfWeek. Your earlier version of this prompt also named airline ID and carrier code. Say if you want those two added.
- **How the provenance file is built.** "Download facts" sit between marker lines that the script rewrites on each run. "Course fields" are written by hand below them. Rerunning the script changed only its "Last run" lines. A script confirmed that all 47 quotes appear word for word on their pages.
- **A correction.** I said nine of my messages in this prompt were saved in the session record. It was ten.

**Files**
- New: [scripts/01_download.py](../../scripts/01_download.py).
- Rewritten: [documentation/data_provenance.md](../data_provenance.md). It was an empty template; it now has one section per source.
- Logged: [prompt_log.md](../prompt_log.md), row 11, and [011_download_script_and_provenance.md](011_download_script_and_provenance.md).
- Added to `data/raw`, all kept out of Git: 13 zips, 2 field-list pages, 5 lookup tables and 2 OPM files. No existing raw file was changed.

**Commit message**

```text
Add the download script and complete the provenance record

Makes the raw data reproducible from one script and documents each
source's origin, version, terms and limits, as the course requires.

- Adds scripts/01_download.py: downloads the 13 BTS on-time zips
  (December 2024 to December 2025), saves the data dictionaries and the
  OPM holiday page and calendar file, measures every raw file (size,
  SHA-256, rows, columns), and compares each zip's CSV with the CSV
  already in data/raw. It never edits, renames or deletes a raw file.
- Rewrites documentation/data_provenance.md: one section per source,
  with the script's download facts and the course's eight fields,
  each quoted from or pointed to the publisher's page. Ten entries
  are marked UNVERIFIED for the analyst.
- Logs prompt 11, and the checks after prompt 10's log commit.

The raw files stay out of the repository (data/raw/ is ignored).

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```
