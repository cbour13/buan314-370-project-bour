# 007: Data-source scorecard and proposal

| | |
|---|---|
| Date | 2026-12-21 |
| Assistant | Claude Code (VS Code extension), model Claude Opus 5.5 (`claude-opus-5-5`) |
| Summary row | [prompt_log.md, row 7](../prompt_log.md) |

## Prompt (verbatim)

```text
Context: You have inspected the 14 BTS on-time files and the T-100 file, planned and tested the join, and built the correlation matrix in prompt 6. My decisions since then: keep the month-level passenger estimate and record it as a limitation; give the five flights scheduled on 31 December 2024 that landed in 2025 their routes' January 2025 rates; leave avg_depdelay_departed and avg_arrdelay_landed_prev60 out of the models. My course scores a data source on eleven criteria: access, license, relevance, granularity, size, variable mix, correlation, documentation, provenance, privacy and ethics, and room to grow into prescriptive work. [PASTE THE SCORECARD TABLE FROM THE INSTRUCTIONS] My three problem statements are: [PASTE YOUR FINAL STATEMENTS]

Ask: Score each criterion pass, concern or fail, with the evidence from the files or the BTS pages, covering both sources. Then recommend one of: go, rescope, or no-go. Save the statements and the scorecard as documentation/proposal.md.

Constraints: Every "concern" must say what would resolve it. Do not soften a fail. The decision is mine; give me the evidence. Write nothing except proposal.md and the log entries.

Verify: For license and provenance, quote the sentence on the source page you relied on, with its address. If no page states a license, say so and score it a concern.
```

## What the assistant did

`<scratch folder>` is the assistant's temporary folder outside the project. `$UA` is a browser user-agent string: `Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15`.

### Step 1. Re-read earlier evidence in the project's own logs

- **Record 002:** the BTS quotes, the row-count check, the column table and the variable mapping.
- **Record 005:** the T-100 quotes gathered by the web-lookup helper.

```bash
cd documentation/ai_prompt_log; grep -n '^## \|^### ' 002_raw_data_audit.md | head -60; grep -n -i 'http' 002_raw_data_audit.md | cut -c1-300 | head -40
```

Then the file tool read `002_raw_data_audit.md` lines 539–814 and `005_t100_link_check.md` lines 478–557.

### Step 2. Download the BTS source pages and search them

Pages were saved to `<scratch folder>/web007/` and turned into plain text by `html2text_007.py` (shown below).

```bash
W=<scratch folder>/web007 && mkdir -p $W && cd $W
fetch(){ curl -sS -L --max-time 60 -A "$UA" -o "$1" -w "%{http_code} %{size_download} %{url_effective}\n" "$2"; }
fetch ot_db.html 'https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD&DB_URL='
fetch ot_tableinfo.html 'https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr&V0s1_b0yB=D'
fetch ot_dl.html 'https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr'
fetch t100_dl.html 'https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45'
fetch t100_tableinfo.html 'https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45&V0s1_b0yB=D'
python3 -I <scratch folder>/html2text_007.py *.html
for f in *.txt; do grep -n -i 'licen\|copyright\|public domain\|terms of use\|open data\|creative commons\|disclaim\|policy\|policies' $f | cut -c1-300 | head -20; done
```

**Result:**
- All five pages returned HTTP 200.
- The only matches were navigation and footer labels: "Statistical Policies and Methods", "NTL Policies", "BTS Open Data Catalog", "Policies, Rights and Legal", "Privacy Policy" and "Web Policies and Notices".

### Step 3. Read the pages' main text and footer links

```bash
grep -o -i '<a[^>]*href="[^"]*"[^>]*>[^<]*\(Policies, Rights and Legal\|Web Policies and Notices\|Open Data Catalog\|Privacy Policy\)[^<]*</a>' ot_db.html | head; sed -n 205,358p ot_db.txt
sed -n 355,385p ot_db.txt; grep -o 'href="[^"]*DatabaseInfo[^"]*"' t100_tableinfo.html t100_dl.html | sort -u; awk 'NR>=226 && NR<=320' t100_tableinfo.txt
grep -o '<a[^>]*>[^<]*Database Profile[^<]*</a>\|<a[^>]*>[^<]*Data Tables[^<]*</a>' t100_tableinfo.html ot_tableinfo.html | head; grep -o 'href="[^"]*\(DatabaseInfo\|Tables.asp\)[^"]*"' t100_tableinfo.html t100_dl.html ot_tableinfo.html | sort -u; grep -n -i 'source\|form 41\|schedule t-100\|14 CFR\|part 2\|reported\|collected' t100_dl.txt ot_dl.txt ot_tableinfo.txt | cut -c1-300 | head -30
```

