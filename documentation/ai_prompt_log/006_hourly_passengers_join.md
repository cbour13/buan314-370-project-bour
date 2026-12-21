# 006: Passenger estimates joined to the LAS flights, and the hourly table with a two-hour decision time

| | |
|---|---|
| Date | 2026-12-21 |
| Assistant | Claude Code (VS Code extension), model Claude Opus 5.5 (`claude-opus-5-5`) |
| Summary row | [prompt_log.md, row 6](../prompt_log.md) |

## Prompt (verbatim)

```text
Context: I approve the join plan from prompt 5, with two conditions. First, sum T-100 class F rows by AIRLINE_ID, ORIGIN_AIRPORT_ID, YEAR and MONTH for DEST_AIRPORT_ID = 12889 before linking, so the relationship is many-to-one. Second, the Frontier flight from SFO dated 31 December 2024 gets Frontier's January 2025 SFO–LAS passengers per flight; if that route-month does not exist, stop and tell me. Each flight's estimated passengers = its route-month's PASSENGERS ÷ DEPARTURES_PERFORMED. My moment of prediction is now two hours before the start of each target hour (19:00 for the 21:00 hour). Keep the earlier rules for scheduled arrival, actual arrival, and cancelled and diverted flights.

Ask: In memory only, rebuild the hourly table for all 8,760 hours of 2025. For each flight, scheduled departure in LAS clock time = scheduled arrival − CRSElapsedTime minutes, and actual departure = that + DepDelay. Numeric target: estimated passengers landing in the hour minus estimated passengers scheduled to land in it. Yes/no target: any arrival scheduled in the hour was cancelled or diverted (1 = yes). Predictors, all as known at the decision time: scheduled arrivals; estimated scheduled passengers; number of the hour's scheduled flights already departed; their average DepDelay; number overdue (scheduled to have departed but not yet departed, including flights later cancelled); average ArrDelay of flights that landed at LAS in the 60 minutes before the decision time; the holiday flag. Show the correlation matrix rounded to two decimals, the five variables most correlated with each target with the hours used, and the average of each target by hour of day, day of week and month.

Constraints: Read only: join and build in memory, save no data. Use nothing that happens after the decision time in any predictor. Where a predictor is undefined (for example, no flights departed yet), report how many hours that affects and do not fill it in. Report any flight with a missing or negative CRSElapsedTime and how you handled it. No causal wording. Log this prompt as CLAUDE.md requires.

Verify: Show that the joined table has 183,788 rows and that estimated scheduled passengers for 2025 sum close to the 24,311,582 T-100 passengers, explaining any difference. For three target hours of my choosing later, be ready to list each flight counted as departed or overdue with its times; for now show this for 21:00 on Friday 11 July 2025. For the strongest correlate of each target, show group averages so I can see it is not driven by a few extreme hours.
```

## What the assistant did

1. **Wrote and ran the main script** (`hourly_pax.py`) in the assistant's temporary scratch folder, outside the project. It ran from the project folder once, took 21 seconds and raised no errors.

   ```bash
   python3 <scratch folder>/hourly_pax.py 2>&1 | tee <scratch folder>/hourly_pax_out.txt
   ```

   Its sections, in order:
   - **Flights.** Read the LAS-bound rows (Dest = LAS) from all 14 on-time files, reading only the 18 columns needed.
   - **Times.** Built each flight's times in LAS clock time:
     - scheduled arrival, actual arrival and landing status, by the prompt 4 rules;
     - scheduled departure = scheduled arrival − CRSElapsedTime;
     - actual departure = scheduled departure + DepDelay;
     - the decision time T = start of the scheduled-arrival hour − 2 hours;
     - the departed and overdue flags at T.
   - **A.** Counted missing, zero and negative CRSElapsedTime values.
   - **B. The join.**
     - Read the T-100 zip in memory and summed class F rows into 12889 by AIRLINE_ID, ORIGIN_AIRPORT_ID, YEAR and MONTH.
     - Checked that the Frontier flight's January 2025 route-month exists. The script would have stopped if it didn't.
     - Joined the 183,788 flights with pandas' many-to-one check.
   - **C.** Checked DepDelay for missing values, cancelled flights that have a DepDelay, and flights spanning a clock change.
   - **D.** Built the 8,760-hour table and counted undefined values.
   - **E.** Built the correlation matrix and the hours used per pair.
   - **F.** Ranked the top correlates of each target.
   - **G.** Averaged each target by hour of day, day of week and month.
   - **H.** Grouped the hours by the strongest correlate of each target.
   - **I.** Reconciled estimated passengers with the T-100 total.
   - **J.** Listed the flights for Friday 11 July 2025, 21:00, with the `explain(hour)` function.
2. **Checked the scratch folder, the log folder and the last rows of `prompt_log.md`.** Then read the structure of record 005 and the prompt 5 reply, to match their format.

   ```bash
   ls -la <scratch folder>; ls documentation/ai_prompt_log; tail -n 3 documentation/prompt_log.md | cut -c1-600
   grep -n '^#\|^\*\*\|^- ' documentation/ai_prompt_log/005_t100_link_check.md | head -80; wc -l documentation/ai_prompt_log/005_t100_link_check.md; sed -n 1,40p documentation/ai_prompt_log/005_t100_link_check.md | cut -c1-300
   ```
3. **Checked how the prompt 4 reply described the clock changes,** to keep the same 8,760 clock hours.

   ```bash
   grep -n -i 'clock\|DST\|daylight\|03-09\|11-02' <scratch folder>/reply_004.md | cut -c1-400
   ```
4. **Ran a read-only follow-up** (`hourly_pax_dst.py`). For the 7 flights in the air during a 2025 clock change, it checked whether moving their LAS-clock departure by the one-hour error changes their departed or overdue status. It changes none.

   ```bash
   python3 <scratch folder>/hourly_pax_dst.py 2>&1 | tee <scratch folder>/hourly_pax_dst_out.txt
   ```
5. **Copied the prompt word for word,** and listed the steps already taken, from Claude Code's own session record. The session had been summarized to save space, so this was the only exact copy. Both scripts are shown below.
6. **Wrote the reply,** this record and row 6 of `prompt_log.md`. Then searched the logs for local folder paths and personal details.

No web pages or web-lookup helpers were used for this prompt. The OPM holiday dates and the BTS lookups come from earlier prompts.

## Code that was run (verbatim)

**Main script** (`hourly_pax.py`), run from the project folder:

```python
import pandas as pd, numpy as np, glob, re, time
pd.set_option('display.width', 230); pd.set_option('display.max_columns', 40); pd.set_option('display.max_rows', 300)
t0 = time.time(); LAS = 12889
def ym(p):
    m = re.search(r'_(\d{4})_(\d{1,2})\.csv$', p); return int(m.group(1)), int(m.group(2))
files = sorted(glob.glob('data/raw/On_Time_Reporting*.csv'), key=ym)
COLS = ['FlightDate','Year','Month','Reporting_Airline','DOT_ID_Reporting_Airline','Flight_Number_Reporting_Airline','Origin',
        'OriginAirportID','Dest','CRSDepTime','CRSArrTime','CRSElapsedTime','DepDelay','ArrDelay',
        'Cancelled','Diverted','DivReachedDest','DivArrDelay']
las = pd.concat([d[d.Dest == 'LAS'] for d in (pd.read_csv(f, usecols=COLS, low_memory=False) for f in files)], ignore_index=True)
las['fid'] = np.arange(len(las))
to_min = lambda h: (h // 100) * 60 + h % 100
las['fdate'] = pd.to_datetime(las.FlightDate)
# earlier rules: scheduled and actual arrival (LAS clock)
las['sched_arr'] = las.fdate + pd.to_timedelta(to_min(las.CRSArrTime) + 1440 * (las.CRSArrTime < las.CRSDepTime), unit='m')
normal = (las.Cancelled == 0) & (las.Diverted == 0); div_ok = (las.Diverted == 1) & (las.DivReachedDest == 1)
las['lands'] = normal | div_ok
las['act_arr'] = las.sched_arr + pd.to_timedelta(las.ArrDelay.where(normal, las.DivArrDelay.where(div_ok)), unit='m')
# new: departures in LAS clock time
las['sched_dep'] = las.sched_arr - pd.to_timedelta(las.CRSElapsedTime, unit='m')
las['act_dep'] = las.sched_dep + pd.to_timedelta(las.DepDelay, unit='m')
las['sched_h'] = las.sched_arr.dt.floor('h'); las['act_h'] = las.act_arr.dt.floor('h')
las['T'] = las.sched_h - pd.Timedelta(hours=2)                      # decision time for the flight's scheduled hour
las['departed'] = las.act_dep < las['T']                             # departed before the decision time (NaT -> False)
las['overdue'] = (las.sched_dep < las['T']) & ~las.departed          # due before the decision time, not departed by then
las['dd_departed'] = las.DepDelay.where(las.departed)
las['cxl_div'] = ((las.Cancelled == 1) | (las.Diverted == 1)).astype(int)
print(f'LAS-bound rows from {len(files)} files: {len(las):,} ({time.time()-t0:.0f}s)')

print('\n=== A. CRSElapsedTime CHECK (all LAS-bound rows) ===')
bad = las.CRSElapsedTime.isna() | (las.CRSElapsedTime <= 0)
print(f'missing: {las.CRSElapsedTime.isna().sum()} | negative: {(las.CRSElapsedTime < 0).sum()} | zero: {(las.CRSElapsedTime == 0).sum()}')
print(las.loc[bad, ['FlightDate','Reporting_Airline','Flight_Number_Reporting_Airline','Origin','CRSDepTime','CRSArrTime','CRSElapsedTime','sched_arr']].to_string(index=False))

print('\n=== B. T-100 SUM AND JOIN ===')
t = pd.read_csv('data/raw/T_T100D_SEGMENT_US_CARRIER_ONLY_20261221_042945.zip', compression='zip', low_memory=False)
KT = ['AIRLINE_ID', 'ORIGIN_AIRPORT_ID', 'YEAR', 'MONTH']
S = t[(t.DEST_AIRPORT_ID == LAS) & (t.CLASS == 'F')].groupby(KT)[['PASSENGERS', 'DEPARTURES_PERFORMED']].sum()
S['pax_per_flight'] = S.PASSENGERS / S.DEPARTURES_PERFORMED
print(f'Summed route-months: {len(S):,} | key unique: {S.index.is_unique} | zero departures performed: {(S.DEPARTURES_PERFORMED == 0).sum()}')
J = las[(las.fdate.dt.year == 2025) | ((las.fdate == '2024-12-31') & (las.sched_arr.dt.year == 2025))].copy()
f9 = J.fdate == '2024-12-31'
print('Flight dated 2024-12-31:'); print(J.loc[f9, ['FlightDate','Reporting_Airline','Flight_Number_Reporting_Airline','Origin','OriginAirportID','DOT_ID_Reporting_Airline','sched_arr','act_arr']].to_string(index=False))
f9key = (int(J.loc[f9, 'DOT_ID_Reporting_Airline'].iloc[0]), int(J.loc[f9, 'OriginAirportID'].iloc[0]), 2025, 1)
if f9key not in S.index:
    raise SystemExit(f'STOP: route-month {f9key} not found in T-100')
print('Its link: January 2025 route-month', f9key, S.loc[f9key].round(2).to_dict())
J['link_year'] = J.Year.where(~f9, 2025); J['link_month'] = J.Month.where(~f9, 1)
n0 = len(J)
J = J.merge(S.reset_index(), how='left', left_on=['DOT_ID_Reporting_Airline', 'OriginAirportID', 'link_year', 'link_month'],
            right_on=KT, validate='many_to_one')
print(f'Flights before join: {n0:,} | joined rows: {len(J):,} | rows without a passenger estimate: {J.pax_per_flight.isna().sum()}')
las['est_pax'] = las.fid.map(J.set_index('fid').pax_per_flight)      # NaN for flights outside the joined set

print('\n=== C. DEPARTURE DATA CHECKS (joined flights) ===')
print(f'DepDelay missing: {J.DepDelay.isna().sum():,} (cancelled: {(J.DepDelay.isna() & (J.Cancelled == 1)).sum():,}, not cancelled: {(J.DepDelay.isna() & (J.Cancelled == 0)).sum()})')
print(f'Cancelled flights WITH a DepDelay (count as departed at scheduled departure + DepDelay): {((J.Cancelled == 1) & J.DepDelay.notna()).sum()}')
dst = ((las.sched_dep < '2025-03-09 02:00') & (las.sched_arr >= '2025-03-09 03:00')) | \
      ((las.sched_dep < '2025-11-02 02:00') & (las.sched_arr > '2025-11-02 01:00'))
print(f'Flights whose scheduled flight spans a 2025 clock change (LAS-clock departure may be off by 1 hour): {dst.sum()}')

print('\n=== D. HOURLY TABLE ===')
hours = pd.date_range('2025-01-01 00:00', '2025-12-31 23:00', freq='h')
HOL = pd.to_datetime(['2025-01-01','2025-01-20','2025-02-17','2025-05-26','2025-06-19','2025-07-04',
                      '2025-09-01','2025-10-13','2025-11-11','2025-11-27','2025-12-25'])
sch = las[las.sched_h.isin(hours)]
print(f'Flights scheduled in 2025 hours: {len(sch):,} | of these without a passenger estimate: {sch.est_pax.isna().sum()}')
g = sch.groupby('sched_h')
H = pd.DataFrame(index=hours)
H['scheduled'] = g.size().reindex(hours, fill_value=0)
H['est_sched_pax'] = g.est_pax.sum().reindex(hours, fill_value=0)
H['departed'] = g.departed.sum().reindex(hours, fill_value=0)
H['avg_depdelay_departed'] = g.dd_departed.mean().reindex(hours)
H['overdue'] = g.overdue.sum().reindex(hours, fill_value=0)
land = las[las.lands]
lw = land.groupby('act_h').agg(n_landed=('fid', 'size'), n_arrdelay=('ArrDelay', 'count'), avg_arrdelay=('ArrDelay', 'mean'))
prev = hours - pd.Timedelta(hours=3)                                   # the 60 minutes before the decision time
H['landed_prev60'] = lw.n_landed.reindex(prev).fillna(0).astype(int).to_numpy()
H['avg_arrdelay_landed_prev60'] = lw.avg_arrdelay.reindex(prev).to_numpy()
H['holiday'] = H.index.normalize().isin(HOL).astype(int)
la = land[land.act_h.isin(hours)]
lp = la.groupby('act_h').est_pax.sum().reindex(hours, fill_value=0)
lp_missing = la.groupby('act_h').est_pax.apply(lambda s: int(s.isna().sum())).reindex(hours, fill_value=0)
H['est_landed_pax'] = lp.where(lp_missing == 0)
H['pax_gap'] = H.est_landed_pax - H.est_sched_pax
H['any_cxl_div'] = (g.cxl_div.sum().reindex(hours, fill_value=0) > 0).astype(int)
print('Landings in 2025 hours without a passenger estimate:', int(lp_missing.sum()), '| hours affected:', list(H.index[lp_missing > 0].strftime('%Y-%m-%d %H:%M')))
print(la[la.est_pax.isna()][['FlightDate','Reporting_Airline','Flight_Number_Reporting_Airline','Origin','sched_arr','act_arr']].to_string(index=False))
PRED = ['scheduled', 'est_sched_pax', 'departed', 'avg_depdelay_departed', 'overdue', 'avg_arrdelay_landed_prev60', 'holiday']
NUM = PRED + ['pax_gap', 'any_cxl_div']
print('Undefined (missing) hours per variable:', H[NUM].isna().sum().to_dict())
print(f'  avg_depdelay_departed missing: {H.avg_depdelay_departed.isna().sum()} hours, of which no scheduled arrival: {(H.avg_depdelay_departed.isna() & (H.scheduled == 0)).sum()}, scheduled but none departed: {(H.avg_depdelay_departed.isna() & (H.scheduled > 0)).sum()}')
print(f'  avg_arrdelay_landed_prev60 missing: {H.avg_arrdelay_landed_prev60.isna().sum()} hours, of which no landing at all: {(H.avg_arrdelay_landed_prev60.isna() & (H.landed_prev60 == 0)).sum()}, only diverted landings: {(H.avg_arrdelay_landed_prev60.isna() & (H.landed_prev60 > 0)).sum()}')
print(H[NUM + ['landed_prev60', 'est_landed_pax']].describe().T.round(2).to_string())

print('\n=== E. CORRELATION MATRIX (Pearson, pairwise complete hours) ===')
M = H[NUM].notna().astype(int); N = M.T @ M; C = H[NUM].corr()
print(C.round(2).to_string()); print('\nHours used per pair:'); print(N.to_string())

print('\n=== F. TOP FIVE CORRELATES OF EACH TARGET ===')
best = {}
for tg in ['pax_gap', 'any_cxl_div']:
    r = C.loc[PRED, tg]; o = r.abs().sort_values(ascending=False).index; best[tg] = o[0]
    print(tg); print(pd.DataFrame({'r': r[o].round(2), 'r_4dp': r[o].round(4), 'hours_used': N.loc[o, tg]}).to_string(), '\n')
print('pax_gap vs any_cxl_div: r =', round(C.loc['pax_gap', 'any_cxl_div'], 2), '| hours', N.loc['pax_gap', 'any_cxl_div'])

print('\n=== G. TARGET AVERAGES BY GROUP ===')
H['hour_of_day'] = H.index.hour; H['dow_num'] = H.index.dayofweek; H['day_of_week'] = H.index.day_name(); H['month'] = H.index.month
for k in [['hour_of_day'], ['dow_num', 'day_of_week'], ['month']]:
    tb = H.groupby(k).agg(hours=('any_cxl_div', 'size'), hours_pax_gap=('pax_gap', 'count'), avg_pax_gap=('pax_gap', 'mean'),
                          hours_any=('any_cxl_div', 'sum'), share_any=('any_cxl_div', 'mean'))
    print(tb.round(3).to_string(), '\n')

print('=== H. GROUP AVERAGES FOR THE STRONGEST CORRELATE OF EACH TARGET ===')
for tg, b in best.items():
    ok = H[b].notna() & H[tg].notna(); x = H.loc[ok, b]
    grp = x if x.nunique() <= 12 else pd.qcut(x, 10, duplicates='drop')
    agg = dict(hours=(tg, 'size'), **{f'avg_{b}': (b, 'mean')}, **{f'avg_{tg}': (tg, 'mean')}, **{f'median_{tg}': (tg, 'median')})
    if tg == 'any_cxl_div': agg['hours_yes'] = (tg, 'sum')
    else: agg.update(min_=(tg, 'min'), max_=(tg, 'max'))
    print(f'{tg} by {"value" if x.nunique() <= 12 else "decile"} of {b} (r = {C.loc[b, tg]:.2f}, hours = {int(ok.sum())})')
    print(H[ok].groupby(grp, observed=True).agg(**agg).round(2).to_string(), '\n')

print('=== I. VERIFY: PASSENGER RECONCILIATION ===')
IDS15 = {20363, 19805, 19930, 20409, 19790, 20436, 20368, 19690, 20398, 20416, 20397, 20304, 19977, 19393, 20452}
A = S.loc[S.index.get_level_values('AIRLINE_ID').isin(IDS15), 'PASSENGERS'].sum()
J25 = J[J.fdate.dt.year == 2025]
k = J25.groupby(KT).agg(n=('fid', 'size'), n_cxl=('Cancelled', 'sum'), est=('pax_per_flight', 'sum')).join(S)
B = S.loc[S.index.get_level_values('AIRLINE_ID').isin(IDS15) & ~S.index.isin(k.index), 'PASSENGERS'].sum()
cxl_part = (k.pax_per_flight * k.n_cxl).sum()
rest_part = (k.pax_per_flight * (k.n - k.n_cxl - k.DEPARTURES_PERFORMED)).sum()
D = k.est.sum(); E = J.loc[J.fdate.dt.year == 2024, 'pax_per_flight'].sum()
G = J.loc[~J.sched_h.isin(hours), 'pax_per_flight'].sum()
rows = [('T-100 class F passengers into LAS, 15 on-time carriers', A),
        ('- route-months with no on-time flight dated 2025', -B),
        ('+ estimates for cancelled flights (they count as scheduled)', cxl_part),
        ('+/- other differences between non-cancelled on-time flights and departures performed', rest_part),
        ('= estimated passengers, 183,787 flights dated 2025', D),
        ('+ Frontier SFO flight dated 2024-12-31 (January 2025 rate)', E),
        ('= joined table, 183,788 flights', D + E),
        ('- flights scheduled to land in 2026 (outside the 8,760 hours)', -G),
        ('= estimated scheduled passengers in the hourly table', D + E - G)]
for lab, v in rows: print(f'{lab:<90} {v:>16,.1f}')
print(f'Check: hourly table column sums to {H.est_sched_pax.sum():,.1f}; ratio to T-100 = {H.est_sched_pax.sum() / A:.4f}')
print(f'Matched route-months: {len(k):,} | on-time flights dated 2025 {int(k.n.sum()):,} (cancelled {int(k.n_cxl.sum()):,}) | T-100 departures performed on them {k.DEPARTURES_PERFORMED.sum():,.0f}')

print('\n=== J. FLIGHT LIST FOR ONE TARGET HOUR ===')
def explain(hour):
    H0 = pd.Timestamp(hour); T = H0 - pd.Timedelta(hours=2)
    f = las[las.sched_h == H0].copy()
    f['status_at_decision'] = np.select([f.departed, f.overdue], ['departed', 'overdue'], 'not yet due')
    for c in ['sched_dep', 'act_dep', 'sched_arr', 'act_arr']: f[c] = f[c].dt.strftime('%m-%d %H:%M')
    print(f'Target hour {H0:%A %d %B %Y %H:%M}; decision time {T:%H:%M}')
    print(f.sort_values(['status_at_decision', 'sched_dep'])[['Reporting_Airline', 'Flight_Number_Reporting_Airline', 'Origin', 'sched_dep', 'DepDelay',
          'act_dep', 'sched_arr', 'ArrDelay', 'act_arr', 'Cancelled', 'Diverted', 'est_pax', 'status_at_decision']].round(1).to_string(index=False))
    print(H.loc[H0, NUM + ['landed_prev60', 'est_landed_pax']].to_string())
    w = land[land.act_h == H0 - pd.Timedelta(hours=3)]
    print(f'Landed {H0 - pd.Timedelta(hours=3):%H:%M}-{T:%H:%M} (before {T:%H:%M}): {len(w)} flights, {w.ArrDelay.notna().sum()} with ArrDelay, mean ArrDelay {w.ArrDelay.mean():.2f}')
explain('2025-07-11 21:00')
print(f'\ndone in {time.time()-t0:.0f}s')
```

