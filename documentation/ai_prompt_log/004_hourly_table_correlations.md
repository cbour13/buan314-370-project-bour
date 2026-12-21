# 004: Hourly LAS table for 2025, correlations and group averages (in memory)

| | |
|---|---|
| Date | 2026-12-21 |
| Assistant | Claude Code (VS Code extension), model Claude Opus 5.5 (`claude-opus-5-5`) |
| Summary row | [prompt_log.md, row 4](../prompt_log.md) |

## Prompt (verbatim)

```text
Context: You inspected the 14 BTS files in data/raw. My unit is one local hour at Harry Reid (Dest = LAS), for every hour of 2025. Build this hourly table in memory only. First confirm that a flight is scheduled to land the next day when CRSArrTime < CRSDepTime, by checking those flights against CRSElapsedTime. Scheduled arrival = FlightDate + CRSArrTime (+1 day under that rule). Actual arrival = scheduled arrival + ArrDelay minutes. Diverted flights with DivReachedDest = 1 land at scheduled arrival + DivArrDelay; other diverted and all canceled flights do not land. My numeric target is the arrival gap: flights landing in the hour minus flights scheduled to land in it. My yes/no target is whether any arrival scheduled in the hour was canceled or diverted (1 = yes).

Ask: For each hour, compute: scheduled arrivals; average scheduled distance; Southwest's share of scheduled arrivals; a holiday flag (1 on the 11 OPM 2025 federal holiday dates); and the average arrival delay and number of cancellations at LAS on the last complete day before 6 p.m. the evening before (two days before the target day). Build the correlation matrix of these numeric variables and both targets, rounded to two decimals. For hour of day, day of week and month, show the average of each target by group instead of a correlation. Then list the five variables most strongly correlated with each target, with the correlation and the number of hours used.

Constraints: Read only: build everything in memory and save nothing. Use only hours where both variables are present. Do not describe any correlation as causal.

Verify: Report total scheduled arrivals in the hourly table next to the 183,787 LAS rows dated 2025, and explain the difference. For the strongest correlate of each target, show a table of group averages so I can see it isn't driven by a few extreme hours.
```

## What the assistant did

1. **Wrote the main script** to the assistant's temporary scratch area, outside the project, and ran it from the project folder. It read the needed columns from all 14 raw files and kept the 213,072 rows with Dest = LAS. The script:
   - checked the next-day rule;
   - built the 8,760-hour table;
   - reconciled the totals;
   - computed the correlation matrix, the group averages, the top-five lists and the group-average tables.

   It took 15 seconds, and its output was copied to a temporary file at the same time.
2. **Asked web-lookup helper 1 at the same time** for the BTS carrier-code row for "WN" and OPM's 2025 holiday list. Its prompt is quoted verbatim below.
   - The assistant said: "The table is built. Every check you asked for came out clean except a handful of flights I want to look at before reporting."
3. **Ran a second, read-only script** to list the 11 next-day flights whose time-zone gap differed from their origin's usual gap that month, the 2 same-day flights with unusual gaps, and the months with no same-day flight to compare.
   - The same command also included a leftover, empty Python snippet that did nothing.
   - The assistant said: "Those exceptions are explained or isolated, and none of them changes how any 2025 flight is placed."
4. **Ran a third short step** that rebuilt the same table silently and printed the correlations to four decimals, to rank the ties in the top-five lists.
5. **Wrote this record, added row 4 to `prompt_log.md`, and wrote the reply.**

## Code that was run (verbatim)

**Main script**, run from the project folder as `python3 hourly_las.py`:

```python
import pandas as pd, numpy as np, glob, re, time
pd.set_option('display.width', 220); pd.set_option('display.max_columns', 40); pd.set_option('display.max_rows', 200)
t0 = time.time()
def ym(p):
    m = re.search(r'_(\d{4})_(\d{1,2})\.csv$', p); return int(m.group(1)), int(m.group(2))
files = sorted(glob.glob('data/raw/*.csv'), key=ym)
COLS = ['FlightDate','Reporting_Airline','Origin','Dest','CRSDepTime','CRSArrTime','ArrDelay',
        'Cancelled','Diverted','DivReachedDest','DivArrDelay','CRSElapsedTime','Distance']
las = pd.concat([d[d['Dest'] == 'LAS'] for d in (pd.read_csv(f, usecols=COLS, low_memory=False) for f in files)],
                ignore_index=True)
print(f'Files read: {len(files)} | LAS-bound rows (Dest == LAS): {len(las):,} | {time.time()-t0:.0f}s')

def to_min(hhmm): return (hhmm // 100) * 60 + hhmm % 100
las['fdate'] = pd.to_datetime(las['FlightDate'], format='%Y-%m-%d')
dep_m, arr_m = to_min(las['CRSDepTime']), to_min(las['CRSArrTime'])
las['next_day'] = las['CRSArrTime'] < las['CRSDepTime']
clock = arr_m - dep_m
las['off_same'] = las['CRSElapsedTime'] - clock            # origin clock minus LAS clock, if same day
las['off_next'] = las['CRSElapsedTime'] - (clock + 1440)   # ... if next day
las['ym'] = las['fdate'].dt.to_period('M')
VALID = [-180, -120, -60, 0, 60, 120, 180, 240]

print('\n=== 1. NEXT-DAY RULE CHECK ===')
nd, sd = las[las.next_day], las[~las.next_day]
print(f'Flights with CRSArrTime < CRSDepTime: {len(nd):,} of {len(las):,} | CRSElapsedTime missing among them: {nd.CRSElapsedTime.isna().sum()} | among all LAS rows: {las.CRSElapsedTime.isna().sum()}')
usual = (sd.dropna(subset=['off_same']).groupby(['Origin', 'ym'])['off_same']
           .agg(lambda s: s.mode().iloc[0]).rename('usual'))
ndu = nd.join(usual, on=['Origin', 'ym'])
match = ndu.off_next == ndu.usual
print(f"Next-day reading matches the origin's usual offset that month (from its same-day flights): {match.sum():,} of {ndu.usual.notna().sum():,} comparable; no same-day flight to compare: {ndu.usual.isna().sum()}")
print('Next-day flights, implied offset under the next-day reading (minutes):')
print(nd.off_next.value_counts(dropna=False).sort_index().to_string())
print(f'Under a same-day reading the implied offset would range {nd.off_same.min():.0f} to {nd.off_same.max():.0f} minutes.')
print('Same-day flights: offset is a whole hour from -3 h to +4 h:', int(sd.off_same.isin(VALID).sum()), 'of', len(sd),
      '| other values:', sd.off_same[~sd.off_same.isin(VALID)].value_counts(dropna=False).to_dict())
print('Same-day offsets, counts:', sd.off_same.value_counts().sort_index().to_dict())
print('Next-day flights by origin:')
print(ndu.groupby('Origin').agg(flights=('off_next', 'size'),
      next_day_offset=('off_next', lambda s: s.mode().iloc[0] if s.notna().any() else np.nan),
      usual_same_day_offset=('usual', lambda s: s.mode().iloc[0] if s.notna().any() else np.nan),
      matches=('off_next', lambda s: int((s == ndu.loc[s.index, 'usual']).sum())))
      .sort_values('flights', ascending=False).to_string())

print('\n=== 2. ARRIVAL TIMES ===')
las['sched'] = las['fdate'] + pd.to_timedelta(arr_m + 1440 * las['next_day'].astype(int), unit='m')
normal = (las.Cancelled == 0) & (las.Diverted == 0)
div_ok = (las.Diverted == 1) & (las.DivReachedDest == 1)
las['lands'] = normal | div_ok
delay = las['ArrDelay'].where(normal, las['DivArrDelay'].where(div_ok))
las['actual'] = las['sched'] + pd.to_timedelta(delay, unit='m')
print('Flights by outcome:', {'cancelled': int(las.Cancelled.sum()), 'diverted, reached LAS': int(div_ok.sum()),
      'diverted, did not reach LAS': int(((las.Diverted == 1) & (las.DivReachedDest != 1)).sum()), 'neither': int(normal.sum())})
print('Should land but delay is missing:', int((normal & las.ArrDelay.isna()).sum()), '(ArrDelay) |',
      int((div_ok & las.DivArrDelay.isna()).sum()), '(DivArrDelay)')

print('\n=== 3. HOURLY TABLE (2025, local clock hours) ===')
hours = pd.date_range('2025-01-01 00:00', '2025-12-31 23:00', freq='h')
las['sched_h'] = las['sched'].dt.floor('h'); las['act_h'] = las['actual'].dt.floor('h')
las['wn'] = (las.Reporting_Airline == 'WN').astype(int)
las['cxl_div'] = ((las.Cancelled == 1) | (las.Diverted == 1)).astype(int)
g = las.groupby('sched_h')
H = pd.DataFrame(index=hours)
H['scheduled'] = g.size().reindex(hours, fill_value=0)
H['landed'] = las[las.lands].groupby('act_h').size().reindex(hours, fill_value=0)
H['avg_distance'] = g['Distance'].mean().reindex(hours)
H['wn_share'] = g['wn'].mean().reindex(hours)
H['n_cxl_div'] = g['cxl_div'].sum().reindex(hours, fill_value=0)
H['arrival_gap'] = H.landed - H.scheduled
H['any_cxl_div'] = (H.n_cxl_div > 0).astype(int)
H['date'] = H.index.normalize()
HOL = pd.to_datetime(['2025-01-01', '2025-01-20', '2025-02-17', '2025-05-26', '2025-06-19', '2025-07-04',
                      '2025-09-01', '2025-10-13', '2025-11-11', '2025-11-27', '2025-12-25'])
print('Holiday dates:', ', '.join(f'{d.date()} {d.day_name()[:3]}' for d in HOL))
H['holiday'] = H.date.isin(HOL).astype(int)
las['sched_date'] = las['sched'].dt.normalize()
day = las.groupby('sched_date').agg(d2_avg_arr_delay=('ArrDelay', 'mean'), d2_delay_flights=('ArrDelay', 'count'),
                                    d2_cancellations=('Cancelled', 'sum'), d2_flights=('Cancelled', 'size'))
H['feat_date'] = H.date - pd.Timedelta(days=2)
H = H.join(day, on='feat_date')
print(f'Hours: {len(H):,} | hours with no scheduled arrival: {(H.scheduled == 0).sum():,} | holiday hours: {H.holiday.sum()}')
print(f'Feature days: {H.feat_date.min().date()} to {H.feat_date.max().date()} | flights per feature day: {H.d2_flights.min():.0f} to {H.d2_flights.max():.0f} | flights with ArrDelay per feature day: {H.d2_delay_flights.min():.0f} to {H.d2_delay_flights.max():.0f}')
NUM = ['scheduled', 'avg_distance', 'wn_share', 'holiday', 'd2_avg_arr_delay', 'd2_cancellations', 'arrival_gap', 'any_cxl_div']
print(H[NUM + ['landed']].describe().T.round(2).to_string())
for ts in ['2025-03-09 02:00', '2025-11-02 01:00']:
    print('DST clock hour', ts, H.loc[ts, ['scheduled', 'landed']].to_dict())

print('\n=== 4. VERIFY: SCHEDULED ARRIVALS VS ROWS DATED 2025 ===')
print('LAS rows dated 2025:', int((las.fdate.dt.year == 2025).sum()), '| scheduled arrivals in hourly table:', int(H.scheduled.sum()))
print(pd.crosstab(las.fdate.dt.year.rename('FlightDate year'), las.sched.dt.year.rename('scheduled arrival year')).to_string())
print('Overnight rows at the year edges:',
      {'dated 2024-12-31, scheduled 2025-01-01': int(((las.fdate == '2024-12-31') & (las.sched.dt.year == 2025)).sum()),
       'dated 2025-12-31, scheduled 2026-01-01': int(((las.fdate == '2025-12-31') & (las.sched.dt.year == 2026)).sum())})
L = las[las.lands]
print('Landings in hourly table:', int(H.landed.sum()), '| sum of arrival gap:', int(H.arrival_gap.sum()))
print(pd.crosstab(L.sched.dt.year.rename('scheduled year'), L.actual.dt.year.rename('landing year')).to_string())

print('\n=== 5. CORRELATION MATRIX (Pearson, pairwise complete hours) ===')
M = H[NUM].notna().astype(int); N = M.T @ M
C = H[NUM].corr()
print(C.round(2).to_string()); print('\nHours used per pair:'); print(N.to_string())

print('\n=== 6. TARGET AVERAGES BY GROUP ===')
H['hour_of_day'] = H.index.hour; H['dow_num'] = H.index.dayofweek; H['day_of_week'] = H.index.day_name(); H['month'] = H.index.month
for k in [['hour_of_day'], ['dow_num', 'day_of_week'], ['month']]:
    t = H.groupby(k).agg(hours=('arrival_gap', 'size'), avg_arrival_gap=('arrival_gap', 'mean'),
                         hours_any_cxl_div=('any_cxl_div', 'sum'), share_any_cxl_div=('any_cxl_div', 'mean'),
                         avg_scheduled=('scheduled', 'mean'))
    print(t.round(3).to_string(), '\n')

print('=== 7. TOP FIVE CORRELATES OF EACH TARGET (predictors only) ===')
PRED = NUM[:6]; best = {}
for t in ['arrival_gap', 'any_cxl_div']:
    r = C.loc[PRED, t]; o = r.abs().sort_values(ascending=False).index; best[t] = o[0]
    print(t); print(pd.DataFrame({'r': r[o].round(2), 'hours_used': N.loc[o, t]}).to_string(), '\n')
print('arrival_gap vs any_cxl_div: r =', round(C.loc['arrival_gap', 'any_cxl_div'], 2), '| hours', N.loc['arrival_gap', 'any_cxl_div'])

print('\n=== 8. GROUP AVERAGES FOR THE STRONGEST CORRELATE OF EACH TARGET ===')
for t, b in best.items():
    ok = H[b].notna() & H[t].notna(); x = H.loc[ok, b]
    grp = x if x.nunique() <= 12 else pd.qcut(x, 10, duplicates='drop')
    agg = dict(hours=(t, 'size'), **{f'avg_{b}': (b, 'mean')}, **{f'avg_{t}': (t, 'mean')}, **{f'median_{t}': (t, 'median')})
    if t == 'any_cxl_div': agg['hours_yes'] = (t, 'sum')
    else: agg.update(min_gap=(t, 'min'), max_gap=(t, 'max'))
    print(f'{t} by {"value" if x.nunique() <= 12 else "decile"} of {b} (r = {C.loc[b, t]:.2f}, hours = {int(ok.sum())})')
    print(H[ok].groupby(grp, observed=True).agg(**agg).round(3).to_string(), '\n')
print(f'done in {time.time()-t0:.0f}s')
```

