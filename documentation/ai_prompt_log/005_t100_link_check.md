# 005: Pre-join check of the T-100 passenger table against the LAS-bound flights

| | |
|---|---|
| Date | 2026-12-21 |
| Assistant | Claude Code (VS Code extension), model Claude Opus 5.5 (`claude-opus-5-5`) |
| Summary row | [prompt_log.md, row 5](../prompt_log.md) |

## Prompt (verbatim)

```text
Context: data/raw now holds the 14 BTS on-time files you profiled, plus [T-100 FILE NAME]: the BTS table "T-100 Domestic Segment (U.S. Carriers)" for 2025, all months, downloaded on [dec 17,2026 (the same for all the other data ] from https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45, with these fields: Passengers, DepPerformed, DepScheduled, Seats, AirlineID, UniqueCarrier, OriginAirportID, Origin, DestAirportID, Dest, Year, Month, Class. [I also downloaded December 2024 as FILE NAME | I did not download December 2024.] I want to give each LAS-bound flight an estimated passenger count: for its airline, origin and month, total passengers ÷ total departures performed on that route into LAS, for scheduled passenger service only. The flights are the 183,787 LAS-bound rows with FlightDate in 2025, plus the one dated 31 December 2024 that lands in 2025.

Ask: Before joining anything, tell me:
1. Which columns link the tables. I propose DOT_ID_Reporting_Airline = AirlineID, OriginAirportID = OriginAirportID, DestAirportID = DestAirportID, plus Year and Month. Confirm from the BTS lookup tables that both tables use the same codes.
2. Which Class values mean scheduled passenger service, quoting the BTS lookup table.
3. Whether the linking columns are unique in T-100 once rows are summed across aircraft types, and whether any route-month has zero departures performed.
4. The relationship this implies: one-to-one, many-to-one or many-to-many.
5. How many LAS-bound flights have no T-100 match, broken down by airline and by month; and how many T-100 routes into LAS have no flights in the on-time data.
6. How many rows the joined table should have.

Constraints: Report only. Do not join, filter, rename or save any data, and do not change the raw files. If the relationship is many-to-many, stop and explain why it would multiply rows. Do not guess what a code means: quote the lookup table or write UNDOCUMENTED. Log this prompt as CLAUDE.md requires.

Verify: Show total 2025 T-100 passengers on routes into LAS, for all carriers and for the 15 on-time reporting carriers only. For three routes (the busiest route, one flown by a regional carrier, and one from Hawaii), show for one month: T-100 passengers, departures performed and the resulting passengers per flight, next to the number of non-cancelled on-time flights on that route in that month.
```

## What the assistant did

1. **Found the T-100 file.** The prompt still had the placeholder "[T-100 FILE NAME]". Listing `data/raw` showed one new file, `T_T100D_SEGMENT_US_CARRIER_ONLY_20261221_042945.zip` (4.0 MB), and no December 2024 T-100 file. The same command listed the 15 on-time carriers' airline IDs:
   - 9E 20363, AA 19805, AS 19930, B6 20409, DL 19790, F9 20436, G4 20368, HA 19690, MQ 20398, NK 20416, OH 20397, OO 20304, UA 19977, WN 19393, YX 20452.
   - The command also printed the zip's first 600 bytes, which are binary and are left out here.

   ```bash
   ls -la data/raw | grep -v 'On_Time_Reporting'
   for f in data/raw/*; do case "$f" in *On_Time_Reporting*|*.gitkeep|*.DS_Store) ;; *) echo "== $f"; file "$f"; head -c 600 "$f"; echo; wc -l "$f";; esac; done
   ```
   ```python
   import pandas as pd, glob
   ids = set()
   for f in glob.glob('data/raw/On_Time_Reporting*.csv'):
       d = pd.read_csv(f, usecols=['Reporting_Airline','DOT_ID_Reporting_Airline'])
       ids |= set(map(tuple, d.drop_duplicates().values.tolist()))
   print(sorted(ids))
   ```
2. **Inspected the zip in memory, without extracting it.**
   - It holds one file, `T_T100D_SEGMENT_US_CARRIER_ONLY.csv`: 29,261,414 bytes, internal date 2026-12-21 04:29:44.
   - The file has 455,832 rows and 13 columns. The headers are `DEPARTURES_SCHEDULED, DEPARTURES_PERFORMED, SEATS, PASSENGERS, UNIQUE_CARRIER, AIRLINE_ID, ORIGIN_AIRPORT_ID, ORIGIN, DEST_AIRPORT_ID, DEST, YEAR, MONTH, CLASS`.
   - All rows are from 2025, months 1–12.

   ```python
   import zipfile, io, pandas as pd
   z = zipfile.ZipFile('data/raw/T_T100D_SEGMENT_US_CARRIER_ONLY_20261221_042945.zip')
   for i in z.infolist(): print(i.filename, i.file_size, 'bytes uncompressed', i.date_time)
   name = z.namelist()[0]
   raw = z.read(name)
   print(raw[:400].decode('utf-8', 'replace'))
   t = pd.read_csv(io.BytesIO(raw), low_memory=False)
   print('rows', len(t), 'cols', t.shape[1]); print(t.dtypes.to_string())
   print('Year/Month:', t.groupby(['YEAR','MONTH']).size().to_dict() if 'YEAR' in t else t.groupby(['Year','Month']).size().to_dict())
   ```
3. **Asked web-lookup helper 1, at the same time,** for the T-100 field definitions, the Class lookup, the airline-ID rows for the 15 carriers, the T-100 table description, and whether both download pages link to the same lookups. The prompt is quoted verbatim below.
4. **Ran the main script** from the assistant's temporary scratch area, outside the project. It reads only, and every count is taken by comparing sets of linking values; no tables are joined. Its code and output are below.
5. **Found and fixed a slip in the script.**
   - The script built its "15 carriers" set from the LAS-bound flights, which hold only 12 carriers.
   - A short follow-up step rebuilt everything with all 15 IDs and checked three more things: zero-passenger route-months, the size of a join to the unsummed rows, and the T-100 codes for all 15 IDs.
   - The totals didn't change, because 9E, OH and YX have no T-100 rows into LAS.
6. **Asked the helper for the BTS names** of the five carriers that appear only in T-100: QX, SY, MX, XP and AN.
7. **Wrote this record, added row 5 to `prompt_log.md`, and wrote the reply.**

## Code that was run (verbatim)

**Main script** (`t100_link_check.py`), run from the project folder:

```python
import pandas as pd, numpy as np, glob, re
pd.set_option('display.width', 220); pd.set_option('display.max_columns', 40); pd.set_option('display.max_rows', 300)
LAS = 12889
# ---- T-100: read the zip in memory (nothing is extracted to disk)
Z = 'data/raw/T_T100D_SEGMENT_US_CARRIER_ONLY_20261221_042945.zip'
t = pd.read_csv(Z, compression='zip', low_memory=False)
print('T-100 rows:', len(t), '| columns:', list(t.columns))
print('YEAR values:', sorted(t.YEAR.unique()), '| MONTH values:', sorted(t.MONTH.unique()))
# ---- On-time: LAS-bound rows from all 14 files
def ym(p):
    m = re.search(r'_(\d{4})_(\d{1,2})\.csv$', p); return int(m.group(1)), int(m.group(2))
files = sorted(glob.glob('data/raw/On_Time_Reporting*.csv'), key=ym)
COLS = ['FlightDate','Year','Month','Reporting_Airline','DOT_ID_Reporting_Airline','Origin','OriginAirportID','OriginState',
        'Dest','DestAirportID','CRSDepTime','CRSArrTime','Cancelled']
las = pd.concat([d[d.Dest == 'LAS'] for d in (pd.read_csv(f, usecols=COLS, low_memory=False) for f in files)], ignore_index=True)
to_min = lambda h: (h // 100) * 60 + h % 100
las['fdate'] = pd.to_datetime(las.FlightDate)
las['sched'] = las.fdate + pd.to_timedelta(to_min(las.CRSArrTime) + 1440 * (las.CRSArrTime < las.CRSDepTime), unit='m')
F = las[(las.fdate.dt.year == 2025) | ((las.fdate == '2024-12-31') & (las.sched.dt.year == 2025))].copy()
print(f'Flights in scope: {len(F):,} (dated 2025: {(F.fdate.dt.year == 2025).sum():,}; dated 2024-12-31 landing in 2025: {(F.fdate.dt.year == 2024).sum()})')

KEY_OT = ['DOT_ID_Reporting_Airline', 'OriginAirportID', 'DestAirportID', 'Year', 'Month']
KEY_T = ['AIRLINE_ID', 'ORIGIN_AIRPORT_ID', 'DEST_AIRPORT_ID', 'YEAR', 'MONTH']

print('\n=== 1. DO THE CODES AGREE IN THE DATA? ===')
ot_air = las.groupby('DOT_ID_Reporting_Airline').Reporting_Airline.agg(lambda s: sorted(s.unique()))
t_air = t.groupby('AIRLINE_ID').UNIQUE_CARRIER.agg(lambda s: sorted(s.unique()))
print(pd.DataFrame({'on-time code(s)': ot_air, 'T-100 code(s)': ot_air.index.map(t_air)}).to_string())
print('T-100 AIRLINE_IDs with >1 UNIQUE_CARRIER:', int((t_air.str.len() > 1).sum()), '| UNIQUE_CARRIERs with >1 AIRLINE_ID:', int((t.groupby('UNIQUE_CARRIER').AIRLINE_ID.nunique() > 1).sum()))
ot_ap = las.groupby('OriginAirportID').Origin.agg(lambda s: sorted(s.unique()))
t_ap = pd.concat([t[['ORIGIN_AIRPORT_ID','ORIGIN']].set_axis(['id','code'], axis=1), t[['DEST_AIRPORT_ID','DEST']].set_axis(['id','code'], axis=1)]).groupby('id').code.agg(lambda s: sorted(s.unique()))
both = ot_ap.index.intersection(t_ap.index)
print(f'Origin airport IDs of LAS-bound on-time flights: {len(ot_ap)}; also in T-100: {len(both)}; same airport code in both: {sum(ot_ap[i] == t_ap[i] for i in both)}')
print('LAS: on-time DestAirportID values for Dest LAS:', sorted(las.DestAirportID.unique()), '| T-100 DEST_AIRPORT_ID for DEST LAS:', sorted(t.loc[t.DEST == 'LAS', 'DEST_AIRPORT_ID'].unique()))

print('\n=== 2. CLASS VALUES ===')
tl_all = t[t.DEST_AIRPORT_ID == LAS]
print(pd.DataFrame({'rows_all_T100': t.CLASS.value_counts(), 'rows_into_LAS': tl_all.CLASS.value_counts(),
                    'passengers_into_LAS': tl_all.groupby('CLASS').PASSENGERS.sum(),
                    'deps_performed_into_LAS': tl_all.groupby('CLASS').DEPARTURES_PERFORMED.sum()}).fillna(0).to_string())
SP = [c for c in ['A', 'C', 'E', 'F'] if c in set(t.CLASS)]
print('Scheduled-passenger classes present in the file:', SP)

print('\n=== 3. UNIQUENESS AFTER SUMMING, AND ZERO DEPARTURES ===')
tl = tl_all[tl_all.CLASS.isin(SP)]
rpk = tl.groupby(KEY_T).size()
print(f'Scheduled-passenger T-100 rows into LAS: {len(tl):,} | distinct link keys: {len(rpk):,} | keys with more than one row: {(rpk > 1).sum():,} | most rows for one key: {rpk.max()}')
print('Rows per key:', rpk.value_counts().sort_index().to_dict())
for c in ['UNIQUE_CARRIER', 'ORIGIN', 'DEST']:
    print(f'  keys with more than one {c} value:', int((tl.groupby(KEY_T)[c].nunique() > 1).sum()))
S = tl.groupby(KEY_T)[['PASSENGERS', 'DEPARTURES_PERFORMED', 'DEPARTURES_SCHEDULED', 'SEATS']].sum()
print(f'After summing: {len(S):,} rows; link key unique: {S.index.is_unique}')
z = S.DEPARTURES_PERFORMED == 0
print(f'Route-months with zero departures performed: {z.sum()} | their passengers: {S.loc[z, "PASSENGERS"].sum():.0f} | their departures scheduled: {S.loc[z, "DEPARTURES_SCHEDULED"].sum():.0f}')
print(f'Route-months with passengers > 0 but zero departures performed: {((S.PASSENGERS > 0) & z).sum()}')
code = t.groupby('AIRLINE_ID').UNIQUE_CARRIER.first(); apc = t_ap.str[0]
if z.any():
    zz = S[z].reset_index(); zz['carrier'] = zz.AIRLINE_ID.map(code); zz['origin'] = zz.ORIGIN_AIRPORT_ID.map(apc)
    print(zz[['carrier', 'origin', 'YEAR', 'MONTH', 'PASSENGERS', 'DEPARTURES_PERFORMED', 'DEPARTURES_SCHEDULED']].to_string(index=False))

print('\n=== 4. RELATIONSHIP ===')
fk = F.groupby(KEY_OT).size()
print(f'On-time link keys: {len(fk):,} | flights per key: min {fk.min()}, median {fk.median():.0f}, max {fk.max()} | keys with more than one flight: {(fk > 1).sum():,}')

print('\n=== 5. MATCHES (set comparison of link keys; no join) ===')
fkeys = pd.MultiIndex.from_frame(F[KEY_OT])
F['matched'] = fkeys.isin(S.index)
F['zero_dep'] = fkeys.isin(S.index[z])
other = pd.MultiIndex.from_frame(tl_all[~tl_all.CLASS.isin(SP)][KEY_T]).unique()
F['other_class_only'] = ~F.matched & fkeys.isin(other)
print(f'Flights with a scheduled-passenger T-100 match: {F.matched.sum():,} | without: {(~F.matched).sum():,} | matched to a zero-departure route-month: {F.zero_dep.sum()} | unmatched but T-100 has another class for that key: {F.other_class_only.sum()}')
by_air = F.groupby('Reporting_Airline').agg(flights=('matched', 'size'), unmatched=('matched', lambda s: int((~s).sum())))
by_air['pct_unmatched'] = (100 * by_air.unmatched / by_air.flights).round(2)
print(by_air.to_string())
F['ym'] = F.Year.astype(str) + '-' + F.Month.astype(str).str.zfill(2)
by_m = F.groupby('ym').agg(flights=('matched', 'size'), unmatched=('matched', lambda s: int((~s).sum())))
by_m['pct_unmatched'] = (100 * by_m.unmatched / by_m.flights).round(2)
print(by_m.to_string())
um = F[~F.matched].groupby(['Reporting_Airline', 'Origin', 'ym']).size().rename('flights').reset_index()
print('Unmatched flights by airline, origin and month:'); print(um.to_string(index=False))

print('\n--- T-100 route-months into LAS with no on-time flights ---')
IDS15 = set(ot_air.index)
To = S[~S.index.isin(fk.index)].reset_index()
To['carrier'] = To.AIRLINE_ID.map(code); To['origin'] = To.ORIGIN_AIRPORT_ID.map(apc)
To['group'] = np.where(To.AIRLINE_ID.isin(IDS15), 'one of the 15 on-time carriers', 'other carrier')
To['flown'] = np.where(To.DEPARTURES_PERFORMED > 0, 'departures > 0', 'zero departures')
print(f'Total: {len(To):,} of {len(S):,} route-months; distinct airline-origin routes: {To.groupby(["AIRLINE_ID","ORIGIN_AIRPORT_ID"]).ngroups}')
print(To.groupby(['group', 'flown']).agg(route_months=('PASSENGERS', 'size'), routes=('origin', lambda s: To.loc[s.index].groupby(['AIRLINE_ID','ORIGIN_AIRPORT_ID']).ngroups),
      passengers=('PASSENGERS', 'sum'), deps_performed=('DEPARTURES_PERFORMED', 'sum')).to_string())
print(To.groupby(['group', 'carrier']).agg(route_months=('PASSENGERS', 'size'), passengers=('PASSENGERS', 'sum'), deps_performed=('DEPARTURES_PERFORMED', 'sum')).sort_values('passengers', ascending=False).to_string())
print('Route-months of the 15 carriers with no on-time flights:')
print(To[To.group != 'other carrier'][['carrier', 'origin', 'YEAR', 'MONTH', 'PASSENGERS', 'DEPARTURES_PERFORMED', 'DEPARTURES_SCHEDULED']].to_string(index=False))

print('\n=== 6. ROW COUNT OF A JOIN ===')
print(f'Left join (keep every flight): {len(F):,} rows | inner join on matches with departures > 0: {int((F.matched & ~F.zero_dep).sum()):,} rows')

print('\n=== VERIFY: 2025 T-100 PASSENGERS ON ROUTES INTO LAS ===')
tot = pd.DataFrame({'all classes': [tl_all.PASSENGERS.sum(), tl_all[tl_all.AIRLINE_ID.isin(IDS15)].PASSENGERS.sum()],
                    'scheduled passenger (' + '+'.join(SP) + ')': [tl.PASSENGERS.sum(), tl[tl.AIRLINE_ID.isin(IDS15)].PASSENGERS.sum()]},
                   index=['all carriers', 'the 15 on-time carriers'])
print(tot.map(lambda v: f'{v:,.0f}').to_string())
print('Carriers into LAS in T-100 (scheduled passenger):', tl.UNIQUE_CARRIER.nunique())
mk = F.matched & ~F.zero_dep
print(f'Matched route-months: T-100 departures performed {S.loc[S.index.isin(fkeys[mk.values]), "DEPARTURES_PERFORMED"].sum():,.0f} vs non-cancelled on-time flights {int((mk & (F.Cancelled == 0)).sum()):,}')

print('\n=== VERIFY: THREE ROUTES, ONE MONTH ===')
rt = S.groupby(level=['AIRLINE_ID', 'ORIGIN_AIRPORT_ID']).PASSENGERS.sum().sort_values(ascending=False)
REG = {20363, 20398, 20397, 20304, 20452}           # 9E, MQ, OH, OO, YX
HI = set(las.loc[las.OriginState == 'HI', 'OriginAirportID'])
pick = {'busiest route': rt.index[0],
        'regional carrier': next(k for k in rt.index if k[0] in REG),
        'from Hawaii': next(k for k in rt.index if k[1] in HI)}
MONTH = 7
rows = []
for lab, (a, o) in pick.items():
    s = S.loc[(a, o, LAS, 2025, MONTH)]
    f = F[(F.DOT_ID_Reporting_Airline == a) & (F.OriginAirportID == o) & (F.Year == 2025) & (F.Month == MONTH)]
    rows.append({'route': lab, 'carrier': code[a], 'origin': apc[o], 'month': f'2025-{MONTH:02d}', 'T100_passengers': int(s.PASSENGERS),
                 'T100_deps_performed': int(s.DEPARTURES_PERFORMED), 'T100_deps_scheduled': int(s.DEPARTURES_SCHEDULED),
                 'passengers_per_flight': round(s.PASSENGERS / s.DEPARTURES_PERFORMED, 1),
                 'ontime_flights': len(f), 'ontime_not_cancelled': int((f.Cancelled == 0).sum()),
                 'route_2025_passengers': int(rt[(a, o)])})
print(pd.DataFrame(rows).to_string(index=False))
```