**Follow-up step** (`hourly_pax_dst.py`), run from the project folder. It runs the main script's flight-level part (everything before section A), then inspects the 7 flights:

```python
# Follow-up, read only: the 7 flights whose scheduled flight spans a 2025 clock change.
# Re-uses the main script's flight-level steps (sections before "A.") by running them, then inspects these flights.
import re, pathlib, pandas as pd, numpy as np
src = pathlib.Path(__file__).with_name('hourly_pax.py').read_text()
exec(src.split("print(f'LAS-bound rows")[0])
dst_spring = (las.sched_dep < '2025-03-09 02:00') & (las.sched_arr >= '2025-03-09 03:00')
dst_fall = (las.sched_dep < '2025-11-02 02:00') & (las.sched_arr > '2025-11-02 01:00')
f = las[dst_spring | dst_fall].copy()
# spring: computed LAS-clock departure is 1 hour later than the true clock time; autumn: 1 hour earlier
shift = np.where(dst_spring[f.index], -60, 60)
f['act_dep_alt'] = f.act_dep + pd.to_timedelta(shift, unit='m'); f['sched_dep_alt'] = f.sched_dep + pd.to_timedelta(shift, unit='m')
f['departed_alt'] = f.act_dep_alt < f['T']; f['overdue_alt'] = (f.sched_dep_alt < f['T']) & ~f.departed_alt
cols = ['FlightDate','Reporting_Airline','Flight_Number_Reporting_Airline','Origin','CRSElapsedTime','sched_dep','act_dep','sched_arr','T','departed','overdue','departed_alt','overdue_alt']
print(f[cols].to_string(index=False))
print('Flights whose departed/overdue status would change with the one-hour correction:', int(((f.departed != f.departed_alt) | (f.overdue != f.overdue_alt)).sum()))
```

**Prompt extraction** (step 5). The session-record path is shortened here:

```python
# First try: matched the session summary (which quotes the prompt) instead of the original message; redone as below.
import json
p = '<session record>.jsonl'
rows = [json.loads(l) for l in open(p)]
def txt(r):
    c = r['message']['content']
    return c if isinstance(c, str) else '\n'.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text')
hits = [i for i, r in enumerate(rows) if r.get('type') == 'user' and 'I approve the join plan from prompt 5' in txt(r)
        and not txt(r).startswith('This session is being continued')]
i = hits[0]; prompt = txt(rows[i]); open('prompt_006.txt', 'w').write(prompt)
# ...then printed every tool call, text and result after that message, to list the steps taken.

# Keep only the pasted prompt text
import re
t = open('prompt_006.txt').read()
m = re.search(r'<pasted_content id="[^"]+">\n(.*?)\n</pasted_content', t, re.S)
open('prompt_006.txt', 'w').write(m.group(1).strip('\n'))
```

## Output (verbatim)

**Main script:**