**Check of the flights that didn't fit the pattern**, run the same way:

```python
import pandas as pd, numpy as np, glob, re
pd.set_option('display.width', 220); pd.set_option('display.max_columns', 40)
def ym(p):
    m = re.search(r'_(\d{4})_(\d{1,2})\.csv$', p); return int(m.group(1)), int(m.group(2))
files = sorted(glob.glob('data/raw/*.csv'), key=ym)
COLS = ['FlightDate','Reporting_Airline','Flight_Number_Reporting_Airline','Origin','Dest','CRSDepTime','CRSArrTime',
        'CRSElapsedTime','DepTime','ArrTime','ArrDelay','Cancelled','Diverted']
las = pd.concat([d[d['Dest'] == 'LAS'] for d in (pd.read_csv(f, usecols=COLS, low_memory=False) for f in files)], ignore_index=True)
to_min = lambda h: (h // 100) * 60 + h % 100
las['fdate'] = pd.to_datetime(las.FlightDate); las['ym'] = las.fdate.dt.to_period('M')
clock = to_min(las.CRSArrTime) - to_min(las.CRSDepTime)
las['next_day'] = las.CRSArrTime < las.CRSDepTime
las['off_same'] = las.CRSElapsedTime - clock; las['off_next'] = las.CRSElapsedTime - (clock + 1440)
sd, nd = las[~las.next_day], las[las.next_day]
usual = sd.groupby(['Origin','ym'])['off_same'].agg(lambda s: s.mode().iloc[0]).rename('usual')
ndu = nd.join(usual, on=['Origin','ym'])
SHOW = ['FlightDate','Reporting_Airline','Flight_Number_Reporting_Airline','Origin','CRSDepTime','CRSArrTime','CRSElapsedTime','off_next','usual','Cancelled']
print('=== Next-day flights whose offset differs from the origin\'s usual offset that month ===')
print(ndu[ndu.usual.notna() & (ndu.off_next != ndu.usual)][SHOW].to_string())
print('\n=== Same-day flights with an offset that is not a whole hour from -3 h to +3 h ===')
print(sd[~sd.off_same.isin([-180,-120,-60,0,60,120,180])][SHOW[:7] + ['off_same']].to_string())
print('\n=== Origins with no same-day flight in some months: next-day offsets by month ===')
x = ndu[ndu.usual.isna()]
print(x.groupby(['Origin','ym']).off_next.agg(['size', lambda s: sorted(s.unique())]).to_string())
```

**Four-decimal ranking**, run with `python3 - <path to the main script>`:

```python
import sys, io, runpy, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(sys.argv[1])          # rebuild the same hourly table in memory, silently
C, N, PRED = g['C'], g['N'], g['PRED']
for t in ['arrival_gap', 'any_cxl_div']:
    r = C.loc[PRED, t]; o = r.abs().sort_values(ascending=False).index
    print(t, '| r to 4 decimals, ranked by absolute value:', ', '.join(f'{v} {r[v]:+.4f} (n={N.loc[v, t]})' for v in o))
```

## Output (verbatim)

<details>
<summary>Main script output</summary>