**Result:**
- **Footer links:** "Web Policies and Notices" points to `https://www.transportation.gov/web-policies`, "Privacy Policy" to `https://www.transportation.gov/dot-website-privacy-policy`, and "BTS Open Data Catalog" to `https://data.bts.gov/`. "Policies, Rights and Legal" is a heading, not a link.
- **The on-time database profile's text** was read, including the Overview, Coverage, Terms and Definitions, and Data Source and Contacts sections. The quotes used are in the reply.
- **The T-100 table profile's link to its database profile has an empty code** (`DatabaseInfo.asp?QO_VQ=&QO_anzr=`).

### Step 4. Find the T-100 database profile through the BTS database directory

```bash
fetch t100_tables.html 'https://www.transtats.bts.gov/Tables.asp?6noyr_vq=FIM'; fetch dataindex.html 'https://www.transtats.bts.gov/DataIndex.asp'
grep -o -i 'href=[^>]*>[^<]*' dataindex.html | grep -i 'form 41\|air carrier stat\|T-100\|DatabaseInfo' | head -20
```

**Result:**
- Both pages returned HTTP 200. An earlier, narrower grep on them found nothing.
- The directory lists "Air Carrier Statistics (Form 41 Traffic)-  U.S. Carriers" with database code `EED`.

### Step 5. Fetch the T-100 database profile, and try the DOT web-policies page

```bash
fetch t100_db.html 'https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EED&Yv0x=D'
fetch dot_webpolicies.html 'https://www.transportation.gov/web-policies'
python3 -I ../html2text_007.py t100_db.html dot_webpolicies.html
grep -n -i 'overview\|this database\|collected\|form 41\|schedule t\|14 CFR\|reported by' t100_db.txt | cut -c1-500 | head -12
grep -n -i 'public domain\|copyright\|licen\|may be\|reproduc\|freely\|permission\|public information' dot_webpolicies.txt | cut -c1-500 | head -30
sed -n 255,272p t100_db.txt
```

**Result:**
- The T-100 database profile returned HTTP 200. Its Overview and Coverage text is quoted in the reply.
- The DOT page returned **HTTP 403**. Its body says: You don't have permission to access "http://www.transportation.gov/web-policies" on this server.

### Step 6. Try the data.gov catalog's search service

The same command also queried `https://catalog.data.gov/api/3/action/package_search?q=...` three times, for "Airline On-Time Performance", "T-100 Segment" and "Air Carrier Statistics T-100". All three returned **HTTP 404**, and the small Python step that read the results stopped with `KeyError: 'result'`.

### Step 7. Web searches (search tool, standard mode)

| Query | Pages the search listed |
|---|---|
| "Bureau of Transportation Statistics data public domain copyright reuse policy" (limited to bts.gov, transportation.gov, data.gov and dot.gov) | ntl.bts.gov Public Access Plan FAQs and Managing Rights pages; data-management-plan PDFs on rosap.ntl.bts.gov; geodata.bts.gov Intercity Bus Atlas pages; data.bts.gov Local Area Transportation Characteristics; bts.gov Freight Mobility and National Transit Map pages |
| "Airline On-Time Performance" catalog.data.gov license Bureau of Transportation Statistics | catalog.data.gov records: U.S. Marketing Air Carriers On-time Performance; BTS Flight Data; Airline On-Time Performance and Causes of Flight Delays – June 2014; performance-321c9; plus the TranStats on-time pages and others |

The search tool's own summaries weren't used as evidence, because they aren't page text. None of the listed pages is about the two tables used here, except TranStats itself.

### Step 8. Fetch the candidate pages the searches named