```text
LAS-bound rows from 14 files: 213,072 (20s)

=== A. CRSElapsedTime CHECK (all LAS-bound rows) ===
missing: 0 | negative: 1 | zero: 0
FlightDate Reporting_Airline  Flight_Number_Reporting_Airline Origin  CRSDepTime  CRSArrTime  CRSElapsedTime           sched_arr
2026-01-01                WN                             1067    PHX        2140        2105           -64.0 2026-01-02 21:05:00

=== B. T-100 SUM AND JOIN ===
Summed route-months: 3,136 | key unique: True | zero departures performed: 0
Flight dated 2024-12-31:
FlightDate Reporting_Airline  Flight_Number_Reporting_Airline Origin  OriginAirportID  DOT_ID_Reporting_Airline           sched_arr             act_arr
2024-12-31                F9                             1850    SFO            14771                     20436 2025-01-01 00:13:00 2024-12-31 23:47:00
Its link: January 2025 route-month (20436, 14771, 2025, 1) {'PASSENGERS': 12175.0, 'DEPARTURES_PERFORMED': 92.0, 'pax_per_flight': 132.34}
Flights before join: 183,788 | joined rows: 183,788 | rows without a passenger estimate: 0

=== C. DEPARTURE DATA CHECKS (joined flights) ===
DepDelay missing: 1,336 (cancelled: 1,336, not cancelled: 0)
Cancelled flights WITH a DepDelay (count as departed at scheduled departure + DepDelay): 62
Flights whose scheduled flight spans a 2025 clock change (LAS-clock departure may be off by 1 hour): 7

=== D. HOURLY TABLE ===
Flights scheduled in 2025 hours: 183,780 | of these without a passenger estimate: 0
Landings in 2025 hours without a passenger estimate: 5 | hours affected: ['2025-01-01 00:00', '2025-01-01 01:00']
FlightDate Reporting_Airline  Flight_Number_Reporting_Airline Origin           sched_arr             act_arr
2024-12-31                AA                             1004    PHL 2024-12-31 21:43:00 2025-01-01 00:12:00
2024-12-31                F9                             3645    AUS 2024-12-31 23:41:00 2025-01-01 00:32:00
2024-12-31                F9                             4967    DEN 2024-12-31 23:39:00 2025-01-01 00:17:00
2024-12-31                HA                               18    HNL 2024-12-31 23:25:00 2025-01-01 01:04:00
2024-12-31                NK                              330    ORD 2024-12-31 23:59:00 2025-01-01 00:10:00
Undefined (missing) hours per variable: {'scheduled': 0, 'est_sched_pax': 0, 'departed': 0, 'avg_depdelay_departed': 1577, 'overdue': 0, 'avg_arrdelay_landed_prev60': 865, 'holiday': 0, 'pax_gap': 2, 'any_cxl_div': 0}
  avg_depdelay_departed missing: 1577 hours, of which no scheduled arrival: 1508, scheduled but none departed: 69
  avg_arrdelay_landed_prev60 missing: 865 hours, of which no landing at all: 861, only diverted landings: 4
                             count     mean      std      min      25%      50%      75%      max
scheduled                   8760.0    20.98    13.39     0.00     7.00    25.00    31.00    54.00
est_sched_pax               8760.0  2792.29  1772.77     0.00   943.67  3272.12  4125.90  7320.77
departed                    8760.0     9.89     6.66     0.00     4.00    11.00    15.00    30.00
avg_depdelay_departed       7183.0     4.69    10.36   -18.00    -1.80     1.93     8.11    96.67
overdue                     8760.0     0.93     1.52     0.00     0.00     0.00     1.00    19.00
avg_arrdelay_landed_prev60  7895.0    12.64    48.77   -57.00    -8.40     0.05    14.08  1155.00
holiday                     8760.0     0.03     0.17     0.00     0.00     0.00     0.00     1.00
pax_gap                     8758.0   -21.56   602.56 -5211.34  -348.69     0.00   310.83  4289.34
any_cxl_div                 8760.0     0.13     0.33     0.00     0.00     0.00     0.00     1.00
landed_prev60               8760.0    20.82    12.49     0.00    10.00    24.00    30.00    54.00
est_landed_pax              8758.0  2771.35  1648.95     0.00  1362.93  3210.96  4012.77  7642.16

=== E. CORRELATION MATRIX (Pearson, pairwise complete hours) ===
                            scheduled  est_sched_pax  departed  avg_depdelay_departed  overdue  avg_arrdelay_landed_prev60  holiday  pax_gap  any_cxl_div
scheduled                        1.00           1.00      0.92                   0.09     0.46                       -0.35    -0.01    -0.36         0.24
est_sched_pax                    1.00           1.00      0.92                   0.10     0.47                       -0.35    -0.01    -0.37         0.24
departed                         0.92           0.92      1.00                  -0.03     0.28                       -0.35    -0.01    -0.33         0.17
avg_depdelay_departed            0.09           0.10     -0.03                   1.00     0.44                        0.10     0.02    -0.02         0.18
overdue                          0.46           0.47      0.28                   0.44     1.00                       -0.02     0.02    -0.29         0.35
avg_arrdelay_landed_prev60      -0.35          -0.35     -0.35                   0.10    -0.02                        1.00     0.02     0.10        -0.03
holiday                         -0.01          -0.01     -0.01                   0.02     0.02                        0.02     1.00     0.01         0.01
pax_gap                         -0.36          -0.37     -0.33                  -0.02    -0.29                        0.10     0.01     1.00        -0.16
any_cxl_div                      0.24           0.24      0.17                   0.18     0.35                       -0.03     0.01    -0.16         1.00

Hours used per pair:
                            scheduled  est_sched_pax  departed  avg_depdelay_departed  overdue  avg_arrdelay_landed_prev60  holiday  pax_gap  any_cxl_div
scheduled                        8760           8760      8760                   7183     8760                        7895     8760     8758         8760
est_sched_pax                    8760           8760      8760                   7183     8760                        7895     8760     8758         8760
departed                         8760           8760      8760                   7183     8760                        7895     8760     8758         8760
avg_depdelay_departed            7183           7183      7183                   7183     7183                        6510     7183     7183         7183
overdue                          8760           8760      8760                   7183     8760                        7895     8760     8758         8760
avg_arrdelay_landed_prev60       7895           7895      7895                   6510     7895                        7895     7895     7893         7895
holiday                          8760           8760      8760                   7183     8760                        7895     8760     8758         8760
pax_gap                          8758           8758      8758                   7183     8758                        7893     8758     8758         8758
any_cxl_div                      8760           8760      8760                   7183     8760                        7895     8760     8758         8760

=== F. TOP FIVE CORRELATES OF EACH TARGET ===
pax_gap
                               r   r_4dp  hours_used
est_sched_pax              -0.37 -0.3679        8758
scheduled                  -0.36 -0.3617        8758
departed                   -0.33 -0.3342        8758
overdue                    -0.29 -0.2905        8758
avg_arrdelay_landed_prev60  0.10  0.1033        7893
avg_depdelay_departed      -0.02 -0.0167        7183
holiday                     0.01  0.0073        8758 

any_cxl_div
                               r   r_4dp  hours_used
overdue                     0.35  0.3533        8760
scheduled                   0.24  0.2399        8760
est_sched_pax               0.24  0.2389        8760
avg_depdelay_departed       0.18  0.1841        7183
departed                    0.17  0.1662        8760
avg_arrdelay_landed_prev60 -0.03 -0.0333        7895
holiday                     0.01  0.0089        8760 

pax_gap vs any_cxl_div: r = -0.16 | hours 8758

=== G. TARGET AVERAGES BY GROUP ===
             hours  hours_pax_gap  avg_pax_gap  hours_any  share_any
hour_of_day                                                         
0              365            364      557.030         27      0.074
1              365            364      303.938          1      0.003
2              365            365       98.529          0      0.000
3              365            365       25.189          0      0.000
4              365            365      224.756          0      0.000
5              365            365     -195.098          6      0.016
6              365            365      472.452         21      0.058
7              365            365      108.414         40      0.110
8              365            365      -17.082         47      0.129
9              365            365     -322.248         70      0.192
10             365            365     -120.497         51      0.140
11             365            365     -312.913         63      0.173
12             365            365      -51.655         56      0.153
13             365            365      -21.097         42      0.115
14             365            365     -317.855         64      0.175
15             365            365       45.541         57      0.156
16             365            365     -195.808         60      0.164
17             365            365     -165.789         53      0.145
18             365            365      -90.583         67      0.184
19             365            365       75.229         64      0.175
20             365            365     -220.453         86      0.236
21             365            365     -111.099         86      0.236
22             365            365       56.419         83      0.227
23             365            365     -340.346         69      0.189 

                     hours  hours_pax_gap  avg_pax_gap  hours_any  share_any
dow_num day_of_week                                                         
0       Monday        1248           1248      -20.253        188      0.151
1       Tuesday       1248           1248       24.304        127      0.102
2       Wednesday     1272           1270      -12.805        105      0.083
3       Thursday      1248           1248      -78.234        187      0.150
4       Friday        1248           1248      -13.244        217      0.174
5       Saturday      1248           1248       17.223        113      0.091
6       Sunday        1248           1248      -68.084        176      0.141 

       hours  hours_pax_gap  avg_pax_gap  hours_any  share_any
month                                                         
1        744            742      -31.582        130      0.175
2        672            672      -23.998         78      0.116
3        744            744      -23.192         83      0.112
4        720            720       -6.433         60      0.083
5        744            744      -15.506         88      0.118
6        720            720      -28.965        111      0.154
7        744            744      -36.118        148      0.199
8        744            744       -9.379         65      0.087
9        720            720      -10.554         54      0.075
10       744            744      -10.184         62      0.083
11       720            720      -47.417        155      0.215
12       744            744      -15.915         79      0.106 

=== H. GROUP AVERAGES FOR THE STRONGEST CORRELATE OF EACH TARGET ===
pax_gap by decile of est_sched_pax (r = -0.37, hours = 8758)
                      hours  avg_est_sched_pax  avg_pax_gap  median_pax_gap     min_     max_
est_sched_pax                                                                                
(-0.001, 480.129]      1753              44.76       157.26            0.00  -475.15  4289.34
(480.129, 2046.087]     875            1063.62       313.23          245.83  -845.59  4152.81
(2046.087, 2860.608]    875            2514.65       231.51          216.39 -1386.45  3393.64
(2860.608, 3272.432]    876            3072.83        94.71           75.37 -2138.96  2953.89
(3272.432, 3607.76]     876            3438.87        41.03           24.94 -1531.22  1960.39
(3607.76, 3940.502]     875            3774.62       -33.67          -55.17 -1750.08  2949.62
(3940.502, 4334.79]     878            4133.66      -218.42         -245.11 -2209.25  2825.48
(4334.79, 4774.957]     874            4531.18      -369.18         -362.16 -2793.70  2141.17
(4774.957, 7320.768]    876            5313.03      -589.25         -560.18 -5211.34  1440.05 

any_cxl_div by decile of overdue (r = 0.35, hours = 8760)
               hours  avg_overdue  avg_any_cxl_div  median_any_cxl_div  hours_yes
overdue                                                                          
(-0.001, 1.0]   6760         0.27             0.08                 0.0        534
(1.0, 2.0]       970         2.00             0.19                 0.0        188
(2.0, 3.0]       488         3.00             0.26                 0.0        128
(3.0, 19.0]      542         5.37             0.49                 0.0        263 

=== I. VERIFY: PASSENGER RECONCILIATION ===
T-100 class F passengers into LAS, 15 on-time carriers                                         24,311,582.0
- route-months with no on-time flight dated 2025                                                  -11,090.0
+ estimates for cancelled flights (they count as scheduled)                                       186,870.9
+/- other differences between non-cancelled on-time flights and departures performed              -25,854.6
= estimated passengers, 183,787 flights dated 2025                                             24,461,508.3
+ Frontier SFO flight dated 2024-12-31 (January 2025 rate)                                            132.3
= joined table, 183,788 flights                                                                24,461,640.6
- flights scheduled to land in 2026 (outside the 8,760 hours)                                      -1,182.3
= estimated scheduled passengers in the hourly table                                           24,460,458.3
Check: hourly table column sums to 24,460,458.3; ratio to T-100 = 1.0061
Matched route-months: 2,777 | on-time flights dated 2025 183,787 (cancelled 1,398) | T-100 departures performed on them 182,606

=== J. FLIGHT LIST FOR ONE TARGET HOUR ===
Target hour Friday 11 July 2025 21:00; decision time 19:00
Reporting_Airline  Flight_Number_Reporting_Airline Origin   sched_dep  DepDelay     act_dep   sched_arr  ArrDelay     act_arr  Cancelled  Diverted  est_pax status_at_decision
               AA                             3005    PHL 07-11 16:25      61.0 07-11 17:26 07-11 21:51      64.0 07-11 22:55        0.0       0.0    142.3           departed
               F9                             1727    MCO 07-11 16:25     -16.0 07-11 16:09 07-11 21:22     -30.0 07-11 20:52        0.0       0.0    200.0           departed
               WN                             2025    CLE 07-11 16:50      16.0 07-11 17:06 07-11 21:15      10.0 07-11 21:25        0.0       0.0    128.9           departed
               AA                             3292    ORD 07-11 16:59      -7.0 07-11 16:52 07-11 21:03      12.0 07-11 21:15        0.0       0.0    151.0           departed
               WN                             1377    CMH 07-11 17:05       8.0 07-11 17:13 07-11 21:25      -2.0 07-11 21:23        0.0       0.0    130.9           departed
               WN                             4028    MDW 07-11 17:05      13.0 07-11 17:18 07-11 21:00      12.0 07-11 21:12        0.0       0.0    138.2           departed
               DL                              916    DTW 07-11 17:24      -5.0 07-11 17:19 07-11 21:40      26.0 07-11 22:06        0.0       0.0    152.4           departed
               UA                             2060    IAH 07-11 17:45      22.0 07-11 18:07 07-11 21:02      20.0 07-11 21:22        0.0       0.0    139.3           departed
               UA                              658    ORD 07-11 17:49      -1.0 07-11 17:48 07-11 21:52      16.0 07-11 22:08        0.0       0.0    146.3           departed
               AS                              391    PAE 07-11 18:44     -20.0 07-11 18:24 07-11 21:17       3.0 07-11 21:20        0.0       0.0     98.5           departed
               AS                              478    SEA 07-11 18:50      -5.0 07-11 18:45 07-11 21:26       6.0 07-11 21:32        0.0       0.0    151.4           departed
               WN                             1058    PDX 07-11 18:55       0.0 07-11 18:55 07-11 21:05     -15.0 07-11 20:50        0.0       0.0    147.9           departed
               WN                             2123    COS 07-11 19:10      41.0 07-11 19:51 07-11 21:10      29.0 07-11 21:39        0.0       0.0    124.1        not yet due
               WN                             3026    ABQ 07-11 19:35      -6.0 07-11 19:29 07-11 21:10     -10.0 07-11 21:00        0.0       0.0    111.9        not yet due
               WN                              199    RNO 07-11 19:35      -8.0 07-11 19:27 07-11 21:00     -23.0 07-11 20:37        0.0       0.0    124.3        not yet due
               WN                             1752    LAX 07-11 19:40       0.0 07-11 19:40 07-11 21:00      -2.0 07-11 20:58        0.0       0.0    133.9        not yet due
               WN                             2541    SLC 07-11 19:40      31.0 07-11 20:11 07-11 21:05      22.0 07-11 21:27        0.0       0.0    118.1        not yet due
               WN                             2862    SMF 07-11 19:40      -1.0 07-11 19:39 07-11 21:10      -6.0 07-11 21:04        0.0       0.0    136.1        not yet due
               WN                             1482    SAN 07-11 19:45       7.0 07-11 19:52 07-11 21:10       3.0 07-11 21:13        0.0       0.0    125.5        not yet due
               F9                             2264    LAX 07-11 19:45       NaN         NaN 07-11 21:11       NaN         NaN        1.0       0.0    183.1        not yet due
               AA                             2785    LAX 07-11 19:47     -10.0 07-11 19:37 07-11 21:00      -7.0 07-11 20:53        0.0       0.0    120.0        not yet due
               WN                             2734    SJC 07-11 19:50      -3.0 07-11 19:47 07-11 21:20     -18.0 07-11 21:02        0.0       0.0    125.2        not yet due
               WN                              472    BUR 07-11 19:55     323.0 07-12 01:18 07-11 21:05     312.0 07-12 02:17        0.0       0.0     89.0        not yet due
               WN                             3295    OAK 07-11 19:55       4.0 07-11 19:59 07-11 21:30       3.0 07-11 21:33        0.0       0.0    133.8        not yet due
               UA                              284    DEN 07-11 19:58      36.0 07-11 20:34 07-11 21:59      38.0 07-11 22:37        0.0       0.0    132.7        not yet due
               NK                             1447    SNA 07-11 19:58      15.0 07-11 20:13 07-11 21:14      -2.0 07-11 21:12        0.0       0.0    130.9        not yet due
               DL                             2202    LAX 07-11 19:59      58.0 07-11 20:57 07-11 21:10      56.0 07-11 22:06        0.0       0.0    119.0        not yet due
               WN                             3288    ONT 07-11 20:05      -7.0 07-11 19:58 07-11 21:10      -2.0 07-11 21:08        0.0       0.0    114.2        not yet due
               WN                             1267    LGB 07-11 20:15      48.0 07-11 21:03 07-11 21:25      43.0 07-11 22:08        0.0       0.0    112.8        not yet due
               NK                             1731    BUR 07-11 20:19      -7.0 07-11 20:12 07-11 21:23       6.0 07-11 21:29        0.0       0.0    104.1        not yet due
               AA                             2106    PHX 07-11 20:45      12.0 07-11 20:57 07-11 21:57       1.0 07-11 21:58        0.0       0.0    132.6        not yet due
               DL                              919    ATL 07-11 16:56     125.0 07-11 19:01 07-11 21:08     147.0 07-11 23:35        0.0       0.0    161.8            overdue
               WN                             1315    SEA 07-11 18:15      73.0 07-11 19:28 07-11 21:00      60.0 07-11 22:00        0.0       0.0    153.2            overdue
               AA                             1797    DFW 07-11 18:55      22.0 07-11 19:17 07-11 21:47      34.0 07-11 22:21        0.0       0.0    162.5            overdue
scheduled                       34.000000
est_sched_pax                 4576.129202
departed                        12.000000
avg_depdelay_departed            5.500000
overdue                          3.000000
avg_arrdelay_landed_prev60       9.888889
holiday                          0.000000
pax_gap                       -132.470163
any_cxl_div                      1.000000
landed_prev60                   27.000000
est_landed_pax                4443.659038
Landed 18:00-19:00 (before 19:00): 27 flights, 27 with ArrDelay, mean ArrDelay 9.89

done in 21s
```

