# Whatever Happens in Vegas Stays in Vegas… But Rarely Stays on Schedule

**When passengers really land at Harry Reid, and how a dispatcher should staff for it**

**Christian Bour** · BUAN 314-370 course project

**[Open the interactive report](https://cbour13.github.io/buan314-370-project-bour/)** · **[Read the static report (PDF)](report/Arrival_Vegas.pdf)** · **[Watch the presentation](https://youtu.be/0oBIAR9dRSE)** · **[Read the postmortem](documentation/postmortem.md)**

How many more or fewer passengers land at Harry Reid International Airport (Las Vegas) in each hour of 2025 than the timetable implied, and what can be known about it two hours ahead. Everything here is rebuilt from public data by the scripts in this repository.

## Problem statements

Quoted from [documentation/proposal.md](documentation/proposal.md), section 1.

> **Descriptive.** A transportation dispatcher staffing limo and taxi drivers at Harry Reid each hour needs to know, for every hour of 2025, how many more or fewer estimated domestic passengers landed than the timetable implied, by time of day, weekday and month, so driver counts match real arrivals.

> **Predictive.** Two hours before each hour, the dispatcher wants two predictions for flights due at Harry Reid in that hour, using only the schedule, calendar and departures so far: how many more or fewer passengers will land than scheduled, and whether any flight will be canceled or diverted (yes/no). Fit on 2025, the passenger model must miss by fewer passengers than the timetable does, and the yes/no model's calls are compared with always guessing no.

> **Prescriptive.** Using those predictions, how many drivers should the dispatcher send to or pull from Harry Reid two hours ahead of each hour to minimize idle driver-hours, keeping taxi riders' average wait at 5 minutes or less, meeting every booked limo on arrival, and using no more than 75 drivers at once? The value is the idle hours saved versus staffing by the timetable.

## Reports

| Deliverable | Where |
|---|---|
| Static report (PDF) | [report/Arrival_Vegas.pdf](report/Arrival_Vegas.pdf) |
| Static report source (Overleaf) | [report/static/report.tex](report/static/report.tex), with its three appendix files and nine figures in the same folder |
| Interactive report | [cbour13.github.io/buan314-370-project-bour](https://cbour13.github.io/buan314-370-project-bour/), published from [docs/index.html](docs/index.html): one file with the nine figures and an explorer. A downloaded copy also works without an internet connection |
| Presentation slides | [presentation/Arrival_Vegas_slides.pdf](presentation/Arrival_Vegas_slides.pdf) |
| Presentation recording | [youtu.be/0oBIAR9dRSE](https://youtu.be/0oBIAR9dRSE), also linked in [presentation/README.md](presentation/README.md) |

## Data sources

The raw files are not in this repository. `scripts/01_download.py` gets them and checks each one. Addresses, dates, checksums and known limits are in [documentation/data_provenance.md](documentation/data_provenance.md).

| Source | What it holds | How it is obtained | Terms of use, as recorded |
|---|---|---|---|
| Bureau of Transportation Statistics (BTS): Reporting Carrier On-Time Performance | Single flights, December 2024 to December 2025 (13 monthly files) | Downloaded and unzipped by the script | "There are no copyright restrictions or charges for use of DOT publications"; asks to be cited ([National Transportation Library](https://transportation.libanswers.com/faq/156950)) |
| BTS: T-100 Domestic Segment (U.S. Carriers) | Passengers and departures by airline, route and month, 2025 | The script fills in BTS's form. If that fails, by hand: see step 4 below | "There are no copyright restrictions or charges for use of DOT publications"; asks to be cited ([National Transportation Library](https://transportation.libanswers.com/faq/156950)) |
| U.S. Office of Personnel Management (OPM): Federal Holidays | The 11 federal holiday dates of 2025 | Downloaded by the script | The page was checked, footer included, and OPM does not state terms of use on it |

BTS lookup tables and the two BTS field-list pages are saved with them as data dictionaries.

## Software

**Python 3.14.5**, with the packages in [requirements.txt](requirements.txt). To check your version, run `python3 --version`. If it shows another one, or none, install 3.14.5 from [python.org](https://www.python.org/downloads/release/python-3145/), open a new terminal window and check again. The five the scripts load by name are numpy 2.5.4, pandas 3.0.6, pyarrow 26.0.1, matplotlib 3.11.2 and statsmodels 0.15.0. These are the versions used to produce the files committed here. A plain-text list of all of them is in [documentation/software_versions.txt](documentation/software_versions.txt).

**Time and space:** about 10 minutes, nearly all of it downloading, and about 5 GB of free disk space. With the raw files already in place, it takes under a minute.

## Run everything in five steps

The commands are for macOS and Linux. On Windows, use `python` for `python3`, and `.venv\Scripts\activate` in step 2.

**1. Get the code**

```
git clone https://github.com/cbour13/buan314-370-project-bour.git
cd buan314-370-project-bour
```

**2. Install the packages**, in an environment of their own

```
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

**3. Run the master script**

```
python3 scripts/run_all.py
```

It downloads and checks the raw data, then runs every script in order. It reports each step, its time and the files it wrote. If the internet connection or a website fails, run it again: files already saved are kept.

**4. Only if it stops at the T-100 file:** download that file by hand, then repeat step 3. BTS builds this file on request, and sometimes sends an incomplete one that looks fine, so the script keeps it only if it has 455,832 rows and the recorded checksum.

1. Open the [T-100 download page](https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45).
2. At the top, set **Filter Geography** to All, **Filter Year** to 2025 and **Filter Period** to All Months.
3. BTS has already ticked 8 boxes. **Untick these two: `UniqueCarrierName` and `AircraftType`.** Leave the other six ticked: `UniqueCarrier`, `OriginAirportID`, `Origin`, `DestAirportID`, `Dest` and `Month`.
4. **Tick these seven:** `DepScheduled`, `DepPerformed`, `Seats`, `Passengers`, `AirlineID`, `Year` and `Class`. That makes 13. Leave the boxes above the table (Prezipped File, % Missing in table, Documentation, Terms) unticked.
5. Click **Download**. BTS sends one zip of about 4 MB, named `T_T100D_SEGMENT_US_CARRIER_ONLY_` and the date and time.
6. Move the zip into `data/raw/`. Do not unzip it. Its name does not matter.
7. If the script says the file is incomplete, delete that zip and download it again.

**5. Check the result**

```
git status
```

It should say there is nothing to commit. That means every table, every figure and the processed data came out byte for byte the same as the files in this repository.

**The figures use the Arial font.** On a computer without Arial they are drawn in another font, so the figure files may not match byte for byte. The tables and the processed data do not depend on it. The model predictions stored in the interactive report are not rounded, so on another kind of computer their last digits may differ.

**To run it again without downloading:** `python3 scripts/run_all.py --skip-download`. It first checks that every raw file is there and matches its recorded checksum.

## If step 3 stops with a checksum message

The download happens in step 3, when the master script runs `scripts/01_download.py`, shown as "[2 of 9]". The script compares most files with the checksum recorded when I downloaded them, and stops if one differs. Three files change with every download, so they are not compared this way: [documentation/data_provenance.md](documentation/data_provenance.md) names them and says why. If it stops, there are two likely reasons: BTS or OPM has updated the page since my download, or the file arrived damaged. The message names the file. Run the master script once more, then use this table.

| The file named in the message | Second try | What it means |
|---|---|---|
| `L_….csv` (a BTS lookup table) or `OPM_federal_holidays.html` | Stops again, and "this file" shows the same checksum as before | **The publisher has updated the page.** You can accept the new version, as below |
| Any file | Passes, or "this file" shows a different checksum each time | **The download was damaged.** Keep the good copy, or try again later. Do not accept it |
| `On_Time_….zip` or `.csv` | Stops again with the same checksum | BTS may have revised the flight data. **Do not accept it** if you want the results in this repository: they come from the recorded version |
| `T_T100D_….zip` | Stops again | The file is incomplete or revised. Follow step 4 above. The option below does not apply to it |

If the message says the file is in `data/raw`, move that file out of the folder before the second try. Otherwise the script checks the same copy again.

**To accept one updated lookup file, after checking it:**

1. Save the new file into `data/raw/` under the exact name in the message. The script does not keep a file it has rejected. The addresses are in [documentation/data_provenance.md](documentation/data_provenance.md). For the OPM page, use your browser's "Save as" with "HTML only".
2. Open it and check that it is what it should be: a lookup table has two columns, `Code` and `Description`, and the OPM page shows the 2025 holidays.
3. Record its checksum. This changes that one entry and nothing else:

   ```
   python3 scripts/01_download.py --replace-checksum "L_AIRPORT.csv"
   ```

4. Run the master script again.

In step 5, `git status` will then list `documentation/data_provenance.md`, and perhaps `documentation/data_audit.md`, which uses the lookup tables. The processed data, the tables and the figures do not use these files, so they should still match.

## Scripts

| Script | What it does | Reads | Writes |
|---|---|---|---|
| [run_all.py](scripts/run_all.py) | The master script: runs the scripts below in order, each in a new Python process, and reports times and files written | `requirements.txt` | Nothing of its own |
| [figure_style.py](scripts/figure_style.py) | The figure style and the fixed colour of every category, which every figure script loads. Run on its own, it writes the colours and a sample figure | Nothing | `figure_colours.css` and `palette_sample` in `output/figures/` |
| [01_download.py](scripts/01_download.py) | Gets the raw data, unzips the monthly CSVs, and stops if a file does not match its recorded checksum | The BTS and OPM websites; `documentation/data_provenance.md` | `data/raw/`; `documentation/data_provenance.md` only with `--update-record` or `--replace-checksum` |
| [02_audit.py](scripts/02_audit.py) | Profiles every column of the raw data and checks it for problems; changes nothing | `data/raw/` | `documentation/data_audit.md` |
| [03_build_hourly.py](scripts/03_build_hourly.py) | Cleans the raw data and builds one row for each of the 8,760 hours of 2025 | `data/raw/` | `data/processed/las_hourly_2025.csv` |
| [04_validate.py](scripts/04_validate.py) | Tests the processed file against the codebook and the wrangling log, and stops if a test fails | The processed file; `codebook.md` and `wrangling_log.md` in `documentation/` | Nothing |
| [05_explore.py](scripts/05_explore.py) | Summary tables for the 12 sub-questions, the correlation matrix, and the evidence for the candidate predictors | The processed file; `data/raw/` for one table | `q01` to `q12`, `correlation_` and `predictor_evidence` tables in `output/tables/` |
| [06_figures.py](scripts/06_figures.py) | The correlation heat map (two sizes) and the figures for sub-questions 3, 5, 8, 9 and 10 | The processed file | `correlation_heatmap`, `correlation_heatmap_report`, `q03`, `q05`, `q08`, `q09` and `q10` figures in `output/figures/`, as PNG and PDF |
| [07_models.py](scripts/07_models.py) | The two linear regressions of `model_plan.md`: the passenger gap, and whether any flight is cancelled or diverted | The processed file; `documentation/codebook.md` | `model1_`, `model2_` and `model_` tables in `output/tables/`; `model1_` and `model2_` figures in `output/figures/` |
| [08_page_data.py](scripts/08_page_data.py) | The data each view of the interactive report needs, checked against the tables and written into a marked block inside the page; stops if the page would load anything from the internet | The processed file; `output/tables/`; `figure_colours.css` in `output/figures/` | The data block in `docs/index.html` |
| [raw_files.py](scripts/raw_files.py) | A helper, not a step: how scripts 01, 02 and 03 find and check the raw files | `data/raw/`; `documentation/data_provenance.md` | Nothing |

## Folders

```
README.md            this file
requirements.txt     the packages and their versions
CLAUDE.md            standing rules for the AI assistant
scripts/             the scripts above
data/raw/            files exactly as downloaded, never edited; made by step 3, not in the repository
data/processed/      the hourly table the analysis uses
output/tables/       summary tables and model results
output/figures/      figures, as PNG and PDF
documentation/       see below
report/              the static report, as a PDF
report/static/       its LaTeX source, for Overleaf
docs/                the interactive report: one HTML file
presentation/        the slides, as a PDF, and the link to the recording
.githooks/           an optional check that keeps files over 50 MB out of commits;
                     turn it on with: git config core.hooksPath .githooks
```

`scratch/`, for quick trials, is ignored by Git and is not part of the project.

## Documentation

| File | What it holds |
|---|---|
| [proposal.md](documentation/proposal.md) | The three problem statements and the scorecard of the data sources |
| [data_provenance.md](documentation/data_provenance.md) | Where each source came from, its terms and limits, and the checksum of every raw file |
| [data_audit.md](documentation/data_audit.md) | What the raw data looked like before cleaning |
| [codebook.md](documentation/codebook.md) | One row per variable |
| [wrangling_log.md](documentation/wrangling_log.md) | One row per cleaning step, with rows before and after |
| [eda_plan.md](documentation/eda_plan.md) | The 12 sub-questions: what was expected and what was found |
| [model_plan.md](documentation/model_plan.md) | The predictors chosen and the directions expected, saved before any model was fitted |
| [model_interpretation.md](documentation/model_interpretation.md) | My reading of the two models |
| [interactive_plan.md](documentation/interactive_plan.md) | The plan for the interactive report |
| [software_versions.txt](documentation/software_versions.txt) | The Python version and every package version, as plain text |
| [prompt_log.md](documentation/prompt_log.md) | What I asked the AI assistant and what came back, one row per request |
| [postmortem.md](documentation/postmortem.md) | My assessment of the assistant as a partner |
| [ai_prompt_log/](documentation/ai_prompt_log/) | Full records of prompts 1 to 11: [001](documentation/ai_prompt_log/001_project_setup.md), [002](documentation/ai_prompt_log/002_raw_data_audit.md), [003](documentation/ai_prompt_log/003_prompt_log_folder.md), [004](documentation/ai_prompt_log/004_hourly_table_correlations.md), [005](documentation/ai_prompt_log/005_t100_link_check.md), [006](documentation/ai_prompt_log/006_hourly_passengers_join.md), [007](documentation/ai_prompt_log/007_data_source_scorecard.md), [008](documentation/ai_prompt_log/008_proposal_rescore.md), [009](documentation/ai_prompt_log/009_proposal_edits_stopped.md), [010](documentation/ai_prompt_log/010_git_setup_and_push.md), [011](documentation/ai_prompt_log/011_download_script_and_provenance.md) |

## AI-use statement

I used the following  AI tools from Anthropic on this project: the Claude chat assistant, and Claude Code in VS Code.

Claude Code wrote and ran all the code by downloading the data, auditing and cleaning it, building the hourly table, the exploration tables, the figures and both models. It also checked its own work, including fresh-copy tests of the repository. I turned on its ultracode setting for some of the checks. The chat assistant explained the assignment, helped with clarity and read Claude Code's reports with me (sometimes difficult to understand), kept my project notes, and drafted the factual sections of the static report (data, preparation and appendices) from my repository's results. Moreover I used it to write better prompts more quickly. I respond in simple terms and Claude uses the prompt layout provided. It is also responsible for writing the HTML and LaTeX files.

I chose the topic, the decision-maker and the three problem statements. I made every scope and cleaning decision, including moving the prediction to two hours ahead and counting passengers instead of flights. I wrote my expectations before seeing the results, then wrote the findings, the model interpretation, the recommendations and the limitations. I picked which recommendations to make and which predictors to use.

How I checked it. I did not accept output on trust. Each script printed checks that passed or failed, the hourly table was validated against 12 tests, and the repository reproduced all 79 outputs byte for byte on a fresh copy. I caught errors myself, such as a broken line in one figure, and the AI tools caught errors in each other's work. Every prompt is recorded in the prompt log.
