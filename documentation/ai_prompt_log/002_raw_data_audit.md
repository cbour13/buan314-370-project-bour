# 002: Read-only audit of the raw data, and mapping the problem statements to columns

| | |
|---|---|
| Date | 2026-12-20 |
| Assistant | Claude Code (VS Code extension), model Claude Opus 5.5 (`claude-opus-5-5`) |
| Summary row | [prompt_log.md, row 2](../prompt_log.md) |

Before this prompt, the user ran the Claude Code command `/autocompact auto all`. That is a session setting, not a prompt, and the AI gave no reply to it.

## Prompt (verbatim)

```text
Context: I downloaded [the data ] into data > raw . I am deciding whether it can support these problem statements: [

Descriptive: 

A shuttle dispatcher staffing drivers at Harry Reid each hour needs to know, for every hour of 2025, how many more or fewer domestic flights landed than scheduled, by time of day, weekday and month, so shifts follow real arrivals, not the timetable.

Predictive 


At 6 p.m., when setting tomorrow's shifts, the dispatcher wants to predict for each hour at Harry Reid, using only the flight schedule, calendar and yesterday's delays: how many more or fewer flights will land than scheduled, and whether any arrival will be canceled or diverted (yes/no). Trained on 2025, the models must beat assuming every flight lands on time.


Prescriptive 

Using those predictions, how many drivers should the dispatcher station at Harry Reid each hour tomorrow to minimize idle-driver wages (dollars), keeping customers' average wait at 15 minutes or less with no more than 75 drivers on duty at once? The value is the idle pay saved versus staffing by the timetable.
].

Ask: Using [PYTHON], read the file and report: number of rows and columns; each column's name, type and share of missing values; the earliest and latest date; the number of distinct values in each categorical column; and five sample rows. State how many variables are numeric, how many are categorical, and which categorical variables have exactly two categories. Tell me what one row represents and test whether the column or columns that should identify a row are unique. Then map every variable my three statements need to a column in the file, or write "absent."

Constraints: Read only. Do not clean, rename, filter or save anything. Do not guess what a column means: quote the data dictionary, or write "undocumented."

Verify: Show the row count next to the count stated on the source page. Show the result of the uniqueness test as a number of duplicated identifiers.
```

## What the assistant did

1. **Listed `data/raw/`.** It held 14 CSV files rather than one: the BTS "Reporting Carrier On-Time Performance (1987-present)" files for December 2024, every month of 2025, and January 2026. Each is 228–286 MB, about 3.6 GB in total. There was no data dictionary file, and there was a `.DS_Store`.
   - The assistant said: "The folder holds 14 monthly BTS files, not one: Dec 2024, all of 2025, and Jan 2026, about 3.6 GB in total. There's no data dictionary file alongside them."
2. **Checked the environment.**
   - The documentation files were still empty templates.
   - The machine has 16 GB of RAM and 10 CPUs. pandas 3.0.6 and numpy 2.5.4 were installed, but pyarrow, polars and duckdb were not.
   - The CSV header ends in a trailing comma, which gives a 110th, unnamed column.
3. **Ran the profiling code below** from the project folder, inline (`python3 - <<'PY' … PY`) and in the background. It read each month with pandas defaults and wrote nothing to the project. It took 69 seconds.
4. **Looked up the BTS sources in parallel.** Two web-lookup helpers (subagents) read BTS pages: one fetched the data dictionary, the other looked for the row counts BTS states. Their prompts are quoted verbatim below, and their reports are summarized.
5. **Checked the totals** with the arithmetic code below:
   - January–October 2025 comes to 5,848,765 rows, a difference of 0 from the BTS figure.
   - The full year 2025 comes to 7,001,619 rows.
   - 183,787 of the 2025 rows have Dest = LAS, about 503.5 a day.
6. **Sent each helper a follow-up.** One was asked which months the BTS yearly rows cover. The other was asked for the airport lookup rows for LAS and for ID 12889, and for the verbatim "domestic" phrase.
7. **Wrote the reply** below.

## Code that was run (verbatim)

Profiling run, Python, from the project folder:

```python
import pandas as pd, numpy as np, glob, re, os, time
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 300)
pd.set_option('display.max_rows', 400); pd.set_option('display.max_colwidth', 60)
t0 = time.time()
def ym(p):
    m = re.search(r'_(\d{4})_(\d{1,2})\.csv$', p); return int(m.group(1)), int(m.group(2))
files = sorted(glob.glob('data/raw/*.csv'), key=ym)

def data_lines(p):                      # physical lines minus the header, as a cross-check
    n, last = 0, b''
    with open(p, 'rb') as fh:
        while True:
            b = fh.read(1 << 24)
            if not b: break
            n += b.count(b'\n'); last = b[-1:]
    if last != b'\n': n += 1
    return n - 1
lines = {f: data_lines(f) for f in files}
total_lines = sum(lines.values())
rng = np.random.default_rng(314)
sample_idx = np.sort(rng.choice(total_lines, size=5, replace=False))

KEYS = {
 'A: FlightDate + Reporting_Airline + Flight_Number_Reporting_Airline': ['FlightDate','Reporting_Airline','Flight_Number_Reporting_Airline'],
 'B: A + Origin': ['FlightDate','Reporting_Airline','Flight_Number_Reporting_Airline','Origin'],
 'C: A + Origin + Dest': ['FlightDate','Reporting_Airline','Flight_Number_Reporting_Airline','Origin','Dest'],
 'D: C + CRSDepTime': ['FlightDate','Reporting_Airline','Flight_Number_Reporting_Airline','Origin','Dest','CRSDepTime'],
}
SHOW = ['FlightDate','Reporting_Airline','Flight_Number_Reporting_Airline','Tail_Number','Origin','Dest','CRSDepTime','CRSArrTime','DepTime','ArrTime','Cancelled','Diverted']
TEXT = ('str','object','string')
cols_order, col_mismatch = None, []
dt_nonempty, dt_all, missing, uniq = {}, {}, {}, {}
per_file = []
dup = {k: [0, 0, 0] for k in KEYS}; dup_ex = {k: [] for k in KEYS}
fullrow_dup = bad_dates = ym_bad = 0
samples, offset, las_city, t2400 = [], 0, set(), {}
for f in files:
    df = pd.read_csv(f, low_memory=False)
    y, m = ym(f)
    if cols_order is None: cols_order = list(df.columns)
    elif list(df.columns) != cols_order: col_mismatch.append(f)
    for c in df.columns:
        nn = int(df[c].notna().sum()); dt = str(df[c].dtype)
        dt_all.setdefault(c, set()).add(dt)
        if nn:
            dt_nonempty.setdefault(c, set()).add(dt)
            uniq.setdefault(c, set()).update(df[c].dropna().unique().tolist())
        missing[c] = missing.get(c, 0) + len(df) - nn
    d = pd.to_datetime(df['FlightDate'], format='%Y-%m-%d', errors='coerce')
    bad_dates += int(d.isna().sum())
    ym_bad += int(((df['Year'] != y) | (df['Month'] != m)).sum())
    for k, cols in KEYS.items():
        s = df.groupby(cols, dropna=False, sort=False).size(); rep = s[s > 1]
        dup[k][0] += len(rep); dup[k][1] += int(rep.sum()); dup[k][2] += int(rep.sum() - len(rep))
        lim = 3 if k.startswith('D') else 1
        for idx in rep.index[: max(0, lim - len(dup_ex[k]))]:
            sel = np.ones(len(df), bool)
            for c, v in zip(cols, idx): sel &= (df[c] == v).to_numpy()
            dup_ex[k].append(df.loc[sel, SHOW])
    fullrow_dup += int(df.duplicated().sum())
    lo, hi = offset, offset + len(df)
    for gi in sample_idx[(sample_idx >= lo) & (sample_idx < hi)]:
        samples.append((f'{y}-{m:02d} row {int(gi-lo)}', df.iloc[int(gi - lo)]))
    offset = hi
    las_city |= set(df.groupby('Dest')['DestCityName'].unique().get('LAS', []))
    for c in ['CRSDepTime','DepTime','WheelsOn','CRSArrTime','ArrTime']:
        t2400[c] = t2400.get(c, 0) + int((df[c] == 2400).sum())
    per_file.append(dict(month=f'{y}-{m:02d}', size_MB=round(os.path.getsize(f)/1e6, 1),
        data_lines=lines[f], pandas_rows=len(df), first_date=d.min().date(), last_date=d.max().date(),
        rows_Dest_LAS=int(df['Dest'].value_counts().get('LAS', 0))))
    del df
    print(f'read {y}-{m:02d}  ({time.time()-t0:.0f}s)', flush=True)

pf = pd.DataFrame(per_file); total = int(pf.pandas_rows.sum())
print('\n=== FILES ===\n' + pf.to_string(index=False))
print(f'TOTAL pandas rows: {total:,}   physical data lines: {pf.data_lines.sum():,}')
print('columns:', len(cols_order), '| identical header in all files:', not col_mismatch, col_mismatch)
print('FlightDate unparseable as YYYY-MM-DD:', bad_dates, '| rows whose Year/Month differ from the file name:', ym_bad)
print('earliest FlightDate:', pf.first_date.min(), '| latest:', pf.last_date.max())

prof = []
for c in cols_order:
    ne = dt_nonempty.get(c, set())
    kind = 'empty' if not ne else ('categorical' if any(t in TEXT for t in ne) else 'numeric')
    n_u = len(uniq.get(c, ()))
    prof.append(dict(column=c, dtype='/'.join(sorted(ne)) or '/'.join(sorted(dt_all[c])), kind=kind,
        missing=missing[c], pct_missing=f'{100*missing[c]/total:.4f}', distinct=n_u,
        values=' | '.join(sorted(map(str, uniq[c]))) if 0 < n_u <= 12 else ''))
P = pd.DataFrame(prof)
print('\n=== COLUMN PROFILE ===\n' + P.to_string())
print('\ndtype differs in files where the column is entirely empty:',
      {c: sorted(dt_all[c]) for c in cols_order if dt_all[c] != dt_nonempty.get(c, set())})
print('\n=== KIND COUNTS ===\n', P.kind.value_counts().to_string())
print('categorical with exactly 2 categories:', P.query("kind=='categorical' and distinct==2").column.tolist())
print('numeric with exactly 2 distinct values:', P.query("kind=='numeric' and distinct==2")[['column','values']].to_string(index=False))
print('numeric with exactly 1 distinct value:', P.query("kind=='numeric' and distinct==1")[['column','values']].to_string(index=False))
print('\n=== CATEGORICAL DISTINCT COUNTS ===\n' + P.query("kind=='categorical'")[['column','distinct']].to_string(index=False))

print('\n=== UNIQUENESS TESTS (all files; Year/Month checks show files do not overlap) ===')
for k, (nid, nrows, extra) in dup.items():
    print(f'{k}\n   identifiers appearing more than once: {nid:,} | rows sharing one: {nrows:,} | surplus rows: {extra:,}')
print('exact duplicate rows (all columns identical):', fullrow_dup)
for k, exs in dup_ex.items():
    for g in exs: print(f'\n-- example for {k}\n' + g.to_string())

print('\n=== FIVE RANDOM SAMPLE ROWS (seed 314; columns empty in all five omitted) ===')
S = pd.DataFrame({lab: s for lab, s in samples}); shown = S.dropna(how='all')
print(shown.to_string()); print('omitted (empty in all five):', len(S) - len(shown), 'columns')

print('\n=== EXTRA READ-ONLY CHECKS ===')
print('rows with Dest == LAS:', int(pf.rows_Dest_LAS.sum()), '| DestCityName for LAS:', las_city)
print('time values equal to 2400:', t2400)
print('Reporting_Airline values:', sorted(uniq['Reporting_Airline']))
print('min/max CRSArrTime, ArrTime, WheelsOn:', {c: (min(uniq[c]), max(uniq[c])) for c in ['CRSArrTime','ArrTime','WheelsOn']})
print(f'done in {time.time()-t0:.0f}s')
```

Arithmetic check, Python, run with `python3 -c`:

```python
r={'2025-01':539747,'2025-02':504884,'2025-03':600872,'2025-04':583950,'2025-05':605648,'2025-06':611575,'2025-07':631428,'2025-08':602378,'2025-09':562439,'2025-10':605844,'2025-11':570550,'2025-12':582304}
las={'2025-01':15004,'2025-02':14180,'2025-03':16447,'2025-04':16033,'2025-05':16708,'2025-06':15785,'2025-07':15724,'2025-08':14921,'2025-09':14405,'2025-10':15606,'2025-11':14437,'2025-12':14537}
jo=sum(v for k,v in r.items() if k<='2025-10'); print('Jan-Oct 2025 rows:',f'{jo:,}','| BTS 2025 figure 5,848,765 | diff:',jo-5848765)
print('full-year 2025 rows:',f'{sum(r.values()):,}','| Nov+Dec:',f'{r["2025-11"]+r["2025-12"]:,}')
print('2025 rows with Dest LAS:',f'{sum(las.values()):,}','| per day:',round(sum(las.values())/365,1))
```

Output:

```text
Jan-Oct 2025 rows: 5,848,765 | BTS 2025 figure 5,848,765 | diff: 0
full-year 2025 rows: 7,001,619 | Nov+Dec: 1,152,854
2025 rows with Dest LAS: 183,787 | per day: 503.5
```

## Raw output of the profiling run (verbatim)

<details>
<summary>Show the full output (284 lines)</summary>