**Follow-up step:**

```text
FlightDate Reporting_Airline  Flight_Number_Reporting_Airline Origin  CRSElapsedTime           sched_dep             act_dep           sched_arr                   T  departed  overdue  departed_alt  overdue_alt
2025-03-08                HA                                8    HNL           340.0 2025-03-09 01:45:00 2025-03-09 02:04:00 2025-03-09 07:25:00 2025-03-09 05:00:00      True    False          True        False
2025-11-01                HA                              808    HNL           344.0 2025-11-02 01:13:00 2025-11-02 02:00:00 2025-11-02 06:57:00 2025-11-02 04:00:00      True    False          True        False
2025-11-01                AS                               56    ANC           317.0 2025-11-01 23:59:00 2025-11-01 23:46:00 2025-11-02 05:16:00 2025-11-02 03:00:00      True    False          True        False
2025-11-01                WN                             1429    HNL           295.0 2025-11-01 22:45:00 2025-11-01 22:35:00 2025-11-02 03:40:00 2025-11-02 01:00:00      True    False          True        False
2025-11-01                WN                             5723    KOA           280.0 2025-11-01 22:55:00 2025-11-01 22:43:00 2025-11-02 03:35:00 2025-11-02 01:00:00      True    False          True        False
2025-11-01                WN                             5354    LIH           295.0 2025-11-01 22:55:00 2025-11-01 22:57:00 2025-11-02 03:50:00 2025-11-02 01:00:00      True    False          True        False
2025-11-01                WN                             5914    OGG           275.0 2025-11-01 22:50:00 2025-11-01 22:46:00 2025-11-02 03:25:00 2025-11-02 01:00:00      True    False          True        False
Flights whose departed/overdue status would change with the one-hour correction: 0
```

