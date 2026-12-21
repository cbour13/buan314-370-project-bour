# 001: Set up the project folder layout

| | |
|---|---|
| Date | 2026-12-20 |
| Assistant | Claude Code (VS Code extension), model Claude Opus 5.5 (`claude-opus-5-5`) |
| Summary row | [prompt_log.md, row 1](../prompt_log.md) |

## Prompt (verbatim)

````text
#attachment:Untitled-1 Context: This empty folder will hold my BUAN 314-370 course project: an exploratory data analysis in [PYTHON] that must be fully reproducible. you will write and run the code. The folder layout I need is: [```
buan314-370-project-lastname/
├── README.md              front door: what this is, links to every deliverable, how to run it
├── CLAUDE.md              standing rules Claude Code reads at the start of every session
├── data/
│   ├── raw/               files exactly as downloaded; never edited
│   └── processed/         analysis-ready files written by the scripts
├── documentation/
│   ├── proposal.md        three problem statements and the viability scorecard
│   ├── data_provenance.md where the data came from
│   ├── data_audit.md      what the raw data looked like before cleaning
│   ├── codebook.md        one row per variable
│   ├── wrangling_log.md   one row per cleaning step
│   ├── prompt_log.md      what you asked and what came back
│   └── postmortem.md      your assessment of the assistant as a partner
├── scripts/               numbered scripts, run in order by one master script
├── output/
│   ├── tables/            summary tables
│   └── figures/           figures for the reports
├── report/
│   └── static/            LaTeX source for Overleaf, and the compiled PDF
├── presentation/          slides and the link to your recording
└── docs/
    └── index.html         the interactive report: one hand-written HTML file (GitHub Pages serves this folder)