**Follow-up step**, run with `python3 - <path to the main script>`:

```python
import sys, io, runpy, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(sys.argv[1])           # rebuild the same in-memory objects, silently
t, tl, tl_all, S, F, rpk, KEY_OT, code = g['t'], g['tl'], g['tl_all'], g['S'], g['F'], g['rpk'], g['KEY_OT'], g['code']
import pandas as pd
ALL15 = {'9E': 20363, 'AA': 19805, 'AS': 19930, 'B6': 20409, 'DL': 19790, 'F9': 20436, 'G4': 20368, 'HA': 19690,
         'MQ': 20398, 'NK': 20416, 'OH': 20397, 'OO': 20304, 'UA': 19977, 'WN': 19393, 'YX': 20452}   # from the on-time files
print('T-100 codes for the 15 on-time airline IDs (whole file):')
print({k: sorted(t.loc[t.AIRLINE_ID == v, 'UNIQUE_CARRIER'].unique()) for k, v in ALL15.items()})
print('9E/OH/YX rows into LAS in T-100, any class:', int(tl_all.AIRLINE_ID.isin([20363, 20397, 20452]).sum()))
ids = set(ALL15.values())
print('2025 T-100 passengers into LAS, the 15 carriers: all classes', f'{tl_all[tl_all.AIRLINE_ID.isin(ids)].PASSENGERS.sum():,.0f}',
      '| scheduled passenger (F)', f'{tl[tl.AIRLINE_ID.isin(ids)].PASSENGERS.sum():,.0f}')
print('Same, all carriers: all classes', f'{tl_all.PASSENGERS.sum():,.0f}', '| F', f'{tl.PASSENGERS.sum():,.0f}')
fkeys = pd.MultiIndex.from_frame(F[KEY_OT])
zp = S.index[S.PASSENGERS == 0]
print('Matched flights whose route-month has 0 T-100 passengers:', int(fkeys.isin(zp).sum()), '| such route-months among matched keys:', int(S.index[S.PASSENGERS == 0].isin(fkeys).sum()))
m = fkeys.isin(rpk.index)
print('Rows a join to the UNSUMMED T-100 rows would create:', f'{int(rpk.reindex(fkeys[m]).sum()) + int((~m).sum()):,}', 'vs', f'{len(F):,} flights')
```