```text
read 2024-12  (7s)
read 2025-01  (12s)
read 2025-02  (16s)
read 2025-03  (21s)
read 2025-04  (25s)
read 2025-05  (30s)
read 2025-06  (36s)
read 2025-07  (41s)
read 2025-08  (46s)
read 2025-09  (50s)
read 2025-10  (55s)
read 2025-11  (60s)
read 2025-12  (65s)
read 2026-01  (69s)

=== FILES ===
  month  size_MB  data_lines  pandas_rows first_date  last_date  rows_Dest_LAS
2024-12    267.9      590581       590581 2024-12-01 2024-12-31          15576
2025-01    243.2      539747       539747 2025-01-01 2025-01-31          15004
2025-02    228.2      504884       504884 2025-02-01 2025-02-28          14180
2025-03    271.6      600872       600872 2025-03-01 2025-03-31          16447
2025-04    264.1      583950       583950 2025-04-01 2025-04-30          16033
2025-05    274.3      605648       605648 2025-05-01 2025-05-31          16708
2025-06    277.4      611575       611575 2025-06-01 2025-06-30          15785
2025-07    286.2      631428       631428 2025-07-01 2025-07-31          15724
2025-08    272.7      602378       602378 2025-08-01 2025-08-31          14921
2025-09    254.1      562439       562439 2025-09-01 2025-09-30          14405
2025-10    274.7      605844       605844 2025-10-01 2025-10-31          15606
2025-11    258.1      570550       570550 2025-11-01 2025-11-30          14437
2025-12    264.5      582304       582304 2025-12-01 2025-12-31          14537
2026-01    244.7      544003       544003 2026-01-01 2026-01-31          13709
TOTAL pandas rows: 8,136,203   physical data lines: 8,136,203
columns: 110 | identical header in all files: True []
FlightDate unparseable as YYYY-MM-DD: 0 | rows whose Year/Month differ from the file name: 0
earliest FlightDate: 2024-12-01 | latest: 2026-01-31

=== COLUMN PROFILE ===
                              column          dtype         kind  missing pct_missing  distinct                                                                 values
0                               Year          int64      numeric        0      0.0000         3                                                     2024 | 2025 | 2026
1                            Quarter          int64      numeric        0      0.0000         4                                                          1 | 2 | 3 | 4
2                              Month          int64      numeric        0      0.0000        12                       1 | 10 | 11 | 12 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9
3                         DayofMonth          int64      numeric        0      0.0000        31                                                                       
4                          DayOfWeek          int64      numeric        0      0.0000         7                                              1 | 2 | 3 | 4 | 5 | 6 | 7
5                         FlightDate            str  categorical        0      0.0000       427                                                                       
6                  Reporting_Airline            str  categorical        0      0.0000        15                                                                       
7           DOT_ID_Reporting_Airline          int64      numeric        0      0.0000        15                                                                       
8        IATA_CODE_Reporting_Airline            str  categorical        0      0.0000        15                                                                       
9                        Tail_Number            str  categorical    17760      0.2183      6356                                                                       
10   Flight_Number_Reporting_Airline          int64      numeric        0      0.0000      6717                                                                       
11                   OriginAirportID          int64      numeric        0      0.0000       355                                                                       
12                OriginAirportSeqID          int64      numeric        0      0.0000       513                                                                       
13                OriginCityMarketID          int64      numeric        0      0.0000       331                                                                       
14                            Origin            str  categorical        0      0.0000       355                                                                       
15                    OriginCityName            str  categorical        0      0.0000       349                                                                       
16                       OriginState            str  categorical        0      0.0000        52                                                                       
17                   OriginStateFips          int64      numeric        0      0.0000        52                                                                       
18                   OriginStateName            str  categorical        0      0.0000        52                                                                       
19                         OriginWac          int64      numeric        0      0.0000        52                                                                       
20                     DestAirportID          int64      numeric        0      0.0000       355                                                                       
21                  DestAirportSeqID          int64      numeric        0      0.0000       513                                                                       
22                  DestCityMarketID          int64      numeric        0      0.0000       331                                                                       
23                              Dest            str  categorical        0      0.0000       355                                                                       
24                      DestCityName            str  categorical        0      0.0000       349                                                                       
25                         DestState            str  categorical        0      0.0000        52                                                                       
26                     DestStateFips          int64      numeric        0      0.0000        52                                                                       
27                     DestStateName            str  categorical        0      0.0000        52                                                                       
28                           DestWac          int64      numeric        0      0.0000        52                                                                       
29                        CRSDepTime          int64      numeric        0      0.0000      1366                                                                       
30                           DepTime        float64      numeric   127219      1.5636      1440                                                                       
31                          DepDelay        float64      numeric   127736      1.5700      1960                                                                       
32                   DepDelayMinutes        float64      numeric   127736      1.5700      1899                                                                       
33                          DepDel15        float64      numeric   127736      1.5700         2                                                              0.0 | 1.0
34              DepartureDelayGroups        float64      numeric   127736      1.5700        15                                                                       
35                        DepTimeBlk            str  categorical        0      0.0000        19                                                                       
36                           TaxiOut        float64      numeric   131736      1.6191       201                                                                       
37                         WheelsOff        float64      numeric   131736      1.6191      1440                                                                       
38                          WheelsOn        float64      numeric   134847      1.6574      1440                                                                       
39                            TaxiIn        float64      numeric   134847      1.6574       256                                                                       
40                        CRSArrTime          int64      numeric        0      0.0000      1433                                                                       
41                           ArrTime        float64      numeric   134847      1.6574      1440                                                                       
42                          ArrDelay        float64      numeric   154665      1.9009      1984                                                                       
43                   ArrDelayMinutes        float64      numeric   154665      1.9009      1890                                                                       
44                          ArrDel15        float64      numeric   154665      1.9009         2                                                              0.0 | 1.0
45                ArrivalDelayGroups        float64      numeric   154665      1.9009        15                                                                       
46                        ArrTimeBlk            str  categorical        0      0.0000        19                                                                       
47                         Cancelled        float64      numeric        0      0.0000         2                                                              0.0 | 1.0
48                  CancellationCode            str  categorical  8003541     98.3695         4                                                          A | B | C | D
49                          Diverted        float64      numeric        0      0.0000         2                                                              0.0 | 1.0
50                    CRSElapsedTime        float64      numeric        2      0.0000       633                                                                       
51                 ActualElapsedTime        float64      numeric   154665      1.9009       727                                                                       
52                           AirTime        float64      numeric   154665      1.9009       686                                                                       
53                           Flights        float64      numeric        0      0.0000         1                                                                    1.0
54                          Distance        float64      numeric        0      0.0000      1702                                                                       
55                     DistanceGroup          int64      numeric        0      0.0000        11                            1 | 10 | 11 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9
56                      CarrierDelay        float64      numeric  6370369     78.2966      1757                                                                       
57                      WeatherDelay        float64      numeric  6370369     78.2966      1202                                                                       
58                          NASDelay        float64      numeric  6370369     78.2966       945                                                                       
59                     SecurityDelay        float64      numeric  6370369     78.2966       225                                                                       
60                 LateAircraftDelay        float64      numeric  6370369     78.2966      1382                                                                       
61                      FirstDepTime        float64      numeric  8073377     99.2278      1338                                                                       
62                     TotalAddGTime        float64      numeric  8073395     99.2280       341                                                                       
63                   LongestAddGTime        float64      numeric  8073397     99.2281       298                                                                       
64                DivAirportLandings  float64/int64      numeric        1      0.0000         5                                                      0 | 1 | 2 | 3 | 9
65                    DivReachedDest        float64      numeric  8114201     99.7296         2                                                              0.0 | 1.0
66              DivActualElapsedTime        float64      numeric  8116385     99.7564      1439                                                                       
67                       DivArrDelay        float64      numeric  8116385     99.7564      1371                                                                       
68                       DivDistance        float64      numeric  8114201     99.7296       412                                                                       
69                       Div1Airport            str  categorical  8113258     99.7180       308                                                                       
70                     Div1AirportID        float64      numeric  8113258     99.7180       308                                                                       
71                  Div1AirportSeqID        float64      numeric  8113258     99.7180       422                                                                       
72                      Div1WheelsOn        float64      numeric  8113258     99.7180      1363                                                                       
73                    Div1TotalGTime        float64      numeric  8113258     99.7180       312                                                                       
74                  Div1LongestGTime        float64      numeric  8113258     99.7180       224                                                                       
75                     Div1WheelsOff        float64      numeric  8116220     99.7544      1362                                                                       
76                       Div1TailNum            str  categorical  8116221     99.7544      5344                                                                       
77                       Div2Airport            str  categorical  8135942     99.9968        81                                                                       
78                     Div2AirportID        float64      numeric  8135942     99.9968        81                                                                       
79                  Div2AirportSeqID        float64      numeric  8135942     99.9968        96                                                                       
80                      Div2WheelsOn        float64      numeric  8135942     99.9968       228                                                                       
81                    Div2TotalGTime        float64      numeric  8135942     99.9968        72                                                                       
82                  Div2LongestGTime        float64      numeric  8135942     99.9968        62                                                                       
83                     Div2WheelsOff        float64      numeric  8136090     99.9986       107                                                                       
84                       Div2TailNum            str  categorical  8136090     99.9986       107                                                                       
85                       Div3Airport            str  categorical  8136198     99.9999         5                                            BHM | DFW | JAX | LIT | SLC
86                     Div3AirportID        float64      numeric  8136197     99.9999         6              10599.0 | 11298.0 | 12339.0 | 12451.0 | 12992.0 | 14869.0
87                  Div3AirportSeqID        float64      numeric  8136197     99.9999         6  1059904.0 | 1129806.0 | 1233904.0 | 1245103.0 | 1299206.0 | 1486903.0
88                      Div3WheelsOn        float64      numeric  8136198     99.9999         5                                1035.0 | 1054.0 | 2147.0 | 35.0 | 929.0
89                    Div3TotalGTime        float64      numeric  8136198     99.9999         5                                        14.0 | 44.0 | 7.0 | 84.0 | 97.0
90                  Div3LongestGTime        float64      numeric  8136198     99.9999         5                                        14.0 | 31.0 | 7.0 | 84.0 | 97.0
91                     Div3WheelsOff        float64      numeric  8136200    100.0000         3                                               1106.0 | 1159.0 | 1309.0
92                       Div3TailNum            str  categorical  8136200    100.0000         3                                               N305CL | N309JR | N337MR
93                       Div4Airport        float64        empty  8136203    100.0000         0                                                                       
94                     Div4AirportID        float64        empty  8136203    100.0000         0                                                                       
95                  Div4AirportSeqID        float64        empty  8136203    100.0000         0                                                                       
96                      Div4WheelsOn        float64        empty  8136203    100.0000         0                                                                       
97                    Div4TotalGTime        float64        empty  8136203    100.0000         0                                                                       
98                  Div4LongestGTime        float64        empty  8136203    100.0000         0                                                                       
99                     Div4WheelsOff        float64        empty  8136203    100.0000         0                                                                       
100                      Div4TailNum        float64        empty  8136203    100.0000         0                                                                       
101                      Div5Airport        float64        empty  8136203    100.0000         0                                                                       
102                    Div5AirportID        float64        empty  8136203    100.0000         0                                                                       
103                 Div5AirportSeqID        float64        empty  8136203    100.0000         0                                                                       
104                     Div5WheelsOn        float64        empty  8136203    100.0000         0                                                                       
105                   Div5TotalGTime        float64        empty  8136203    100.0000         0                                                                       
106                 Div5LongestGTime        float64        empty  8136203    100.0000         0                                                                       
107                    Div5WheelsOff        float64        empty  8136203    100.0000         0                                                                       
108                      Div5TailNum        float64        empty  8136203    100.0000         0                                                                       
109                     Unnamed: 109        float64        empty  8136203    100.0000         0                                                                       

dtype differs in files where the column is entirely empty: {'Div3Airport': ['float64', 'str'], 'Div3TailNum': ['float64', 'str'], 'Div4Airport': ['float64'], 'Div4AirportID': ['float64'], 'Div4AirportSeqID': ['float64'], 'Div4WheelsOn': ['float64'], 'Div4TotalGTime': ['float64'], 'Div4LongestGTime': ['float64'], 'Div4WheelsOff': ['float64'], 'Div4TailNum': ['float64'], 'Div5Airport': ['float64'], 'Div5AirportID': ['float64'], 'Div5AirportSeqID': ['float64'], 'Div5WheelsOn': ['float64'], 'Div5TotalGTime': ['float64'], 'Div5LongestGTime': ['float64'], 'Div5WheelsOff': ['float64'], 'Div5TailNum': ['float64'], 'Unnamed: 109': ['float64']}

=== KIND COUNTS ===
 kind
numeric        72
categorical    21
empty          17
categorical with exactly 2 categories: []
numeric with exactly 2 distinct values:         column    values
      DepDel15 0.0 | 1.0
      ArrDel15 0.0 | 1.0
     Cancelled 0.0 | 1.0
      Diverted 0.0 | 1.0
DivReachedDest 0.0 | 1.0
numeric with exactly 1 distinct value:  column values
Flights    1.0

=== CATEGORICAL DISTINCT COUNTS ===
                     column  distinct
                 FlightDate       427
          Reporting_Airline        15
IATA_CODE_Reporting_Airline        15
                Tail_Number      6356
                     Origin       355
             OriginCityName       349
                OriginState        52
            OriginStateName        52
                       Dest       355
               DestCityName       349
                  DestState        52
              DestStateName        52
                 DepTimeBlk        19
                 ArrTimeBlk        19
           CancellationCode         4
                Div1Airport       308
                Div1TailNum      5344
                Div2Airport        81
                Div2TailNum       107
                Div3Airport         5
                Div3TailNum         3

=== UNIQUENESS TESTS (all files; Year/Month checks show files do not overlap) ===
A: FlightDate + Reporting_Airline + Flight_Number_Reporting_Airline
   identifiers appearing more than once: 1,188,447 | rows sharing one: 2,463,000 | surplus rows: 1,274,553
B: A + Origin
   identifiers appearing more than once: 1 | rows sharing one: 2 | surplus rows: 1
C: A + Origin + Dest
   identifiers appearing more than once: 0 | rows sharing one: 0 | surplus rows: 0
D: C + CRSDepTime
   identifiers appearing more than once: 0 | rows sharing one: 0 | surplus rows: 0
exact duplicate rows (all columns identical): 0

-- example for A: FlightDate + Reporting_Airline + Flight_Number_Reporting_Airline
    FlightDate Reporting_Airline  Flight_Number_Reporting_Airline Tail_Number Origin Dest  CRSDepTime  CRSArrTime  DepTime  ArrTime  Cancelled  Diverted
0   2024-12-25                9E                             5125      N902XJ    GSO  LGA        1240        1429   1235.0   1356.0        0.0       0.0
13  2024-12-25                9E                             5125      N902XJ    LGA  GSO         950        1157    945.0   1114.0        0.0       0.0

-- example for B: A + Origin
        FlightDate Reporting_Airline  Flight_Number_Reporting_Airline Tail_Number Origin Dest  CRSDepTime  CRSArrTime  DepTime  ArrTime  Cancelled  Diverted
210320  2026-01-04                F9                             3237         NaN    JFK  CVG         659        1230      NaN      NaN        1.0       0.0
210321  2026-01-04                F9                             3237         NaN    JFK  LAS         659         945      NaN      NaN        1.0       0.0

=== FIVE RANDOM SAMPLE ROWS (seed 314; columns empty in all five omitted) ===
                                2025-06 row 329746  2025-07 row 518215 2025-09 row 242874 2025-09 row 527183 2025-12 row 496091
Year                                          2025                2025               2025               2025               2025
Quarter                                          2                   3                  3                  3                  4
Month                                            6                   7                  9                  9                 12
DayofMonth                                      16                  15                 27                 27                  5
DayOfWeek                                        1                   2                  6                  6                  5
FlightDate                              2025-06-16          2025-07-15         2025-09-27         2025-09-27         2025-12-05
Reporting_Airline                               WN                  DL                 DL                 AS                 OO
DOT_ID_Reporting_Airline                     19393               19790              19790              19930              20304
IATA_CODE_Reporting_Airline                     WN                  DL                 DL                 AS                 OO
Tail_Number                                 N8838Q              N3760C             N322DU             N402AS             N706SK
Flight_Number_Reporting_Airline               3158                1786               2974                405               4994
OriginAirportID                              12889               14869              12264              13851              14107
OriginAirportSeqID                         1288904             1486903            1226403            1385104            1410703
OriginCityMarketID                           32211               34614              30852              33851              30466
Origin                                         LAS                 SLC                IAD                OKC                PHX
OriginCityName                       Las Vegas, NV  Salt Lake City, UT     Washington, DC  Oklahoma City, OK        Phoenix, AZ
OriginState                                     NV                  UT                 VA                 OK                 AZ
OriginStateFips                                 32                  49                 51                 40                  4
OriginStateName                             Nevada                Utah           Virginia           Oklahoma            Arizona
OriginWac                                       85                  87                 38                 73                 81
DestAirportID                                10821               13891              10397              14747              11413
DestAirportSeqID                           1082106             1389101            1039708            1474703            1141307
DestCityMarketID                             30852               32575              30397              30559              30285
Dest                                           BWI                 ONT                ATL                SEA                DRO
DestCityName                         Baltimore, MD         Ontario, CA        Atlanta, GA        Seattle, WA        Durango, CO
DestState                                       MD                  CA                 GA                 WA                 CO
DestStateFips                                   24                   6                 13                 53                  8
DestStateName                             Maryland          California            Georgia         Washington           Colorado
DestWac                                         35                  91                 34                 93                 82
CRSDepTime                                     840                1130                900               1504               1703
DepTime                                      839.0              1126.0              859.0             1508.0             1829.0
DepDelay                                      -1.0                -4.0               -1.0                4.0               86.0
DepDelayMinutes                                0.0                 0.0                0.0                4.0               86.0
DepDel15                                       0.0                 0.0                0.0                0.0                1.0
DepartureDelayGroups                          -1.0                -1.0               -1.0                0.0                5.0
DepTimeBlk                               0800-0859           1100-1159          0900-0959          1500-1559          1700-1759
TaxiOut                                       16.0                18.0               15.0               14.0               14.0
WheelsOff                                    855.0              1144.0              914.0             1522.0             1843.0
WheelsOn                                    1554.0              1203.0             1032.0             1632.0             1939.0
TaxiIn                                        32.0                 4.0                6.0                7.0                3.0
CRSArrTime                                    1615                1214               1044               1655               1826
ArrTime                                     1626.0              1207.0             1038.0             1639.0             1942.0
ArrDelay                                      11.0                -7.0               -6.0              -16.0               76.0
ArrDelayMinutes                               11.0                 0.0                0.0                0.0               76.0
ArrDel15                                       0.0                 0.0                0.0                0.0                1.0
ArrivalDelayGroups                             0.0                -1.0               -1.0               -2.0                5.0
ArrTimeBlk                               1600-1659           1200-1259          1000-1059          1600-1659          1800-1859
Cancelled                                      0.0                 0.0                0.0                0.0                0.0
Diverted                                       0.0                 0.0                0.0                0.0                0.0
CRSElapsedTime                               275.0               104.0              104.0              231.0               83.0
ActualElapsedTime                            287.0               101.0               99.0              211.0               73.0
AirTime                                      239.0                79.0               78.0              190.0               56.0
Flights                                        1.0                 1.0                1.0                1.0                1.0
Distance                                    2106.0               558.0              534.0             1519.0              352.0
DistanceGroup                                    9                   3                  3                  7                  2
CarrierDelay                                   NaN                 NaN                NaN                NaN               76.0
WeatherDelay                                   NaN                 NaN                NaN                NaN                0.0
NASDelay                                       NaN                 NaN                NaN                NaN                0.0
SecurityDelay                                  NaN                 NaN                NaN                NaN                0.0
LateAircraftDelay                              NaN                 NaN                NaN                NaN                0.0
DivAirportLandings                               0                   0                0.0                0.0                  0
omitted (empty in all five): 49 columns

=== EXTRA READ-ONLY CHECKS ===
rows with Dest == LAS: 213072 | DestCityName for LAS: {'Las Vegas, NV'}
time values equal to 2400: {'CRSDepTime': 1, 'DepTime': 857, 'WheelsOn': 3767, 'CRSArrTime': 2, 'ArrTime': 4239}
Reporting_Airline values: ['9E', 'AA', 'AS', 'B6', 'DL', 'F9', 'G4', 'HA', 'MQ', 'NK', 'OH', 'OO', 'UA', 'WN', 'YX']
min/max CRSArrTime, ArrTime, WheelsOn: {'CRSArrTime': (1, 2400), 'ArrTime': (1.0, 2400.0), 'WheelsOn': (1.0, 2400.0)}
done in 69s

[exited with code 0]
```