```].

Ask: Create that folder layout. Create a README with my project title [Arrival Gap], my name, and placeholders for the links to my reports and video. Create an ignore file for Git that keeps out temporary files, a scratch folder for quick trials, operating-system clutter, any file holding passwords or keys, and any file over 50 MB. Start each documentation file with a title and an empty table with the right column headings.

Constraints: Create nothing outside this folder. Do not write analysis code yet.

Verify: Show me the folder tree when you are done, and the headings you put in each documentation file.
````

## What the assistant did

1. **Checked the folder.** `Arrival Gap/` was empty. Git 2.39.5 and Python 3.14.5 were available.
2. **Created the folders** in the layout, plus `scratch/` and `.githooks/`. Each empty folder got a `.gitkeep` file so Git keeps it.
3. **Wrote** `README.md`, `CLAUDE.md`, `.gitignore` and `.githooks/pre-commit`.
4. **Wrote the seven documentation files** (a title and an empty table each) and a placeholder `docs/index.html`, and made the hook executable.
5. **Tested the ignore rules and the hook** in a throwaway Git repo at `scratch/hooktest`, then deleted it:
   - All 17 sample paths that should be ignored were ignored: `scratch/trial.py`, `notes.tmp`, `~$draft.docx`, `.DS_Store`, `._foo`, `Thumbs.db`, `.env`, `.env.local`, `api.key`, `kaggle.json`, `credentials.json`, `my_passwords.txt`, `id_rsa`, `scripts/__pycache__/a.pyc`, `report/static/main.aux`, `report/static/main.log`, `.venv/bin/python`.
   - All 7 that should be kept were kept: `.env.example`, `data/raw/arrivals.csv`, `scripts/01_load.py`, `report/static/main.tex`, `report/static/main.pdf`, `docs/index.html`, `documentation/wrangling_log.md`.
   - A 51 MB file was unstaged and added to `.gitignore`, and the commit stopped with exit code 1. After `.gitignore` was staged, the second commit succeeded without the large file.
6. **Printed the folder tree and each documentation file's headings.**

## Files created

`README.md`, `CLAUDE.md`, `.gitignore`, `.githooks/pre-commit`, `docs/index.html`, the seven files in `documentation/`, and `.gitkeep` in `data/raw/`, `data/processed/`, `scripts/`, `output/tables/`, `output/figures/`, `report/static/` and `presentation/`. The empty folder `scratch/` was also created.

## Assumptions and deviations

- The author's name, "Christian Bour", was inferred from the Mac username. The prompt didn't give it.
- The layout names the root folder `buan314-370-project-lastname/`. The assistant used the existing folder `Arrival Gap` and didn't rename it.
- A `.gitignore` file can't match by file size, so the assistant added `.githooks/pre-commit`, which isn't in the requested layout. It documented the one-time `git config core.hooksPath .githooks` step.
- Added beyond the request: the `.gitkeep` files, `scratch/`, the placeholder `docs/index.html`, and the standing rules in `CLAUDE.md`.
- The assistant chose the proposal scorecard criteria itself. They don't come from a course rubric.
- The assistant didn't run `git init`, because the prompt didn't ask for it.

## Reply (verbatim; links adjusted to work from this folder)

I've built the folder layout inside **Arrival Gap**, with a README, a `.gitignore`, a `CLAUDE.md`, and the seven documentation files. I tested the ignore rules in a throwaway Git repo inside `scratch/` and deleted it afterwards. I created nothing outside the folder and wrote no analysis code.

### Folder tree

```
Arrival Gap/
├── .githooks/pre-commit   blocks files over 50 MB (see below)
├── .gitignore
├── CLAUDE.md
├── README.md
├── data/
│   ├── raw/.gitkeep
│   └── processed/.gitkeep
├── docs/index.html        placeholder page
├── documentation/         7 files, headings below
├── output/
│   ├── figures/.gitkeep
│   └── tables/.gitkeep
├── presentation/.gitkeep
├── report/static/.gitkeep
├── scratch/               ignored by Git
└── scripts/.gitkeep
```

Git doesn't save empty folders, so each empty one has a `.gitkeep` file to make sure the layout gets saved.

### Documentation headings

| File | Title | Column headings |
|---|---|---|
| [proposal.md](../proposal.md) | Proposal: Problem Statements and Viability Scorecard | # · Problem statement · Decision it informs · Data source · Data access (1–5) · Data quality (1–5) · Business relevance (1–5) · Feasible by deadline (1–5) · Total (/20) · Chosen? |
| [data_provenance.md](../data_provenance.md) | Data Provenance | File in data/raw/ · Publisher · URL · Date downloaded · Period covered · How obtained · License / terms of use · Citation |
| [data_audit.md](../data_audit.md) | Data Audit: Raw Data Before Cleaning | File · Column · Type as read · Rows · Missing · % missing · Unique values · Range or example values · Issues found |
| [codebook.md](../codebook.md) | Codebook | Variable · Dataset · Description · Type · Units · Allowed values / range · Missing values · Derived from · Created in script |
| [wrangling_log.md](../wrangling_log.md) | Wrangling Log | Step · Script · Action · Variables affected · Rows before · Rows after · Reason |
| [prompt_log.md](../prompt_log.md) | Prompt Log | # · Date · What I asked · What came back · Files created or changed · Outcome (kept / revised / rejected) · My notes |
| [postmortem.md](../postmortem.md) | Postmortem: The AI Assistant as a Partner | Area · Rating (1–5) · What went well · What went wrong · Evidence (prompt log #) · Lesson for next time |

### Things to check

- **Your name:** I used "Christian Bour", based on your Mac username. Please correct it in [README.md](../../README.md) if that's wrong. The report and video links are marked "TBD".
- **Files over 50 MB:** a `.gitignore` file can only match file names, not sizes. So I added a check that runs before each commit. If a file is over 50 MB, it removes the file from the commit, adds it to `.gitignore`, and stops the commit. In testing it caught a 51 MB file and let a small one through.
- **Git isn't set up yet:** this folder isn't a Git repository, and I didn't create one because you didn't ask. Once you run `git init`, also run `git config core.hooksPath .githooks` once, or the 50 MB check won't run.
- **What the ignore file keeps out:** it ignores any file with "password" or "passwd" in its name, plus files like `.env`, `kaggle.json` and `*.key`. It keeps `.env.example`, raw data, scripts, the LaTeX source and the compiled PDF, and I confirmed each of those.
- **Scorecard columns:** the criteria in `proposal.md` are my guess. If your course gives a rubric, swap them in.
- **Folder name:** the course layout names the root folder `buan314-370-project-lastname`, but your folder is called "Arrival Gap". I didn't rename it. A name without a space will be easier to use in scripts and on GitHub.
- **CLAUDE.md:** it sets these rules for future sessions:
  - Never edit `data/raw/`.
  - Every output must come from a numbered script.
  - Use relative paths, set random seeds, and pin package versions.
  - Update the logs in the same task as each change.
  - Never write in `postmortem.md`.

  Edit any rule you don't want.

The prompt log is empty, as you asked. This request would be its first row.