## Output (verbatim)

<details>
<summary>Main script output</summary>

```text
T-100 rows: 455832 | columns: ['DEPARTURES_SCHEDULED', 'DEPARTURES_PERFORMED', 'SEATS', 'PASSENGERS', 'UNIQUE_CARRIER', 'AIRLINE_ID', 'ORIGIN_AIRPORT_ID', 'ORIGIN', 'DEST_AIRPORT_ID', 'DEST', 'YEAR', 'MONTH', 'CLASS']
YEAR values: [np.int64(2025)] | MONTH values: [np.int64(1), np.int64(2), np.int64(3), np.int64(4), np.int64(5), np.int64(6), np.int64(7), np.int64(8), np.int64(9), np.int64(10), np.int64(11), np.int64(12)]
Flights in scope: 183,788 (dated 2025: 183,787; dated 2024-12-31 landing in 2025: 1)

=== 1. DO THE CODES AGREE IN THE DATA? ===
                         on-time code(s) T-100 code(s)
DOT_ID_Reporting_Airline                              
19393                               [WN]          [WN]
19690                               [HA]          [HA]
19790                               [DL]          [DL]
19805                               [AA]          [AA]
19930                               [AS]          [AS]
19977                               [UA]          [UA]
20304                               [OO]          [OO]
20368                               [G4]          [G4]
20398                               [MQ]          [MQ]
20409                               [B6]          [B6]
20416                               [NK]          [NK]
20436                               [F9]          [F9]
T-100 AIRLINE_IDs with >1 UNIQUE_CARRIER: 0 | UNIQUE_CARRIERs with >1 AIRLINE_ID: 0
Origin airport IDs of LAS-bound on-time flights: 128; also in T-100: 128; same airport code in both: 128
LAS: on-time DestAirportID values for Dest LAS: [np.int64(12889)] | T-100 DEST_AIRPORT_ID for DEST LAS: [np.int64(12889)]

=== 2. CLASS VALUES ===
       rows_all_T100  rows_into_LAS  passengers_into_LAS  deps_performed_into_LAS
CLASS                                                                            
F             358904           7333           24762353.0                 188094.0
G              33488            111                  0.0                   1645.0
L              53905            505             188962.0                   8613.0
P               9535             43                157.0                    757.0
Scheduled-passenger classes present in the file: ['F']

=== 3. UNIQUENESS AFTER SUMMING, AND ZERO DEPARTURES ===
Scheduled-passenger T-100 rows into LAS: 7,333 | distinct link keys: 3,136 | keys with more than one row: 2,207 | most rows for one key: 9
Rows per key: {1: 929, 2: 828, 3: 978, 4: 274, 5: 70, 6: 41, 7: 10, 8: 2, 9: 4}
  keys with more than one UNIQUE_CARRIER value: 0
  keys with more than one ORIGIN value: 0
  keys with more than one DEST value: 0
After summing: 3,136 rows; link key unique: True
Route-months with zero departures performed: 0 | their passengers: 0 | their departures scheduled: 0
Route-months with passengers > 0 but zero departures performed: 0

=== 4. RELATIONSHIP ===
On-time link keys: 2,778 | flights per key: min 1, median 31, max 399 | keys with more than one flight: 2,752

=== 5. MATCHES (set comparison of link keys; no join) ===
Flights with a scheduled-passenger T-100 match: 183,787 | without: 1 | matched to a zero-departure route-month: 0 | unmatched but T-100 has another class for that key: 0
                   flights  unmatched  pct_unmatched
Reporting_Airline                                   
AA                   14551          0           0.00
AS                    5611          0           0.00
B6                    3339          0           0.00
DL                   15995          0           0.00
F9                   11955          1           0.01
G4                    7446          0           0.00
HA                    1585          0           0.00
MQ                       9          0           0.00
NK                   16133          0           0.00
OO                    5136          0           0.00
UA                   15226          0           0.00
WN                   86802          0           0.00
         flights  unmatched  pct_unmatched
ym                                        
2024-12        1          1          100.0
2025-01    15004          0            0.0
2025-02    14180          0            0.0
2025-03    16447          0            0.0
2025-04    16033          0            0.0
2025-05    16708          0            0.0
2025-06    15785          0            0.0
2025-07    15724          0            0.0
2025-08    14921          0            0.0
2025-09    14405          0            0.0
2025-10    15606          0            0.0
2025-11    14437          0            0.0
2025-12    14537          0            0.0
Unmatched flights by airline, origin and month:
Reporting_Airline Origin      ym  flights
               F9    SFO 2024-12        1

--- T-100 route-months into LAS with no on-time flights ---
Total: 359 of 3,136 route-months; distinct airline-origin routes: 104
                                               route_months  routes  passengers  deps_performed
group                          flown                                                           
one of the 15 on-time carriers departures > 0           109      69     11090.0           158.0
other carrier                  departures > 0           250      35    450771.0          5330.0
                                        route_months  passengers  deps_performed
group                          carrier                                          
other carrier                  QX                 60    145079.0          2331.0
                               SY                 18    144124.0           897.0
                               MX                126    137316.0          1203.0
                               XP                 21     21559.0           193.0
one of the 15 on-time carriers AA                 20      3730.0            26.0
other carrier                  AN                 25      2693.0           706.0
one of the 15 on-time carriers UA                 14      1989.0            15.0
                               DL                  9      1612.0            11.0
                               G4                  7      1159.0             7.0
                               AS                  8       881.0             8.0
                               B6                  6       778.0             6.0
                               WN                  8       734.0             8.0
                               NK                  1       132.0             1.0
                               MQ                  1        74.0             1.0
                               OO                 35         1.0            75.0
Route-months of the 15 carriers with no on-time flights:
carrier origin  YEAR  MONTH  PASSENGERS  DEPARTURES_PERFORMED  DEPARTURES_SCHEDULED
     WN    CVG  2025      5       167.0                   1.0                   0.0
     WN    FLL  2025     11        39.0                   1.0                   0.0
     WN    LGA  2025      1         0.0                   1.0                   0.0
     WN    RIC  2025      1         9.0                   1.0                   0.0
     WN    RIC  2025      7       135.0                   1.0                   0.0
     WN    SGU  2025      1       132.0                   1.0                   0.0
     WN    SGU  2025      7        96.0                   1.0                   0.0
     WN    SGU  2025     10       156.0                   1.0                   0.0
     DL    ABQ  2025     11       174.0                   1.0                   0.0
     DL    LIH  2025     12        89.0                   1.0                   0.0
     DL    ONT  2025      6       138.0                   1.0                   0.0
     DL    ONT  2025      7       326.0                   2.0                   0.0
     DL    PHX  2025      6       290.0                   2.0                   0.0
     DL    PSP  2025      1       160.0                   1.0                   0.0
     DL    TPA  2025     12       168.0                   1.0                   0.0
     DL    TUL  2025      2       117.0                   1.0                   0.0
     DL    TUL  2025     10       150.0                   1.0                   0.0
     AA    AUS  2025     10       171.0                   1.0                   1.0
     AA    BOS  2025      9       169.0                   1.0                   1.0
     AA    BOS  2025     10       196.0                   1.0                   1.0
     AA    CLE  2025     10       166.0                   1.0                   1.0
     AA    COS  2025      6       190.0                   1.0                   1.0
     AA    CVG  2025      8        96.0                   1.0                   1.0
     AA    CVG  2025     10       149.0                   1.0                   1.0
     AA    EUG  2025      5       131.0                   1.0                   1.0
     AA    EUG  2025      9       105.0                   1.0                   1.0
     AA    EWR  2025      6       172.0                   1.0                   1.0
     AA    GEG  2025      5       148.0                   1.0                   1.0
     AA    MCI  2025      3        70.0                   1.0                   1.0
     AA    MCO  2025      1         0.0                   1.0                   1.0
     AA    ONT  2025      6       245.0                   2.0                   2.0
     AA    ONT  2025      7       839.0                   5.0                   5.0
     AA    ONT  2025      9       168.0                   1.0                   1.0
     AA    PDX  2025      8       272.0                   2.0                   2.0
     AA    RNO  2025      9       170.0                   1.0                   1.0
     AA    SFO  2025      8       165.0                   1.0                   1.0
     AA    SLC  2025      6       108.0                   1.0                   1.0
     AS    AUS  2025      7       144.0                   1.0                   0.0
     AS    FAT  2025      1       122.0                   1.0                   0.0
     AS    JFK  2025      9       134.0                   1.0                   0.0
     AS    ORD  2025     10        51.0                   1.0                   0.0
     AS    PSP  2025      6        49.0                   1.0                   0.0
     AS    PSP  2025      7        51.0                   1.0                   0.0
     AS    SAN  2025     10       162.0                   1.0                   0.0
     AS    SAN  2025     12       168.0                   1.0                   0.0
     UA    ABQ  2025      6       162.0                   1.0                   0.0
     UA    BNA  2025     12       148.0                   1.0                   0.0
     UA    IND  2025      5       103.0                   1.0                   0.0
     UA    MFR  2025      5        84.0                   1.0                   0.0
     UA    OMA  2025      8       173.0                   1.0                   0.0
     UA    ONT  2025      6        55.0                   1.0                   0.0
     UA    ONT  2025      7        92.0                   1.0                   0.0
     UA    ONT  2025      9       164.0                   1.0                   0.0
     UA    PHX  2025      1       317.0                   2.0                   0.0
     UA    PHX  2025      5       114.0                   1.0                   0.0
     UA    PHX  2025      6       174.0                   1.0                   0.0
     UA    PSP  2025      1       171.0                   1.0                   0.0
     UA    PSP  2025      7       153.0                   1.0                   0.0
     UA    SLC  2025      7        79.0                   1.0                   0.0
     OO    ACT  2025     11         0.0                   1.0                   1.0
     OO    BUR  2025     12         0.0                   1.0                   1.0
     OO    BZN  2025      3         0.0                   1.0                   1.0
     OO    DEN  2025      3         0.0                   2.0                   2.0
     OO    DEN  2025      5         0.0                   1.0                   1.0
     OO    DEN  2025      7         0.0                   1.0                   1.0
     OO    DEN  2025     11         1.0                   3.0                   3.0
     OO    DFW  2025      9         0.0                   1.0                   1.0
     OO    DSM  2025      8         0.0                   1.0                   1.0
     OO    EUG  2025      2         0.0                   1.0                   1.0
     OO    FAT  2025      9         0.0                   1.0                   1.0
     OO    LAS  2025      1         0.0                   5.0                   5.0
     OO    LAS  2025      2         0.0                   3.0                   3.0
     OO    LAS  2025      3         0.0                   3.0                   3.0
     OO    LAS  2025      4         0.0                   3.0                   3.0
     OO    LAS  2025      5         0.0                   2.0                   2.0
     OO    LAS  2025      6         0.0                   4.0                   4.0
     OO    LAS  2025      7         0.0                   4.0                   4.0
     OO    LAS  2025      8         0.0                   2.0                   2.0
     OO    LAS  2025      9         0.0                   5.0                   5.0
     OO    LAS  2025     10         0.0                   8.0                   8.0
     OO    LAS  2025     11         0.0                   4.0                   4.0
     OO    LAS  2025     12         0.0                   5.0                   5.0
     OO    OKC  2025      3         0.0                   1.0                   1.0
     OO    OKC  2025     11         0.0                   1.0                   1.0
     OO    OMA  2025     11         0.0                   1.0                   1.0
     OO    PSP  2025      1         0.0                   1.0                   1.0
     OO    PSP  2025      5         0.0                   1.0                   1.0
     OO    SEA  2025      8         0.0                   1.0                   1.0
     OO    SFO  2025      5         0.0                   1.0                   1.0
     OO    SFO  2025      9         0.0                   1.0                   1.0
     OO    SLC  2025      1         0.0                   1.0                   1.0
     OO    SLC  2025      3         0.0                   1.0                   1.0
     OO    SLC  2025      9         0.0                   1.0                   1.0
     OO    SLC  2025     12         0.0                   2.0                   2.0
     G4    AZA  2025      2       169.0                   1.0                   1.0
     G4    AZA  2025     11       178.0                   1.0                   1.0
     G4    LAS  2025      4       120.0                   1.0                   1.0
     G4    PDX  2025      3       167.0                   1.0                   1.0
     G4    PDX  2025      6       166.0                   1.0                   1.0
     G4    PVU  2025      6       179.0                   1.0                   1.0
     G4    SNA  2025      2       180.0                   1.0                   1.0
     MQ    SEA  2025      8        74.0                   1.0                   1.0
     B6    ABQ  2025      7       152.0                   1.0                   0.0
     B6    DEN  2025      4       127.0                   1.0                   0.0
     B6    DEN  2025      6       149.0                   1.0                   0.0
     B6    DFW  2025     10       137.0                   1.0                   0.0
     B6    SFO  2025      2        63.0                   1.0                   0.0
     B6    SLC  2025      9       150.0                   1.0                   0.0
     NK    DEN  2025      5       132.0                   1.0                   1.0

=== 6. ROW COUNT OF A JOIN ===
Left join (keep every flight): 183,788 rows | inner join on matches with departures > 0: 183,787 rows

=== VERIFY: 2025 T-100 PASSENGERS ON ROUTES INTO LAS ===
                        all classes scheduled passenger (F)
all carriers             24,951,472              24,762,353
the 15 on-time carriers  24,321,593              24,311,582
Carriers into LAS in T-100 (scheduled passenger): 17
Matched route-months: T-100 departures performed 182,606 vs non-cancelled on-time flights 182,389

=== VERIFY: THREE ROUTES, ONE MONTH ===
           route carrier origin   month  T100_passengers  T100_deps_performed  T100_deps_scheduled  passengers_per_flight  ontime_flights  ontime_not_cancelled  route_2025_passengers
   busiest route      AA    DFW 2025-07            49563                  305                  317                  162.5             320                   308                 630258
regional carrier      OO    SAN 2025-07            10840                  198                  198                   54.7             201                   198                 110001
     from Hawaii      HA    HNL 2025-07            24375                   93                   93                  262.1              93                    93                 285281
```