</details>

## Prompts sent to the web-lookup helpers (verbatim)

**Helper 1: data dictionary**

```text
I need the official data dictionary text, quoted exactly, for the U.S. Bureau of Transportation Statistics (BTS) TranStats table "Reporting Carrier On-Time Performance (1987-present)" (the files are named On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_YYYY_M.csv).

Pages to try (try several; BTS pages are ASP.NET and some may fail):
- https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr  (download page; lists each field with a description)
- https://www.transtats.bts.gov/Fields.asp?gnoyr_VQ=FGJ  (field definitions)
- https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr&V0s1_b0yB=D  (table profile)
- https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD&DB_URL=  (database description)
If all of those fail, a faithful copy of the readme.html that ships inside the BTS PREZIP zip for this table is acceptable, but say exactly where the copy came from.

Return, copying text VERBATIM (no paraphrase, no summarizing):
1. The table/database description text: what the table contains, which carriers report, and anything saying what one record (row) represents or which fields identify a record.
2. For EACH field name below, the exact description BTS gives. Format each as `FieldName: <exact text>`. If a field is not described, write `FieldName: NOT FOUND`.
Year, Quarter, Month, DayofMonth, DayOfWeek, FlightDate, Reporting_Airline, DOT_ID_Reporting_Airline, IATA_CODE_Reporting_Airline, Tail_Number, Flight_Number_Reporting_Airline, OriginAirportID, OriginAirportSeqID, OriginCityMarketID, Origin, OriginCityName, OriginState, OriginStateFips, OriginStateName, OriginWac, DestAirportID, DestAirportSeqID, DestCityMarketID, Dest, DestCityName, DestState, DestStateFips, DestStateName, DestWac, CRSDepTime, DepTime, DepDelay, DepDelayMinutes, DepDel15, DepartureDelayGroups, DepTimeBlk, TaxiOut, WheelsOff, WheelsOn, TaxiIn, CRSArrTime, ArrTime, ArrDelay, ArrDelayMinutes, ArrDel15, ArrivalDelayGroups, ArrTimeBlk, Cancelled, CancellationCode, Diverted, CRSElapsedTime, ActualElapsedTime, AirTime, Flights, Distance, DistanceGroup, CarrierDelay, WeatherDelay, NASDelay, SecurityDelay, LateAircraftDelay, FirstDepTime, TotalAddGTime, LongestAddGTime, DivAirportLandings, DivReachedDest, DivActualElapsedTime, DivArrDelay, DivDistance, Div1Airport, Div1AirportID, Div1AirportSeqID, Div1WheelsOn, Div1TotalGTime, Div1LongestGTime, Div1WheelsOff, Div1TailNum (Div2–Div5 fields follow the same pattern; give the Div2 descriptions verbatim and say whether Div3–Div5 use the same wording with the number changed).
3. Any code list shown for CancellationCode (e.g., A/B/C/D meanings) and for DayOfWeek, verbatim.
4. Any statement anywhere on these pages of a record count / number of rows / number of flights for the table or for a given month.
5. The URL each piece of text came from.
```

