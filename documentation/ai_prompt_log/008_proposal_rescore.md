# 008: Proposal rewritten with the final statements, and rescored against the course definitions

| | |
|---|---|
| Date | 2026-12-21 |
| Assistant | Claude Code (VS Code extension), model Claude Opus 5.5 (`claude-opus-5-5`) |
| Summary row | [prompt_log.md, row 8](../prompt_log.md) |

## Prompt (verbatim)

The prompt pasted the three statements into the brackets. The paste markers are removed here; the text is otherwise unchanged.

```text
Context: documentation/proposal.md was scored against criteria you wrote, because I left two placeholders unfilled. My final problem statements are: [

Descriptive (46 words, about 19 seconds; only the first words change)
A transportation dispatcher staffing drivers at Harry Reid each hour needs to know, (for every hour of 2025) how many more or fewer estimated domestic passengers landed than the timetable implied, by time of day, weekday and month, so shifts scheduling is accurate.
Predictive (unchanged)
Two hours before each hour, the dispatcher wants two predictions (using only the schedule, calendar, departures so far and the last hour's landings) how many more or fewer passengers will land than scheduled, and whether any flight will be canceled or diverted (yes/no). Fit on 2025, the models must miss by fewer passengers than the timetable does.
Prescriptive (revised)
Using those predictions, how many drivers should the dispatcher send to or pull from Harry Reid two hours ahead of each hour to minimize idle driver-hours, keeping taxi riders' average wait at 5 minutes or less, meeting every booked limo on arrival, and using no more than 75 drivers at once? The value is the idle hours saved versus staffing by the timetable.

]. My course defines a pass on each criterion as follows.
Access: anyone can download it today without paying or asking permission, and I downloaded it myself.
License: the terms allow academic use; if they forbid reposting, the repository carries a download script.
Relevance: it contains the outcome in my descriptive statement, both targets in my predictive statement, and several plausible drivers of each.
Granularity: one row is the unit my statement is about, not a national annual total.
Size: about 500 observations or more, small enough to open on a laptop.
Variable mix: at least three numeric and two categorical variables I will use, one with two categories.
Correlation: each target correlates with at least one other variable at about 0.2 or more in absolute value.
Documentation: the publisher provides a data dictionary that defines the variables.
Provenance: I can name who collected the data and how; it is the original publisher; not simulated.
Privacy and ethics: no personal identifiers; nothing collected against a site's terms.
Room to grow: the data hold, or could be joined to, something the decision-maker controls; a concern is acceptable if I can say what is missing.
One fail means the source is not viable. Download dates: on-time files [DATE], T-100 file 21 December 2026.

Ask: Rewrite documentation/proposal.md: replace the old statements with my final ones, remove the "To replace" and "To check" markers and the difference table, and rescore all eleven criteria against the course definitions above, keeping the evidence you already gathered. Move anything that is a limitation rather than a scoring matter (98.18% passenger coverage, monthly passenger averages) into a short "Known limitations" section.

Constraints: Change no file except proposal.md and the log entries. Every concern must say what would resolve it. Do not soften a fail. Leave the decision line blank for me.

Verify: Show a table of each criterion's old score and new score, with the reason for every change.
```

## What the assistant did

`<scratch folder>` is the assistant's temporary folder outside the project. No web pages were fetched and no helpers were used. The page evidence is the set of pages saved during prompt 7 (record [007](007_data_source_scorecard.md)).

1. **Summed the raw file sizes** for the Size criterion. Only file metadata was read; the files weren't opened.

   ```bash
   stat -f '%z' data/raw/On_Time_Reporting*.csv | awk '{s+=$1; n++} END {printf "on-time CSVs: %d files, %d bytes (%.2f GB)\n", n, s, s/1e9}'; stat -f '%z' data/raw/T_T100D*.zip
   ```

   ```text
   on-time CSVs: 14 files, 3681655566 bytes (3.68 GB)
   3974320
   ```
2. **Rewrote `documentation/proposal.md` in full.**
   - Added the final statements.
   - Replaced the difference table with a plain "Analysis design" list.
   - Rescored all 11 criteria against the course definitions, each quoted as its test.
   - Added "Known limitations" and left both blanks (the on-time download date and the decision line).
3. **Checked the two saved download pages for sign-in or payment words,** before keeping the wording "no sign-in, registration, account or payment step".

   ```bash
   cd <scratch folder>/web007; for f in ot_dl t100_dl; do printf '%-8s ' $f; grep -c -i 'login\|log in\|register\|sign in\|account\|payment\|purchase\|price\|fee\b\|subscri' $f.txt; done; grep -n -i 'subscri' ot_dl.txt | head -3
   ```

   ```text
   ot_dl    1
   t100_dl  1
   653:Subscribe to email updates
   ```