</details>

<details>
<summary>Follow-up step output</summary>

```text
T-100 codes for the 15 on-time airline IDs (whole file):
{'9E': ['9E'], 'AA': ['AA'], 'AS': ['AS'], 'B6': ['B6'], 'DL': ['DL'], 'F9': ['F9'], 'G4': ['G4'], 'HA': ['HA'], 'MQ': ['MQ'], 'NK': ['NK'], 'OH': ['OH'], 'OO': ['OO'], 'UA': ['UA'], 'WN': ['WN'], 'YX': ['YX']}
9E/OH/YX rows into LAS in T-100, any class: 0
2025 T-100 passengers into LAS, the 15 carriers: all classes 24,321,593 | scheduled passenger (F) 24,311,582
Same, all carriers: all classes 24,951,472 | F 24,762,353
Matched flights whose route-month has 0 T-100 passengers: 0 | such route-months among matched keys: 0
Rows a join to the UNSUMMED T-100 rows would create: 577,213 vs 183,788 flights
```

</details>

## Prompts sent to web-lookup helper 1 (verbatim)

```text
New verbatim lookups for a second BTS table, please; same rules as before (verbatim only, say NOT FOUND if absent, give URLs).
(A) T-100 Domestic Segment (U.S. Carriers) download page: https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45
 1. Quote the description the page gives for each field: Passengers, DepPerformed, DepScheduled, Seats, AirlineID, UniqueCarrier, OriginAirportID, Origin, DestAirportID, Dest, Year, Month, Class.
 2. For every one of those fields that has a "Get Lookup Table" link, give the link URL (the Y11x72=... code) and the lookup's name.
 3. Fetch the Class lookup and quote ALL of its rows verbatim.
 4. From the AirlineID lookup, quote verbatim the rows for these IDs: 20363, 19805, 19930, 20409, 19790, 20436, 20368, 19690, 20398, 20416, 20397, 20304, 19977, 19393, 20452.
 5. From the table's TableInfo page (linked from the download page; or https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FIM ...), quote short verbatim phrases saying what the table contains, what one record represents (e.g. by aircraft type / service class), and its "Latest Available Data".
(B) On the On-Time download page https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr, give the "Get Lookup Table" link URLs for DOT_ID_Reporting_Airline, OriginAirportID and DestAirportID, and say for each whether it is exactly the same URL as the T-100 page's link for AirlineID, OriginAirportID and DestAirportID respectively.
```