Follow-up to helper 1:

```text
Two short verbatim quotes needed. (1) From the "Get Lookup Table" links on the DL_SelectFields download page, fetch the airport lookups for the Dest field (L_AIRPORT, codes like "LAS") and for DestAirportID (L_AIRPORT_ID, numeric IDs). Quote verbatim the row for code "LAS" and the row for ID 12889, with the URL of each. (2) On the TableInfo page (https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr&V0s1_b0yB=D), quote verbatim the shortest phrase, under 125 characters, that contains the word "domestic" in the table Description. If you can't quote it verbatim, say so.
```

**Helper 2: row counts stated by BTS**

```text
I have the U.S. Bureau of Transportation Statistics (BTS) TranStats monthly files for the table "Reporting Carrier On-Time Performance (1987-present)" for these months: December 2024, January–December 2025, and January 2026. I want to compare my row counts to counts that BTS itself states. Find what BTS (or US DOT) officially states as the number of records / flights for EACH of those 14 months in this reporting-carrier on-time data.

Places to check (try several; some BTS ASP.NET pages may fail to load — report which ones failed):
- The download page itself: https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr — does it state any record/row count? Say clearly yes or no.
- Table profile: https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr&V0s1_b0yB=D
- BTS "Airline On-Time Statistics and Delay Causes": https://www.transtats.bts.gov/OT_Delay/OT_DelayCause1.asp (often shows totals such as "Total Operations" / number of flights for a chosen month)
- BTS "Flight Delays at a Glance": https://www.transtats.bts.gov/HomeDrillChart.asp
- BTS newsroom monthly airline on-time performance releases on https://www.bts.gov/newsroom (search e.g. "January 2025 airline on-time performance") and the US DOT Air Travel Consumer Report, which often say how many scheduled domestic flights the reporting carriers operated, how many were canceled, etc.

For each month return: the stated number, exactly what it counts (quote the sentence or table label verbatim, e.g. "operated X scheduled domestic flights" vs "total operations"), and the URL. If a source only gives a rounded figure, say so. If you cannot find a figure for a month, write NOT FOUND for that month. Do not estimate or compute numbers yourself.
```

Follow-up to helper 2:

```text
Follow-up on https://www.transtats.bts.gov/HomeDrillChart.asp: what exactly is the row label (and any column header, note or footnote) next to the 2025 value 5,848,765 and the 2024 value 5,913,076? My Jan–Oct 2025 row total equals 5,848,765 exactly, so I suspect every year's row there covers only Jan–Oct (year-to-date matching the latest month). Quote verbatim any text on the page that says which months the yearly rows cover (e.g., "January - October", "To-Date", "YTD"). If nothing says so, state that plainly.
```