4. **Made three small edits to the proposal:**
   - reworded the Relevance summary row;
   - reworded the provenance line "both files come from BTS's own TranStats site";
   - removed a bullet the assistant had added, claiming the on-time CSV names match BTS's prezipped files. That was not verified (no prezipped zip was opened).
5. **Copied this prompt word for word** from Claude Code's session record. In the same step, checked that each final statement appears word for word in the proposal, and that the old markers are gone. The two file paths are shortened here:

   ```python
   import json, re, pathlib
   p = '<session record>.jsonl'
   rows = [json.loads(l) for l in open(p)]
   def txt(r):
       c = r['message']['content']
       return c if isinstance(c, str) else '\n'.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text')
   hits = [i for i, r in enumerate(rows) if r.get('type') == 'user' and 'My final problem statements are' in txt(r)
           and not txt(r).startswith('This session is being continued')]
   print('matches:', hits)
   t = txt(rows[hits[-1]])
   t = re.sub(r'^\s*<ide_[^>]*>.*?</ide_[^>]*>\s*', '', t, flags=re.S)   # drop any IDE note the editor attached
   t = re.sub(r'\n?<pasted_content id="[^"]+">\n', '\n', t).replace('\n</pasted_content id="20f5">\n', '\n')
   open('prompt_008.txt', 'w').write(t.strip('\n'))
   print(repr(t[:200])); print('...'); print(repr(t[-300:]))
   paste = re.search(r'Descriptive \(46 words.*?\n(.*?)\nPredictive \(unchanged\)\n(.*?)\nPrescriptive \(revised\)\n(.*?)\n', t, re.S)
   prop = pathlib.Path('<project>/documentation/proposal.md').read_text()
   for name, s in zip(['Descriptive', 'Predictive', 'Prescriptive'], paste.groups()):
       print(name, 'found verbatim in proposal:', ('**%s.** %s' % (name, s.strip())) in prop)
   for w in ['To replace', 'To check', 'Compared with the statements', 'PASTE']:
       print(f'"{w}" in proposal:', w in prop)
   ```

   ```text
   matches: [1215]
   Descriptive found verbatim in proposal: True
   Predictive found verbatim in proposal: True
   Prescriptive found verbatim in proposal: True
   "To replace" in proposal: False
   "To check" in proposal: False
   "Compared with the statements" in proposal: False
   "PASTE" in proposal: False
   ```
6. **Wrote the reply,** this record and row 8 of `prompt_log.md`. Then checked relative links, and searched the logs for local folder paths and personal details.

## Files created or changed

- **Rewritten:** `documentation/proposal.md`.
- **Created:** `documentation/ai_prompt_log/008_proposal_rescore.md` (this record).
- **Changed:** `documentation/prompt_log.md` (row 8).
- **Nothing in `data/`, `output/` or `scripts/`.**
- **Temporary files** in the assistant's scratch folder, outside the project: `prompt_008.txt` and `reply_008.md`.

## Assumptions and deviations

- **The statements were copied word for word,** including "(for every hour of 2025)" and "so shifts scheduling is accurate". The notes in their headings, such as "(46 words, about 19 seconds; only the first words change)", "(unchanged)" and "(revised)", were left out. By a plain word count the descriptive statement has 43 words.
- **The on-time download date was still a placeholder ("[DATE]").** The proposal shows a blank (______) for it. The T-100 date, 21 December 2026, was taken from the prompt.
- **How scores were assigned.** The course defines only a pass.
  - **Concern:** given where a pass couldn't be shown but nothing showed the condition broken (License, where no terms could be read), or where the course says a concern is acceptable (Room to grow, with the missing items named).
  - **Fail:** reserved for evidence that a pass condition is broken. None was found.
- **"The difference table"** was read as section 1's table "Design decisions made after these statements", with its comparison column. It was replaced by a plain list of the analysis design, with no comparisons.
- **What moved to Known limitations:** passenger coverage (98.18%, the 5 missing carriers, and no international flights) and the monthly passenger averages, with their timing.
- **What stayed under its criterion:** the documentation gaps stay under Documentation, and the correlations among predictors stay under Correlation.
- **Two notes from the old version were dropped or moved:**
  - The Correlation note "under a stricter course threshold this would be a concern" was dropped, because the course line is about 0.2.
  - The Access note about the 50 MB rule moved under License, where the course's reposting clause applies.
- **Two things were flagged to the analyst and not changed:**
  - The predictive statement names "the last hour's landings", while prompt 7 removed the only last-hour predictor.
  - The benchmark sentence covers only the passenger model.