```bash
fetch(){ curl -sS -L --max-time 60 -A "$UA" -H 'Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8' -H 'Accept-Language: en-US,en;q=0.9' -o "$1" -w "%{http_code} %{size_download} %{url_effective}\n" "$2"; }
fetch dg_marketing.html 'https://catalog.data.gov/dataset/u-s-marketing-air-carriers-on-time-performance'
fetch dg_2014.html 'https://catalog.data.gov/dataset/airline-on-time-performance-and-causes-of-flight-delays-june-2014'
fetch dot_webpolicies2.html 'https://www.transportation.gov/web-policies'
fetch transtats_ontime.html 'https://www.transtats.bts.gov/ONTIME/'
python3 -I ../html2text_007.py dg_marketing.html dg_2014.html dot_webpolicies2.html transtats_ontime.html
for f in dg_marketing.txt dg_2014.txt dot_webpolicies2.txt transtats_ontime.txt; do grep -n -i -B1 -A2 'licen\|public domain\|copyright\|publisher' $f | cut -c1-300 | head -30; done
sed -n 1,140p dg_marketing.txt | cut -c1-250
```

**Result:**

| Page | HTTP status |
|---|---|
| data.gov U.S. Marketing Air Carriers On-time Performance | 200 |
| data.gov June 2014 record | 404 |
| DOT web policies (second try) | 403 |
| TranStats ONTIME | 200 |

The data.gov record says "Published by Bureau of Transportation Statistics" and "Access Level public", and has no license field.

### Step 9. Web-reading helper for the DOT page (third try)

**Prompt sent (verbatim):**

```text
Fetch https://www.transportation.gov/web-policies (the U.S. DOT "Web Policies and Notices" page). I need VERBATIM text only, no paraphrase.

1. Does the page say anything about copyright, public domain, licensing, reuse, reproduction or permission to copy/distribute information or data on DOT websites? Quote every such sentence exactly as written (full sentences, not truncated), with the section heading it sits under. If there is none, answer exactly: NONE FOUND.
2. Does it say anything about third-party / non-government content or data being subject to copyright? Quote it exactly, or say NONE FOUND.
3. If the page fails to load (e.g. HTTP 403 or an error page), say so plainly with the status, and do not fill in from memory.

Report the final URL you actually read. Keep the report short: just the quotes with headings, or the failure.
```

**Helper's report (summary):** HTTP 403 Forbidden; no page text was retrieved, and nothing was filled in from memory.

### Step 10. File dates, a direct BTS address, and earlier results

