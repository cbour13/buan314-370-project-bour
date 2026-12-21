# 003: Create the AI prompt log folder and log every request

| | |
|---|---|
| Date | 2026-12-20 |
| Assistant | Claude Code (VS Code extension), model Claude Opus 5.5 (`claude-opus-5-5`) |
| Summary row | [prompt_log.md, row 3](../prompt_log.md) |

## Prompt (verbatim)

```text
ok make a aiprompt log folder and log everything as well
```

## What the assistant did

1. **Created `documentation/ai_prompt_log/`.** It sits inside `documentation/` so the top level still matches the course layout.
2. **Wrote one full record per request so far:** [001](001_project_setup.md), [002](002_raw_data_audit.md) and this one. Each holds:
   - the prompt, verbatim;
   - every step taken, including the code that ran and the prompts sent to helpers;
   - the reply, verbatim;
   - the files created or changed;
   - the assumptions and deviations.
3. **Copied the raw profiling output into record 002** from the file Claude Code saved when the background run finished, using a short Python step. It wasn't retyped, and all 284 lines went in.
4. **Checked that no log contains a local file path or an email address.**
5. **Filled rows 1–3 in [prompt_log.md](../prompt_log.md).**
   - The first version summarized each prompt in a sentence.
   - While this request was in progress, the student replaced `CLAUDE.md` with a new version. The new version asks for "my prompt as I wrote it" and "a one-line summary of what you did".
   - A short Python step then rebuilt the rows. It copied each prompt exactly from records 001–003, with line breaks shown as `<br>` and backticks and pipes escaped so the table still works.
   - The Outcome and My notes columns were left blank for the student.
6. **Added one line to the student's new `CLAUDE.md`.** The assistant's first edit, aimed at the old version, failed because the file had changed. The assistant then read the new file and added one line under "Documentation" telling future sessions to keep writing full records to this folder. Nothing else in the file was changed.
7. **Added the folder to the documentation table in `README.md`.**

## Files created or changed

- Created: `documentation/ai_prompt_log/001_project_setup.md`, `002_raw_data_audit.md`, `003_prompt_log_folder.md`
- Changed: `documentation/prompt_log.md`, `CLAUDE.md` (one line added), `README.md`

## Assumptions and deviations

- The prompt says "aiprompt log folder". The assistant named it `ai_prompt_log` and put it inside `documentation/`, not at the top level.
- "Log everything" was read as covering both earlier requests as well as this one. It includes the code that ran, the helpers' prompts verbatim, and a summary of each helper's report. The helpers' full reports are not copied word for word.
- Each reply is logged word for word. Headings were moved down one level and links were changed so they work from this folder.
- The `/autocompact` command the user ran before request 002 is a session setting, not a prompt. It is noted in record 002 but has no record of its own.
- The assistant didn't fill in the `[R | Python]` placeholder in the new `CLAUDE.md`, and didn't remove the leftover first title. It raised both with the student instead.
- The new `CLAUDE.md` says to commit and push after each finished step. The folder isn't a Git repository yet, so nothing was committed. The assistant asked the student whether to set Git up.

## Reply (verbatim; links adjusted to work from this folder)

I've made the AI prompt log folder, logged your three requests so far, and filled in the summary table.

**Where everything is saved**

- **[documentation/ai_prompt_log/](./)** has one full record per request:
  - [001_project_setup.md](001_project_setup.md): setting up the folders.
  - [002_raw_data_audit.md](002_raw_data_audit.md): checking the raw data. It also holds the exact Python code that ran and its complete 284-line output, so the check can be rerun and compared.
  - [003_prompt_log_folder.md](003_prompt_log_folder.md): this request.

  Each record has your prompt word for word, every step I took, my reply word for word, the files I changed, and anything I assumed or did differently from what you asked. That last part includes a mistake one of my web-lookup helpers made and then corrected, which may be useful for your postmortem.
- **[documentation/prompt_log.md](../prompt_log.md)** has one row per request. As your new CLAUDE.md asks, each row gives the date, your prompt exactly as you wrote it, a one-line summary, and the files changed. I left Outcome and My notes blank for you.
- **[README.md](../../README.md)** now links to the new folder.

I also checked that the logs contain no email address or local file paths.

**Your new CLAUDE.md**

- I added one line under Documentation so future sessions keep writing full records to this folder. Delete it if you don't want that. I didn't change anything else.
- Line 7 still says `Language: [R | Python]`. Your prompts say Python, so you may want to fill that in.
- The file now starts with two titles: my old "Arrival Gap: standing rules" and your "Project rules".

**Git**

Your new rules say to commit and push after each finished step, but this folder isn't a Git repository yet, and there's nowhere on GitHub to push to. Setting up Git would also switch on the 50 MB check, which will keep all 14 raw data files out, since each is over 200 MB. I'd ask again before creating anything on GitHub.

Do you want me to turn this folder into a Git repository, switch on the 50 MB check, and make the first commit?