## Files created or changed

- **Created:** `documentation/ai_prompt_log/006_hourly_passengers_join.md` (this record).
- **Changed:** `documentation/prompt_log.md` (row 6).
- **Nothing in `data/`, `output/` or `scripts/`.** The T-100 zip was read in memory and not extracted, and no table was saved.
- **Temporary files** in the assistant's scratch folder, outside the project: `hourly_pax.py`, `hourly_pax_out.txt`, `hourly_pax_dst.py`, `hourly_pax_dst_out.txt`, `prompt_006.txt`, `reply_006.md`.

## Assumptions and deviations

- **The passenger estimate uses information from after the decision time.** `est_sched_pax` uses each route's whole-month T-100 rate, which includes flights after T. This conflicts with "Use nothing that happens after the decision time in any predictor."
  - It was built as the prompt specified and flagged to the student.
  - Options were offered; nothing was changed.
- **The decision time:**
  - "Before the decision time" means strictly before T. A departure or landing at exactly T is not counted.
  - T is the target hour's clock start minus 2 hours. The 8,760 hours are the same clock hours as in prompt 4: 2025-03-09 02:00 is included though it didn't exist on the clock, and 2025-11-02 01:00 holds both real hours.
- **Which flights count:** `departed`, `overdue`, `avg_depdelay_departed`, `scheduled` and `est_sched_pax` count the flights whose scheduled arrival falls in the target hour.
- **The landing window** for `avg_arrdelay_landed_prev60` is T − 60 minutes up to T, i.e. landings in the clock hour 3 hours before the target hour.
  - It counts every LAS landing, whatever hour the flight was scheduled for.
  - For the first hours of 2025, the window falls on 31 December 2024 and comes from the December 2024 file.
- **Diverted flights that reached LAS** count as landings but have no ArrDelay. The average uses ArrDelay only, so they are left out; DivArrDelay was not used.
- **Cancelled flights with a DepDelay:** 62 of them were treated by the prompt's formula, departed at scheduled departure + DepDelay. The assistant did not look up what a DepDelay on a cancelled flight records.
- **Zeros are not fill-ins.** Counts and passenger sums are 0 in hours with no scheduled flight, because nothing is counted. Averages are left empty in those hours, not filled in.
- **5 landings early on 1 January 2025 have no passenger estimate.** These flights were scheduled for 31 December 2024 and aren't among the 183,788. As a result, `pax_gap` is left empty for 2 hours, and offered for a decision.
- **Each landing keeps its own flight's estimate,** even when it lands in a different hour than scheduled.
- **The 7 flights spanning a clock change** were left as computed. The follow-up step shows the one-hour error changes no status.
- **The WN 1067 flight with a negative CRSElapsedTime** was left unchanged. It is outside every 2025 hour and window.
- **Method choices:**
  - Correlations are Pearson, using the hours where both variables are defined.
  - Ranking is by absolute r.
  - The strongest-correlate groups are tenths of the hours (`pd.qcut`, 10 groups, merged where edges tie).
- **No findings were interpreted,** as CLAUDE.md asks.

## Reply (verbatim; links adjusted to work from this folder)

Here's the rebuilt hourly table, built in memory with nothing saved. The raw files are untouched, and the only files written are the two log entries. Every number below is in the log's output section.

**One thing for you to decide: the passenger estimate uses information from after the decision time.** Each flight's estimate is its route's passengers ÷ departures performed for the whole calendar month. So the 21:00 hour on 11 July uses passengers carried on that route up to 31 July, and a month's T-100 total can't be known until the month is over. For the predictor `est_sched_pax`, that breaks your rule "Use nothing that happens after the decision time in any predictor." The target `pax_gap` uses the same rates, but your rule is about predictors. I built it as you specified and changed nothing. Possible fixes, your call:
- the same route's rate from an earlier month (January 2025 has no earlier month in your file);
- the same route and month from 2024 (needs another T-100 download);
- keep it and record it as a limitation.

### Verify: the joined table has 183,788 rows

| | Flights |
|---|---:|
| LAS-bound flights dated 2025 | 183,787 |
| + Frontier F9 1850 from SFO, dated 31 Dec 2024, scheduled to land 1 Jan 2025 00:13 | 1 |
| = flights going into the join | 183,788 |
| Rows after the join | 183,788 |
| Rows without a passenger estimate | 0 |

- **T-100 summed as you set:** class F rows into 12889, summed by AIRLINE_ID, ORIGIN_AIRPORT_ID, YEAR and MONTH. That gives 3,136 route-months, each appearing once, none with 0 departures performed.
- **Many-to-one checked:** the join ran with pandas' many-to-one check, which stops with an error if any route-month appears twice. It passed.
- **Frontier flight:** its January 2025 route-month (airline 20436, origin 14771 = SFO) exists, so I didn't need to stop. 12,175 passengers ÷ 92 departures performed = 132.34 passengers per flight.

### Verify: estimated passengers vs the 24,311,582 T-100 passengers

| Step | Passengers |
|---|---:|
| T-100 class F passengers into LAS, 15 on-time carriers | 24,311,582.0 |
| − route-months with no on-time flight dated 2025 | −11,090.0 |
| + estimates for cancelled flights | +186,870.9 |
| ± other differences between non-cancelled flights and departures performed | −25,854.6 |
| = 183,787 flights dated 2025 | 24,461,508.3 |
| + the Frontier flight | +132.3 |
| = joined table, 183,788 flights | 24,461,640.6 |
| − flights scheduled to land in 2026 | −1,182.3 |
| = `est_sched_pax` summed over the 8,760 hours | 24,460,458.3 |