## What the helpers reported (summary)

**Helper 1: data dictionary**

- **Pages read, all HTTP 200:** the download page `DL_SelectFields.aspx` (the main source; complete field list), `Fields.asp`, `TableInfo.asp`, `DatabaseInfo.asp`, and the CancellationCode and DayOfWeek lookups. The `Fields.asp` page came back cut off after "Cancelled", so it was used only as a cross-check.
- **Quote limit:** the helper could quote at most 125 characters per passage. It marked any longer BTS sentence it had to paraphrase.
- **All 109 fields were found.** Div3–Div5 use the same wording as Div1 and Div2, with the number changed.
- **Table facts:** "Records" 236,812,048; "Fields" 109; "First Year" 1987; "Last Year" 2026; "Latest Available Data" October, 2026.
- **Coverage:** "US certified air carriers that account for at least half of one percent of domestic scheduled passenger revenues." and "In 2018 the percent changed from one percent to half of one percent."
- **What a row is:** no page says what one row represents or which fields identify a record.
- **Code lists:**
  - CancellationCode: A = Carrier, B = Weather, C = National Air System, D = Security.
  - DayOfWeek: 1 = Monday … 7 = Sunday, 9 = Unknown.
- **Follow-up results:**
  - Airport lookup: `"LAS","Las Vegas, NV: Harry Reid International"`.
  - Airport ID lookup: `"12889","Las Vegas, NV: Harry Reid International"`.
  - TableInfo phrase: "non-stop domestic flights".
  - The helper said the automatic summaries of the lookup pages were unreliable: one claimed ID 12889 wasn't on the page when the raw text showed it was. It used only the raw text.

**Helper 2: row counts stated by BTS**

- **Download page:** no record count. It shows only "Latest Available Data: October 2026".
- **TableInfo:** "Records 236,812,048" for the whole table since 1987, with no month.
- **OT_DelayCause1.asp:** percentages only.
- **HomeDrillChart.asp:** yearly "Flight Operations": 2024 = 5,913,076; 2025 = 5,848,765; 2026 = 5,922,035.
- **HomeDrillChart_Month.asp:** monthly figures for 2026 only, including January 2026 = 544,003 "Flight Operations" (filter "Arrivals"). Requests for the 2024 and 2025 versions returned the 2026 page.
- **Blocked:** bts.gov/newsroom and the DOT Air Travel Consumer Report page returned HTTP 403.
- **Correction:** the first report called the yearly figures "annual totals". After the follow-up, the helper said that wording was its own inference, not page text. The page says "January to October", so the yearly rows cover January–October.

## Files created or changed

None in the project. Claude Code kept the background run's output and the fetched pages in its own temporary folders outside the project.

## Assumptions and deviations

- The prompt said "the file", but there were 14 monthly files. The assistant profiled all 14 as one dataset.
- "Type" means the type pandas 3.0.6 assigns with default settings. "Categorical" means read as text. The 17 columns with no values at all were counted separately as "empty".
- The five sample rows were drawn at random with seed 314.
- Counting rows with Dest = LAS was a read-only count. No data was filtered or saved.
- The profiling code ran inline and wasn't saved to `scripts/`, because the prompt said read-only.
- At the time, no row was added to `prompt_log.md`, also because of the read-only rule. It was logged later, in [003](003_prompt_log_folder.md).
- In the reply's sample-row table, decimals were trimmed and related columns were grouped into one row.
- The counts helper's "annual totals" mistake was caught because the 2025 figure matched the January–October sum exactly. The follow-up confirmed it.
- No BTS figure was found for December 2024, November 2025, December 2025, or the single months of 2025.

## Reply (verbatim)

Your 14 files can support the descriptive and predictive statements. They can't support the prescriptive one: every driver, wage, passenger and wait-time variable is absent. This was read-only throughout. Nothing in the project was cleaned, renamed, filtered or saved, and the profiling code ran inline rather than from a file.

What you downloaded is 14 monthly BTS "Reporting Carrier On-Time Performance" files: December 2024, all of 2025, and January 2026. All 14 have the same header. pandas 3.0.6 read them with default settings.

### Size, and the row count against BTS

The data has **8,136,203 rows and 110 columns**. BTS documents 109 fields ("Fields 109" on its table profile page). The 110th column, `Unnamed: 109`, appears because every line ends in a trailing comma, and it's empty in every row. For every file, pandas read exactly as many rows as the file has lines after the header.

| Month | Rows | BTS stated count | Rows with Dest = LAS |
|---|---:|---:|---:|
| 2024-12 | 590,581 | not found | 15,576 |
| 2025-01 | 539,747 | | 15,004 |
| 2025-02 | 504,884 | | 14,180 |
| 2025-03 | 600,872 | | 16,447 |
| 2025-04 | 583,950 | | 16,033 |
| 2025-05 | 605,648 | | 16,708 |
| 2025-06 | 611,575 | | 15,785 |
| 2025-07 | 631,428 | | 15,724 |
| 2025-08 | 602,378 | | 14,921 |
| 2025-09 | 562,439 | | 14,405 |
| 2025-10 | 605,844 | | 15,606 |
| **Jan–Oct 2025 total** | **5,848,765** | **5,848,765 ✓** | |
| 2025-11 | 570,550 | not found | 14,437 |
| 2025-12 | 582,304 | not found | 14,537 |
| 2026-01 | **544,003** | **544,003 ✓** | 13,709 |
| **Total** | **8,136,203** | | **213,072** |

- **The download page states no row count.** It only says "Latest Available Data: October 2026". The table profile page says "Records 236,812,048", but that covers every year since 1987, so it can't be compared.
- **Two BTS figures match mine exactly.** Both are "Flight Operations" on the BTS "Flight Delays at a Glance" pages, filtered to arrivals. The page doesn't define "Flight Operations", but both figures match to the row.
  - **January 2026:** 544,003, from the monthly page.
  - **2025:** the row labelled "2025" reads 5,848,765, and the page header says "January to October". So that row covers January–October only. Your full-year 2025 total is 7,001,619.
- **Not found:** December 2024, November 2025, December 2025, and single months of 2025. The BTS newsroom and the DOT Air Travel Consumer Report would have them, but both refused automated access (HTTP 403).

### Dates

- **Earliest:** 2024-12-01. **Latest:** 2026-01-31.
- There are 427 distinct dates, which is exactly 31 + 365 + 31, so no day is missing.
- Every FlightDate parses as YYYY-MM-DD.
- In every row, Year and Month match the file name, so the files don't overlap.
- The dictionary says "Flight Date (yyyymmdd)", but the file actually stores dates as YYYY-MM-DD.

### Columns

"Type as read" is what pandas assigns by default. "Kind" is num (read as a number), cat (read as text) or empty (no value in any row). "Distinct" counts non-missing values. Origin/Dest pairs with identical results share a row.