```text
One more verbatim lookup: from the unique-carrier lookup https://www.transtats.bts.gov/Download_Lookup.asp?Y11x72=Y_haVdhR_PNeeVRef quote verbatim the rows for codes QX, SY, MX, XP and AN. If a code has several rows (e.g. with numeric suffixes like "AN (1)"), quote all of them. Say NOT FOUND for any code that isn't there.
```

## What the helper reported (summary)

- **T-100 field descriptions** (download page):
  - Passengers: "Non-Stop Segment Passengers Transported"
  - DepPerformed: "Departures Performed"
  - DepScheduled: "Departures Scheduled"
  - Seats: "Available Seats"
  - AirlineID: "An identification number assigned by US DOT to identify a unique airline (carrier)." [the rest paraphrased by the helper]
  - UniqueCarrier: "Unique Carrier Code. …"
  - OriginAirportID / DestAirportID: "Origin Airport, Airport ID." / "Destination Airport, Airport ID." followed by "An identification number assigned by US DOT to identify a unique airport."
  - Origin: "Origin Airport"; Dest: "Destination Airport"; Year: "Year"; Month: "Month"; Class: "Service Class".
- **Lookup links.** Both pages link to the same lookups:
  - Airline ID: `Download_Lookup.asp?Y11x72=Y_NVeYVaR_VQ` for T-100 AirlineID and on-time DOT_ID_Reporting_Airline.
  - Airport ID: `Download_Lookup.asp?Y11x72=Y_NVecbeg_VQ` for origin and destination airport IDs on both pages.
  - Class: `Y_fReiVPR_PYNff`. Unique carrier: `Y_haVdhR_PNeeVRef`.
