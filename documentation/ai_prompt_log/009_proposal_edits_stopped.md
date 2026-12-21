# 009: Proposal edits 1–3 made; stopped at step 4 (the predictive statement doesn't name Harry Reid)

| | |
|---|---|
| Date | 2026-12-21 |
| Assistant | Claude Code (VS Code extension), model Claude Opus 5.5 (`claude-opus-5-5`) |
| Summary row | [prompt_log.md, row 9](../prompt_log.md) |

## Prompt (verbatim)

This is the version the assistant acted on:

```text
Context: documentation/proposal.md scores my data 9 pass, 2 concern, 0 fail. Your prompt 8 answer listed four things for me to check. My decisions: (1) I downloaded the on-time files on [dec 19,2026]. (2) The predictive statement should not name the last hour's landings, because no kept predictor describes them. (3) The yes/no model needs its own benchmark. (4) The predictive statement must name Harry Reid. My decision on the data source is: go.

Ask: Make these edits to documentation/proposal.md and nothing else in it:
1. Fill both blanks for the on-time download date with the date above.
2. In the predictive statement, delete the words "and the last hour's landings" and fix the punctuation around them, so the inputs read "the schedule, calendar and departures so far".
3. In the predictive statement, add this sentence after the passenger benchmark: "[Its cancellation calls are compared with always guessing no.]"
4. If the predictive statement does not already say that the flights are those due at Harry Reid in that hour, stop and show me the sentence; do not write it for me.
5. Write "Go" on the decision line, with today's date.
6. Update the "Analysis design" list if any of these edits changes it.
Then add two entries to the "loops" part of documentation/prompt_log.md, using these words:
- Loop 1. Tried: predicting each hour's arrival gap at 6 p.m. the evening before. Failed: evening-before predictors correlated at 0.12 or less with both targets. Changed: the moment of prediction to two hours before each hour, using departures so far.
- Loop 2. Tried: counting flights. Failed: a dispatcher staffs for passengers, and plane sizes range from about 55 to 262 passengers per flight. Changed: joined BTS T-100 to estimate passengers per flight.
Then check that data/raw is in the Git ignore file, commit and push.

Constraints: Change no other words in my statements. Do not rescore any criterion. Do not touch data/raw. Show me the commit message before you commit; it must say what changed and why. If the folder is not under Git or not connected to GitHub yet, stop and tell me instead of setting it up.

Verify: Show the three statements as they now read, with a word count for each. Confirm proposal.md has no blanks, placeholders or "To check" markers left. List any file over 50 MB that Git would try to commit. Give me the date and message of the latest commit on GitHub.
```

**An earlier version was interrupted** by the analyst before the assistant did anything. It differed only in step 3, which read:

```text
3. In the predictive statement, add this sentence after the passenger benchmark: "[YOUR OWN WORDS, FOR EXAMPLE: Its cancellation calls are compared with always guessing no.]"
```

## What the assistant did

`<scratch folder>` is the assistant's temporary folder outside the project. No web pages were fetched and no helpers were used.

### Step 1. Located the text to edit and checked for a "loops" part

```bash
grep -n '______\|^\*\*Predictive\|Harry Reid\|\[\|To check\|To replace' documentation/proposal.md | cut -c1-400; grep -n -i 'loop' documentation/prompt_log.md | cut -c1-120; grep -n '^#' documentation/prompt_log.md
```

**Result:**
- **Three blanks:**
  - the on-time download date in the header table (line 7);
  - the on-time download date in the sources table (line 44);
  - the decision line, which appears twice (line 11 in the header table, line 271 in section 5).
- **Harry Reid:** the predictive statement (line 17) doesn't contain it.
- **`prompt_log.md`:** it has no line containing "loop", and its only heading is "# Prompt Log".

### Step 2. Edits 1–3 to `documentation/proposal.md`

Each edit was an exact text replacement:

| Edit | Old text | New text |
|---|---|---|
| 1 (header table) | `\| Downloaded \| On-time files: ______ · T-100 file: 21 December 2026 \|` | `\| Downloaded \| On-time files: 19 December 2026 · T-100 file: 21 December 2026 \|` |
| 1 (sources table) | `\| Downloaded \| ______ \| 21 December 2026 \|` | `\| Downloaded \| 19 December 2026 \| 21 December 2026 \|` |
| 2 and 3 (predictive statement) | (using only the schedule, calendar, departures so far and the last hour's landings) … than the timetable does. | (using only the schedule, calendar and departures so far) … than the timetable does. Its cancellation calls are compared with always guessing no. |

### Step 3. Step 4's check, and read-only checks for the Verify list

```bash
python3 - <<'PY'
import re, pathlib
t = pathlib.Path('documentation/proposal.md').read_text()
for name in ['Descriptive', 'Predictive', 'Prescriptive']:
    s = re.search(r'^\*\*%s\.\*\* (.*)$' % name, t, re.M).group(1)
    print(f'{name}: {len(s.split())} words | names Harry Reid: {"Harry Reid" in s}')
print('Remaining blanks (______):', [ (i+1, l.strip()) for i, l in enumerate(t.splitlines()) if '______' in l])
print('Square-bracket placeholders outside links:', re.findall(r'\[[^\]]*\](?!\()', t))
for w in ['To check', 'To replace', 'PASTE', 'last hour']:
    print(f'"{w}":', w in t)
PY
echo "--- Git:"; git rev-parse --is-inside-work-tree 2>&1 | head -2; ls -a | grep -i '^\.git'
echo "--- data/raw in .gitignore:"; grep -n 'data/raw\|^data' .gitignore || echo "no data/raw line"
echo "--- files over 50 MB in the project:"; find . -path ./.git -prune -o -type f -size +50M -print | sort
```

**Output (verbatim):**

```text
Descriptive: 43 words | names Harry Reid: True
Predictive: 62 words | names Harry Reid: False
Prescriptive: 63 words | names Harry Reid: True
Remaining blanks (______): [(11, '| Decision (analyst) | ______ |'), (271, '**Decision (analyst):** ______')]
Square-bracket placeholders outside links: []
"To check": False
"To replace": False
"PASTE": False
"last hour": False
--- Git:
fatal: not a git repository (or any of the parent directories): .git
.githooks
.gitignore
--- data/raw in .gitignore:
no data/raw line
--- files over 50 MB in the project:
./data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2024_12.csv
./data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_1.csv
./data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_10.csv
./data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_11.csv
./data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_12.csv
./data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_2.csv
./data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_3.csv
./data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_4.csv
./data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_5.csv
./data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_6.csv
./data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_7.csv
./data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_8.csv
./data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_9.csv
./data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2026_1.csv
```

The `data/raw` files were only listed by size; none was opened or changed.

### Step 4. Read the ignore file's patterns and the README's 50 MB notes

```bash
grep -v '^\s*$' .gitignore | grep -v '^#' | tr '\n' ' '; grep -n -i 'csv\|raw\|50 MB\|hooksPath' .gitignore README.md | cut -c1-200
```

**Result:**
- No pattern in `.gitignore` matches `data/raw` or `.csv` files.
- The 50 MB rule is a pre-commit hook. `.gitignore` line 102 and the README say it must be turned on after `git init` with `git config core.hooksPath .githooks`.

### Step 5. Stopped, as step 4 of the prompt requires

The predictive statement does not say the flights are those due at Harry Reid in that hour. So the assistant did not do:
- step 5, the decision line;
- step 6, the Analysis design list;
- the two loop entries in `prompt_log.md`;
- the ignore-file change, the commit and the push.

### Step 6. Logging

1. Copied both versions of the prompt from Claude Code's session record, the same way as records 006–008.
2. Compared the two versions: the only difference is step 3. No assistant turn came between them.
3. Wrote the reply, this record and row 9 of `prompt_log.md`, which CLAUDE.md requires after every prompt.
4. Checked links, and searched the logs for local folder paths and personal details.

## Files created or changed

- **Changed:** `documentation/proposal.md`, edits 1–3 only.
- **Created:** `documentation/ai_prompt_log/009_proposal_edits_stopped.md` (this record).
- **Changed:** `documentation/prompt_log.md`. This is the standard row 9, not the loop entries.
- **Not touched:** `data/raw`, `.gitignore`, and everything else.
- **Temporary files** in the assistant's scratch folder, outside the project: `prompt_009.txt`, `prompt_009_interrupted.txt` and `reply_009.md`.

## Assumptions and deviations

- **What "stop" covered.** "Stop" at step 4 was read as stopping the requested work at that point. Edits 1–3 were made because they come before the check and don't depend on it. Everything after step 4 was left undone.
- **Logging still happened.** Row 9 and this record were still written, because CLAUDE.md requires them after every prompt.
- **The date format** follows the file's style: "[dec 19,2026]" became "19 December 2026".
- **Square brackets were dropped** from the step 3 sentence. The analyst's other filled-in values also came in brackets, and the brackets would have looked like a leftover placeholder in the proposal.
- **The read-only Git checks were reported** so the analyst can resume. Nothing was set up, consistent with "stop and tell me instead of setting it up".
- **Two facts were flagged** about the loop wording supplied for later: the 0.12 figure excludes scheduled arrivals, and 55–262 is passengers per flight on three example routes. No wording was changed.

## Reply (verbatim; links adjusted to work from this folder)

I made edits 1–3, then stopped at step 4. The predictive statement doesn't name Harry Reid, or say the flights are those due there in that hour. Steps 5–6, the loop entries, and the ignore-file check, commit and push were not done. The only files changed are `proposal.md` and the two log entries.

### Step 4: the sentence to rewrite

This is the predictive statement's first sentence as it now reads:

> Two hours before each hour, the dispatcher wants two predictions (using only the schedule, calendar and departures so far) how many more or fewer passengers will land than scheduled, and whether any flight will be canceled or diverted (yes/no).

### Done: edits 1–3

1. **Download date:** both blanks now read **19 December 2026** (the header table and the sources table).
2. **Inputs:** "the schedule, calendar, departures so far and the last hour's landings" now reads "the schedule, calendar and departures so far".
3. **Benchmark:** I added "Its cancellation calls are compared with always guessing no." after the passenger benchmark, without the square brackets. Your other filled-in values also came in brackets, so I read them as template markers rather than as words of the sentence.

### Verify

**The three statements as they now read:**

| Statement | Words | Text |
|---|---:|---|
| Descriptive | 43 | A transportation dispatcher staffing drivers at Harry Reid each hour needs to know, (for every hour of 2025) how many more or fewer estimated domestic passengers landed than the timetable implied, by time of day, weekday and month, so shifts scheduling is accurate. |
| Predictive | 62 | Two hours before each hour, the dispatcher wants two predictions (using only the schedule, calendar and departures so far) how many more or fewer passengers will land than scheduled, and whether any flight will be canceled or diverted (yes/no). Fit on 2025, the models must miss by fewer passengers than the timetable does. Its cancellation calls are compared with always guessing no. |
| Prescriptive | 63 | Using those predictions, how many drivers should the dispatcher send to or pull from Harry Reid two hours ahead of each hour to minimize idle driver-hours, keeping taxi riders' average wait at 5 minutes or less, meeting every booked limo on arrival, and using no more than 75 drivers at once? The value is the idle hours saved versus staffing by the timetable. |

**Blanks and markers in `proposal.md`:**
- **Not yet clean:** two blanks remain, both decision lines, because step 5 wasn't reached. One is in the header table (line 11), the other in section 5 (line 271).
- **Otherwise clear:** no square-bracket placeholders, and no "To check", "To replace" or "PASTE" text.

**Git: everything here was checked read-only, and nothing was set up.**
- **No repository:** the folder isn't under Git ("fatal: not a git repository"), so step 7 would also have stopped under your own rule. With no repository there is no commit on GitHub, so I can't give a latest-commit date or message.
- **`data/raw` isn't in the ignore file.** No line in `.gitignore` names it, and no pattern there matches its files.
- **Files over 50 MB:** all 14 on-time CSVs in `data/raw` (228–286 MB each). In a new repository they would be staged by a plain "add everything". Only the 50 MB hook would catch them, and it works only after `git config core.hooksPath .githooks` is run.

### For when you resume

- **The Harry Reid wording** is yours to write, per step 4.
- **There are two decision lines,** one in the header table and one in section 5. I'd write "Go — 21 December 2026" in both.
- **The "Analysis design" list has no benchmark line.** Step 6 would add one: the timetable for `pax_gap`, and always guessing "no" for `any_cxl_div`.
- **`prompt_log.md` has no "loops" part yet.** It's a title and one table. Say where it should go, for example a "## Loops" section under the table.
- **Two facts behind your loop wording:**
  - **Loop 1:** in prompt 4, the 6 p.m. predictors other than scheduled arrivals had \|r\| ≤ 0.12. But scheduled arrivals, also known the evening before, had r = −0.36 with the arrival gap and 0.24 with cancellations or diversions.
  - **Loop 2:** "about 55 to 262" comes from the three example routes in July 2025: SkyWest from SAN, 54.7, and Hawaiian from HNL, 262.1. It is passengers per flight, not seats, and not the range across all routes.
  
  I'll use your words as written unless you change them.
- **Git setup needs your go-ahead:** running `git init`, turning on the hook, adding `data/raw/` to `.gitignore`, and creating the GitHub repository. CLAUDE.md also says to ask before creating anything on GitHub.

### Logged

- [prompt_log.md](../prompt_log.md), row 9.
- [009_proposal_edits_stopped.md](009_proposal_edits_stopped.md), the full record.