| Column | Type as read | Kind | % missing | Distinct |
|---|---|---|---:|---:|
| Year | int64 | num | 0 | 3 |
| Quarter | int64 | num | 0 | 4 |
| Month | int64 | num | 0 | 12 |
| DayofMonth | int64 | num | 0 | 31 |
| DayOfWeek | int64 | num | 0 | 7 |
| FlightDate | str | cat | 0 | 427 |
| Reporting_Airline | str | cat | 0 | 15 |
| DOT_ID_Reporting_Airline | int64 | num | 0 | 15 |
| IATA_CODE_Reporting_Airline | str | cat | 0 | 15 |
| Tail_Number | str | cat | 0.22 | 6,356 |
| Flight_Number_Reporting_Airline | int64 | num | 0 | 6,717 |
| OriginAirportID, DestAirportID | int64 | num | 0 | 355 each |
| OriginAirportSeqID, DestAirportSeqID | int64 | num | 0 | 513 each |
| OriginCityMarketID, DestCityMarketID | int64 | num | 0 | 331 each |
| Origin, Dest | str | cat | 0 | 355 each |
| OriginCityName, DestCityName | str | cat | 0 | 349 each |
| OriginState, DestState | str | cat | 0 | 52 each |
| OriginStateFips, DestStateFips | int64 | num | 0 | 52 each |
| OriginStateName, DestStateName | str | cat | 0 | 52 each |
| OriginWac, DestWac | int64 | num | 0 | 52 each |
| CRSDepTime | int64 | num | 0 | 1,366 |
| DepTime | float64 | num | 1.56 | 1,440 |
| DepDelay | float64 | num | 1.57 | 1,960 |
| DepDelayMinutes | float64 | num | 1.57 | 1,899 |
| DepDel15 | float64 | num | 1.57 | 2 |
| DepartureDelayGroups | float64 | num | 1.57 | 15 |
| DepTimeBlk | str | cat | 0 | 19 |
| TaxiOut | float64 | num | 1.62 | 201 |
| WheelsOff | float64 | num | 1.62 | 1,440 |
| WheelsOn | float64 | num | 1.66 | 1,440 |
| TaxiIn | float64 | num | 1.66 | 256 |
| CRSArrTime | int64 | num | 0 | 1,433 |
| ArrTime | float64 | num | 1.66 | 1,440 |
| ArrDelay | float64 | num | 1.90 | 1,984 |
| ArrDelayMinutes | float64 | num | 1.90 | 1,890 |
| ArrDel15 | float64 | num | 1.90 | 2 |
| ArrivalDelayGroups | float64 | num | 1.90 | 15 |
| ArrTimeBlk | str | cat | 0 | 19 |
| Cancelled | float64 | num | 0 | 2 |
| CancellationCode | str | cat | 98.37 | 4 |
| Diverted | float64 | num | 0 | 2 |
| CRSElapsedTime | float64 | num | <0.01 (2 rows) | 633 |
| ActualElapsedTime | float64 | num | 1.90 | 727 |
| AirTime | float64 | num | 1.90 | 686 |
| Flights | float64 | num | 0 | 1 |
| Distance | float64 | num | 0 | 1,702 |
| DistanceGroup | int64 | num | 0 | 11 |
| CarrierDelay | float64 | num | 78.30 | 1,757 |
| WeatherDelay | float64 | num | 78.30 | 1,202 |
| NASDelay | float64 | num | 78.30 | 945 |
| SecurityDelay | float64 | num | 78.30 | 225 |
| LateAircraftDelay | float64 | num | 78.30 | 1,382 |
| FirstDepTime | float64 | num | 99.23 | 1,338 |
| TotalAddGTime | float64 | num | 99.23 | 341 |
| LongestAddGTime | float64 | num | 99.23 | 298 |
| DivAirportLandings | int64 or float64, by file | num | <0.01 (1 row) | 5 |
| DivReachedDest | float64 | num | 99.73 | 2 |
| DivActualElapsedTime | float64 | num | 99.76 | 1,439 |
| DivArrDelay | float64 | num | 99.76 | 1,371 |
| DivDistance | float64 | num | 99.73 | 412 |
| Div1Airport | str | cat | 99.72 | 308 |
| Div1AirportID | float64 | num | 99.72 | 308 |
| Div1AirportSeqID | float64 | num | 99.72 | 422 |
| Div1WheelsOn | float64 | num | 99.72 | 1,363 |
| Div1TotalGTime | float64 | num | 99.72 | 312 |
| Div1LongestGTime | float64 | num | 99.72 | 224 |
| Div1WheelsOff | float64 | num | 99.75 | 1,362 |
| Div1TailNum | str | cat | 99.75 | 5,344 |
| Div2Airport | str | cat | 99.997 (261 rows have a value) | 81 |
| Div2AirportID | float64 | num | 99.997 | 81 |
| Div2AirportSeqID | float64 | num | 99.997 | 96 |
| Div2WheelsOn | float64 | num | 99.997 | 228 |
| Div2TotalGTime | float64 | num | 99.997 | 72 |
| Div2LongestGTime | float64 | num | 99.997 | 62 |
| Div2WheelsOff | float64 | num | 99.999 (113 rows) | 107 |
| Div2TailNum | str | cat | 99.999 (113 rows) | 107 |
| Div3Airport | str | cat | 5 rows have a value | 5 |
| Div3AirportID | float64 | num | 6 rows | 6 |
| Div3AirportSeqID | float64 | num | 6 rows | 6 |
| Div3WheelsOn | float64 | num | 5 rows | 5 |
| Div3TotalGTime | float64 | num | 5 rows | 5 |
| Div3LongestGTime | float64 | num | 5 rows | 5 |
| Div3WheelsOff | float64 | num | 3 rows | 3 |
| Div3TailNum | str | cat | 3 rows | 3 |
| Div4Airport … Div4TailNum, Div5Airport … Div5TailNum (16 columns) | float64 | empty | 100 | 0 |
| Unnamed: 109 | float64 | empty | 100 | 0 |

**Counts: 72 numeric, 21 categorical, 17 empty.**

- **Categorical columns with exactly two categories: none, as the files are read.** However, five columns read as numbers hold only 0 and 1, and the dictionary documents each one as "(1=Yes)": DepDel15, ArrDel15, Cancelled, Diverted and DivReachedDest. They are yes/no variables stored as numbers.
- **Some numeric columns are documented as codes, not quantities.** Examples are DayOfWeek, the AirportIDs, StateFips, DistanceGroup ("Distance Intervals, every 250 Miles"), the delay groups and flight numbers.
- **FlightDate is a date** that pandas reads as text.
- **Default reading drops leading zeros.** The file stores times as quoted text such as `"0659"`, which pandas reads as the number 659.
- **2400 appears in the time columns.** ArrTime has it 4,239 times and WheelsOn 3,767 times, alongside values like 1 (00:01). The dictionary says only "hhmm".

### Five sample rows

These rows were drawn at random (seed 314). Values are shown without the trailing ".0". The 49 columns that are empty in all five rows are left out: CancellationCode, FirstDepTime, TotalAddGTime, LongestAddGTime, the DivReachedDest/DivActualElapsedTime/DivArrDelay/DivDistance columns, all 40 Div1–Div5 columns, and Unnamed: 109.