- **Class lookup, all rows:**
  - "A","Scheduled First Class Passenger/ Cargo Service A"
  - "C","Scheduled Coach Passenger/ Cargo Service C"
  - "E","Scheduled Mixed First Class And Coach, Passenger/ Cargo Service E"
  - "F","Scheduled Passenger/ Cargo Service F"
  - "G","Scheduled All Cargo Service G"
  - "H","Humane Reason Unscheduled, Non-Revenue-Generating"
  - "K","Scheduled Service K (F+G)"
  - "L","Non-Scheduled Civilian Passenger/ Cargo Service L"
  - "N","Non-Scheduled Military Passenger/ Cargo Service N"
  - "P","Non-Scheduled Civilian All Cargo Service P"
  - "Q","Non-Scheduled Services (Other Than Charter) Q"
  - "R","Non-Scheduled Military All Cargo R"
  - "V","Non-Scheduled Service V (L+N+P+R) For U.S. Carrier And (L+P+Q) For Foreign Carrier"
  - "Z","All Service Z (K+V)"
- **Airline-ID lookup:** all 15 IDs were found. Examples: "19393","Southwest Airlines Co.: WN"; "20304","SkyWest Airlines Inc.: OO"; "19690","Hawaiian Airlines Inc.: HA"; "19805","American Airlines Inc.: AA"; "20436","Frontier Airlines Inc.: F9". The helper quoted every one of the 15 rows.
- **T-100 TableInfo:**
  - "This table contains domestic non-stop segment data reported by U.S. air carriers, including carrier, origin, destination, aircraft type and service class".
  - "Latest Available Data": "September, 2026".
  - No sentence defines what one record is.
- **Unique-carrier lookup:**
  - "QX","Horizon Air"
  - "SY","Sun Country Airlines d/b/a MN Airlines"
  - "MX","Breeze Aviation Group DBA  Breeze" (there is also "MX (1)","Compania Mexicana De Aviaci")
  - "XP","TEM Enterprises dba  Avelo Airlines"
  - "AN","ADVANCED AIR, LLC"
  - The helper said the automatic summary of its first read had wrongly reported QX missing. It used only the raw text.

## Files created or changed

- Created: `documentation/ai_prompt_log/005_t100_link_check.md` (this record)
- Changed: `documentation/prompt_log.md` (row 5)
- Nothing in `data/`, `output/` or `scripts/`. The raw zip was read in memory and not extracted.

## Assumptions and deviations

- **The prompt still had two template placeholders:** the T-100 file name and the December 2024 choice. The assistant found the file in `data/raw` and found no December 2024 T-100 file.
- **The download date** in the prompt (17 December 2026) differs from the file's name and the zip's internal date (21 December 2026, 04:29). The assistant reported this and didn't change anything.
- **"Do not join, filter"** was read as "don't build or keep a joined or filtered table". To count, the assistant selected rows in memory (LAS-bound flights; class F rows into LAS) and compared sets of linking values.
- **A flight's month** is its on-time `Month`, the month of its FlightDate. That is why the 31 December 2024 flight looks for December 2024 in T-100.
- **"Regional carrier"** isn't a BTS category. The assistant chose 9E, MQ, OH, OO and YX and said so in the reply.
- **"Busiest route"** means the airline–origin route with the most 2025 class F passengers into LAS. **"From Hawaii"** means an origin with OriginState = HI. The month shown for all three is July 2025.
- **The first run's "15 carriers" set held only 12 IDs.** This was fixed in the follow-up step, and the totals didn't change.
- **No findings were interpreted,** as CLAUDE.md asks.

## Reply (verbatim; links adjusted to work from this folder)

Here's what you asked, from the files as they are. Nothing was joined or saved, and the raw files are untouched. To count matches, I selected rows in memory and compared the sets of linking values; no joined table was ever built. The only files written are the two log entries.

**About the T-100 file.** Your prompt still has two template placeholders, so here is what's in `data/raw`:
- **The file** is `T_T100D_SEGMENT_US_CARRIER_ONLY_20261221_042945.zip`. It's a zip archive holding one CSV of 455,832 rows, which I read without extracting.
- **The months** are January–December 2025 only. There's no December 2024 T-100 file.
- **The download date doesn't match.** Both the file name and the zip's internal date say 21 December 2026, 04:29, but your prompt says 17 December 2026. Worth checking before you fill in `data_provenance.md`.
- **The column headers** differ from the download page's field names: `DEPARTURES_SCHEDULED`, `DEPARTURES_PERFORMED`, `SEATS`, `PASSENGERS`, `UNIQUE_CARRIER`, `AIRLINE_ID`, `ORIGIN_AIRPORT_ID`, `ORIGIN`, `DEST_AIRPORT_ID`, `DEST`, `YEAR`, `MONTH`, `CLASS`.

### 1. Linking columns: confirmed

| On-time | T-100 | BTS lookup used by both download pages |
|---|---|---|
| DOT_ID_Reporting_Airline | AIRLINE_ID (AirlineID) | the same airline-ID lookup (`Y_NVeYVaR_VQ`) |
| OriginAirportID | ORIGIN_AIRPORT_ID | the same airport-ID lookup (`Y_NVecbeg_VQ`) |
| DestAirportID | DEST_AIRPORT_ID | the same airport-ID lookup (`Y_NVecbeg_VQ`) |
| Year, Month | YEAR, MONTH | Year has no lookup; both files hold 2025 and 1–12 |

Both pages define the airline ID the same way: "An identification number assigned by US DOT to identify a unique airline (carrier)." The data agrees too:
- **Airlines:** the airline-ID lookup lists all 15 IDs; for example, "19393","Southwest Airlines Co.: WN" and "20304","SkyWest Airlines Inc.: OO". In T-100, each of the 15 IDs carries the same carrier code as in the on-time files. Across the whole T-100 file, no ID has two codes and no code has two IDs.
- **Origin airports:** all 128 origin airport IDs of the LAS-bound flights are in T-100, each with the same airport code.
- **LAS:** it is 12889 in both files.
- **Month to use:** each flight's month is its on-time `Month`, the month of its FlightDate.

