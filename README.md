# Arrival Gap

**Author:** Christian Bour
**Course:** BUAN 314-370 course project

An exploratory data analysis in Python, built so that anyone can rerun it from the raw data and get the same results.

## Deliverables

| Deliverable | Link |
|---|---|
| Interactive report (GitHub Pages) | TBD: `https://<github-username>.github.io/<repo-name>/` |
| Static report (PDF) | TBD: [report/static/](report/static/) |
| Static report source (Overleaf) | TBD |
| Presentation slides | TBD: [presentation/](presentation/) |
| Presentation recording (video) | TBD |

## Documentation

| File | What it holds |
|---|---|
| [proposal.md](documentation/proposal.md) | Three problem statements and the viability scorecard |
| [data_provenance.md](documentation/data_provenance.md) | Where the data came from |
| [data_audit.md](documentation/data_audit.md) | What the raw data looked like before cleaning |
| [codebook.md](documentation/codebook.md) | One row per variable |
| [wrangling_log.md](documentation/wrangling_log.md) | One row per cleaning step |
| [prompt_log.md](documentation/prompt_log.md) | What I asked the AI assistant and what came back, one row per request |
| [ai_prompt_log/](documentation/ai_prompt_log/) | Full records of prompts 1 to 11, kept as written; later prompts are logged only in prompt_log.md |
| [postmortem.md](documentation/postmortem.md) | My assessment of the assistant as a partner |

## How to run it

Run the numbered scripts from the project folder, in this order:

1. `python3 scripts/01_download.py`: downloads the raw data into `data/raw/`
2. `python3 scripts/02_audit.py`: writes the data audit, `documentation/data_audit.md`
3. `python3 scripts/03_build_hourly.py`: builds `data/processed/las_hourly_2025.csv`
4. `python3 scripts/04_validate.py`: checks the processed file against the codebook and the wrangling log
5. `python3 scripts/05_explore.py`: writes the summary tables for the EDA plan's sub-questions, the correlation matrix, and the evidence for the candidate predictors to `output/tables/` (that last table also reads `data/raw/`)
6. `python3 scripts/06_figures.py`: draws the figures into `output/figures/` as PNG and PDF: the correlation heat map at slide size (`correlation_heatmap`) and at the report's 6.5-inch width (`correlation_heatmap_report`), the Q3 figure (gap by hour of the day), the Q5 figure (median and 10th percentile of the gap in the 168 hours of the week), the Q8 figure (share of hours with a cancellation or diversion by the number of flights overdue two hours ahead), the Q9 figure (every hour's gap against its projected shift, with the line where the gap equals the projected shift and the median gap of each projected-shift band) and the Q10 figure (share of each November 2025 date's hours with a cancellation or diversion, flight-cut days 7 to 16 November in their own colour)
7. `python3 scripts/07_models.py`: fits the two models of `documentation/model_plan.md`. Model 1 is a linear regression of the passenger gap; Model 2 is a linear probability model of whether any flight is cancelled or diverted. Writes their estimates, fit measures and equations, Model 1's errors by tenths of the predicted value, Model 2's two-by-two table, both models' predictions for three cases and a breakdown of chosen hours against noon to `output/tables/` (`model1_*`, `model2_*`, `model_cases.csv`, `model_hour_breakdown.csv`), and three figures to `output/figures/` (`model1_predicted_vs_actual`, `model1_errors_vs_predicted`, `model2_predicted_probability`)

`scripts/figure_style.py` is not a step of its own. It holds the project's figure style (title and source note inside each figure, report and slide sizes) and the fixed colour of every category and of the diverging scale, and every figure script loads it. Run it directly (`python3 scripts/figure_style.py`) only after changing a colour: it rewrites `output/figures/figure_colours.css`, the same colours for the HTML report, and the sample figure `output/figures/palette_sample.png` and `.pdf`.

One master script in `scripts/` will later run every numbered script in this order, reading from `data/raw/` and writing to `data/processed/` and `output/`.

## Folder layout

```
README.md              this file
CLAUDE.md              standing rules for Claude Code
data/raw/              files exactly as downloaded; never edited
data/processed/        analysis-ready files written by the scripts
documentation/         proposal, provenance, audit, codebook, logs, postmortem
scripts/               numbered scripts, run in order by one master script
output/tables/         summary tables
output/figures/        figures for the reports
report/static/         LaTeX source for Overleaf, and the compiled PDF
presentation/          slides and the link to the recording
docs/index.html        the interactive report (served by GitHub Pages)
```

`scratch/` is for quick trials. Git ignores it, so nothing in it is part of the project.

## Files over 50 MB

A `.gitignore` file can't filter by file size, so the hook in `.githooks/pre-commit` keeps large files out instead. Turn it on once, after `git init`:

```
git config core.hooksPath .githooks
```

From then on, if you try to commit a file over 50 MB, the hook unstages it, adds its path to `.gitignore`, and stops the commit. Stage `.gitignore` and commit again.