**The hourly table is 148,876.3 passengers (0.61%) above T-100,** a ratio of 1.0061. Line by line:
- **Route-months with no on-time flight:** the 15 carriers' 109 route-months found in prompt 5 carry 11,090 passengers, and there's no flight to give them to.
- **Cancelled flights:** they're scheduled, so each carries an estimate, but T-100 counts only flights performed. There are 1,398 cancelled flights dated 2025.
- **Other differences:** on the 2,777 matched route-months, T-100 shows 182,606 departures performed, against 182,389 non-cancelled on-time flights (217 fewer). Each route-month's difference times its passengers per flight sums to −25,854.6.
- **2026 landings:** 8 flights dated 31 December 2025 are scheduled to land after midnight, outside the 8,760 hours. That leaves 183,780 scheduled flights in the hourly table (183,788 − 8).

### How each column was built

The decision time, T, is two hours before the target hour starts (19:00 for the 21:00 hour). "Before T" means strictly before, so a flight that departs at exactly 19:00 has not yet departed. All times are LAS clock time.

| Column | Definition |
|---|---|
| `scheduled` | flights with a scheduled arrival in the hour, including those later cancelled or diverted |
| `est_sched_pax` | the sum of those flights' estimated passengers (0 when nothing is scheduled) |
| `departed` | how many of those flights had an actual departure (scheduled departure + DepDelay) before T |
| `avg_depdelay_departed` | the mean DepDelay of those departed flights |
| `overdue` | flights with a scheduled departure before T that had not departed before T, cancelled flights included |
| `avg_arrdelay_landed_prev60` | the mean ArrDelay of all flights that landed at LAS from T − 60 minutes up to T (18:00–18:59 for the 21:00 hour), whatever hour they were scheduled for |
| `holiday` | 1 on the 11 OPM 2025 holiday dates |
| `pax_gap` (target) | estimated passengers on flights landing in the hour − `est_sched_pax` |
| `any_cxl_div` (target) | 1 if any flight scheduled in the hour was cancelled or diverted |

Choices I made where the prompt left room:
- **Cancelled flights:**
  - 62 of them have a DepDelay. They count as departed at scheduled departure + DepDelay.
  - The other 1,336 have no DepDelay. They count as overdue once their scheduled departure is before T.
- **Diverted flights that reached LAS** count as landings, as in prompt 4. They have no ArrDelay, so they're left out of `avg_arrdelay_landed_prev60`.
- **Clock changes:**
  - 7 flights were in the air during a 2025 clock change (1 on 9 March, 6 on 2 November). For them, arrival − CRSElapsedTime gives a LAS-clock departure that is one hour off.
  - I checked: correcting the hour changes none of their departed or overdue statuses (all 7 departed before their decision time either way). I left them as computed.
  - The 8,760 hours are the same clock hours as in prompt 4.

### CRSElapsedTime: missing or negative

Of all 213,072 LAS-bound rows in the 14 files: **0 missing, 0 zero and 1 negative.**
- **The negative one:** Southwest WN 1067 from PHX, dated 1 January 2026, CRSElapsedTime −64.
- **How I handled it:** its scheduled arrival is in 2026, so it isn't among the 183,788 flights and falls in no 2025 hour or landing window. I left it as it is; it affects nothing.

### Undefined values: counted, not filled in

| Column | Hours undefined | Why |
|---|---:|---|
| `avg_depdelay_departed` | 1,577 | 1,508 hours have no scheduled arrival; 69 have flights scheduled but none departed before T |
| `avg_arrdelay_landed_prev60` | 865 | 861 hours have no landing in the 60 minutes before T; 4 have only diverted landings, which have no ArrDelay |
| `pax_gap` | 2 | 2025-01-01 00:00 and 01:00 |

**Why `pax_gap` is missing for those 2 hours.** 5 flights scheduled to land on 31 December 2024 landed late, after midnight. They aren't among the 183,788 flights, so they have no passenger estimate:
- AA 1004 from PHL
- F9 3645 from AUS
- F9 4967 from DEN
- HA 18 from HNL
- NK 330 from ORD

If you want, I can give them their routes' January 2025 rates, as you did for the Frontier flight.

**The other columns are defined in all 8,760 hours.** Each correlation uses only the hours where both of its variables are defined.

### Correlation matrix

Columns are numbered as the rows.

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 `scheduled` | 1.00 | 1.00 | 0.92 | 0.09 | 0.46 | −0.35 | −0.01 | −0.36 | 0.24 |
| 2 `est_sched_pax` | 1.00 | 1.00 | 0.92 | 0.10 | 0.47 | −0.35 | −0.01 | −0.37 | 0.24 |
| 3 `departed` | 0.92 | 0.92 | 1.00 | −0.03 | 0.28 | −0.35 | −0.01 | −0.33 | 0.17 |
| 4 `avg_depdelay_departed` | 0.09 | 0.10 | −0.03 | 1.00 | 0.44 | 0.10 | 0.02 | −0.02 | 0.18 |
| 5 `overdue` | 0.46 | 0.47 | 0.28 | 0.44 | 1.00 | −0.02 | 0.02 | −0.29 | 0.35 |
| 6 `avg_arrdelay_landed_prev60` | −0.35 | −0.35 | −0.35 | 0.10 | −0.02 | 1.00 | 0.02 | 0.10 | −0.03 |
| 7 `holiday` | −0.01 | −0.01 | −0.01 | 0.02 | 0.02 | 0.02 | 1.00 | 0.01 | 0.01 |
| 8 `pax_gap` | −0.36 | −0.37 | −0.33 | −0.02 | −0.29 | 0.10 | 0.01 | 1.00 | −0.16 |
| 9 `any_cxl_div` | 0.24 | 0.24 | 0.17 | 0.18 | 0.35 | −0.03 | 0.01 | −0.16 | 1.00 |

**Hours used per pair:**
- 8,760 for pairs among 1, 2, 3, 5, 7 and 9;
- 8,758 for `pax_gap` with any of those;
- 7,183 for any pair with `avg_depdelay_departed`, including with `pax_gap`;
- 7,895 for any pair with `avg_arrdelay_landed_prev60`, or 7,893 with `pax_gap`;
- 6,510 for `avg_depdelay_departed` with `avg_arrdelay_landed_prev60`.

### Five variables most correlated with each target

They're ranked by the size of r, ignoring its sign. Four decimals are shown because some tie at two.

**`pax_gap`**

| Rank | Variable | r | r (4 dp) | Hours used |
|---:|---|---:|---:|---:|
| 1 | `est_sched_pax` | −0.37 | −0.3679 | 8,758 |
| 2 | `scheduled` | −0.36 | −0.3617 | 8,758 |
| 3 | `departed` | −0.33 | −0.3342 | 8,758 |
| 4 | `overdue` | −0.29 | −0.2905 | 8,758 |
| 5 | `avg_arrdelay_landed_prev60` | 0.10 | 0.1033 | 7,893 |

**`any_cxl_div`**

| Rank | Variable | r | r (4 dp) | Hours used |
|---:|---|---:|---:|---:|
| 1 | `overdue` | 0.35 | 0.3533 | 8,760 |
| 2 | `scheduled` | 0.24 | 0.2399 | 8,760 |
| 3 | `est_sched_pax` | 0.24 | 0.2389 | 8,760 |
| 4 | `avg_depdelay_departed` | 0.18 | 0.1841 | 7,183 |
| 5 | `departed` | 0.17 | 0.1662 | 8,760 |

**The two remaining predictors:**
- for `pax_gap`: `avg_depdelay_departed` (−0.0167, 7,183 hours) and `holiday` (0.0073, 8,758 hours);
- for `any_cxl_div`: `avg_arrdelay_landed_prev60` (−0.0333, 7,895 hours) and `holiday` (0.0089, 8,760 hours).

### Averages of each target by group

**Overall:** `pax_gap` averages −21.56 over 8,758 hours, and `any_cxl_div` = 1 in 1,113 of 8,760 hours (12.7%). In each table below, "Hours with gap" counts the hours where `pax_gap` is defined; the average is taken over those.

**Hour of day**

