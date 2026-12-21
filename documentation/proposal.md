# Proposal: Problem Statements and Data-Source Scorecard

| | |
|---|---|
| Project | Arrival Gap: hourly arrivals at Harry Reid International Airport (LAS), 2025 |
| Sources scored | BTS Reporting Carrier On-Time Performance (1987-present), and BTS T-100 Domestic Segment (U.S. Carriers) |
| Downloaded | On-time files: 19 December 2026 · T-100 file: 21 December 2026 |
| Scored on | 21 December 2026, against the course's definition of a pass for each criterion |
| Result | 9 pass, 2 concern, 0 fail |
| Recommendation | Go (section 5) |
| Decision (analyst) | Go — 21 December 2026 |

## 1. Problem statements

**Descriptive.** A transportation dispatcher staffing limo and taxi drivers at Harry Reid each hour needs to know, for every hour of 2025, how many more or fewer estimated domestic passengers landed than the timetable implied, by time of day, weekday and month, so driver counts match real arrivals.

**Predictive.** Two hours before each hour, the dispatcher wants two predictions for flights due at Harry Reid in that hour, using only the schedule, calendar and departures so far: how many more or fewer passengers will land than scheduled, and whether any flight will be canceled or diverted (yes/no). Fit on 2025, the passenger model must miss by fewer passengers than the timetable does, and the yes/no model's calls are compared with always guessing no.

**Prescriptive.** Using those predictions, how many drivers should the dispatcher send to or pull from Harry Reid two hours ahead of each hour to minimize idle driver-hours, keeping taxi riders' average wait at 5 minutes or less, meeting every booked limo on arrival, and using no more than 75 drivers at once? The value is the idle hours saved versus staffing by the timetable.

### Analysis design

The prompt numbers refer to [prompt_log.md](prompt_log.md).

- **Unit:** one local clock hour at LAS, for all 8,760 hours of 2025.
- **Numeric target, `pax_gap`:** estimated passengers landing in the hour minus estimated passengers scheduled to land in it.
- **Yes/no target, `any_cxl_div`:** 1 if any arrival scheduled in the hour was cancelled or diverted.
- **Decision time:** two hours before the target hour starts (19:00 for the 21:00 hour).
- **Passenger estimate:** each flight gets its route-month's T-100 class F passengers ÷ departures performed. Rows are summed by airline, origin, year and month into LAS (airport ID 12889). The 5 flights scheduled for 31 December 2024 that landed on 1 January 2025 get their routes' January 2025 rates (prompt 7).
- **Kept predictors:**
  - `scheduled`, `est_sched_pax`, `departed`, `overdue` and `holiday`;
  - hour of day, weekday and month.
  
  `avg_depdelay_departed` and `avg_arrdelay_landed_prev60` are left out (prompt 7).
- **Models:** ordinary linear regressions fitted on all rows; the yes/no target uses a linear probability model.
- **Benchmarks:** the timetable (a gap of zero) for `pax_gap`, and always guessing "no" for `any_cxl_div`.

## 2. The two sources

| | On-time | T-100 |
|---|---|---|
| BTS table | Reporting Carrier On-Time Performance (1987-present) | T-100 Domestic Segment (U.S. Carriers) |
| BTS database | Airline On-Time Performance Data | Air Carrier Statistics (Form 41 Traffic) - U.S. Carriers |
| Files in `data/raw` | 14 monthly CSV files, December 2024 to January 2026, 228–286 MB each (3.68 GB in all) | 1 zip file (4.0 MB) holding 1 CSV, January–December 2025 |
| Downloaded | 19 December 2026 | 21 December 2026 |
| Rows × fields | 8,136,203 × 109, plus one empty column caused by a trailing comma | 455,832 × 13 |
| One row | One carrier's flight number on one date, on one non-stop leg. The identifier was tested: 0 duplicates. | One carrier, origin, destination, month and service class, sometimes split into several rows (up to 9) that the 13 downloaded fields can't tell apart |
| Used for | 183,788 LAS-bound flights: their times, delays, cancellations and diversions | Passengers per flight on 3,136 class F route-months into LAS |