```text
Files read: 14 | LAS-bound rows (Dest == LAS): 213,072 | 15s

=== 1. NEXT-DAY RULE CHECK ===
Flights with CRSArrTime < CRSDepTime: 3,919 of 213,072 | CRSElapsedTime missing among them: 0 | among all LAS rows: 0
Next-day reading matches the origin's usual offset that month (from its same-day flights): 3,297 of 3,308 comparable; no same-day flight to compare: 611
Next-day flights, implied offset under the next-day reading (minutes):
off_next
-1469.0       1
-180.0     1012
-120.0      553
-60.0       132
 0.0        754
 60.0        19
 120.0      492
 180.0      956
Under a same-day reading the implied offset would range -29 to 1620 minutes.
Same-day flights: offset is a whole hour from -3 h to +4 h: 209152 of 209153 | other values: {92.0: 1}
Same-day offsets, counts: {-180.0: 1364, -120.0: 1135, -60.0: 4, 0.0: 84450, 60.0: 24759, 92.0: 1, 120.0: 53860, 180.0: 43579, 240.0: 1}
Next-day flights by origin:
        flights  next_day_offset  usual_same_day_offset  matches
Origin                                                          
HNL         726           -180.0                 -180.0      718
SFO         562              0.0                    0.0      562
JFK         439            180.0                  180.0      439
KOA         299           -180.0                 -180.0       23
OGG         299           -180.0                 -180.0      298
LIH         241           -180.0                 -180.0       26
ATL         193            180.0                  180.0      193
LAX         141              0.0                    0.0      141
ANC         133            -60.0                  -60.0       13
ORD         129            120.0                  120.0      129
BNA         108            120.0                  120.0      108
STL          80            120.0                  120.0       80
FLL          72            180.0                  180.0       72
DFW          57            120.0                  120.0       57
IAD          55            180.0                  180.0       55
HOU          55            120.0                  120.0       55
MDW          50            120.0                  120.0       50
DTW          49            180.0                  180.0       49
BOS          48            180.0                  180.0       48
SEA          42              0.0                    0.0       42
PHL          39            180.0                  180.0       39
BWI          24            180.0                  180.0       24
MCO          16            180.0                  180.0       16
SLC          13             60.0                   60.0       13
TPA          11            180.0                  180.0       11
MIA          10            180.0                  180.0       10
MCI           8            120.0                  120.0        8
DEN           5             60.0                   60.0        5
SMF           4              0.0                    0.0        4
MSY           3            120.0                  120.0        3
OAK           2              0.0                    0.0        2
PHX           2          -1469.0                   60.0        1
ONT           1              0.0                    0.0        1
PDX           1              0.0                    0.0        1
CMH           1            120.0                  180.0        0
AUS           1            120.0                  120.0        1

=== 2. ARRIVAL TIMES ===
Flights by outcome: {'cancelled': 1720, 'diverted, reached LAS': 252, 'diverted, did not reach LAS': 18, 'neither': 211082}
Should land but delay is missing: 0 (ArrDelay) | 0 (DivArrDelay)

=== 3. HOURLY TABLE (2025, local clock hours) ===
Holiday dates: 2025-01-01 Wed, 2025-01-20 Mon, 2025-02-17 Mon, 2025-05-26 Mon, 2025-06-19 Thu, 2025-07-04 Fri, 2025-09-01 Mon, 2025-10-13 Mon, 2025-11-11 Tue, 2025-11-27 Thu, 2025-12-25 Thu
Hours: 8,760 | hours with no scheduled arrival: 1,508 | holiday hours: 264
Feature days: 2024-12-30 to 2025-12-29 | flights per feature day: 307 to 601 | flights with ArrDelay per feature day: 307 to 597
                   count     mean     std     min     25%     50%      75%     max
scheduled         8760.0    20.98   13.39    0.00    7.00   25.00    31.00    54.0
avg_distance      7252.0  1076.61  388.98  236.00  888.48  999.29  1130.68  2762.0
wn_share          7252.0     0.47    0.22    0.00    0.36    0.47     0.57     1.0
holiday           8760.0     0.03    0.17    0.00    0.00    0.00     0.00     1.0
d2_avg_arr_delay  8760.0     5.21   12.63  -16.52   -2.89    3.21    10.33   111.3
d2_cancellations  8760.0     3.82    6.46    0.00    0.00    2.00     4.00    66.0
arrival_gap       8760.0    -0.16    4.48  -38.00   -3.00    0.00     2.00    34.0
any_cxl_div       8760.0     0.13    0.33    0.00    0.00    0.00     0.00     1.0
landed            8760.0    20.82   12.49    0.00   10.00   24.00    30.00    54.0
DST clock hour 2025-03-09 02:00 {'scheduled': 0, 'landed': 0}
DST clock hour 2025-11-02 01:00 {'scheduled': 0, 'landed': 1}

=== 4. VERIFY: SCHEDULED ARRIVALS VS ROWS DATED 2025 ===
LAS rows dated 2025: 183787 | scheduled arrivals in hourly table: 183780
scheduled arrival year   2024    2025   2026
FlightDate year                             
2024                    15575       1      0
2025                        0  183779      8
2026                        0       0  13709
Overnight rows at the year edges: {'dated 2024-12-31, scheduled 2025-01-01': 1, 'dated 2025-12-31, scheduled 2026-01-01': 8}
Landings in hourly table: 182372 | sum of arrival gap: -1408
landing year     2024    2025   2026
scheduled year                      
2024            15507       5      0
2025                1  182367      2
2026                0       0  13452

=== 5. CORRELATION MATRIX (Pearson, pairwise complete hours) ===
                  scheduled  avg_distance  wn_share  holiday  d2_avg_arr_delay  d2_cancellations  arrival_gap  any_cxl_div
scheduled              1.00         -0.47     -0.02    -0.01             -0.04             -0.02        -0.36         0.24
avg_distance          -0.47          1.00      0.15    -0.00              0.02              0.01        -0.02        -0.07
wn_share              -0.02          0.15      1.00    -0.00              0.02             -0.00        -0.01        -0.06
holiday               -0.01         -0.00     -0.00     1.00              0.02              0.03         0.01         0.01
d2_avg_arr_delay      -0.04          0.02      0.02     0.02              1.00              0.53         0.01         0.03
d2_cancellations      -0.02          0.01     -0.00     0.03              0.53              1.00        -0.01         0.12
arrival_gap           -0.36         -0.02     -0.01     0.01              0.01             -0.01         1.00        -0.16
any_cxl_div            0.24         -0.07     -0.06     0.01              0.03              0.12        -0.16         1.00

Hours used per pair:
                  scheduled  avg_distance  wn_share  holiday  d2_avg_arr_delay  d2_cancellations  arrival_gap  any_cxl_div
scheduled              8760          7252      7252     8760              8760              8760         8760         8760
avg_distance           7252          7252      7252     7252              7252              7252         7252         7252
wn_share               7252          7252      7252     7252              7252              7252         7252         7252
holiday                8760          7252      7252     8760              8760              8760         8760         8760
d2_avg_arr_delay       8760          7252      7252     8760              8760              8760         8760         8760
d2_cancellations       8760          7252      7252     8760              8760              8760         8760         8760
arrival_gap            8760          7252      7252     8760              8760              8760         8760         8760
any_cxl_div            8760          7252      7252     8760              8760              8760         8760         8760

=== 6. TARGET AVERAGES BY GROUP ===
             hours  avg_arrival_gap  hours_any_cxl_div  share_any_cxl_div  avg_scheduled
hour_of_day                                                                             
0              365            3.932                 27              0.074          5.195
1              365            2.126                  1              0.003          0.145
2              365            0.690                  0              0.000          0.005
3              365            0.178                  0              0.000          0.011
4              365            1.449                  0              0.000          0.000
5              365           -1.252                  6              0.016          2.693
6              365            3.874                 21              0.058         11.742
7              365            0.685                 40              0.110         25.055
8              365           -0.271                 47              0.129         29.636
9              365           -2.447                 70              0.192         33.299
10             365           -0.937                 51              0.140         28.797
11             365           -2.247                 63              0.173         29.148
12             365           -0.523                 56              0.153         28.504
13             365           -0.052                 42              0.115         25.225
14             365           -2.485                 64              0.175         30.597
15             365            0.512                 57              0.156         24.225
16             365           -1.682                 60              0.164         29.836
17             365           -1.142                 53              0.145         29.342
18             365           -0.562                 67              0.184         29.773
19             365            0.285                 64              0.175         27.729
20             365           -1.381                 86              0.236         32.430
21             365           -0.726                 86              0.236         30.603
22             365            0.556                 83              0.227         26.033
23             365           -2.438                 69              0.189         23.485 

                     hours  avg_arrival_gap  hours_any_cxl_div  share_any_cxl_div  avg_scheduled
dow_num day_of_week                                                                             
0       Monday        1248           -0.147                188              0.151         23.070
1       Tuesday       1248            0.171                127              0.102         18.737
2       Wednesday     1272           -0.101                105              0.083         18.719
3       Thursday      1248           -0.593                187              0.150         22.750
4       Friday        1248           -0.094                217              0.174         22.952
5       Saturday      1248            0.136                113              0.091         17.709
6       Sunday        1248           -0.500                176              0.141         22.963 

       hours  avg_arrival_gap  hours_any_cxl_div  share_any_cxl_div  avg_scheduled
month                                                                             
1        744           -0.239                130              0.175         20.160
2        672           -0.195                 78              0.116         21.088
3        744           -0.177                 83              0.112         22.112
4        720           -0.050                 60              0.083         22.272
5        744           -0.113                 88              0.118         22.458
6        720           -0.204                111              0.154         21.915
7        744           -0.254                148              0.199         21.138
8        744           -0.065                 65              0.087         20.059
9        720           -0.082                 54              0.075         20.007
10       744           -0.075                 62              0.083         20.969
11       720           -0.374                155              0.215         20.042
12       744           -0.106                 79              0.106         19.554 

=== 7. TOP FIVE CORRELATES OF EACH TARGET (predictors only) ===
arrival_gap
                     r  hours_used
scheduled        -0.36        8760
avg_distance     -0.02        7252
wn_share         -0.01        7252
holiday           0.01        8760
d2_cancellations -0.01        8760
d2_avg_arr_delay  0.01        8760 

any_cxl_div
                     r  hours_used
scheduled         0.24        8760
d2_cancellations  0.12        8760
avg_distance     -0.07        7252
wn_share         -0.06        7252
d2_avg_arr_delay  0.03        8760
holiday           0.01        8760 

arrival_gap vs any_cxl_div: r = -0.16 | hours 8760

=== 8. GROUP AVERAGES FOR THE STRONGEST CORRELATE OF EACH TARGET ===
arrival_gap by decile of scheduled (r = -0.36, hours = 8760)
               hours  avg_scheduled  avg_arrival_gap  median_arrival_gap  min_gap  max_gap
scheduled                                                                                 
(-0.001, 3.0]   1796          0.364            1.062                 0.0       -3       32
(3.0, 15.0]      863          8.045            2.501                 2.0       -6       34
(15.0, 21.0]     880         18.960            1.599                 2.0      -11       25
(21.0, 25.0]    1083         23.579            1.004                 1.0      -17       23
(25.0, 27.0]     690         26.575            0.019                 0.0      -13       22
(27.0, 30.0]     995         28.926           -0.542                -1.0      -16       16
(30.0, 33.0]     962         31.995           -1.849                -2.0      -21       22
(33.0, 36.0]     743         34.879           -3.040                -3.0      -21       13
(36.0, 54.0]     748         40.309           -4.551                -4.0      -38        9 

any_cxl_div by decile of scheduled (r = 0.24, hours = 8760)
               hours  avg_scheduled  avg_any_cxl_div  median_any_cxl_div  hours_yes
scheduled                                                                          
(-0.001, 3.0]   1796          0.364            0.003                 0.0          5
(3.0, 15.0]      863          8.045            0.064                 0.0         55
(15.0, 21.0]     880         18.960            0.115                 0.0        101
(21.0, 25.0]    1083         23.579            0.149                 0.0        161
(25.0, 27.0]     690         26.575            0.125                 0.0         86
(27.0, 30.0]     995         28.926            0.169                 0.0        168
(30.0, 33.0]     962         31.995            0.198                 0.0        190
(33.0, 36.0]     743         34.879            0.203                 0.0        151
(36.0, 54.0]     748         40.309            0.262                 0.0        196 

done in 15s
```