```bash
stat -f '%z bytes | modified %Sm | born %SB | %N' -t '%Y-%m-%d %H:%M' data/raw/*
curl -sS -I -L --max-time 60 -A "$UA" 'https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_1.zip' | grep -i '^HTTP\|content-length\|content-type\|last-modified'
grep -n -i 'top\|strongest\|r = \|rank' documentation/ai_prompt_log/004_hourly_table_correlations.md | grep -v '^.*```' | sed -n 1,60p | cut -c1-220
```

**Output, file dates (verbatim; metadata only, the files weren't opened):**

```text
267887743 bytes | modified 2025-03-14 09:19 | born 2025-03-14 09:19 | data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2024_12.csv
243177378 bytes | modified 2025-05-08 07:59 | born 2025-05-08 07:59 | data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_1.csv
274710359 bytes | modified 2026-01-13 06:50 | born 2026-01-13 06:50 | data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_10.csv
258071953 bytes | modified 2026-02-10 05:16 | born 2026-02-10 05:16 | data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_11.csv
264519889 bytes | modified 2026-03-20 05:51 | born 2026-03-20 05:51 | data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_12.csv
228245475 bytes | modified 2025-05-28 07:21 | born 2025-05-28 07:21 | data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_2.csv
271623365 bytes | modified 2025-06-18 07:37 | born 2025-06-18 07:37 | data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_3.csv
264080573 bytes | modified 2025-07-09 07:33 | born 2025-07-09 07:33 | data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_4.csv
274325754 bytes | modified 2025-08-11 07:35 | born 2025-08-11 07:35 | data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_5.csv
277398709 bytes | modified 2025-09-11 07:35 | born 2025-09-11 07:35 | data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_6.csv
286174102 bytes | modified 2025-10-14 07:36 | born 2025-10-14 07:36 | data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_7.csv
272692924 bytes | modified 2025-12-12 05:35 | born 2025-12-12 05:35 | data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_8.csv
254072675 bytes | modified 2025-12-12 05:36 | born 2025-12-12 05:36 | data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_9.csv
244674667 bytes | modified 2026-05-01 07:16 | born 2026-05-01 07:16 | data/raw/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2026_1.csv
3974320 bytes | modified 2026-12-21 01:29 | born 2026-12-21 01:29 | data/raw/T_T100D_SEGMENT_US_CARRIER_ONLY_20261221_042945.zip
```

**Output, prezipped file (verbatim):**

```text
HTTP/1.1 200 OK
Content-Length: 27108664
Content-Type: application/x-zip-compressed
Last-Modified: Thu, 08 May 2025 14:59:27 GMT
X-Content-Type-Options: nosniff
```

**From record 004** (the four-decimal ranking output for the 6 p.m. design):
- For the flight-count arrival gap, scheduled arrivals had r = −0.3609 (n = 8,760), and every other predictor had |r| ≤ 0.0158.
- For any cancellation or diversion, scheduled arrivals had r = +0.2399, and the next was d2_cancellations at +0.1178.

### Step 11. Apply the prompt 7 decisions in memory and recompute

The script is `proposal_checks.py`, shown below.

```bash
python3 <scratch folder>/proposal_checks.py 2>&1 | tee <scratch folder>/proposal_checks_out.txt
```

- It reruns the prompt 6 script (`hourly_pax.py`, logged in record 006) with its printout suppressed.
- It gives the five flights their January 2025 rates. It would have stopped if any route-month were missing.
- It rebuilds `pax_gap`, then recomputes the correlations of the five kept predictors.
- It ran once without errors. pandas printed one harmless warning: rounding has no effect on date columns in a printed table.

### Step 12. The download pages' option text and sign-in check

```bash
grep -n -i 'prezip' <scratch folder>/web007/ot_dl.txt <scratch folder>/web007/t100_dl.txt | cut -c1-200 | head
sed -n 355,380p ot_dl.txt; sed -n 355,378p t100_dl.txt; grep -n -i 'login\|register\|sign in\|account' ot_dl.txt t100_dl.txt | head -5
```

**Result:**
- Both pages list "Select all fields", "Select all groups", "Prezipped File", "% Missing in table", "Merge groups into one table" and "Documentation".
- No line contains login, register, sign in or account.

### Step 13. Write the proposal, check it, and log

1. **Read the old file:** read `documentation/proposal.md`. It held only a title and an empty placeholder table from prompt 1.
2. **Wrote** the new `proposal.md`.
3. **Corrected one sentence.** 182,372 is the number of landings in 2025 hours, not a subset of the 183,780 scheduled flights.
4. **Re-checked every fetched page for license words.** Each one had 0 matches for license, copyright, public domain, terms of use or terms and conditions:

   ```bash
   for f in ot_dl ot_tableinfo ot_db t100_dl t100_tableinfo t100_db transtats_ontime dg_marketing; do printf '%-17s ' $f; grep -c -i 'licen\|copyright\|public domain\|terms of use\|terms and conditions' $f.txt; done
   ```
5. **Copied the prompt** word for word from Claude Code's session record, with the same method as record 006.
6. **Wrote** this record and row 7 of `prompt_log.md`.
7. **Checked** the logs for local folder paths and personal details.

## Code that was run (verbatim)

**`html2text_007.py`** turns a saved web page into plain text. It was run with `python3 -I` from the folder holding the pages.

```python
import sys, re, html
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(s): super().__init__(); s.out=[]; s.skip=0
    def handle_starttag(s, t, a):
        if t in ('script','style'): s.skip+=1
        if t in ('br','p','div','tr','li','h1','h2','h3','h4','td','th','table'): s.out.append('\n')
    def handle_endtag(s, t):
        if t in ('script','style'): s.skip-=1
    def handle_data(s, d):
        if not s.skip: s.out.append(d)
for f in sys.argv[1:]:
    p=P(); p.feed(open(f, encoding='utf-8', errors='replace').read())
    t=re.sub(r'[ \t\r\xa0]+',' ',''.join(p.out)); t=re.sub(r'\n\s*\n+','\n',t)
    open(f.replace('.html','.txt'),'w').write(t)
    print(f, len(t))