- **"Small enough to open on a laptop"** rests on prompt 2, which read all 14 files in full on this computer.

## Reply (verbatim; links adjusted to work from this folder)

Written for: the course reader (instructor or grader) of `proposal.md`. This message itself is for you.

I rewrote [proposal.md](../proposal.md). The new score is **9 pass, 2 concern, 0 fail**, and the recommendation is still **go**. No other project file changed apart from the two log entries.

What changed in the file:
- **Your three final statements** replace the old ones, word for word.
- **Removed:** the "To replace" and "To check" markers, and the difference table. In place of the table there's a plain "Analysis design" list (unit, targets, decision time, passenger estimate, kept predictors, model type), with no comparison column.
- **Rescored:** each criterion now quotes your course's pass definition as its test.
- **Evidence:** it's the evidence gathered in prompt 7. Two small additions: the 14 on-time files total 3.68 GB, and a search of the two saved download pages found no payment step (the only match was the footer link "Subscribe to email updates").
- **Known limitations:** the 98.18% coverage (with the 5 missing carriers and international flights) and the monthly passenger averages (with their timing problem) moved to a new section 4.

### Verify: old and new scores

| # | Criterion | Old | New | Reason |
|---:|---|---|---|---|
| 1 | Access | Pass | Pass | No change. The course test adds "I downloaded it myself", which holds: you did. |
| 2 | License | Concern | Concern | No change. The course test needs terms that allow academic use, and none of the pages read states any terms. The resolution now also covers the course's reposting clause: if the terms forbid reposting, add a download script (the repository has none yet). |
| 3 | Relevance | Concern | **Pass** | The course test asks only whether the data contain the descriptive outcome, both targets and several drivers, and they do. Both old reasons are gone: the 98.18% coverage moved to Known limitations, and your final statements now use passengers and the two-hour decision time, matching what was built. |
| 4 | Granularity | Concern | **Pass** | The course test asks that rows be your statement's unit rather than a national annual total. On-time flight rows build every LAS hour, and T-100 rows are route-months. The old reason, monthly passenger averages, moved to Known limitations. |
| 5 | Size | Pass | Pass | No change. 8,760 hours is well over "about 500", and all 14 on-time files (3.68 GB) opened on this laptop. |
| 6 | Variable mix | Pass | Pass | No change. 5 numeric and 5 categorical variables are used; `holiday` and `any_cxl_div` have two categories. |
| 7 | Correlation | Pass | Pass | No change. The course line is about 0.2 (mine was 0.30), and the best values are 0.37 and 0.35. My old note that a stricter line could make this a concern no longer applies, so I removed it. |
| 8 | Documentation | Pass | Pass | No change. |
| 9 | Provenance | Concern | **Pass** | The course test asks who collected the data and how, whether it's the original publisher, and whether it's simulated. The BTS quotes answer all three. The old reasons were about the project's own records: your date settles the T-100 conflict (21 December 2026, matching the file name), and keeping a provenance record isn't part of the course test. |
| 10 | Privacy and ethics | Pass | Pass | No change. The course test adds "nothing collected against a site's terms". The data came through BTS's own download pages and prezipped files; the written terms are still unread (see License). |
| 11 | Room to grow | Concern | Concern | Same score, new reason. Your revised statement acts two hours ahead, matching the predictors, and counts idle hours instead of wages, so the old timing and wage points are gone. Still missing: driver numbers per hour, the taxi share, limo bookings, trip times and a wait rule. The course accepts a concern when the missing items are named, and they are. |

**No fails, so no fail was softened.** License is the one score that could still turn into a fail: if the terms, once found, forbid academic use, the course rule makes the source not viable.

### Things for you to check

- **The on-time download date was still a placeholder** ("[DATE]"). I left a blank (______) for it in the header and the sources table.
- **The predictive statement names "the last hour's landings" as an input.** But in prompt 7 you left `avg_arrdelay_landed_prev60` out of the models, so no kept predictor describes the last hour's landings.
  - The table built in prompt 6 does have the count of flights that landed in that hour (`landed_prev60`), but its correlations with the targets were never computed.
  - Either the wording or the predictor list would need to change; I changed neither.
- **The benchmark sentence covers only the passenger model.** "the models must miss by fewer passengers than the timetable does" doesn't apply to the yes/no model, which has no stated benchmark.
- **Statement headings:** I kept the statements word for word but left out your heading notes, such as "(46 words, about 19 seconds; …)". By my count, the descriptive statement has 43 words.

### Logged

- [prompt_log.md](../prompt_log.md), row 8.
- [008_proposal_rescore.md](008_proposal_rescore.md), the full record.