</details>

<details>
<summary>Check output</summary>

```text
=== Next-day flights whose offset differs from the origin's usual offset that month ===
        FlightDate Reporting_Airline  Flight_Number_Reporting_Airline Origin  CRSDepTime  CRSArrTime  CRSElapsedTime  off_next  usual  Cancelled
59941   2025-03-01                HA                                8    HNL        2315         655           340.0    -120.0 -180.0        0.0
59942   2025-03-02                HA                                8    HNL        2315         655           340.0    -120.0 -180.0        0.0
59943   2025-03-03                HA                                8    HNL        2315         655           340.0    -120.0 -180.0        0.0
59944   2025-03-04                HA                                8    HNL        2315         655           340.0    -120.0 -180.0        0.0
59945   2025-03-05                HA                                8    HNL        2315         655           340.0    -120.0 -180.0        0.0
59946   2025-03-06                HA                                8    HNL        2315         655           340.0    -120.0 -180.0        0.0
59947   2025-03-07                HA                                8    HNL        2315         655           340.0    -120.0 -180.0        0.0
60730   2025-03-08                NK                              750    CMH        2201          40           279.0     120.0  180.0        0.0
180495  2025-11-01                WN                             1429    HNL        1945         340           295.0    -180.0 -120.0        0.0
180549  2025-11-01                WN                             5914    OGG        1950         325           275.0    -180.0 -120.0        0.0
204936  2026-01-01                WN                             1067    PHX        2140        2105           -64.0   -1469.0   60.0        0.0

=== Same-day flights with an offset that is not a whole hour from -3 h to +3 h ===
        FlightDate Reporting_Airline  Flight_Number_Reporting_Airline Origin  CRSDepTime  CRSArrTime  CRSElapsedTime  off_same
57073   2025-03-08                DL                              766    DTW        1625        1800           335.0     240.0
122696  2025-07-09                F9                             4891    ATL        1030        1321           263.0      92.0

=== Origins with no same-day flight in some months: next-day offsets by month ===
                size        <lambda_0>
Origin ym                             
ANC    2024-12     9           [-60.0]
       2025-01     2           [-60.0]
       2025-02     5           [-60.0]
       2025-03     9           [-60.0]
       2025-04     8           [-60.0]
       2025-05     9           [-60.0]
       2025-06     9           [-60.0]
       2025-07     8           [-60.0]
       2025-08    10           [-60.0]
       2025-09     8           [-60.0]
       2025-11    21      [-60.0, 0.0]
       2025-12    16           [-60.0]
       2026-01     6           [-60.0]
KOA    2025-05    31          [-180.0]
       2025-06    30          [-180.0]
       2025-07    31          [-180.0]
       2025-08    31          [-180.0]
       2025-09    30          [-180.0]
       2025-10    31          [-180.0]
       2025-11    30  [-180.0, -120.0]
       2025-12    31          [-120.0]
       2026-01    31          [-120.0]
LIH    2025-07    31          [-180.0]
       2025-08    31          [-180.0]
       2025-09    30          [-180.0]
       2025-10    31          [-180.0]
       2025-11    30  [-180.0, -120.0]
       2025-12    31          [-120.0]
       2026-01    31          [-120.0]
```