| Hour | Hours | Hours with gap | Avg `pax_gap` | Hours with `any_cxl_div` = 1 | Share |
|---:|---:|---:|---:|---:|---:|
| 0 | 365 | 364 | 557.0 | 27 | 7.4% |
| 1 | 365 | 364 | 303.9 | 1 | 0.3% |
| 2 | 365 | 365 | 98.5 | 0 | 0.0% |
| 3 | 365 | 365 | 25.2 | 0 | 0.0% |
| 4 | 365 | 365 | 224.8 | 0 | 0.0% |
| 5 | 365 | 365 | −195.1 | 6 | 1.6% |
| 6 | 365 | 365 | 472.5 | 21 | 5.8% |
| 7 | 365 | 365 | 108.4 | 40 | 11.0% |
| 8 | 365 | 365 | −17.1 | 47 | 12.9% |
| 9 | 365 | 365 | −322.2 | 70 | 19.2% |
| 10 | 365 | 365 | −120.5 | 51 | 14.0% |
| 11 | 365 | 365 | −312.9 | 63 | 17.3% |
| 12 | 365 | 365 | −51.7 | 56 | 15.3% |
| 13 | 365 | 365 | −21.1 | 42 | 11.5% |
| 14 | 365 | 365 | −317.9 | 64 | 17.5% |
| 15 | 365 | 365 | 45.5 | 57 | 15.6% |
| 16 | 365 | 365 | −195.8 | 60 | 16.4% |
| 17 | 365 | 365 | −165.8 | 53 | 14.5% |
| 18 | 365 | 365 | −90.6 | 67 | 18.4% |
| 19 | 365 | 365 | 75.2 | 64 | 17.5% |
| 20 | 365 | 365 | −220.5 | 86 | 23.6% |
| 21 | 365 | 365 | −111.1 | 86 | 23.6% |
| 22 | 365 | 365 | 56.4 | 83 | 22.7% |
| 23 | 365 | 365 | −340.3 | 69 | 18.9% |

**Day of week**

| Day | Hours | Hours with gap | Avg `pax_gap` | Hours with `any_cxl_div` = 1 | Share |
|---|---:|---:|---:|---:|---:|
| Monday | 1,248 | 1,248 | −20.3 | 188 | 15.1% |
| Tuesday | 1,248 | 1,248 | 24.3 | 127 | 10.2% |
| Wednesday | 1,272 | 1,270 | −12.8 | 105 | 8.3% |
| Thursday | 1,248 | 1,248 | −78.2 | 187 | 15.0% |
| Friday | 1,248 | 1,248 | −13.2 | 217 | 17.4% |
| Saturday | 1,248 | 1,248 | 17.2 | 113 | 9.1% |
| Sunday | 1,248 | 1,248 | −68.1 | 176 | 14.1% |

**Month**

| Month | Hours | Hours with gap | Avg `pax_gap` | Hours with `any_cxl_div` = 1 | Share |
|---:|---:|---:|---:|---:|---:|
| 1 | 744 | 742 | −31.6 | 130 | 17.5% |
| 2 | 672 | 672 | −24.0 | 78 | 11.6% |
| 3 | 744 | 744 | −23.2 | 83 | 11.2% |
| 4 | 720 | 720 | −6.4 | 60 | 8.3% |
| 5 | 744 | 744 | −15.5 | 88 | 11.8% |
| 6 | 720 | 720 | −29.0 | 111 | 15.4% |
| 7 | 744 | 744 | −36.1 | 148 | 19.9% |
| 8 | 744 | 744 | −9.4 | 65 | 8.7% |
| 9 | 720 | 720 | −10.6 | 54 | 7.5% |
| 10 | 744 | 744 | −10.2 | 62 | 8.3% |
| 11 | 720 | 720 | −47.4 | 155 | 21.5% |
| 12 | 744 | 744 | −15.9 | 79 | 10.6% |

### Verify: the strongest correlate of each target, by group

The groups are tenths of the hours, ranked by the correlate. Tenths that share an edge value are merged, and each group includes its upper edge.

**`pax_gap` by `est_sched_pax`** (r = −0.37, 8,758 hours). 1,508 hours have 0 scheduled passengers, so the bottom two tenths merge into one group of 1,753 hours.

| `est_sched_pax` group | Hours | Avg `est_sched_pax` | Avg `pax_gap` | Median `pax_gap` | Min `pax_gap` | Max `pax_gap` |
|---|---:|---:|---:|---:|---:|---:|
| 0–480.1 | 1,753 | 44.76 | 157.26 | 0.00 | −475.15 | 4,289.34 |
| 480.1–2,046.1 | 875 | 1,063.62 | 313.23 | 245.83 | −845.59 | 4,152.81 |
| 2,046.1–2,860.6 | 875 | 2,514.65 | 231.51 | 216.39 | −1,386.45 | 3,393.64 |
| 2,860.6–3,272.4 | 876 | 3,072.83 | 94.71 | 75.37 | −2,138.96 | 2,953.89 |
| 3,272.4–3,607.8 | 876 | 3,438.87 | 41.03 | 24.94 | −1,531.22 | 1,960.39 |
| 3,607.8–3,940.5 | 875 | 3,774.62 | −33.67 | −55.17 | −1,750.08 | 2,949.62 |
| 3,940.5–4,334.8 | 878 | 4,133.66 | −218.42 | −245.11 | −2,209.25 | 2,825.48 |
| 4,334.8–4,775.0 | 874 | 4,531.18 | −369.18 | −362.16 | −2,793.70 | 2,141.17 |
| 4,775.0–7,320.8 | 876 | 5,313.03 | −589.25 | −560.18 | −5,211.34 | 1,440.05 |

**`any_cxl_div` by `overdue`** (r = 0.35, 8,760 hours). `overdue` is a whole number and is 0 or 1 in 6,760 hours, so the tenths merge into 4 groups.

| `overdue` group | Hours | Avg `overdue` | Hours with `any_cxl_div` = 1 | Share |
|---|---:|---:|---:|---:|
| 0–1 | 6,760 | 0.27 | 534 | 7.9% |
| 2 | 970 | 2.00 | 188 | 19.4% |
| 3 | 488 | 3.00 | 128 | 26.2% |
| 4–19 | 542 | 5.37 | 263 | 48.5% |

### Verify: Friday 11 July 2025, 21:00 (decision time 19:00)

**Of the 34 flights scheduled to land 21:00–21:59:** 12 departed before 19:00, 3 were overdue and 19 were not yet due.
- All times are LAS clock, on 11 July.
- Actual arrivals are shown for checking only; no predictor uses them.

**Departed (12)**

| Flight | From | Sched. dep. | DepDelay | Actual dep. | Sched. arr. | Actual arr. | Est. passengers |
|---|---|---|---:|---|---|---|---:|
| AA 3005 | PHL | 16:25 | +61 | 17:26 | 21:51 | 22:55 | 142.3 |
| F9 1727 | MCO | 16:25 | −16 | 16:09 | 21:22 | 20:52 | 200.0 |
| WN 2025 | CLE | 16:50 | +16 | 17:06 | 21:15 | 21:25 | 128.9 |
| AA 3292 | ORD | 16:59 | −7 | 16:52 | 21:03 | 21:15 | 151.0 |
| WN 1377 | CMH | 17:05 | +8 | 17:13 | 21:25 | 21:23 | 130.9 |
| WN 4028 | MDW | 17:05 | +13 | 17:18 | 21:00 | 21:12 | 138.2 |
| DL 916 | DTW | 17:24 | −5 | 17:19 | 21:40 | 22:06 | 152.4 |
| UA 2060 | IAH | 17:45 | +22 | 18:07 | 21:02 | 21:22 | 139.3 |
| UA 658 | ORD | 17:49 | −1 | 17:48 | 21:52 | 22:08 | 146.3 |
| AS 391 | PAE | 18:44 | −20 | 18:24 | 21:17 | 21:20 | 98.5 |
| AS 478 | SEA | 18:50 | −5 | 18:45 | 21:26 | 21:32 | 151.4 |
| WN 1058 | PDX | 18:55 | 0 | 18:55 | 21:05 | 20:50 | 147.9 |

**Overdue (3)**

| Flight | From | Sched. dep. | DepDelay | Actual dep. | Sched. arr. | Actual arr. | Est. passengers |
|---|---|---|---:|---|---|---|---:|
| DL 919 | ATL | 16:56 | +125 | 19:01 | 21:08 | 23:35 | 161.8 |
| WN 1315 | SEA | 18:15 | +73 | 19:28 | 21:00 | 22:00 | 153.2 |
| AA 1797 | DFW | 18:55 | +22 | 19:17 | 21:47 | 22:21 | 162.5 |

**Not yet due (19):**
- Their scheduled departures run from 19:10 to 20:45.
- They include F9 2264 from LAX, scheduled to depart 19:45 and cancelled.
- The full list is in the log.

**This hour's row:**

| Column | Value |
|---|---:|
| `scheduled` | 34 |
| `est_sched_pax` | 4,576.13 |
| `departed` | 12 |
| `avg_depdelay_departed` | 5.50, over 12 flights |
| `overdue` | 3 |
| `avg_arrdelay_landed_prev60` | 9.89, over 27 flights that landed 18:00–18:59, all with an ArrDelay |
| `holiday` | 0 |
| estimated landed passengers | 4,443.66 |
| `pax_gap` | −132.47 |
| `any_cxl_div` | 1 (F9 2264 cancelled) |

**For your three hours later:** the logged code has an `explain(hour)` function that prints this same list for any hour.

### Logged

- [prompt_log.md](../prompt_log.md), row 6.
- [006_hourly_passengers_join.md](006_hourly_passengers_join.md), the full record.