## 3. Scorecard

Each criterion is scored against the course's definition of a pass, quoted under its heading. Under the course rule, one fail means the source is not viable.

| # | Criterion | Score | Summary |
|---:|---|---|---|
| 1 | Access | **Pass** | Free from BTS TranStats with no sign-in, and you downloaded the files yourself. |
| 2 | License | **Concern** | None of the pages read states the terms of use. |
| 3 | Relevance | **Pass** | The descriptive outcome, both predictive targets and several drivers of each can be built: 4 numeric predictors, plus the holiday flag and calendar. |
| 4 | Granularity | **Pass** | On-time rows are single flights, which build every LAS hour. T-100 rows are carrier-route-months, not national annual totals. |
| 5 | Size | **Pass** | 8,760 hours. All 14 on-time files (3.68 GB) were opened on this laptop. |
| 6 | Variable mix | **Pass** | 5 numeric and 5 categorical variables used; 2 of the categorical ones have two categories. |
| 7 | Correlation | **Pass** | \|r\| = 0.37 with `pax_gap` and 0.35 with `any_cxl_div`. |
| 8 | Documentation | **Pass** | BTS publishes a description of every field, lookup tables and term definitions. |
| 9 | Provenance | **Pass** | BTS names who collects each table and how; BTS is the original publisher; the records are carrier reports, not simulated. |
| 10 | Privacy and ethics | **Pass** | No personal identifiers. The data came through BTS's own download pages. |
| 11 | Room to grow | **Concern** | The hourly table can be joined to the dispatcher's driver numbers by hour, but drivers, rider demand, limo bookings and service times are missing. |

### 3.1 Access: Pass

**Course test:** "anyone can download it today without paying or asking permission, and I downloaded it myself."

- **On-time:**
  - The [download page](https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr) lets you choose the year and month, "Select all fields" and "Prezipped File".
  - The prezipped January 2025 file has a fixed address, https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_1.zip. On 21 December 2026 it answered HTTP 200 with 27,108,664 bytes.
- **T-100:** the [download page](https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45) has the same layout, with field, year and month selection.
- **No payment or permission:** neither download page contains any sign-in, registration, account or payment step.
- **Downloaded by the analyst:** all 15 files are in `data/raw`, and all were read in full without errors (prompts 2 and 5). The T-100 file was downloaded on 21 December 2026.

### 3.2 License: Concern

**Course test:** "the terms allow academic use; if they forbid reposting, the repository carries a download script."