</details>

<details>
<summary>Four-decimal ranking output</summary>

```text
arrival_gap | r to 4 decimals, ranked by absolute value: scheduled -0.3609 (n=8760), avg_distance -0.0158 (n=7252), wn_share -0.0122 (n=7252), holiday +0.0075 (n=8760), d2_cancellations -0.0064 (n=8760), d2_avg_arr_delay +0.0064 (n=8760)
any_cxl_div | r to 4 decimals, ranked by absolute value: scheduled +0.2399 (n=8760), d2_cancellations +0.1178 (n=8760), avg_distance -0.0656 (n=7252), wn_share -0.0599 (n=7252), d2_avg_arr_delay +0.0286 (n=8760), holiday +0.0089 (n=8760)
```

</details>

## Prompt sent to web-lookup helper 1 (verbatim)

```text
Two more verbatim lookups, please. (1) On the BTS download page https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr, follow the "Get Lookup Table" link for the Reporting_Airline field (the unique-carrier lookup, likely L_UNIQUE_CARRIERS) and quote verbatim the row for code "WN", with the URL. (2) From the U.S. Office of Personnel Management (OPM) federal holidays page for 2025 (try https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/#url=2025, or whatever OPM page or PDF lists the 2025 holidays), quote verbatim each 2025 holiday's date and name, with the URL. Say how many dates are listed, and quote any note on that page about Inauguration Day or about any extra 2025 closures (for example, around Christmas). If OPM pages refuse automated access, say so and don't substitute another site.
```

## What the helper reported (summary)