| Columns | 2025-06 row 329746 | 2025-07 row 518215 | 2025-09 row 242874 | 2025-09 row 527183 | 2025-12 row 496091 |
|---|---|---|---|---|---|
| Year / Quarter / Month / DayofMonth / DayOfWeek | 2025/2/6/16/1 | 2025/3/7/15/2 | 2025/3/9/27/6 | 2025/3/9/27/6 | 2025/4/12/5/5 |
| FlightDate | 2025-06-16 | 2025-07-15 | 2025-09-27 | 2025-09-27 | 2025-12-05 |
| Reporting_Airline / DOT_ID / IATA_CODE | WN/19393/WN | DL/19790/DL | DL/19790/DL | AS/19930/AS | OO/20304/OO |
| Tail_Number / Flight_Number | N8838Q / 3158 | N3760C / 1786 | N322DU / 2974 | N402AS / 405 | N706SK / 4994 |
| Origin / OriginCityName | LAS / Las Vegas, NV | SLC / Salt Lake City, UT | IAD / Washington, DC | OKC / Oklahoma City, OK | PHX / Phoenix, AZ |
| OriginAirportID / SeqID / CityMarketID | 12889/1288904/32211 | 14869/1486903/34614 | 12264/1226403/30852 | 13851/1385104/33851 | 14107/1410703/30466 |
| OriginState / Fips / StateName / Wac | NV/32/Nevada/85 | UT/49/Utah/87 | VA/51/Virginia/38 | OK/40/Oklahoma/73 | AZ/4/Arizona/81 |
| Dest / DestCityName | BWI / Baltimore, MD | ONT / Ontario, CA | ATL / Atlanta, GA | SEA / Seattle, WA | DRO / Durango, CO |
| DestAirportID / SeqID / CityMarketID | 10821/1082106/30852 | 13891/1389101/32575 | 10397/1039708/30397 | 14747/1474703/30559 | 11413/1141307/30285 |
| DestState / Fips / StateName / Wac | MD/24/Maryland/35 | CA/6/California/91 | GA/13/Georgia/34 | WA/53/Washington/93 | CO/8/Colorado/82 |
| CRSDepTime / DepTime / DepTimeBlk | 840/839/0800-0859 | 1130/1126/1100-1159 | 900/859/0900-0959 | 1504/1508/1500-1559 | 1703/1829/1700-1759 |
| DepDelay / DepDelayMinutes / DepDel15 / DepartureDelayGroups | −1/0/0/−1 | −4/0/0/−1 | −1/0/0/−1 | 4/4/0/0 | 86/86/1/5 |
| TaxiOut / WheelsOff / WheelsOn / TaxiIn | 16/855/1554/32 | 18/1144/1203/4 | 15/914/1032/6 | 14/1522/1632/7 | 14/1843/1939/3 |
| CRSArrTime / ArrTime / ArrTimeBlk | 1615/1626/1600-1659 | 1214/1207/1200-1259 | 1044/1038/1000-1059 | 1655/1639/1600-1659 | 1826/1942/1800-1859 |
| ArrDelay / ArrDelayMinutes / ArrDel15 / ArrivalDelayGroups | 11/11/0/0 | −7/0/0/−1 | −6/0/0/−1 | −16/0/0/−2 | 76/76/1/5 |
| Cancelled / Diverted | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| CRSElapsedTime / ActualElapsedTime / AirTime | 275/287/239 | 104/101/79 | 104/99/78 | 231/211/190 | 83/73/56 |
| Flights / Distance / DistanceGroup | 1/2106/9 | 1/558/3 | 1/534/3 | 1/1519/7 | 1/352/2 |
| Carrier / Weather / NAS / Security / LateAircraft delay | empty | empty | empty | empty | 76/0/0/0/0 |
| DivAirportLandings | 0 | 0 | 0 | 0 | 0 |

### What one row represents

The dictionary never says what a row is, and it names no identifying fields. Three pieces of evidence point to the same answer:
- The BTS table description covers "non-stop domestic flights" and says "Use Download for individual flight data."
- `Flights` ("Number of Flights") equals 1 in all 8,136,203 rows.
- The uniqueness test below finds no duplicates once origin and destination are included.

So one row appears to be **one carrier's flight number on one date, flying one non-stop leg from origin to destination.** Cancelled and diverted flights are included.

**Uniqueness test, across all 8,136,203 rows:**

| Identifier tested | Duplicated identifiers | Rows sharing one |
|---|---:|---:|
| FlightDate + Reporting_Airline + Flight_Number_Reporting_Airline | 1,188,447 | 2,463,000 |
| … + Origin | 1 | 2 |
| **… + Origin + Dest** | **0** | **0** |

There are also **0** rows that are exact duplicates across all columns.

- **Date, carrier and flight number fail** because one flight number flies several legs a day. For example, 9E 5125 on 2024-12-25 flew LGA→GSO at 09:50 and GSO→LGA at 12:40.
- **The single clash left after adding Origin** is F9 3237 on 2026-01-04: it is listed twice from JFK, once to CVG and once to LAS, both cancelled.
- **So the identifier is date + carrier + flight number + Origin + Dest.**

### Variables your statements need

D = descriptive, P = predictive, R = prescriptive. Quotes are from the BTS field list and lookup tables.

| Needed for | Variable | Column(s) | Dictionary text |
|---|---|---|---|
| D P R | Harry Reid airport | `Dest` = LAS (also `DestAirportID` = 12889) | Dest: "Destination Airport". Lookups: "LAS","Las Vegas, NV: Harry Reid International" and "12889","Las Vegas, NV: Harry Reid International". In 2025: 183,787 rows, about 503 a day. |
| D | Domestic flights only | **No column**: it's the table's scope | "non-stop domestic flights". Carriers covered: "US certified air carriers that account for at least half of one percent of domestic scheduled passenger revenues" (15 carriers in the file). Other carriers' flights aren't in the data. |
| D P | Year 2025 / date | `Year`, `FlightDate` | "Year"; "Flight Date (yyyymmdd)". The dictionary doesn't say whether this is the departure or the arrival date, which matters for flights landing after midnight. |
| D P | Hour scheduled to land | `CRSArrTime`, `ArrTimeBlk` | "CRS Arrival Time (local time: hhmm)"; "CRS Arrival Time Block, Hourly Intervals". "CRS" is undocumented, but in all five sample rows ArrDelay = ArrTime − CRSArrTime. |
| D P | Hour actually landed | `WheelsOn` or `ArrTime` | "Wheels On Time (local time: hhmm)"; "Actual Arrival Time (local time: hhmm)". In the samples, ArrTime = WheelsOn + TaxiIn. You need to decide which one counts as "landed". |
| D P | Scheduled flight that didn't land | `Cancelled`, `Diverted`, `DivReachedDest`, `DivArrDelay` | "Cancelled Flight Indicator (1=Yes)"; "Diverted Flight Indicator (1=Yes)"; "Diverted Flight Reaching Scheduled Destination Indicator (1=Yes)"; "The ArrDelay column remains NULL for all diverted flights." |
| D P | Number of flights | `Flights`, or count the rows | "Number of Flights" (always 1) |
| D P | Time of day, weekday, month | `CRSArrTime`/`WheelsOn`, `DayOfWeek`, `Month` | "Day of Week" (lookup: 1 = Monday … 7 = Sunday, 9 = Unknown; only 1–7 occur); "Month" |
| P | Other calendar fields | `Quarter`, `DayofMonth` | "Quarter (1-4)"; "Day of Month" |
| P | Holidays | **absent** | |
| P | Tomorrow's flight schedule | `CRSArrTime`, `CRSDepTime`, `Origin`, `Reporting_Airline`, `CRSElapsedTime` | "CRS … (local time: hhmm)"; "CRS Elapsed Time of Flight, in Minutes". These exist only after the fact (latest data is October 2026). They work for a 2025 backtest, but a real dispatcher would need the schedule from another source. |
| P | Yesterday's delays | `ArrDelay`, `DepDelay`, `ArrDel15`, `CarrierDelay` … `LateAircraftDelay` on the previous date | "Difference in minutes between scheduled and actual arrival time. Early arrivals show negative numbers." The December 2024 file supplies 1 January 2025's "yesterday". At 6 p.m., today's evening flights haven't landed yet. |
| P | Target: more or fewer landings than scheduled | Built from the scheduled-hour, landed-hour and didn't-land rows above | |
| P | Target: any cancellation or diversion (yes/no) | `Cancelled`, `Diverted` | as above |
| P | "Every flight on time" baseline | Built from `CRSArrTime` | |
| R | Drivers on duty per hour | **absent** | |
| R | Idle-driver wage (dollars) | **absent** | |
| R | Customer wait time (≤ 15 minutes) | **absent** | |
| R | Passengers per flight / aircraft size | **absent** (only `Tail_Number`: "Tail Number") | |
| R | Share of passengers who take the shuttle | **absent** | |
| R | Customers one driver serves per hour / trip time | **absent** | |
| R | 75-driver cap | **absent** (a rule you set, not data) | |
| R | Staffing by the timetable (the benchmark) | Scheduled arrivals per hour come from `CRSArrTime`; the rule that turns them into drivers is **absent** | |

### Other things to know

- **Every raw file is over 50 MB (228–286 MB).** The 50 MB rule will keep all of them out of Git. For anyone to rerun the analysis, the README and `data_provenance.md` will need the BTS download steps.
- **Prompt log:** I didn't add this request's row to `prompt_log.md`, because you asked for read-only. I can add rows for both requests when you're ready.
- **Saving the code:** because nothing could be saved, the code that produced these numbers isn't in the project. It could become `scripts/01_audit.py` later.
- **Where the dictionary text came from:** the [BTS download page](https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr) field list, the table profile and database pages, and the BTS lookup tables for airports, airport IDs, CancellationCode and DayOfWeek.