**No page read states the terms of use.** None of these pages contains the words license, copyright, public domain or terms of use in its own text (all read 21 December 2026):
- the on-time [download page](https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr), [table profile](https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr&V0s1_b0yB=D) and [database profile](https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD&DB_URL=);
- the T-100 [download page](https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45), [table profile](https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45&V0s1_b0yB=D) and [database profile](https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EED&Yv0x=D);
- the TranStats [on-time page](https://www.transtats.bts.gov/ONTIME/);
- the data.gov record for a related BTS product, [U.S. Marketing Air Carriers On-time Performance](https://catalog.data.gov/dataset/u-s-marketing-air-carriers-on-time-performance). It shows "Access Level public" and no license field.

**Not read:** every TranStats page links in its footer to the DOT [Web Policies and Notices](https://www.transportation.gov/web-policies) page. That page refused automated access (HTTP 403) on all three attempts.

**Reposting:**
- **On-time:** each CSV is 228–286 MB, so the project's 50 MB rule already keeps them out of the repository. Each month has a fixed prezipped address, so a download script is possible.
- **T-100:** the zip is 4.0 MB.
- **Current state:** the repository has no download script yet.

**What would resolve it:**
- Find terms that cover these two tables, and quote them in `data_provenance.md`. Two places to look:
  - the DOT Web Policies and Notices page, opened in a browser;
  - the contact the source pages list: "TranStats Customer Support", "Email: answers@dot.gov".
- If the terms forbid reposting, add a download script to the repository.
- If they forbid academic use, this criterion is a fail, and under the course rule the source is not viable.

### 3.3 Relevance: Pass

**Course test:** "it contains the outcome in my descriptive statement, both targets in my predictive statement, and several plausible drivers of each."

- **Descriptive outcome:** estimated passengers landed minus estimated passengers scheduled, per hour (`pax_gap`). It was built for all 8,760 hours of 2025, with hour of day, weekday and month.
- **Predictive targets:**
  - the passenger gap (`pax_gap`);
  - whether any flight was cancelled or diverted (`any_cxl_div`), which is 1 in 1,113 hours.
- **Drivers:** correlations over 8,760 hours (section 3.7).
  - For `pax_gap`: `est_sched_pax`, `scheduled`, `departed` and `overdue`, with r from −0.37 to −0.29.
  - For `any_cxl_div`: `overdue`, `scheduled`, `est_sched_pax` and `departed`, with r from 0.35 to 0.17.
  - Both also have hour of day, weekday, month and `holiday`.
- **Where the variables come from:**
  - **On-time:** each flight's scheduled and actual landing hour, its departure times, and cancellations and diversions. Prompt 4 counted 183,780 flights scheduled to land in 2025 hours, and 182,372 landings in those hours.
  - **T-100:** a passenger estimate for every one of the 183,788 joined flights (0 unmatched), and for the 5 flights covered by the prompt 7 decision.

### 3.4 Granularity: Pass

**Course test:** "one row is the unit my statement is about, not a national annual total."

- **On-time:** one row per flight leg, with scheduled and actual times to the minute ("local time: hhmm"). Every flight falls in exactly one LAS hour, so the rows build the statement's unit, one hour at Harry Reid. The table has 8,760 rows, one per hour.
- **T-100:** one row per carrier, origin, destination and month, by service class ("Frequency Monthly", [table profile](https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45&V0s1_b0yB=D)). The rows are route-months into LAS, not a national annual total. Spreading them over single flights is a known limitation (section 4).

### 3.5 Size: Pass

**Course test:** "about 500 observations or more, small enough to open on a laptop."

- **Observations:** 8,760 hours. In every hour, both targets and all kept predictors are defined.
  - `any_cxl_div` is 1 in 1,113 hours (12.7%) and 0 in 7,647.
  - `holiday` is 1 in 264 hours (11 days).
- **Opened on a laptop:**
  - All 14 on-time files (8,136,203 rows, 3.68 GB) were read in full on this laptop in prompt 2.
  - Reading the LAS-bound rows from all 14 takes about 20 seconds.
  - The T-100 file has 455,832 rows (4.0 MB).

### 3.6 Variable mix: Pass

**Course test:** "at least three numeric and two categorical variables I will use, one with two categories."

- **Numeric, 5:**
  - `pax_gap`: 8,760 hours, mean −21.48, standard deviation 602.51, range −5,211.34 to 4,289.34;
  - `scheduled`, `est_sched_pax`, `departed` and `overdue`.
- **Categorical, 5:**
  - hour of day (24 categories), weekday (7) and month (12);
  - `holiday` (2 categories);
  - `any_cxl_div` (2 categories).
- **Raw data:**
  - On-time: 72 numeric, 21 categorical and 17 empty columns.
  - T-100: 4 counts (passengers, seats, departures scheduled, departures performed) and 9 code or date fields.

### 3.7 Correlation: Pass

**Course test:** "each target correlates with at least one other variable at about 0.2 or more in absolute value."

Pearson r over 8,760 hours, after the prompt 7 decisions:

| Kept predictor | r with `pax_gap` | r with `any_cxl_div` |
|---|---:|---:|
| `est_sched_pax` | −0.3679 | 0.2389 |
| `scheduled` | −0.3618 | 0.2399 |
| `departed` | −0.3343 | 0.1662 |
| `overdue` | −0.2905 | 0.3533 |
| `holiday` | 0.0081 | 0.0089 |

- **Against the course line:** 4 predictors reach |r| ≥ 0.2 with `pax_gap`, and 3 with `any_cxl_div`.
- **Among the predictors themselves:**
  - `scheduled` with `est_sched_pax`: 0.9962;
  - `departed` with those two: 0.9151 and 0.9210;
  - `overdue` with those two: 0.4573 and 0.4662.

### 3.8 Documentation: Pass

**Course test:** "the publisher provides a data dictionary that defines the variables."

- **On-time:**
  - The download page describes all 109 fields.
  - Lookup tables give the codes, for example "12889","Las Vegas, NV: Harry Reid International".
  - The database profile defines terms, for example Cancelled Flight: "A flight that was listed in a carrier's computer reservation system during the seven calendar days prior to scheduled departure but was not operated."
- **T-100:**
  - The download page describes all 13 fields.
  - The Class lookup gives "F","Scheduled Passenger/ Cargo Service F".
  - The table profile defines terms, for example Passenger: "Any person on board a flight who is not a member of the flight or cabin crew."
- **Gaps,** to be marked UNDOCUMENTED in `codebook.md`:
  - **What one row represents:** neither source says. For the on-time data, a uniqueness test stands in: 0 duplicates on date + carrier + flight number + origin + destination.
  - **FlightDate's format:** it is described as "(yyyymmdd)" but stored as YYYY-MM-DD.
  - **The value 2400 in time fields:** it appears (ArrTime 4,239 times), but the description says only "hhmm".
  - **DepDelay on cancelled flights:** 62 cancelled LAS-bound flights in the joined table have a DepDelay. What it records isn't explained.
  - **One negative CRSElapsedTime:** −64, on WN 1067 dated 1 January 2026, outside the study period.
  - **Repeated T-100 rows:** rows repeat within a route-month (up to 9), and nothing in the 13 downloaded fields tells them apart. The table profile lists "aircraft type" among the table's contents, but that field wasn't downloaded.

### 3.9 Provenance: Pass

**Course test:** "I can name who collected the data and how; it is the original publisher; not simulated."

- **On-time,** https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD&DB_URL= :
  - "This database contains scheduled and actual departure and arrival times reported by certified U.S. air carriers that account for at least half of one percent of domestic scheduled passenger revenues."
  - "The data is collected by the Office of Airline Information, Bureau of Transportation Statistics (BTS)."
- **T-100 database,** https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EED&Yv0x=D :
  - "Certificated U.S. air carriers report monthly air carrier traffic information using Form T-100. The data is collected by the Office of Airline Information, Bureau of Transportation Statistics."
  - "For reporting requirements, please see 14 CFR 241."
- **T-100 table,** https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45&V0s1_b0yB=D :
  - "This table contains domestic non-stop segment data reported by U.S. air carriers, including carrier, origin, destination, aircraft type and service class for transported passengers, freight and mail, available capacity, scheduled departures, departures performed, aircraft hours, and load factor when both origin and destination airports are located within the boundaries of the United States and its territories."
- **Who and how:** airlines report to the U.S. Department of Transportation, and BTS's Office of Airline Information collects the reports.
- **Original publisher:** both files come from BTS's own TranStats site.
  - The January 2025 on-time file's date (8 May 2025, 07:59 local time) matches the Last-Modified date of BTS's prezipped January 2025 file (8 May 2025, 14:59 GMT).
  - The T-100 file name, `T_T100D_SEGMENT_US_CARRIER_ONLY_20261221_042945.zip`, matches its stated download date.
- **Not simulated:** both tables are carriers' reports of operated, cancelled and diverted flights and of carried passengers.

### 3.10 Privacy and ethics: Pass

**Course test:** "no personal identifiers; nothing collected against a site's terms."

- **On-time:** the identifiers are carriers, flight numbers, airports and `Tail_Number` ("Tail Number"), which identifies an aircraft (6,356 distinct values). There are no passenger or crew fields.
- **T-100:** monthly totals per carrier, route and service class, with no records of individuals.
- **How the data were collected:** both were downloaded through the download pages and prezipped files that BTS offers. The site's written terms could not be read (section 3.2).
- **For the report:** the prescriptive statement minimizes idle driver-hours, so its output sets how long drivers wait at the airport.

### 3.11 Room to grow into prescriptive work: Concern

**Course test:** "the data hold, or could be joined to, something the decision-maker controls; a concern is acceptable if I can say what is missing."

- **What the dispatcher controls:** how many drivers to send to, or pull from, Harry Reid two hours ahead of each hour. The predictors are known at that same time.
- **What the data hold, for each hour:**
  - scheduled and landed flights;
  - estimated passengers, scheduled and landing;
  - the timetable benchmark (scheduled arrivals and passengers).
  
  The hour is the key on which the dispatcher's own hourly driver numbers could be joined.
- **What is missing from both sources:**
  - drivers on duty per hour;
  - the share of passengers who take a taxi;
  - booked limos per hour;
  - trip time, or riders one driver serves per hour;
  - how a rider's wait is measured.
  
  The 75-driver cap is a rule set by the statement, not data.

**What would resolve it:** join the dispatcher's hourly driver records by hour, or state assumptions for each missing item:
- taxi riders per landed passenger;
- limo bookings per hour;
- trip time;
- a wait-time rule.

## 4. Known limitations

- **Passenger coverage:**
  - The on-time data cover only "certified U.S. air carriers that account for at least half of one percent of domestic scheduled passenger revenues" ([database profile](https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD&DB_URL=)).
  - In T-100, those 15 carriers carried 24,311,582 of the 24,762,353 class F passengers into LAS in 2025 (98.18%). The other 450,771 (1.82%) flew with 5 carriers missing from the on-time data:

    | Carrier | Passengers |
    |---|---:|
    | Horizon Air (QX) | 145,079 |
    | Sun Country (SY) | 144,124 |
    | Breeze (MX) | 137,316 |
    | Avelo (XP) | 21,559 |
    | Advanced Air (AN) | 2,693 |

  - International arrivals are in neither source.
- **Monthly passenger averages:**
  - T-100's finest period is the month, so every flight on a route in a month gets the same estimate. For example, American from DFW in July 2025: 49,563 passengers ÷ 305 departures performed = 162.5 passengers for each of its 320 on-time flights.
  - The estimate uses the whole month's passengers, including flights after each hour's decision time and totals that don't exist until the month is over.
  - It is kept as is (prompt 7).

## 5. Recommendation: go

- **The scores:** 9 pass, 2 concern, 0 fail. Under the course rule, only a fail makes the source not viable.
- **License (3.2)** stays open until the terms are found. If they forbid academic use, it becomes a fail, and the source is not viable.
- **Room to grow (3.11)** is a concern of the kind the course accepts: the missing items are named.

**Decision (analyst):** Go — 21 December 2026

## Pages relied on (read 21 December 2026)

- On-time download page: https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr
- On-time table profile: https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr&V0s1_b0yB=D
- On-time database profile: https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD&DB_URL=
- T-100 download page: https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45
- T-100 table profile: https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45&V0s1_b0yB=D
- T-100 database profile: https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EED&Yv0x=D
- TranStats on-time page: https://www.transtats.bts.gov/ONTIME/
- Prezipped on-time file, January 2025: https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_1.zip
- data.gov record for a related product: https://catalog.data.gov/dataset/u-s-marketing-air-carriers-on-time-performance
- Not readable (HTTP 403): https://www.transportation.gov/web-policies