### 2. Scheduled passenger service = Class F

The BTS Class lookup ("Service Class") has four scheduled passenger codes:
- "A","Scheduled First Class Passenger/ Cargo Service A"
- "C","Scheduled Coach Passenger/ Cargo Service C"
- "E","Scheduled Mixed First Class And Coach, Passenger/ Cargo Service E"
- "F","Scheduled Passenger/ Cargo Service F"

**Only F occurs in your file.** The other classes in the file are:
- "G","Scheduled All Cargo Service G"
- "L","Non-Scheduled Civilian Passenger/ Cargo Service L"
- "P","Non-Scheduled Civilian All Cargo Service P"

Also in the lookup, but not in the file: "K","Scheduled Service K (F+G)", a total that includes all-cargo flights.

| Class, rows into LAS | Rows | Passengers | Departures performed |
|---|---:|---:|---:|
| F | 7,333 | 24,762,353 | 188,094 |
| G | 111 | 0 | 1,645 |
| L | 505 | 188,962 | 8,613 |
| P | 43 | 157 | 757 |

### 3. Unique once summed; no zero-departure route-months

- **Before summing:** there are 7,333 class F rows into LAS on 3,136 linking-value combinations. 2,207 of those combinations have 2–9 rows (the file has no aircraft-type column, so the rows can't be told apart).
- **Rows per combination:** 929 have 1, 828 have 2, 978 have 3, 274 have 4, 70 have 5, 41 have 6, 10 have 7, 2 have 8 and 4 have 9.
- **Code columns:** within each combination, the carrier code, origin code and destination code never vary.
- **After summing:** there are 3,136 rows, and the linking columns are unique.
- **Zero departures performed:** 0 route-months. There are also 0 matched route-months with 0 passengers.

### 4. Relationship: many-to-one, after summing

Many flights share one T-100 route-month. On the on-time side there are 2,778 linking-value combinations, holding 1 to 399 flights each (median 31). On the T-100 side, after summing, each combination appears once.

**Without summing first, it would be many-to-many.** Each flight would be repeated once for every T-100 row of its route-month: 577,213 rows instead of 183,788.

### 5. Unmatched flights and unmatched T-100 routes

**Flights without a T-100 match: 1 of 183,788.** It's the Frontier (F9) flight from SFO dated 31 December 2024; its month, December 2024, isn't in your T-100 file. All 183,787 flights dated 2025 match.

| Airline | Flights | No match |
|---|---:|---:|
| WN | 86,802 | 0 |
| NK | 16,133 | 0 |
| DL | 15,995 | 0 |
| UA | 15,226 | 0 |
| AA | 14,551 | 0 |
| F9 | 11,955 | 1 |
| G4 | 7,446 | 0 |
| AS | 5,611 | 0 |
| OO | 5,136 | 0 |
| B6 | 3,339 | 0 |
| HA | 1,585 | 0 |
| MQ | 9 | 0 |

| Month | Flights | No match |
|---|---:|---:|
| 2024-12 | 1 | 1 |
| 2025-01 to 2025-12 | 183,787 (14,180 to 16,708 a month) | 0 in every month |

9E, OH and YX have no LAS-bound flights in the on-time data.

**T-100 route-months into LAS with no on-time flights: 359 of 3,136**, on 104 airline–origin routes.

| Carrier group | Route-months | Routes | Passengers | Departures performed |
|---|---:|---:|---:|---:|
| Carriers not in the on-time data | 250 | 35 | 450,771 | 5,330 |
| The 15 on-time carriers | 109 | 69 | 11,090 | 158 |

- **Carriers not in the on-time data**, with their names from the BTS carrier lookup:

  | Carrier | Passengers | Route-months |
  |---|---:|---:|
  | QX "Horizon Air" | 145,079 | 60 |
  | SY "Sun Country Airlines d/b/a MN Airlines" | 144,124 | 18 |
  | MX "Breeze Aviation Group DBA  Breeze" | 137,316 | 126 |
  | XP "TEM Enterprises dba  Avelo Airlines" | 21,559 | 21 |
  | AN "ADVANCED AIR, LLC" | 2,693 | 25 |

- **The 15 on-time carriers' 109 route-months:**
  - Each has 1–8 departures performed.
  - 45 of them, all WN, DL, AS, UA and B6 rows, show 0 departures scheduled.
  - 35 are SkyWest (OO) route-months carrying 1 passenger in total. Twelve of those have LAS as both origin and destination.

### 6. Rows in the joined table

**183,788 rows**, one per flight, if every flight is kept. The December 2024 flight would have no passenger estimate. Keeping only matched flights gives 183,787.

### Verify

**2025 T-100 passengers on routes into LAS**

| | All classes | Scheduled passenger (F) |
|---|---:|---:|
| All carriers (17 in class F) | 24,951,472 | 24,762,353 |
| The 15 on-time carriers | 24,321,593 | 24,311,582 |

The 15-carrier figures come only from the 12 that fly into LAS. 9E, OH and YX have no T-100 rows into LAS in any class.

**Three routes, July 2025**

| Route | T-100 passengers | Departures performed | Departures scheduled | Passengers per flight | On-time flights | On-time not cancelled |
|---|---:|---:|---:|---:|---:|---:|
| Busiest: AA from DFW | 49,563 | 305 | 317 | 162.5 | 320 | 308 |
| Regional: OO from SAN | 10,840 | 198 | 198 | 54.7 | 201 | 198 |
| Hawaii: HA from HNL | 24,375 | 93 | 93 | 262.1 | 93 | 93 |

- **How the three routes were picked:**
  - **Busiest:** the airline–origin route with the most 2025 class F passengers into LAS: American "AA" from DFW, with 630,258.
  - **Regional:** BTS doesn't label carriers as regional, so that grouping is mine: Endeavor (9E), Envoy (MQ), PSA (OH), SkyWest (OO) and Republic (YX). The route is SkyWest's busiest, from SAN, with 110,001 passengers.
  - **Hawaii:** the busiest route from an origin with OriginState = HI ("Origin Airport, State Code"): Hawaiian "HA" from HNL, with 285,281.
- **Across all matched route-months:** T-100 shows 182,606 departures performed, against 182,389 non-cancelled on-time flights.

### A correction, and the logs

**A slip in my own code.** My first run built the "15 carriers" set from the LAS-bound flights, so it held only 12 carriers. I reran with all 15, and every total came out the same, because 9E, OH and YX have no T-100 rows into LAS.

**Logged:**
- [prompt_log.md](../prompt_log.md), row 5.
- [005_t100_link_check.md](005_t100_link_check.md), the full record.