```

**`proposal_checks.py`**, run from the project folder:

```python
# Read only, in memory: apply the decisions made after prompt 6 and recompute the evidence for the scorecard.
import io, contextlib, pathlib, pandas as pd, numpy as np
src = pathlib.Path(__file__).with_name('hourly_pax.py').read_text()
with contextlib.redirect_stdout(io.StringIO()):
    exec(src)                                    # rebuilds las, S, H, hours, land exactly as in prompt 6 (its printout is suppressed)
print('Prompt 6 table rebuilt:', len(H), 'hours |', int(H.scheduled.sum()), 'scheduled flights | pax_gap missing in', int(H.pax_gap.isna().sum()), 'hours')

print('\n=== 1. DECISION: the 5 flights scheduled on 2024-12-31 that landed in 2025 get their routes\' January 2025 rates ===')
five = las[(las.fdate == '2024-12-31') & (las.sched_arr < '2025-01-01') & las.lands & las.act_h.isin(hours)].copy()
five['key'] = list(zip(five.DOT_ID_Reporting_Airline.astype(int), five.OriginAirportID.astype(int), [2025] * len(five), [1] * len(five)))
five['key_found'] = five.key.isin(S.index)
five['jan_rate'] = five.key.map(lambda k: S.pax_per_flight.get(k, np.nan))
print(five[['FlightDate', 'Reporting_Airline', 'Flight_Number_Reporting_Airline', 'Origin', 'sched_arr', 'act_arr', 'key', 'key_found', 'jan_rate']].round(2).to_string(index=False))
if not five.key_found.all(): raise SystemExit('STOP: a January 2025 route-month is missing')
las.loc[five.index, 'est_pax'] = five.jan_rate
land = las[las.lands]; la = land[land.act_h.isin(hours)]
lp = la.groupby('act_h').est_pax.sum().reindex(hours, fill_value=0)
miss = la.groupby('act_h').est_pax.apply(lambda s: int(s.isna().sum())).reindex(hours, fill_value=0)
H['est_landed_pax'] = lp.where(miss == 0); H['pax_gap'] = H.est_landed_pax - H.est_sched_pax
print('Landings in 2025 hours still without an estimate:', int(miss.sum()), '| pax_gap missing in', int(H.pax_gap.isna().sum()), 'hours')
print(H.loc[['2025-01-01 00:00', '2025-01-01 01:00'], ['scheduled', 'est_sched_pax', 'est_landed_pax', 'pax_gap']].round(2).to_string())

print('\n=== 2. KEPT PREDICTORS vs TARGETS (avg_depdelay_departed and avg_arrdelay_landed_prev60 left out) ===')
KEEP = ['scheduled', 'est_sched_pax', 'departed', 'overdue', 'holiday']; T = ['pax_gap', 'any_cxl_div']
C = H[KEEP + T].corr(); N = H[KEEP + T].notna().astype(int); N = N.T @ N
for t in T:
    r = C.loc[KEEP, t]; o = r.abs().sort_values(ascending=False).index
    print(t, '|', ', '.join(f'{v} {r[v]:+.4f} (n={N.loc[v, t]})' for v in o))
print('pax_gap vs any_cxl_div:', f'{C.loc["pax_gap", "any_cxl_div"]:+.4f}', '(n=%d)' % N.loc['pax_gap', 'any_cxl_div'])
print('\nKept predictors with each other (4 dp):'); print(C.loc[KEEP, KEEP].round(4).to_string())

print('\n=== 3. TARGET SUMMARIES ===')
print(f'pax_gap: n={H.pax_gap.notna().sum()}, mean={H.pax_gap.mean():.2f}, sd={H.pax_gap.std():.2f}, min={H.pax_gap.min():.2f}, max={H.pax_gap.max():.2f}')
print(f'any_cxl_div: 1 in {int(H.any_cxl_div.sum())} of {len(H)} hours ({H.any_cxl_div.mean():.4f})')
print(f'holiday: 1 in {int(H.holiday.sum())} of {len(H)} hours | hours with no scheduled arrival: {int((H.scheduled == 0).sum())}')
print(f'est_sched_pax summed over the hours: {H.est_sched_pax.sum():,.1f} (unchanged by decision 1: the 5 flights are scheduled in 2024)')
```

## Output of `proposal_checks.py` (verbatim)

```text
<scratch folder>/proposal_checks.py:13: UserWarning: obj.round has no effect with datetime, timedelta, or period dtypes. Use obj.dt.round(...) instead.
  print(five[['FlightDate', 'Reporting_Airline', 'Flight_Number_Reporting_Airline', 'Origin', 'sched_arr', 'act_arr', 'key', 'key_found', 'jan_rate']].round(2).to_string(index=False))