- **BTS carrier lookup** (https://www.transtats.bts.gov/Download_Lookup.asp?Y11x72=Y_haVdhR_PNeeVRef): `"WN","Southwest Airlines Co."`.
- **OPM 2025 holiday table** (https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/#url=2025): 12 rows on 11 distinct dates, because 20 January is listed twice, as "Birthday of Martin Luther King, Jr." and "Inauguration Day".
  - The rows: Wednesday, January 01, New Year's Day; Monday, January 20, Birthday of Martin Luther King, Jr.; Monday, January 20, Inauguration Day; Monday, February 17, Washington's Birthday; Monday, May 26, Memorial Day; Thursday, June 19, Juneteenth National Independence Day; Friday, July 04, Independence Day; Monday, September 01, Labor Day; Monday, October 13, Columbus Day; Tuesday, November 11, Veterans Day; Thursday, November 27, Thanksgiving Day; Thursday, December 25, Christmas Day.
  - The Inauguration Day note says that holiday applies to federal employees in the Washington, DC, area.
  - The page lists no extra 2025 closures.
- These 11 dates match the ones the script used.

## Files created or changed

- Created: `documentation/ai_prompt_log/004_hourly_table_correlations.md` (this record)
- Changed: `documentation/prompt_log.md` (row 4)
- Nothing in `data/`, `output/` or `scripts/`. The scripts and their outputs were kept in the assistant's temporary scratch area outside the project.

## Assumptions and deviations

- **Logging versus "save nothing".** The prompt said "save nothing", but the student's CLAUDE.md requires a log entry after every prompt, and request 003 asked for everything to be logged. So the two log files were written, and nothing else.
- **"At LAS"** for the two-days-before figures was read as flights arriving at LAS (Dest = LAS), grouped by scheduled arrival date. Departures from LAS aren't counted.
- **The two-days-before average delay** uses ArrDelay only, so diverted flights are left out. The dictionary says "The ArrDelay column remains NULL for all diverted flights."
- **Hours with no scheduled arrival** (1,508 of them) get 0 on the yes/no target, because none of their scheduled arrivals was cancelled or diverted. Their average distance and Southwest share are left missing, not filled in.
- **Hours are local clock hours.** The clock hour 2:00 on 9 March didn't exist, and it has 0 flights. The clock hour 1:00 on 2 November happened twice; it has 0 scheduled arrivals and 1 landing.
- **The month-by-month offset comparison** didn't allow for clock changes partway through a month. That produced 9 false mismatches, all Hawaii flights dated 1–7 March and 1 November, which the second script explained.
- **The top-five lists** rank ties on unrounded values. For the arrival gap, 5th and 6th tie even at four decimals.
- **The strongest-correlate table** uses tenths of scheduled arrivals. Because so many hours share the same count, only 9 groups formed.
- **No findings were interpreted,** as CLAUDE.md asks, and no correlation was described as causal.

## Reply (verbatim; links adjusted to work from this folder)

I built the hourly table in memory and ran everything you asked for. The only things written to the project are the two log entries your CLAUDE.md requires. The code ran from my temporary scratch area outside the project, and it's copied word for word into the log.

### 1. The next-day rule holds

For each flight, CRSElapsedTime ("CRS Elapsed Time of Flight, in Minutes") minus the clock difference between departure and arrival gives the time-zone gap between the origin and Las Vegas. If a flight with CRSArrTime < CRSDepTime really lands the next day, adding 24 hours to its clock difference should leave an ordinary whole-hour gap.

| Check, LAS-bound flights in all 14 files | Flights |
|---|---:|
| All LAS-bound rows | 213,072 |
| CRSArrTime < CRSDepTime | 3,919 |
| … whose next-day reading leaves a whole-hour gap of −3 h to +3 h | 3,918 |
| … whose gap matches the one the same origin's same-day flights show that month | 3,297 of the 3,308 that can be compared |
| … with no same-day flight from that origin that month to compare (KOA, LIH, ANC) | 611 |

- **Under a same-day reading**, the gap for these 3,919 flights would run from −29 to 1,620 minutes, which no time zone allows.
- **The 11 that don't match their origin's usual gap:**
  - 9 are Hawaii flights (HNL, OGG) dated 1–7 March and 1 November. Those dates fall just before the clocks changed on 9 March and 2 November, and their gaps match what those airports show on the other side of the change.
  - 1 is a Columbus (CMH) flight on 8 March whose CRSElapsedTime is one hour shorter than its schedule implies. Under your rule it lands at 00:40 on 9 March.
  - 1 is a Phoenix flight dated 1 January 2026, outside your year, with a CRSElapsedTime of −64 minutes.
- **The reverse also holds.** None of the 209,153 flights with CRSArrTime ≥ CRSDepTime looks like a next-day arrival: all have gaps between −3 h and +4 h.

So I applied the rule exactly as you stated it.

### 2. How the hourly table was built

There is one row per local clock hour at LAS, from 1 January 00:00 to 31 December 23:00: **8,760 hours**. The dictionary gives every time as "local time: hhmm".

- **Flights used.** All 213,072 LAS-bound rows from the 14 files:
  - 211,082 neither cancelled nor diverted;
  - 1,720 cancelled;
  - 252 diverted that reached LAS;
  - 18 diverted that didn't.

  Every flight that should land had its delay value; none was missing.
- **Delay columns.**
  - ArrDelay: "Difference in minutes between scheduled and actual arrival time. Early arrivals show negative numbers."
  - DivArrDelay: "Difference in minutes between scheduled and actual arrival time for a diverted flight reaching scheduled destination."
- **Scheduled arrivals.** Flights scheduled to land in the hour, including those later cancelled or diverted.
- **Average scheduled distance.** Mean of Distance ("Distance between airports (miles)") over the hour's scheduled arrivals.
- **Southwest share.** Share of the hour's scheduled arrivals with Reporting_Airline = WN. The BTS carrier lookup reads: "WN","Southwest Airlines Co.".
- **Holiday flag.** OPM's 2025 table has 12 rows on 11 dates, because 20 January is listed twice: "Birthday of Martin Luther King, Jr." and "Inauguration Day". The dates are 1 Jan, 20 Jan, 17 Feb, 26 May, 19 Jun, 4 Jul, 1 Sep, 13 Oct, 11 Nov, 27 Nov and 25 Dec, which gives 264 flagged hours.
- **Two days before.** Flights scheduled to land at LAS on the day two days before the target day, covering 30 Dec 2024 to 29 Dec 2025:
  - their average ArrDelay, from 307–597 flights per day;
  - their number of cancellations.

  Each value repeats across all 24 hours of the target day.

Three choices were mine. Correct me if you meant otherwise:
- **"At LAS"** means flights arriving at LAS, grouped by scheduled arrival date. Departures from LAS aren't counted.
- **The two-days-before average delay** uses ArrDelay only, so diverted flights are left out ("The ArrDelay column remains NULL for all diverted flights").
- **The 1,508 hours with nothing scheduled** get 0 on the yes/no target, because none of their scheduled arrivals was cancelled or diverted. Those hours have no average distance or Southwest share, so any pair involving those two uses the remaining 7,252 hours.

**Clock changes:** 2:00 on 9 March didn't exist, and it has 0 flights. 1:00 on 2 November happened twice; it has 0 scheduled arrivals and 1 landing.

### 3. Scheduled arrivals vs the 183,787 rows dated 2025

| | Flights |
|---|---:|
| LAS rows with FlightDate in 2025 | 183,787 |
| + dated 31 Dec 2024, scheduled to land after midnight on 1 Jan 2025 | +1 |
| − dated 31 Dec 2025, scheduled to land after midnight on 1 Jan 2026 | −8 |
| **= scheduled arrivals in the hourly table** | **183,780** |

The difference of 7 comes entirely from overnight flights at the two ends of the year, which FlightDate places on their departure day. No flight dated January 2026 is scheduled to land in 2025.

For landings, the table holds 182,372, so the arrival gap sums to −1,408:
- 1,410 flights scheduled in 2025 didn't land.
- 3 more landed outside 2025: 1 just before midnight on 31 Dec 2024, and 2 after midnight on 1 Jan 2026.
- 5 flights scheduled in 2024 landed in 2025.

### 4. Correlation matrix

Pearson correlations, rounded to two decimals. "Two days before" is abbreviated "D−2".

| | Scheduled | Avg distance | Southwest share | Holiday | D−2 avg delay | D−2 cancellations | Arrival gap | Any cxl/div |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Scheduled arrivals | 1.00 | −0.47 | −0.02 | −0.01 | −0.04 | −0.02 | −0.36 | 0.24 |
| Avg scheduled distance | −0.47 | 1.00 | 0.15 | −0.00 | 0.02 | 0.01 | −0.02 | −0.07 |
| Southwest share | −0.02 | 0.15 | 1.00 | −0.00 | 0.02 | −0.00 | −0.01 | −0.06 |
| Holiday | −0.01 | −0.00 | −0.00 | 1.00 | 0.02 | 0.03 | 0.01 | 0.01 |
| D−2 avg arrival delay | −0.04 | 0.02 | 0.02 | 0.02 | 1.00 | 0.53 | 0.01 | 0.03 |
| D−2 cancellations | −0.02 | 0.01 | −0.00 | 0.03 | 0.53 | 1.00 | −0.01 | 0.12 |
| **Arrival gap** | −0.36 | −0.02 | −0.01 | 0.01 | 0.01 | −0.01 | 1.00 | −0.16 |
| **Any cancellation or diversion** | 0.24 | −0.07 | −0.06 | 0.01 | 0.03 | 0.12 | −0.16 | 1.00 |

**Hours used:** 7,252 for every pair involving average distance or Southwest share, and 8,760 for every other pair. A "−0.00" is a small negative value that rounds to zero.

### 5. Targets by hour of day, day of week and month

The arrival gap is flights landed minus flights scheduled. "Any" means the hour had at least one scheduled arrival cancelled or diverted. Across the year, 1,113 of 8,760 hours (12.7%) did.

**Hour of day** (365 hours each)

| Hour | Avg gap | Any: hours (share) |
|---:|---:|---:|
| 0 | 3.93 | 27 (7.4%) |
| 1 | 2.13 | 1 (0.3%) |
| 2 | 0.69 | 0 (0.0%) |
| 3 | 0.18 | 0 (0.0%) |
| 4 | 1.45 | 0 (0.0%) |
| 5 | −1.25 | 6 (1.6%) |
| 6 | 3.87 | 21 (5.8%) |
| 7 | 0.68 | 40 (11.0%) |
| 8 | −0.27 | 47 (12.9%) |
| 9 | −2.45 | 70 (19.2%) |
| 10 | −0.94 | 51 (14.0%) |
| 11 | −2.25 | 63 (17.3%) |
| 12 | −0.52 | 56 (15.3%) |
| 13 | −0.05 | 42 (11.5%) |
| 14 | −2.48 | 64 (17.5%) |
| 15 | 0.51 | 57 (15.6%) |
| 16 | −1.68 | 60 (16.4%) |
| 17 | −1.14 | 53 (14.5%) |
| 18 | −0.56 | 67 (18.4%) |
| 19 | 0.28 | 64 (17.5%) |
| 20 | −1.38 | 86 (23.6%) |
| 21 | −0.73 | 86 (23.6%) |
| 22 | 0.56 | 83 (22.7%) |
| 23 | −2.44 | 69 (18.9%) |

**Day of week**

| Day | Hours | Avg gap | Any: hours (share) |
|---|---:|---:|---:|
| Monday | 1,248 | −0.15 | 188 (15.1%) |
| Tuesday | 1,248 | 0.17 | 127 (10.2%) |
| Wednesday | 1,272 | −0.10 | 105 (8.3%) |
| Thursday | 1,248 | −0.59 | 187 (15.0%) |
| Friday | 1,248 | −0.09 | 217 (17.4%) |
| Saturday | 1,248 | 0.14 | 113 (9.1%) |
| Sunday | 1,248 | −0.50 | 176 (14.1%) |

**Month**

| Month | Hours | Avg gap | Any: hours (share) |
|---:|---:|---:|---:|
| 1 | 744 | −0.24 | 130 (17.5%) |
| 2 | 672 | −0.19 | 78 (11.6%) |
| 3 | 744 | −0.18 | 83 (11.2%) |
| 4 | 720 | −0.05 | 60 (8.3%) |
| 5 | 744 | −0.11 | 88 (11.8%) |
| 6 | 720 | −0.20 | 111 (15.4%) |
| 7 | 744 | −0.25 | 148 (19.9%) |
| 8 | 744 | −0.06 | 65 (8.7%) |
| 9 | 720 | −0.08 | 54 (7.5%) |
| 10 | 744 | −0.08 | 62 (8.3%) |
| 11 | 720 | −0.37 | 155 (21.5%) |
| 12 | 744 | −0.11 | 79 (10.6%) |

### 6. Five variables most correlated with each target

Ranked by the size of the correlation, ignoring its sign. Ties at two decimals were ranked on unrounded values.

| Rank | Arrival gap | r | Hours | Any cancellation or diversion | r | Hours |
|---:|---|---:|---:|---|---:|---:|
| 1 | Scheduled arrivals | −0.36 | 8,760 | Scheduled arrivals | 0.24 | 8,760 |
| 2 | Avg scheduled distance | −0.02 | 7,252 | D−2 cancellations | 0.12 | 8,760 |
| 3 | Southwest share | −0.01 | 7,252 | Avg scheduled distance | −0.07 | 7,252 |
| 4 | Holiday | 0.01 | 8,760 | Southwest share | −0.06 | 7,252 |
| 5 | D−2 cancellations | −0.01 | 8,760 | D−2 avg arrival delay | 0.03 | 8,760 |
| Left out | D−2 avg arrival delay | 0.01 | 8,760 | Holiday | 0.01 | 8,760 |

- **Tie for the arrival gap:** 5th and 6th place tie even at four decimals (−0.0064 and +0.0064).
- **The two targets with each other:** r = −0.16 over 8,760 hours.

### 7. Group averages for the strongest correlate: scheduled arrivals, for both targets

The hours are split into tenths by scheduled arrivals. Many hours share the same count, especially zero, so there are 9 groups of unequal size rather than 10.

| Scheduled arrivals | Hours | Avg scheduled | Avg gap | Median gap | Lowest gap | Highest gap | Any: hours (share) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0–3 | 1,796 | 0.4 | 1.06 | 0 | −3 | 32 | 5 (0.3%) |
| 4–15 | 863 | 8.0 | 2.50 | 2 | −6 | 34 | 55 (6.4%) |
| 16–21 | 880 | 19.0 | 1.60 | 2 | −11 | 25 | 101 (11.5%) |
| 22–25 | 1,083 | 23.6 | 1.00 | 1 | −17 | 23 | 161 (14.9%) |
| 26–27 | 690 | 26.6 | 0.02 | 0 | −13 | 22 | 86 (12.5%) |
| 28–30 | 995 | 28.9 | −0.54 | −1 | −16 | 16 | 168 (16.9%) |
| 31–33 | 962 | 32.0 | −1.85 | −2 | −21 | 22 | 190 (19.8%) |
| 34–36 | 743 | 34.9 | −3.04 | −3 | −21 | 13 | 151 (20.3%) |
| 37–54 | 748 | 40.3 | −4.55 | −4 | −38 | 9 | 196 (26.2%) |

Each group holds 690–1,796 hours. The median, lowest and highest columns let you compare single extreme hours with each group's average.

### Logged

- **Prompt log:** row 4 in [prompt_log.md](../prompt_log.md).
- **Full record:** [004_hourly_table_correlations.md](004_hourly_table_correlations.md), with all three pieces of code and their full output.
- **Keeping the table:** your CLAUDE.md says changes to the data belong in a numbered script, so when you want to keep this hourly table, the next step is to turn this code into a script in `scripts/`.