Prompt 6 table rebuilt: 8760 hours | 183780 scheduled flights | pax_gap missing in 2 hours

=== 1. DECISION: the 5 flights scheduled on 2024-12-31 that landed in 2025 get their routes' January 2025 rates ===
FlightDate Reporting_Airline  Flight_Number_Reporting_Airline Origin           sched_arr             act_arr                     key  key_found  jan_rate
2024-12-31                AA                             1004    PHL 2024-12-31 21:43:00 2025-01-01 00:12:00 (19805, 14100, 2025, 1)       True    148.12
2024-12-31                F9                             3645    AUS 2024-12-31 23:41:00 2025-01-01 00:32:00 (20436, 10423, 2025, 1)       True    112.26
2024-12-31                F9                             4967    DEN 2024-12-31 23:39:00 2025-01-01 00:17:00 (20436, 11292, 2025, 1)       True    148.36
2024-12-31                HA                               18    HNL 2024-12-31 23:25:00 2025-01-01 01:04:00 (19690, 12173, 2025, 1)       True    238.83
2024-12-31                NK                              330    ORD 2024-12-31 23:59:00 2025-01-01 00:10:00 (20416, 13930, 2025, 1)       True    151.77
Landings in 2025 hours still without an estimate: 0 | pax_gap missing in 0 hours
                     scheduled  est_sched_pax  est_landed_pax  pax_gap
2025-01-01 00:00:00          1         132.34          560.51   428.17
2025-01-01 01:00:00          0           0.00          238.83   238.83

=== 2. KEPT PREDICTORS vs TARGETS (avg_depdelay_departed and avg_arrdelay_landed_prev60 left out) ===
pax_gap | est_sched_pax -0.3679 (n=8760), scheduled -0.3618 (n=8760), departed -0.3343 (n=8760), overdue -0.2905 (n=8760), holiday +0.0081 (n=8760)
any_cxl_div | overdue +0.3533 (n=8760), scheduled +0.2399 (n=8760), est_sched_pax +0.2389 (n=8760), departed +0.1662 (n=8760), holiday +0.0089 (n=8760)
pax_gap vs any_cxl_div: -0.1639 (n=8760)

Kept predictors with each other (4 dp):
               scheduled  est_sched_pax  departed  overdue  holiday
scheduled         1.0000         0.9962    0.9151   0.4573  -0.0090
est_sched_pax     0.9962         1.0000    0.9210   0.4662  -0.0094
departed          0.9151         0.9210    1.0000   0.2836  -0.0142
overdue           0.4573         0.4662    0.2836   1.0000   0.0170
holiday          -0.0090        -0.0094   -0.0142   0.0170   1.0000

=== 3. TARGET SUMMARIES ===
pax_gap: n=8760, mean=-21.48, sd=602.51, min=-5211.34, max=4289.34
any_cxl_div: 1 in 1113 of 8760 hours (0.1271)
holiday: 1 in 264 of 8760 hours | hours with no scheduled arrival: 1508
est_sched_pax summed over the hours: 24,460,458.3 (unchanged by decision 1: the 5 flights are scheduled in 2024)
```

## Files created or changed

- **Replaced:** `documentation/proposal.md`. The old version held only a title and an empty placeholder table.
- **Created:** `documentation/ai_prompt_log/007_data_source_scorecard.md` (this record).
- **Changed:** `documentation/prompt_log.md` (row 7).
- **Nothing in `data/`, `output/` or `scripts/`.** The three decisions were applied only in memory, to compute evidence.
- **Temporary files** in the assistant's scratch folder, outside the project: the `web007/` folder of fetched pages, `html2text_007.py`, `proposal_checks.py`, `proposal_checks_out.txt`, `prompt_007.txt` and `reply_007.md`.

## Assumptions and deviations

- **Two placeholders were not filled:** "[PASTE THE SCORECARD TABLE FROM THE INSTRUCTIONS]" and "[PASTE YOUR FINAL STATEMENTS]".
  - The proposal uses the prompt 2 statements word for word, marked "To replace".
  - It states the test applied under each criterion, marked "To check". The tests and the |r| ≥ 0.30 correlation line are the assistant's, not the course's.
- **"Covering both sources"** was read as one score per criterion, with evidence for each source given separately.
- **One edit to the verbatim output:** in pandas' warning line, the scratch folder's full path was replaced with `<scratch folder>`, to keep local paths out of the log.
- **License** was scored a concern under the prompt's own rule: none of the pages read states a license. The DOT Web Policies page could not be read (HTTP 403 on three tries), so what it says is unknown.
- **No page from the web searches** was used as license evidence unless the assistant read it. The search tool's summaries were not used.
- **Provenance:** the on-time CSV dates were read as BTS packaging dates, not download dates. This rests on the January 2025 match with the prezipped file's Last-Modified date.
- **The 6 p.m. comparison** under criterion 11 uses record 004's existing output; nothing was rerun for it.
- **The prompt 7 decisions were not written to any data file.** CLAUDE.md requires data changes to happen in a numbered script, and the prompt allowed only `proposal.md` and the logs.
- **The recommendation** follows from the scores (no fail; every concern resolvable without a different source). The decision line is left blank for the analyst.

## Reply (verbatim; links adjusted to work from this folder)

Written for: the course reader (instructor or grader) of `proposal.md`. This message itself is for you.

I saved [proposal.md](../proposal.md). Apart from the two log entries, nothing else in the project changed. Your three decisions were applied in memory only, to recompute the evidence.

**Two placeholders in your prompt weren't filled in.** The proposal flags both at the top of the section they affect:
- **[PASTE YOUR FINAL STATEMENTS]:** I used your prompt 2 statements word for word and marked them "To replace".
  - They still describe flight counts and a 6 p.m. prediction for the next day, while prompt 6 moved to passengers and a two-hour decision time.
  - A table under the statements lists each difference.
- **[PASTE THE SCORECARD TABLE FROM THE INSTRUCTIONS]:** without the course's definitions, I wrote the test I applied under each criterion and marked the section "To check". The correlation cut-off (|r| ≥ 0.30) is my choice.

### Scorecard

| # | Criterion | Score | Main evidence |
|---:|---|---|---|
| 1 | Access | Pass | Free from TranStats with no sign-in. Each on-time month also has a fixed prezipped address; January 2025 answered HTTP 200 with 27,108,664 bytes. |
| 2 | License | **Concern** | None of the pages I could read states a license (see below). |
| 3 | Relevance | **Concern** | Both targets and all kept predictors can be built. But the 15 on-time carriers carry only 24,311,582 of the 24,762,353 class F passengers into LAS (98.18%), and the statements don't match the prompt 6 design. |
| 4 | Granularity | **Concern** | T-100 is monthly per route, so every flight on a route in a month gets the same passenger estimate. |
| 5 | Size | Pass | 8,760 hours from 183,788 flights. The yes/no target is 1 in 1,113 hours (12.7%). |
| 6 | Variable mix | Pass | A numeric and a yes/no target. Predictors: 4 numeric, 1 yes/no and 3 calendar categories. |
| 7 | Correlation | Pass | The best \|r\| is 0.3679 with `pax_gap` and 0.3533 with `any_cxl_div`, over 8,760 hours each. `scheduled` and `est_sched_pax` correlate 0.9962 with each other. |
| 8 | Documentation | Pass | Both tables have field descriptions, lookup tables and term definitions. 6 gaps are listed for the codebook. |
| 9 | Provenance | **Concern** | BTS states who collects both tables. But your provenance record is empty, and the T-100 download date conflicts with the file. |
| 10 | Privacy and ethics | Pass | No field describes a person; `Tail_Number` identifies aircraft. |
| 11 | Room to grow into prescriptive | **Concern** | Wages, wait time, shuttle share and trip time are absent. The statement says "tomorrow", but the predictors are known only two hours ahead. |

The proposal gives each concern's resolution under its criterion.

**Recommendation: go.** There are 0 fails, and each of the 5 concerns can be resolved without a different data source. It would become no-go if the license terms, once found, forbid this use. I left the decision line in the proposal blank for you.

### Verify: license

**No page I read states a license, so License is scored a concern.** None of these pages contains "license", "copyright", "public domain" or "terms of use":
- **On-time:** the [download page](https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr), [table profile](https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr&V0s1_b0yB=D) and [database profile](https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD&DB_URL=).
- **T-100:** the [download page](https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45), [table profile](https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45&V0s1_b0yB=D) and [database profile](https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EED&Yv0x=D).
- **Other pages:** the [TranStats on-time page](https://www.transtats.bts.gov/ONTIME/), and the data.gov record for a related BTS product, [U.S. Marketing Air Carriers On-time Performance](https://catalog.data.gov/dataset/u-s-marketing-air-carriers-on-time-performance). The data.gov record shows "Access Level public" and no license field.

**One page I couldn't read.** Every TranStats page's footer links to DOT's [Web Policies and Notices](https://www.transportation.gov/web-policies), but that page refused automated access (HTTP 403) all three times I tried.

**To resolve it:** open that page in a browser, or ask the contact the source pages list ("TranStats Customer Support", "Email: answers@dot.gov"). Then quote the answer in `data_provenance.md`.

### Verify: provenance

**On-time**, https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD&DB_URL= :
> "This database contains scheduled and actual departure and arrival times reported by certified U.S. air carriers that account for at least half of one percent of domestic scheduled passenger revenues."
> "The data is collected by the Office of Airline Information, Bureau of Transportation Statistics (BTS)."

**T-100**, https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EED&Yv0x=D :
> "Certificated U.S. air carriers report monthly air carrier traffic information using Form T-100. The data is collected by the Office of Airline Information, Bureau of Transportation Statistics."

**T-100 table**, https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45&V0s1_b0yB=D :
> "This table contains domestic non-stop segment data reported by U.S. air carriers, including carrier, origin, destination, aircraft type and service class for transported passengers, freight and mail, available capacity, scheduled departures, departures performed, aircraft hours, and load factor when both origin and destination airports are located within the boundaries of the United States and its territories."

**A date conflict to settle:**
- Your prompt 5 says all files were downloaded on 17 December 2026.
- But the T-100 file is named `..._20261221_042945.zip`, and it was created on this computer on 21 December 2026 at 01:29.
- The on-time CSVs carry BTS's own packaging dates (14 March 2025 to 1 May 2026), so they can't show when you downloaded them.

### Your decisions, applied in memory

**All five January 2025 route-months exist,** so no stop was needed:

| Flight | From | Landed | January 2025 rate |
|---|---|---|---:|
| AA 1004 | PHL | 1 Jan 00:12 | 148.12 |
| F9 3645 | AUS | 1 Jan 00:32 | 112.26 |
| F9 4967 | DEN | 1 Jan 00:17 | 148.36 |
| HA 18 | HNL | 1 Jan 01:04 | 238.83 |
| NK 330 | ORD | 1 Jan 00:10 | 151.77 |

**`pax_gap` is now defined in all 8,760 hours** (it was 8,758):
- 1 January 00:00 is 428.17;
- 1 January 01:00 is 238.83.

**The kept predictors' correlations with `pax_gap` moved only at the fourth decimal:**
- `scheduled`: −0.3617 to −0.3618;
- `departed`: −0.3342 to −0.3343;
- `holiday`: 0.0073 to 0.0081;
- `est_sched_pax` (−0.3679) and `overdue` (−0.2905) are unchanged.

`any_cxl_div` doesn't use passengers, so its correlations are the same as in prompt 6.

**Nothing was saved.** The five rates and the two dropped predictors will need to go into a numbered script in `scripts/` when you build the processed data.

### Logged

- [prompt_log.md](../prompt_log.md), row 7.
- [007_data_source_scorecard.md](007_data_source_scorecard.md), the full record.

Sources:
- [BTS on-time database profile](https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD&DB_URL=)
- [BTS T-100 database profile](https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EED&Yv0x=D)
- [BTS T-100 table profile](https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45&V0s1_b0yB=D)
- [data.gov: U.S. Marketing Air Carriers On-time Performance](https://catalog.data.gov/dataset/u-s-marketing-air-carriers-on-time-performance)
- [DOT Web Policies and Notices](https://www.transportation.gov/web-policies) (not readable: HTTP 403)
