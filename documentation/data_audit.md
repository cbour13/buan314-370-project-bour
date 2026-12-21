# Data Audit: Raw Data Before Cleaning

Profiled on 21 December 2026 from the files in `data/raw`, restricted to the rows the project uses. This is a report only: nothing in `data/raw` was changed, no row was dropped or fixed, and no data file was saved.

**How the files were read.** Every value was read as text, exactly as written in the file, so times and codes keep their leading zeros. "Missing" means an empty field. Minimum, median, mean and maximum are given only for columns whose dictionary entry describes an amount (minutes, miles, passengers, seats, departures, or a number of flights or landings); every other column is treated as categorical and gets its five most common values. Dictionary text is quoted from the saved BTS field-list pages (`BTS_ontime_field_list_DL_SelectFields_FGJ.html`, `BTS_T100_field_list_DL_SelectFields_FIM.html`); a column not on its page is marked UNDOCUMENTED.

## Rows kept by each restriction

### On-time

| File (month) | Rows in file | Rows, first inspection (prompt 2) | Dest = LAS | Dest = LAS, first inspection | Same | Rows kept |
|---|---:|---:|---:|---:|---|---:|
| 2024-12 | 590,581 | 590,581 | 15,576 | 15,576 | yes | 6 |
| 2025-01 | 539,747 | 539,747 | 15,004 | 15,004 | yes | 15,004 |
| 2025-02 | 504,884 | 504,884 | 14,180 | 14,180 | yes | 14,180 |
| 2025-03 | 600,872 | 600,872 | 16,447 | 16,447 | yes | 16,447 |
| 2025-04 | 583,950 | 583,950 | 16,033 | 16,033 | yes | 16,033 |
| 2025-05 | 605,648 | 605,648 | 16,708 | 16,708 | yes | 16,708 |
| 2025-06 | 611,575 | 611,575 | 15,785 | 15,785 | yes | 15,785 |
| 2025-07 | 631,428 | 631,428 | 15,724 | 15,724 | yes | 15,724 |
| 2025-08 | 602,378 | 602,378 | 14,921 | 14,921 | yes | 14,921 |
| 2025-09 | 562,439 | 562,439 | 14,405 | 14,405 | yes | 14,405 |
| 2025-10 | 605,844 | 605,844 | 15,606 | 15,606 | yes | 15,606 |
| 2025-11 | 570,550 | 570,550 | 14,437 | 14,437 | yes | 14,437 |
| 2025-12 | 582,304 | 582,304 | 14,537 | 14,537 | yes | 14,537 |
| **Total** | **7,592,200** | **7,592,200** | **199,363** | **199,363** | yes | **183,793** |

- **Restriction 1, the 13 files for December 2024 to December 2025:** 7,592,200 rows. The January 2026 file is not read.
- **Restriction 2, Dest = LAS:** keeps 199,363 rows.
- **Restriction 3, December 2024 rows that land or feed a predictor in 2025:** keeps 6 of the 15,576 December 2024 rows with Dest = LAS; all 183,787 rows dated 2025 stay.
  - "Feed a predictor" was read as: scheduled to land in a 2025 hour. The kept predictors `scheduled`, `est_sched_pax`, `departed` and `overdue` count only flights scheduled to land in the target hour (prompt 6), and `holiday`, hour, weekday and month use no flight rows. "Land in 2025" means an actual landing on or after 1 January 2025 00:00.
  - Landing times follow prompts 4 and 6: scheduled landing = FlightDate + CRSArrTime, plus one day when CRSArrTime is earlier than CRSDepTime; actual landing = scheduled landing + ArrDelay, or + DivArrDelay for diverted flights with DivReachedDest = 1.
- **Rows kept: 183,793** (183,787 dated 2025 + 6 dated December 2024).

The December 2024 rows kept:

| `FlightDate` | `Reporting_Airline` | `Flight_Number_Reporting_Airline` | `Origin` | `Dest` | `CRSDepTime` | `CRSArrTime` | `ArrTime` | `ArrDelay` | `Cancelled` | `Diverted` | Scheduled landing | Actual landing | Why kept |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2024-12-31 | AA | 1004 | PHL | LAS | 1855 | 2143 | 0012 | 149.00 | 0.00 | 0.00 | 2024-12-31 21:43 | 2025-01-01 00:12 | landed in 2025 |
| 2024-12-31 | F9 | 3645 | AUS | LAS | 2230 | 2341 | 0032 | 51.00 | 0.00 | 0.00 | 2024-12-31 23:41 | 2025-01-01 00:32 | landed in 2025 |
| 2024-12-31 | F9 | 1850 | SFO | LAS | 2229 | 0013 | 2347 | -26.00 | 0.00 | 0.00 | 2025-01-01 00:13 | 2024-12-31 23:47 | scheduled to land in 2025 |
| 2024-12-31 | F9 | 4967 | DEN | LAS | 2226 | 2339 | 0017 | 38.00 | 0.00 | 0.00 | 2024-12-31 23:39 | 2025-01-01 00:17 | landed in 2025 |
| 2024-12-31 | HA | 18 | HNL | LAS | 1540 | 2325 | 0104 | 99.00 | 0.00 | 0.00 | 2024-12-31 23:25 | 2025-01-01 01:04 | landed in 2025 |
| 2024-12-31 | NK | 330 | ORD | LAS | 2154 | 2359 | 0010 | 11.00 | 0.00 | 0.00 | 2024-12-31 23:59 | 2025-01-01 00:10 | landed in 2025 |

### T-100

| Restriction | Rows kept |
|---|---:|
| All rows in the file | 455,832 |
| CLASS = F | 358,904 |
| CLASS = F and DEST_AIRPORT_ID = 12889 | **7,333** |

The join check (prompt 5) found 7,333 class F rows into LAS: the same. All 7,333 kept rows have DEST = `LAS`.

## 1. On-time table: column profile

Over the 183,793 kept rows. "Stored as" describes the values as written in the file; "pandas default" is the type pandas would give the column for these rows if the file were read with its default settings.

### 1.1 Type, missing values and distinct values

| Column | Dictionary (field list) | Stored as | pandas default | Missing | Distinct values |
|---|---|---|---|---|---:|
| `Year` | "Year" | whole numbers (no quotes) | int64 | 0% (0 of 183,793) | 2 |
| `Quarter` | "Quarter (1-4)" Lookup table: L_QUARTERS (not saved in data/raw) | whole numbers (no quotes) | int64 | 0% (0 of 183,793) | 4 |
| `Month` | "Month" Lookup table: L_MONTHS (not saved in data/raw) | whole numbers (no quotes) | int64 | 0% (0 of 183,793) | 12 |
| `DayofMonth` | "Day of Month" | whole numbers (no quotes) | int64 | 0% (0 of 183,793) | 31 |
| `DayOfWeek` | "Day of Week" Lookup table: L_WEEKDAYS (saved) | whole numbers (no quotes) | int64 | 0% (0 of 183,793) | 7 |
| `FlightDate` | "Flight Date (yyyymmdd)" | date text yyyy-mm-dd (no quotes) | str | 0% (0 of 183,793) | 366 |
| `Reporting_Airline` | "Unique Carrier Code. When the same code has been used by multiple carriers, a numeric suffix is used for earlier users, for example, PA, PA(1), PA(2). Use this field for analysis across a range of years." Lookup table: L_UNIQUE_CARRIERS (saved) | text (in quotes) | str | 0% (0 of 183,793) | 12 |
| `DOT_ID_Reporting_Airline` | "An identification number assigned by US DOT to identify a unique airline (carrier). A unique airline (carrier) is defined as one holding and reporting under the same DOT certificate regardless of its Code, Name, or holding company/corporation." Lookup table: L_AIRLINE_ID (saved) | whole numbers (no quotes) | int64 | 0% (0 of 183,793) | 12 |
| `IATA_CODE_Reporting_Airline` | "Code assigned by IATA and commonly used to identify a carrier. As the same code may have been assigned to different carriers over time, the code is not always unique. For analysis, use the Unique Carrier Code." Lookup table: L_CARRIER_HISTORY (not saved in data/raw) | text (in quotes) | str | 0% (0 of 183,793) | 12 |
| `Tail_Number` | "Tail Number" | text (in quotes) | str | 0.2% (290 of 183,793) | 4,162 |
| `Flight_Number_Reporting_Airline` | "Flight Number" | whole numbers (in quotes) | int64 | 0% (0 of 183,793) | 3,671 |
| `OriginAirportID` | "Origin Airport, Airport ID. An identification number assigned by US DOT to identify a unique airport. Use this field for airport analysis across a range of years because an airport can change its airport code and airport codes can be reused." Lookup table: L_AIRPORT_ID (saved) | whole numbers (no quotes) | int64 | 0% (0 of 183,793) | 128 |
| `OriginAirportSeqID` | "Origin Airport, Airport Sequence ID. An identification number assigned by US DOT to identify a unique airport at a given point of time. Airport attributes, such as airport name or coordinates, may change over time." Lookup table: L_AIRPORT_SEQ_ID (not saved in data/raw) | whole numbers (no quotes) | int64 | 0% (0 of 183,793) | 192 |
| `OriginCityMarketID` | "Origin Airport, City Market ID. City Market ID is an identification number assigned by US DOT to identify a city market. Use this field to consolidate airports serving the same city market." Lookup table: L_CITY_MARKET_ID (not saved in data/raw) | whole numbers (no quotes) | int64 | 0% (0 of 183,793) | 113 |
| `Origin` | "Origin Airport" Lookup table: L_AIRPORT (saved) | text (in quotes) | str | 0% (0 of 183,793) | 128 |
| `OriginCityName` | "Origin Airport, City Name" | text (in quotes) | str | 0% (0 of 183,793) | 124 |
| `OriginState` | "Origin Airport, State Code" Lookup table: L_STATE_ABR_AVIATION (not saved in data/raw) | text (in quotes) | str | 0% (0 of 183,793) | 41 |
| `OriginStateFips` | "Origin Airport, State Fips" Lookup table: L_STATE_FIPS (not saved in data/raw) | whole numbers (in quotes) | int64 | 0% (0 of 183,793) | 41 |
| `OriginStateName` | "Origin Airport, State Name" | text (in quotes) | str | 0% (0 of 183,793) | 41 |
| `OriginWac` | "Origin Airport, World Area Code" Lookup table: L_WORLD_AREA_CODES (not saved in data/raw) | whole numbers (no quotes) | int64 | 0% (0 of 183,793) | 41 |
| `DestAirportID` | "Destination Airport, Airport ID. An identification number assigned by US DOT to identify a unique airport. Use this field for airport analysis across a range of years because an airport can change its airport code and airport codes can be reused." Lookup table: L_AIRPORT_ID (saved) | whole numbers (no quotes) | int64 | 0% (0 of 183,793) | 1 |
| `DestAirportSeqID` | "Destination Airport, Airport Sequence ID. An identification number assigned by US DOT to identify a unique airport at a given point of time. Airport attributes, such as airport name or coordinates, may change over time." Lookup table: L_AIRPORT_SEQ_ID (not saved in data/raw) | whole numbers (no quotes) | int64 | 0% (0 of 183,793) | 1 |
| `DestCityMarketID` | "Destination Airport, City Market ID. City Market ID is an identification number assigned by US DOT to identify a city market. Use this field to consolidate airports serving the same city market." Lookup table: L_CITY_MARKET_ID (not saved in data/raw) | whole numbers (no quotes) | int64 | 0% (0 of 183,793) | 1 |
| `Dest` | "Destination Airport" Lookup table: L_AIRPORT (saved) | text (in quotes) | str | 0% (0 of 183,793) | 1 |
| `DestCityName` | "Destination Airport, City Name" | text (in quotes) | str | 0% (0 of 183,793) | 1 |
| `DestState` | "Destination Airport, State Code" Lookup table: L_STATE_ABR_AVIATION (not saved in data/raw) | text (in quotes) | str | 0% (0 of 183,793) | 1 |
| `DestStateFips` | "Destination Airport, State Fips" Lookup table: L_STATE_FIPS (not saved in data/raw) | whole numbers (in quotes) | int64 | 0% (0 of 183,793) | 1 |
| `DestStateName` | "Destination Airport, State Name" | text (in quotes) | str | 0% (0 of 183,793) | 1 |
| `DestWac` | "Destination Airport, World Area Code" Lookup table: L_WORLD_AREA_CODES (not saved in data/raw) | whole numbers (no quotes) | int64 | 0% (0 of 183,793) | 1 |
| `CRSDepTime` | "CRS Departure Time (local time: hhmm)" | 4-digit hhmm text (in quotes) | int64 | 0% (0 of 183,793) | 1,033 |
| `DepTime` | "Actual Departure Time (local time: hhmm)" | 4-digit hhmm text (in quotes) | float64 | 0.7% (1,335 of 183,793) | 1,296 |
| `DepDelay` | "Difference in minutes between scheduled and actual departure time. Early departures show negative numbers." | numbers with 2 decimals (no quotes) | float64 | 0.7% (1,336 of 183,793) | 678 |
| `DepDelayMinutes` | "Difference in minutes between scheduled and actual departure time. Early departures set to 0." | numbers with 2 decimals (no quotes) | float64 | 0.7% (1,336 of 183,793) | 640 |
| `DepDel15` | "Departure Delay Indicator, 15 Minutes or More (1=Yes)" Lookup table: L_YESNO_RESP (not saved in data/raw) | numbers with 2 decimals (no quotes) | float64 | 0.7% (1,336 of 183,793) | 2 |
| `DepartureDelayGroups` | "Departure Delay intervals, every (15 minutes from <-15 to >180)" Lookup table: L_ONTIME_DELAY_GROUPS (not saved in data/raw) | whole numbers (no quotes) | float64 | 0.7% (1,336 of 183,793) | 15 |
| `DepTimeBlk` | "CRS Departure Time Block, Hourly Intervals" Lookup table: L_DEPARRBLK (not saved in data/raw) | text (in quotes) | str | 0% (0 of 183,793) | 19 |
| `TaxiOut` | "Taxi Out Time, in Minutes" | numbers with 2 decimals (no quotes) | float64 | 0.8% (1,396 of 183,793) | 156 |
| `WheelsOff` | "Wheels Off Time (local time: hhmm)" | 4-digit hhmm text (in quotes) | float64 | 0.8% (1,396 of 183,793) | 1,309 |
| `WheelsOn` | "Wheels On Time (local time: hhmm)" | 4-digit hhmm text (in quotes) | float64 | 0.8% (1,410 of 183,793) | 1,401 |
| `TaxiIn` | "Taxi In Time, in Minutes" | numbers with 2 decimals (no quotes) | float64 | 0.8% (1,410 of 183,793) | 82 |
| `CRSArrTime` | "CRS Arrival Time (local time: hhmm)" | 4-digit hhmm text (in quotes) | int64 | 0% (0 of 183,793) | 1,127 |
| `ArrTime` | "Actual Arrival Time (local time: hhmm)" | 4-digit hhmm text (in quotes) | float64 | 0.8% (1,410 of 183,793) | 1,408 |
| `ArrDelay` | "Difference in minutes between scheduled and actual arrival time. Early arrivals show negative numbers." | numbers with 2 decimals (no quotes) | float64 | 0.9% (1,620 of 183,793) | 733 |
| `ArrDelayMinutes` | "Difference in minutes between scheduled and actual arrival time. Early arrivals set to 0." | numbers with 2 decimals (no quotes) | float64 | 0.9% (1,620 of 183,793) | 660 |
| `ArrDel15` | "Arrival Delay Indicator, 15 Minutes or More (1=Yes)" Lookup table: L_YESNO_RESP (not saved in data/raw) | numbers with 2 decimals (no quotes) | float64 | 0.9% (1,620 of 183,793) | 2 |
| `ArrivalDelayGroups` | "Arrival Delay intervals, every (15-minutes from <-15 to >180)" Lookup table: L_ONTIME_DELAY_GROUPS (not saved in data/raw) | whole numbers (no quotes) | float64 | 0.9% (1,620 of 183,793) | 15 |
| `ArrTimeBlk` | "CRS Arrival Time Block, Hourly Intervals" Lookup table: L_DEPARRBLK (not saved in data/raw) | text (in quotes) | str | 0% (0 of 183,793) | 19 |
| `Cancelled` | "Cancelled Flight Indicator (1=Yes)" Lookup table: L_YESNO_RESP (not saved in data/raw) | numbers with 2 decimals (no quotes) | float64 | 0% (0 of 183,793) | 2 |
| `CancellationCode` | "Specifies The Reason For Cancellation" Lookup table: L_CANCELLATION (saved) | text (in quotes) | str | 99.2% (182,395 of 183,793) | 3 |
| `Diverted` | "Diverted Flight Indicator (1=Yes)" Lookup table: L_YESNO_RESP (not saved in data/raw) | numbers with 2 decimals (no quotes) | float64 | 0% (0 of 183,793) | 2 |
| `CRSElapsedTime` | "CRS Elapsed Time of Flight, in Minutes" | numbers with 2 decimals (no quotes) | float64 | 0% (0 of 183,793) | 321 |
| `ActualElapsedTime` | "Elapsed Time of Flight, in Minutes" | numbers with 2 decimals (no quotes) | float64 | 0.9% (1,620 of 183,793) | 429 |
| `AirTime` | "Flight Time, in Minutes" | numbers with 2 decimals (no quotes) | float64 | 0.9% (1,620 of 183,793) | 351 |
| `Flights` | "Number of Flights" | numbers with 2 decimals (no quotes) | float64 | 0% (0 of 183,793) | 1 |
| `Distance` | "Distance between airports (miles)" | numbers with 2 decimals (no quotes) | float64 | 0% (0 of 183,793) | 134 |
| `DistanceGroup` | "Distance Intervals, every 250 Miles, for Flight Segment" Lookup table: link code Y_QVfgNaPR_Tebhc_FID (name not decoded) (not saved in data/raw) | whole numbers (no quotes) | int64 | 0% (0 of 183,793) | 11 |
| `CarrierDelay` | "Carrier Delay, in Minutes" | numbers with 2 decimals (no quotes) | float64 | 79.3% (145,730 of 183,793) | 464 |
| `WeatherDelay` | "Weather Delay, in Minutes" | numbers with 2 decimals (no quotes) | float64 | 79.3% (145,730 of 183,793) | 272 |
| `NASDelay` | "National Air System Delay, in Minutes" | numbers with 2 decimals (no quotes) | float64 | 79.3% (145,730 of 183,793) | 322 |
| `SecurityDelay` | "Security Delay, in Minutes" | numbers with 2 decimals (no quotes) | float64 | 79.3% (145,730 of 183,793) | 60 |
| `LateAircraftDelay` | "Late Aircraft Delay, in Minutes" | numbers with 2 decimals (no quotes) | float64 | 79.3% (145,730 of 183,793) | 450 |
| `FirstDepTime` | "First Gate Departure Time at Origin Airport" | whole numbers (in quotes) | float64 | 99.3% (182,574 of 183,793) | 720 |
| `TotalAddGTime` | "Total Ground Time Away from Gate for Gate Return or Cancelled Flight" | numbers with 2 decimals (no quotes) | float64 | 99.3% (182,574 of 183,793) | 156 |
| `LongestAddGTime` | "Longest Time Away from Gate for Gate Return or Cancelled Flight" | numbers with 2 decimals (no quotes) | float64 | 99.3% (182,574 of 183,793) | 152 |
| `DivAirportLandings` | "Number of Diverted Airport Landings" Lookup table: L_DIVERSIONS (not saved in data/raw) | whole numbers (no quotes) | int64 | 0% (0 of 183,793) | 3 |
| `DivReachedDest` | "Diverted Flight Reaching Scheduled Destination Indicator (1=Yes)" Lookup table: L_YESNO_RESP (not saved in data/raw) | numbers with 2 decimals (no quotes) | float64 | 99.9% (183,571 of 183,793) | 2 |
| `DivActualElapsedTime` | "Elapsed Time of Diverted Flight Reaching Scheduled Destination, in Minutes. The ActualElapsedTime column remains NULL for all diverted flights." | numbers with 2 decimals (no quotes) | float64 | 99.9% (183,583 of 183,793) | 172 |
| `DivArrDelay` | "Difference in minutes between scheduled and actual arrival time for a diverted flight reaching scheduled destination. The ArrDelay column remains NULL for all diverted flights." | numbers with 2 decimals (no quotes) | float64 | 99.9% (183,583 of 183,793) | 163 |
| `DivDistance` | "Distance between scheduled destination and final diverted airport (miles). Value will be 0 for diverted flight reaching scheduled destination." | numbers with 2 decimals (no quotes) | float64 | 99.9% (183,571 of 183,793) | 8 |
| `Div1Airport` | "Diverted Airport Code1" | text (in quotes) | str | 99.9% (183,569 of 183,793) | 49 |
| `Div1AirportID` | "Airport ID of Diverted Airport 1. Airport ID is a Unique Key for an Airport" Lookup table: L_AIRPORT_ID (saved) | whole numbers (no quotes) | float64 | 99.9% (183,569 of 183,793) | 49 |
| `Div1AirportSeqID` | "Airport Sequence ID of Diverted Airport 1. Unique Key for Time Specific Information for an Airport" Lookup table: L_AIRPORT_SEQ_ID (not saved in data/raw) | whole numbers (no quotes) | float64 | 99.9% (183,569 of 183,793) | 60 |
| `Div1WheelsOn` | "Wheels On Time (local time: hhmm) at Diverted Airport Code1" | 4-digit hhmm text (in quotes) | float64 | 99.9% (183,569 of 183,793) | 199 |
| `Div1TotalGTime` | "Total Ground Time Away from Gate at Diverted Airport Code1" | numbers with 2 decimals (no quotes) | float64 | 99.9% (183,569 of 183,793) | 77 |
| `Div1LongestGTime` | "Longest Ground Time Away from Gate at Diverted Airport Code1" | numbers with 2 decimals (no quotes) | float64 | 99.9% (183,569 of 183,793) | 66 |
| `Div1WheelsOff` | "Wheels Off Time (local time: hhmm) at Diverted Airport Code1" | 4-digit hhmm text (in quotes) | float64 | 99.9% (183,583 of 183,793) | 190 |
| `Div1TailNum` | "Aircraft Tail Number for Diverted Airport Code1" | text (in quotes) | str | 99.9% (183,583 of 183,793) | 202 |
| `Div2Airport` | "Diverted Airport Code2" | always empty (in quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div2AirportID` | "Airport ID of Diverted Airport 2. Airport ID is a Unique Key for an Airport" Lookup table: L_AIRPORT_ID (saved) | always empty (no quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div2AirportSeqID` | "Airport Sequence ID of Diverted Airport 2. Unique Key for Time Specific Information for an Airport" Lookup table: L_AIRPORT_SEQ_ID (not saved in data/raw) | always empty (no quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div2WheelsOn` | "Wheels On Time (local time: hhmm) at Diverted Airport Code2" | always empty (in quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div2TotalGTime` | "Total Ground Time Away from Gate at Diverted Airport Code2" | always empty (no quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div2LongestGTime` | "Longest Ground Time Away from Gate at Diverted Airport Code2" | always empty (no quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div2WheelsOff` | "Wheels Off Time (local time: hhmm) at Diverted Airport Code2" | always empty (in quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div2TailNum` | "Aircraft Tail Number for Diverted Airport Code2" | always empty (in quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div3Airport` | "Diverted Airport Code3" | always empty (in quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div3AirportID` | "Airport ID of Diverted Airport 3. Airport ID is a Unique Key for an Airport" Lookup table: L_AIRPORT_ID (saved) | always empty (no quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div3AirportSeqID` | "Airport Sequence ID of Diverted Airport 3. Unique Key for Time Specific Information for an Airport" Lookup table: L_AIRPORT_SEQ_ID (not saved in data/raw) | always empty (no quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div3WheelsOn` | "Wheels On Time (local time: hhmm) at Diverted Airport Code3" | always empty (in quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div3TotalGTime` | "Total Ground Time Away from Gate at Diverted Airport Code3" | always empty (no quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div3LongestGTime` | "Longest Ground Time Away from Gate at Diverted Airport Code3" | always empty (no quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div3WheelsOff` | "Wheels Off Time (local time: hhmm) at Diverted Airport Code3" | always empty (in quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div3TailNum` | "Aircraft Tail Number for Diverted Airport Code3" | always empty (in quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div4Airport` | "Diverted Airport Code4" | always empty (in quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div4AirportID` | "Airport ID of Diverted Airport 4. Airport ID is a Unique Key for an Airport" Lookup table: L_AIRPORT_ID (saved) | always empty (no quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div4AirportSeqID` | "Airport Sequence ID of Diverted Airport 4. Unique Key for Time Specific Information for an Airport" Lookup table: L_AIRPORT_SEQ_ID (not saved in data/raw) | always empty (no quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div4WheelsOn` | "Wheels On Time (local time: hhmm) at Diverted Airport Code4" | always empty (in quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div4TotalGTime` | "Total Ground Time Away from Gate at Diverted Airport Code4" | always empty (no quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div4LongestGTime` | "Longest Ground Time Away from Gate at Diverted Airport Code4" | always empty (no quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div4WheelsOff` | "Wheels Off Time (local time: hhmm) at Diverted Airport Code4" | always empty (in quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div4TailNum` | "Aircraft Tail Number for Diverted Airport Code4" | always empty (in quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div5Airport` | "Diverted Airport Code5" | always empty (in quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div5AirportID` | "Airport ID of Diverted Airport 5. Airport ID is a Unique Key for an Airport" Lookup table: L_AIRPORT_ID (saved) | always empty (no quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div5AirportSeqID` | "Airport Sequence ID of Diverted Airport 5. Unique Key for Time Specific Information for an Airport" Lookup table: L_AIRPORT_SEQ_ID (not saved in data/raw) | always empty (no quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div5WheelsOn` | "Wheels On Time (local time: hhmm) at Diverted Airport Code5" | always empty (in quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div5TotalGTime` | "Total Ground Time Away from Gate at Diverted Airport Code5" | always empty (no quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div5LongestGTime` | "Longest Ground Time Away from Gate at Diverted Airport Code5" | always empty (no quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div5WheelsOff` | "Wheels Off Time (local time: hhmm) at Diverted Airport Code5" | always empty (in quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Div5TailNum` | "Aircraft Tail Number for Diverted Airport Code5" | always empty (in quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |
| `Unnamed: 109` | UNDOCUMENTED | always empty (no quotes) | float64 | 100.0% (183,793 of 183,793) | 0 |

### 1.2 Numeric columns

| Column | Values (n) | Minimum | Median | Mean | Maximum | Not numbers |
|---|---:|---:|---:|---:|---:|---:|
| `DepDelay` | 182,457 | -49 | -1 | 12.08 | 1,378 | 0 |
| `DepDelayMinutes` | 182,457 | 0 | 0 | 15.18 | 1,378 | 0 |
| `TaxiOut` | 182,397 | 1 | 14 | 17.07 | 176 | 0 |
| `TaxiIn` | 182,383 | 1 | 6 | 7.55 | 139 | 0 |
| `ArrDelay` | 182,173 | -82 | -6 | 5.68 | 1,394 | 0 |
| `ArrDelayMinutes` | 182,173 | 0 | 0 | 14.46 | 1,394 | 0 |
| `CRSElapsedTime` | 183,793 | 59 | 154 | 170.93 | 384 | 0 |
| `ActualElapsedTime` | 182,173 | 41 | 149 | 164.53 | 503 | 0 |
| `AirTime` | 182,173 | 22 | 120 | 139.91 | 382 | 0 |
| `Flights` | 183,793 | 1 | 1 | 1.00 | 1 | 0 |
| `Distance` | 183,793 | 173 | 867 | 1,002.03 | 2,818 | 0 |
| `CarrierDelay` | 38,063 | 0 | 0 | 18.27 | 1,358 | 0 |
| `WeatherDelay` | 38,063 | 0 | 0 | 2.98 | 1,259 | 0 |
| `NASDelay` | 38,063 | 0 | 1 | 15.67 | 1,095 | 0 |
| `SecurityDelay` | 38,063 | 0 | 0 | 0.12 | 391 | 0 |
| `LateAircraftDelay` | 38,063 | 0 | 8 | 27.35 | 1,378 | 0 |
| `TotalAddGTime` | 1,219 | 1 | 29 | 40.00 | 356 | 0 |
| `LongestAddGTime` | 1,219 | 1 | 28 | 39.29 | 307 | 0 |
| `DivAirportLandings` | 183,793 | 0 | 0 | 0.00 | 9 | 0 |
| `DivActualElapsedTime` | 210 | 173 | 405 | 429.43 | 1,286 | 0 |
| `DivArrDelay` | 210 | 20 | 194.50 | 229.65 | 1,080 | 0 |
| `DivDistance` | 222 | 0 | 0 | 22.92 | 1,521 | 0 |
| `Div1TotalGTime` | 224 | 2 | 24 | 32.82 | 143 | 0 |
| `Div1LongestGTime` | 224 | 2 | 16 | 24.86 | 132 | 0 |
| `Div2TotalGTime` | 0 |  |  |  |  | 0 |
| `Div2LongestGTime` | 0 |  |  |  |  | 0 |
| `Div3TotalGTime` | 0 |  |  |  |  | 0 |
| `Div3LongestGTime` | 0 |  |  |  |  | 0 |
| `Div4TotalGTime` | 0 |  |  |  |  | 0 |
| `Div4LongestGTime` | 0 |  |  |  |  | 0 |
| `Div5TotalGTime` | 0 |  |  |  |  | 0 |
| `Div5LongestGTime` | 0 |  |  |  |  | 0 |

### 1.3 Categorical columns: five most common values

| Column | Most common values (rows) |
|---|---|
| `Year` | `2025` (183,787); `2024` (6) |
| `Quarter` | `2` (48,526); `1` (45,631); `3` (45,050); `4` (44,586) |
| `Month` | `5` (16,708); `3` (16,447); `4` (16,033); `6` (15,785); `7` (15,724) |
| `DayofMonth` | `14` (6,256); `10` (6,217); `17` (6,210); `7` (6,204); `2` (6,200) |
| `DayOfWeek` | `7` (28,867); `5` (28,727); `1` (28,680); `4` (28,510); `3` (23,812) |
| `FlightDate` | `2025-05-15` (602); `2025-05-11` (600); `2025-05-18` (600); `2025-05-02` (598); `2025-06-01` (598) |
| `Reporting_Airline` | `WN` (86,802); `NK` (16,134); `DL` (15,995); `UA` (15,226); `AA` (14,552) |
| `DOT_ID_Reporting_Airline` | `19393` (86,802); `20416` (16,134); `19790` (15,995); `19977` (15,226); `19805` (14,552) |
| `IATA_CODE_Reporting_Airline` | `WN` (86,802); `NK` (16,134); `DL` (15,995); `UA` (15,226); `AA` (14,552) |
| `Tail_Number` | `307NV` (427); `320NV` (418); `331NV` (396); `306NV` (377); `301NV` (373) |
| `Flight_Number_Reporting_Airline` | `777` (1,999); `711` (743); `607` (597); `3292` (544); `778` (494) |
| `OriginAirportID` | `12892` (8,741); `11292` (7,264); `14679` (7,102); `14107` (6,364); `14771` (6,103) |
| `OriginAirportSeqID` | `1467903` (7,102); `1477104` (6,103); `1474703` (5,876); `1129806` (5,605); `1393008` (5,280) |
| `OriginCityMarketID` | `32575` (22,479); `32457` (14,383); `30194` (8,542); `30977` (7,885); `30325` (7,264) |
| `Origin` | `LAX` (8,741); `DEN` (7,264); `SAN` (7,102); `PHX` (6,364); `SFO` (6,103) |
| `OriginCityName` | `Los Angeles, CA` (8,741); `Chicago, IL` (7,885); `Denver, CO` (7,264); `San Diego, CA` (7,102); `Phoenix, AZ` (6,417) |
| `OriginState` | `CA` (53,468); `TX` (22,453); `IL` (8,274); `CO` (8,134); `AZ` (7,751) |
| `OriginStateFips` | `06` (53,468); `48` (22,453); `17` (8,274); `08` (8,134); `04` (7,751) |
| `OriginStateName` | `California` (53,468); `Texas` (22,453); `Illinois` (8,274); `Colorado` (8,134); `Arizona` (7,751) |
| `OriginWac` | `91` (53,468); `74` (22,453); `41` (8,274); `82` (8,134); `81` (7,751) |
| `DestAirportID` | `12889` (183,793) |
| `DestAirportSeqID` | `1288904` (183,793) |
| `DestCityMarketID` | `32211` (183,793) |
| `Dest` | `LAS` (183,793) |
| `DestCityName` | `Las Vegas, NV` (183,793) |
| `DestState` | `NV` (183,793) |
| `DestStateFips` | `32` (183,793) |
| `DestStateName` | `Nevada` (183,793) |
| `DestWac` | `85` (183,793) |
| `CRSDepTime` | `0700` (3,091); `0600` (2,010); `0730` (1,560); `0900` (1,419); `0615` (1,377) |
| `DepTime` | `0655` (396); `0656` (388); `0657` (363); `0700` (356); `0658` (347) |
| `DepDel15` | `0.00` (142,065); `1.00` (40,392) |
| `DepartureDelayGroups` | `-1` (97,188); `0` (43,263); `1` (14,540); `2` (7,936); `3` (4,968) |
| `DepTimeBlk` | `0700-0759` (14,436); `1900-1959` (12,523); `0600-0659` (11,992); `0800-0859` (11,499); `1600-1659` (11,370) |
| `WheelsOff` | `0630` (304); `0711` (301); `0700` (291); `0713` (283); `0704` (278) |
| `WheelsOn` | `0744` (243); `0742` (235); `0746` (229); `0747` (223); `0909` (221) |
| `CRSArrTime` | `1700` (1,047); `0810` (990); `1850` (949); `1655` (917); `0825` (844) |
| `ArrTime` | `0755` (239); `0750` (227); `0910` (222); `1857` (221); `2027` (220) |
| `ArrDel15` | `0.00` (144,110); `1.00` (38,063) |
| `ArrivalDelayGroups` | `-1` (68,977); `-2` (43,600); `0` (31,533); `1` (13,489); `2` (7,391) |
| `ArrTimeBlk` | `0900-0959` (12,154); `2000-2059` (11,837); `2100-2159` (11,171); `1400-1459` (11,168); `1600-1659` (10,890) |
| `Cancelled` | `0.00` (182,395); `1.00` (1,398) |
| `CancellationCode` | `B` (666); `A` (452); `C` (280) |
| `Diverted` | `0.00` (183,571); `1.00` (222) |
| `DistanceGroup` | `2` (47,452); `5` (25,534); `7` (24,254); `1` (23,205); `9` (18,423) |
| `FirstDepTime` | `0652` (7); `0812` (7); `1431` (6); `0730` (5); `0803` (5) |
| `DivReachedDest` | `1.00` (210); `0.00` (12) |
| `Div1Airport` | `PHX` (40); `ONT` (34); `LAX` (25); `DEN` (17); `SLC` (10) |
| `Div1AirportID` | `14107` (40); `13891` (34); `12892` (25); `11292` (17); `14869` (10) |
| `Div1AirportSeqID` | `1389101` (34); `1410702` (27); `1289209` (18); `1410703` (13); `1486903` (10) |
| `Div1WheelsOn` | `1408` (3); `1610` (3); `1441` (2); `1501` (2); `1506` (2) |
| `Div1WheelsOff` | `1725` (3); `1912` (3); `0947` (2); `1532` (2); `1635` (2) |
| `Div1TailNum` | `N13110` (2); `N26210` (2); `N440LV` (2); `N665JB` (2); `N8784Q` (2) |
| `Div2Airport` | (empty in every kept row) |
| `Div2AirportID` | (empty in every kept row) |
| `Div2AirportSeqID` | (empty in every kept row) |
| `Div2WheelsOn` | (empty in every kept row) |
| `Div2WheelsOff` | (empty in every kept row) |
| `Div2TailNum` | (empty in every kept row) |
| `Div3Airport` | (empty in every kept row) |
| `Div3AirportID` | (empty in every kept row) |
| `Div3AirportSeqID` | (empty in every kept row) |
| `Div3WheelsOn` | (empty in every kept row) |
| `Div3WheelsOff` | (empty in every kept row) |
| `Div3TailNum` | (empty in every kept row) |
| `Div4Airport` | (empty in every kept row) |
| `Div4AirportID` | (empty in every kept row) |
| `Div4AirportSeqID` | (empty in every kept row) |
| `Div4WheelsOn` | (empty in every kept row) |
| `Div4WheelsOff` | (empty in every kept row) |
| `Div4TailNum` | (empty in every kept row) |
| `Div5Airport` | (empty in every kept row) |
| `Div5AirportID` | (empty in every kept row) |
| `Div5AirportSeqID` | (empty in every kept row) |
| `Div5WheelsOn` | (empty in every kept row) |
| `Div5WheelsOff` | (empty in every kept row) |
| `Div5TailNum` | (empty in every kept row) |
| `Unnamed: 109` | (empty in every kept row) |

## 2. T-100 table: column profile

Over the 7,333 kept rows. "Stored as" describes the values as written in the file; "pandas default" is the type pandas would give the column for these rows if the file were read with its default settings.

### 2.1 Type, missing values and distinct values

| Column | Dictionary (field list) | Stored as | pandas default | Missing | Distinct values |
|---|---|---|---|---|---:|
| `DEPARTURES_SCHEDULED` | "Departures Scheduled" | numbers with 2 decimals (no quotes) | float64 | 0% (0 of 7,333) | 207 |
| `DEPARTURES_PERFORMED` | "Departures Performed" | numbers with 2 decimals (no quotes) | float64 | 0% (0 of 7,333) | 206 |
| `SEATS` | "Available Seats" | numbers with 2 decimals (no quotes) | float64 | 0% (0 of 7,333) | 1,701 |
| `PASSENGERS` | "Non-Stop Segment Passengers Transported" | numbers with 2 decimals (no quotes) | float64 | 0% (0 of 7,333) | 4,426 |
| `UNIQUE_CARRIER` | "Unique Carrier Code. When the same code has been used by multiple carriers, a numeric suffix is used for earlier users, for example, PA, PA(1), PA(2). Use this field for analysis across a range of years." Lookup table: L_UNIQUE_CARRIERS (saved) | text (no quotes) | str | 0% (0 of 7,333) | 17 |
| `AIRLINE_ID` | "An identification number assigned by US DOT to identify a unique airline (carrier). A unique airline (carrier) is defined as one holding and reporting under the same DOT certificate regardless of its Code, Name, or holding company/corporation." Lookup table: L_AIRLINE_ID (saved) | whole numbers (no quotes) | int64 | 0% (0 of 7,333) | 17 |
| `ORIGIN_AIRPORT_ID` | "Origin Airport, Airport ID. An identification number assigned by US DOT to identify a unique airport. Use this field for airport analysis across a range of years because an airport can change its airport code and airport codes can be reused." Lookup table: L_AIRPORT_ID (saved) | whole numbers (no quotes) | int64 | 0% (0 of 7,333) | 145 |
| `ORIGIN` | "Origin Airport" Lookup table: L_AIRPORT (saved) | text (no quotes) | str | 0% (0 of 7,333) | 145 |
| `DEST_AIRPORT_ID` | "Destination Airport, Airport ID. An identification number assigned by US DOT to identify a unique airport. Use this field for airport analysis across a range of years because an airport can change its airport code and airport codes can be reused." Lookup table: L_AIRPORT_ID (saved) | whole numbers (no quotes) | int64 | 0% (0 of 7,333) | 1 |
| `DEST` | "Destination Airport" Lookup table: L_AIRPORT (saved) | text (no quotes) | str | 0% (0 of 7,333) | 1 |
| `YEAR` | "Year" | whole numbers (no quotes) | int64 | 0% (0 of 7,333) | 1 |
| `MONTH` | "Month" Lookup table: L_MONTHS (not saved in data/raw) | whole numbers (no quotes) | int64 | 0% (0 of 7,333) | 12 |
| `CLASS` | "Service Class" Lookup table: L_SERVICE_CLASS (saved) | text (no quotes) | str | 0% (0 of 7,333) | 1 |

### 2.2 Numeric columns

| Column | Values (n) | Minimum | Median | Mean | Maximum | Not numbers |
|---|---:|---:|---:|---:|---:|---:|
| `DEPARTURES_SCHEDULED` | 7,333 | 0 | 13 | 25.80 | 294 | 0 |
| `DEPARTURES_PERFORMED` | 7,333 | 1 | 13 | 25.65 | 287 | 0 |
| `SEATS` | 7,333 | 8 | 2,275 | 4,336.88 | 54,530 | 0 |
| `PASSENGERS` | 7,333 | 0 | 1,739 | 3,376.84 | 47,975 | 0 |

### 2.3 Categorical columns: five most common values

| Column | Most common values (rows) |
|---|---|
| `UNIQUE_CARRIER` | `WN` (2,301); `F9` (1,030); `NK` (1,006); `G4` (954); `DL` (448) |
| `AIRLINE_ID` | `19393` (2,301); `20436` (1,030); `20416` (1,006); `20368` (954); `19790` (448) |
| `ORIGIN_AIRPORT_ID` | `12892` (295); `13930` (208); `14747` (208); `14771` (200); `10397` (184) |
| `ORIGIN` | `LAX` (295); `ORD` (208); `SEA` (208); `SFO` (200); `ATL` (184) |
| `DEST_AIRPORT_ID` | `12889` (7,333) |
| `DEST` | `LAS` (7,333) |
| `YEAR` | `2025` (7,333) |
| `MONTH` | `5` (645); `8` (636); `1` (634); `3` (619); `7` (619) |
| `CLASS` | `F` (7,333) |

## 3. Problems

Counts are of kept rows unless a line says otherwise. Each problem shows up to three example rows, the first in file order (December 2024, then January to December 2025, each in file line order), with the identifier columns and the columns involved. Values are shown exactly as written in the file. Checks that found nothing are listed at the end of the section.

### Summary

| # | Kind | Table | Problem | Count |
|---|---|---|---|---|
| P1 | Duplicated identifiers | T-100 | Rows sharing carrier + origin + destination + year + month + class (UNIQUE_CARRIER, AIRLINE_ID, ORIGIN_AIRPORT_ID, ORIGIN, DEST_AIRPORT_ID, DEST, YEAR, MONTH, CLASS) | 6,404 rows (of 7,333 kept T-100 rows) |
| P2 | Impossible or implausible values | On-time | Time columns holding 2400 | 196 values in 196 rows (of 183,793 kept on-time rows) |
| P3 | Impossible or implausible values | On-time | Cancelled flights with a DepTime or ArrTime | 63 rows (of 183,793 kept on-time rows) |
| P4 | Impossible or implausible values | On-time | Routes (Origin to LAS) with more than one Distance | 9 routes (of 128 routes) |
| P5 | Impossible or implausible values | On-time | `ArrDel15` empty (neither 0 nor 1) | 1,620 rows (of 183,793 kept on-time rows) |
| P6 | Impossible or implausible values | On-time | `DepDel15` empty (neither 0 nor 1) | 1,336 rows (of 183,793 kept on-time rows) |
| P7 | Impossible or implausible values | T-100 | Rows with the same airport as origin and destination | 14 rows (of 7,333 kept T-100 rows) |
| P8 | Impossible or implausible values | On-time | Implied speed (Distance ÷ AirTime) above 650 or below 100 miles per hour (thresholds chosen by the assistant) | 1 row (of 183,793 kept on-time rows) |
| P9 | Impossible or implausible values | On-time | Flights not diverted but with DivAirportLandings above 0 or a Div1Airport | 2 rows (of 183,793 kept on-time rows) |
| P10 | Dates outside the stated period | On-time | Flights dated in the period but scheduled to land after 31 December 2025 (landing time by the rules of prompts 4 and 6) | 8 rows (of 183,793 kept on-time rows) |
| P11 | Dates outside the stated period | On-time | Flights dated in the period that landed after 31 December 2025 (same rules) | 10 rows (of 183,793 kept on-time rows) |
| P12 | Columns stored as the wrong type | On-time | Values with leading zeros that pandas, with its default settings, reads as numbers and so drops the zeros | 353,114 values in 109,331 rows (of 183,793 kept on-time rows) |
| P13 | Columns stored as the wrong type | On-time | Whole numbers written with decimals (for example `1.00`), so pandas reads them as decimal numbers | 28 columns (of 110 columns) |
| P14 | Columns stored as the wrong type | On-time | Identifier and code columns written as numbers, which pandas reads as numbers by default | 17 columns (of 110 columns) |
| P15 | Columns stored as the wrong type | T-100 | Whole numbers written with decimals (for example `1.00`), so pandas reads them as decimal numbers | 4 columns (of 13 columns) |
| P16 | Columns stored as the wrong type | T-100 | Identifier and code columns written as numbers, which pandas reads as numbers by default | 3 columns (of 13 columns) |
| P17 | Columns stored as the wrong type | On-time | FlightDate written as yyyy-mm-dd text, while the dictionary says "Flight Date (yyyymmdd)"; pandas reads it as text, not as a date, by default | 183,793 rows (of 183,793 kept on-time rows) |
| P18 | Columns the data dictionary does not explain | On-time | Columns not on the field list (UNDOCUMENTED) | 1 column (of 110 columns) |

### 3.1 Duplicated identifiers

#### P1. T-100: Rows sharing carrier + origin + destination + year + month + class (UNIQUE_CARRIER, AIRLINE_ID, ORIGIN_AIRPORT_ID, ORIGIN, DEST_AIRPORT_ID, DEST, YEAR, MONTH, CLASS)

**Count:** 6,404 rows (of 7,333 kept T-100 rows).

2,207 identifier values are each shared by 2 to 9 rows (2 rows: 828 values, 3 rows: 978 values, 4 rows: 274 values, 5 rows: 70 values, 6 rows: 41 values, 7 rows: 10 values, 8 rows: 2 values, 9 rows: 4 values).

Your prompt expects this: the file has no aircraft-type column, so several rows can share these values.

Example rows (3 shown):

| `UNIQUE_CARRIER` | `AIRLINE_ID` | `ORIGIN_AIRPORT_ID` | `ORIGIN` | `DEST_AIRPORT_ID` | `DEST` | `YEAR` | `MONTH` | `CLASS` | `DEPARTURES_SCHEDULED` | `DEPARTURES_PERFORMED` | `SEATS` | `PASSENGERS` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AA | 19805 | 11057 | CLT | 12889 | LAS | 2025 | 10 | F | 4.00 | 4.00 | 688.00 | 653.00 |
| AA | 19805 | 11057 | CLT | 12889 | LAS | 2025 | 10 | F | 32.00 | 32.00 | 5504.00 | 5131.00 |
| AA | 19805 | 11057 | CLT | 12889 | LAS | 2025 | 10 | F | 38.00 | 38.00 | 7406.00 | 6290.00 |

### 3.2 Impossible or implausible values

#### P2. On-time: Time columns holding 2400

**Count:** 196 values in 196 rows (of 183,793 kept on-time rows).

By column:

| Time column | Values present | 2400 | Not valid hhmm |
|---|---:|---:|---:|
| `CRSDepTime` | 183,793 | 0 | 0 |
| `DepTime` | 182,458 | 13 | 0 |
| `WheelsOff` | 182,397 | 18 | 0 |
| `WheelsOn` | 182,383 | 71 | 0 |
| `CRSArrTime` | 183,793 | 0 | 0 |
| `ArrTime` | 182,383 | 94 | 0 |
| `Div1WheelsOn` | 224 | 0 | 0 |
| `Div1WheelsOff` | 210 | 0 | 0 |
| `Div2WheelsOn` | 0 | 0 | 0 |
| `Div2WheelsOff` | 0 | 0 | 0 |
| `Div3WheelsOn` | 0 | 0 | 0 |
| `Div3WheelsOff` | 0 | 0 | 0 |
| `Div4WheelsOn` | 0 | 0 | 0 |
| `Div4WheelsOff` | 0 | 0 | 0 |
| `Div5WheelsOn` | 0 | 0 | 0 |
| `Div5WheelsOff` | 0 | 0 | 0 |
| `FirstDepTime` (format not stated in the dictionary) | 1,219 | 0 | 0 |

Example rows (3 shown):

| `FlightDate` | `Reporting_Airline` | `Flight_Number_Reporting_Airline` | `Origin` | `Dest` | Column | Value |
|---|---|---|---|---|---|---|
| 2025-01-20 | AS | 704 | SEA | LAS | `ArrTime` | 2400 |
| 2025-01-30 | AS | 704 | SEA | LAS | `WheelsOn` | 2400 |
| 2025-01-02 | B6 | 111 | JFK | LAS | `ArrTime` | 2400 |

#### P3. On-time: Cancelled flights with a DepTime or ArrTime

**Count:** 63 rows (of 183,793 kept on-time rows).

With a DepTime: 63; with an ArrTime: 0 (of 1,398 cancelled rows).

Example rows (3 shown):

| `FlightDate` | `Reporting_Airline` | `Flight_Number_Reporting_Airline` | `Origin` | `Dest` | `Cancelled` | `CancellationCode` | `CRSDepTime` | `DepTime` | `DepDelay` | `ArrTime` |
|---|---|---|---|---|---|---|---|---|---|---|
| 2025-01-09 | AA | 3036 | DFW | LAS | 1.00 | B | 0851 | 0904 | 13.00 | (empty) |
| 2025-01-20 | UA | 1657 | IAH | LAS | 1.00 | B | 2025 | 2102 | 37.00 | (empty) |
| 2025-01-05 | UA | 2485 | ORD | LAS | 1.00 | B | 2019 | 2240 | 141.00 | (empty) |

#### P4. On-time: Routes (Origin to LAS) with more than one Distance

**Count:** 9 routes (of 128 routes).

5,806 rows are on these routes.

| Origin | Distance values (rows) |
|---|---|
| `AMA` | 758 miles (181 rows); 759 miles (183 rows) |
| `ELP` | 583 miles (652 rows); 584 miles (656 rows) |
| `FCA` | 845 miles (54 rows); 846 miles (58 rows) |
| `GTF` | 810 miles (59 rows); 811 miles (52 rows) |
| `IDA` | 538 miles (54 rows); 539 miles (61 rows) |
| `KOA` | 2,717 miles (181 rows); 2,718 miles (184 rows) |
| `LIH` | 2,817 miles (184 rows); 2,818 miles (181 rows) |
| `PHL` | 2,176 miles (950 rows); 2,177 miles (782 rows) |
| `TUS` | 364 miles (694 rows); 365 miles (640 rows) |

Example rows (3 shown):

| `FlightDate` | `Reporting_Airline` | `Flight_Number_Reporting_Airline` | `Origin` | `Dest` | `OriginAirportID` | `Distance` | `DistanceGroup` |
|---|---|---|---|---|---|---|---|
| 2025-01-01 | WN | 4855 | AMA | LAS | 10279 | 758.00 | 4 |
| 2025-01-02 | WN | 2044 | AMA | LAS | 10279 | 758.00 | 4 |
| 2025-07-03 | WN | 300 | AMA | LAS | 10279 | 759.00 | 4 |

#### P5. On-time: `ArrDel15` empty (neither 0 nor 1)

**Count:** 1,620 rows (of 183,793 kept on-time rows).

Of these, cancelled: 1,398; diverted: 222; neither: 0.

Example rows (3 shown):

| `FlightDate` | `Reporting_Airline` | `Flight_Number_Reporting_Airline` | `Origin` | `Dest` | `ArrDel15` | `Cancelled` | `Diverted` | `ArrDelay` | `DepDelay` |
|---|---|---|---|---|---|---|---|---|---|
| 2025-01-09 | AA | 1778 | DFW | LAS | (empty) | 1.00 | 0.00 | (empty) | (empty) |
| 2025-01-05 | AA | 1797 | DFW | LAS | (empty) | 1.00 | 0.00 | (empty) | (empty) |
| 2025-01-09 | AA | 1797 | DFW | LAS | (empty) | 1.00 | 0.00 | (empty) | (empty) |

#### P6. On-time: `DepDel15` empty (neither 0 nor 1)

**Count:** 1,336 rows (of 183,793 kept on-time rows).

Of these, cancelled: 1,336; diverted: 0; neither: 0.

Example rows (3 shown):

| `FlightDate` | `Reporting_Airline` | `Flight_Number_Reporting_Airline` | `Origin` | `Dest` | `DepDel15` | `Cancelled` | `Diverted` | `ArrDelay` | `DepDelay` |
|---|---|---|---|---|---|---|---|---|---|
| 2025-01-09 | AA | 1778 | DFW | LAS | (empty) | 1.00 | 0.00 | (empty) | (empty) |
| 2025-01-05 | AA | 1797 | DFW | LAS | (empty) | 1.00 | 0.00 | (empty) | (empty) |
| 2025-01-09 | AA | 1797 | DFW | LAS | (empty) | 1.00 | 0.00 | (empty) | (empty) |

#### P7. T-100: Rows with the same airport as origin and destination

**Count:** 14 rows (of 7,333 kept T-100 rows).

Example rows (3 shown):

| `UNIQUE_CARRIER` | `AIRLINE_ID` | `ORIGIN_AIRPORT_ID` | `ORIGIN` | `DEST_AIRPORT_ID` | `DEST` | `YEAR` | `MONTH` | `CLASS` | `DEPARTURES_SCHEDULED` | `DEPARTURES_PERFORMED` | `SEATS` | `PASSENGERS` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AN | 21894 | 12889 | LAS | 12889 | LAS | 2025 | 9 | F | 1.00 | 1.00 | 8.00 | 1.00 |
| G4 | 20368 | 12889 | LAS | 12889 | LAS | 2025 | 4 | F | 1.00 | 1.00 | 156.00 | 120.00 |
| OO | 20304 | 12889 | LAS | 12889 | LAS | 2025 | 5 | F | 2.00 | 2.00 | 146.00 | 0.00 |

#### P8. On-time: Implied speed (Distance ÷ AirTime) above 650 or below 100 miles per hour (thresholds chosen by the assistant)

**Count:** 1 row (of 183,793 kept on-time rows).

Above 650: 1; below 100: 0. Checked on 182,173 rows with Distance and a positive AirTime.

Example rows (1 shown):

| `FlightDate` | `Reporting_Airline` | `Flight_Number_Reporting_Airline` | `Origin` | `Dest` | `Distance` | `AirTime` | Implied mph |
|---|---|---|---|---|---|---|---|
| 2025-11-01 | WN | 5914 | OGG | LAS | 2695.00 | 247.00 | 655 |

#### P9. On-time: Flights not diverted but with DivAirportLandings above 0 or a Div1Airport

**Count:** 2 rows (of 183,793 kept on-time rows).

DivAirportLandings in these rows: `9`: 2. In all kept rows: `0`: 183,569; `1`: 222; `9`: 2.

The field list links DivAirportLandings to lookup table L_DIVERSIONS, which is not saved in `data/raw`, so what each value means cannot be checked here.

Example rows (2 shown):

| `FlightDate` | `Reporting_Airline` | `Flight_Number_Reporting_Airline` | `Origin` | `Dest` | `Cancelled` | `Diverted` | `DivAirportLandings` | `Div1Airport` | `Div1AirportID` |
|---|---|---|---|---|---|---|---|---|---|
| 2025-07-01 | OO | 3336 | SAN | LAS | 1.00 | 0.00 | 9 | SAN | 14679 |
| 2025-11-28 | WN | 1551 | MAF | LAS | 1.00 | 0.00 | 9 | MAF | 13158 |

No ArrDelay is beyond 24 hours. The ten largest ArrDelay values:

| `FlightDate` | `Reporting_Airline` | `Flight_Number_Reporting_Airline` | `Origin` | `Dest` | `CRSArrTime` | `ArrTime` | `ArrDelay` | `CRSDepTime` | `DepTime` | `DepDelay` |
|---|---|---|---|---|---|---|---|---|---|---|
| 2025-10-10 | G4 | 19 | FSD | LAS | 1630 | 1544 | 1394.00 | 1537 | 1435 | 1378.00 |
| 2025-12-12 | F9 | 2518 | PDX | LAS | 1245 | 1123 | 1358.00 | 1029 | 0913 | 1364.00 |
| 2025-10-10 | G4 | 79 | FWA | LAS | 1510 | 1315 | 1325.00 | 1410 | 1212 | 1322.00 |
| 2025-09-23 | F9 | 3292 | LAX | LAS | 1659 | 1423 | 1284.00 | 1532 | 1316 | 1304.00 |
| 2025-08-15 | G4 | 61 | IDA | LAS | 1906 | 1617 | 1271.00 | 1820 | 1540 | 1280.00 |
| 2025-01-09 | G4 | 10 | BZN | LAS | 1247 | 0950 | 1263.00 | 1133 | 0832 | 1259.00 |
| 2025-06-09 | F9 | 4131 | IAH | LAS | 2055 | 1752 | 1257.00 | 1943 | 1643 | 1260.00 |
| 2025-07-11 | F9 | 4248 | RNO | LAS | 2035 | 1730 | 1255.00 | 1908 | 1616 | 1268.00 |
| 2025-08-17 | F9 | 2017 | STL | LAS | 1603 | 1240 | 1237.00 | 1427 | 1128 | 1261.00 |
| 2025-09-12 | G4 | 48 | PSC | LAS | 1637 | 1310 | 1233.00 | 1425 | 1104 | 1239.00 |

No DepDelay is beyond 24 hours. The ten largest DepDelay values:

| `FlightDate` | `Reporting_Airline` | `Flight_Number_Reporting_Airline` | `Origin` | `Dest` | `CRSArrTime` | `ArrTime` | `ArrDelay` | `CRSDepTime` | `DepTime` | `DepDelay` |
|---|---|---|---|---|---|---|---|---|---|---|
| 2025-10-10 | G4 | 19 | FSD | LAS | 1630 | 1544 | 1394.00 | 1537 | 1435 | 1378.00 |
| 2025-12-12 | F9 | 2518 | PDX | LAS | 1245 | 1123 | 1358.00 | 1029 | 0913 | 1364.00 |
| 2025-10-10 | G4 | 79 | FWA | LAS | 1510 | 1315 | 1325.00 | 1410 | 1212 | 1322.00 |
| 2025-09-23 | F9 | 3292 | LAX | LAS | 1659 | 1423 | 1284.00 | 1532 | 1316 | 1304.00 |
| 2025-08-15 | G4 | 61 | IDA | LAS | 1906 | 1617 | 1271.00 | 1820 | 1540 | 1280.00 |
| 2025-07-11 | F9 | 4248 | RNO | LAS | 2035 | 1730 | 1255.00 | 1908 | 1616 | 1268.00 |
| 2025-08-17 | F9 | 2017 | STL | LAS | 1603 | 1240 | 1237.00 | 1427 | 1128 | 1261.00 |
| 2025-06-09 | F9 | 4131 | IAH | LAS | 2055 | 1752 | 1257.00 | 1943 | 1643 | 1260.00 |
| 2025-01-09 | G4 | 10 | BZN | LAS | 1247 | 0950 | 1263.00 | 1133 | 0832 | 1259.00 |
| 2025-09-12 | G4 | 48 | PSC | LAS | 1637 | 1310 | 1233.00 | 1425 | 1104 | 1239.00 |

**Yes/no fields, all values as written:**

| Field | Values as written (rows) | Other than 0 or 1 | Empty |
|---|---|---:|---:|
| `Cancelled` | `0.00`: 182,395; `1.00`: 1,398 | 0 | 0 |
| `Diverted` | `0.00`: 183,571; `1.00`: 222 | 0 | 0 |
| `ArrDel15` | `(empty)`: 1,620; `0.00`: 144,110; `1.00`: 38,063 | 0 | 1,620 |
| `DepDel15` | `(empty)`: 1,336; `0.00`: 142,065; `1.00`: 40,392 | 0 | 1,336 |

### 3.3 Categories spelled more than one way

No problem of this kind was found. The checks run are listed under "Checks that found nothing" at the end of this section.

### 3.4 Dates outside the stated period

#### P10. On-time: Flights dated in the period but scheduled to land after 31 December 2025 (landing time by the rules of prompts 4 and 6)

**Count:** 8 rows (of 183,793 kept on-time rows).

Example rows (3 shown):

| `FlightDate` | `Reporting_Airline` | `Flight_Number_Reporting_Airline` | `Origin` | `Dest` | `CRSDepTime` | `CRSArrTime` | Scheduled landing |
|---|---|---|---|---|---|---|---|
| 2025-12-31 | WN | 2845 | HNL | LAS | 2125 | 0515 | 2026-01-01 05:15 |
| 2025-12-31 | WN | 3100 | KOA | LAS | 2115 | 0505 | 2026-01-01 05:05 |
| 2025-12-31 | WN | 3499 | LIH | LAS | 2110 | 0500 | 2026-01-01 05:00 |

#### P11. On-time: Flights dated in the period that landed after 31 December 2025 (same rules)

**Count:** 10 rows (of 183,793 kept on-time rows).

Example rows (3 shown):

| `FlightDate` | `Reporting_Airline` | `Flight_Number_Reporting_Airline` | `Origin` | `Dest` | `CRSArrTime` | `ArrTime` | `ArrDelay` | Actual landing |
|---|---|---|---|---|---|---|---|---|
| 2025-12-31 | WN | 2845 | HNL | LAS | 0515 | 0445 | -30.00 | 2026-01-01 04:45 |
| 2025-12-31 | WN | 3100 | KOA | LAS | 0505 | 0428 | -37.00 | 2026-01-01 04:28 |
| 2025-12-31 | WN | 3499 | LIH | LAS | 0500 | 0434 | -26.00 | 2026-01-01 04:34 |

### 3.5 Columns stored as the wrong type

#### P12. On-time: Values with leading zeros that pandas, with its default settings, reads as numbers and so drops the zeros

**Count:** 353,114 values in 109,331 rows (of 183,793 kept on-time rows).

By column: `OriginStateFips` 70,319; `CRSDepTime` 53,524; `DepTime` 53,264; `WheelsOff` 50,715; `WheelsOn` 43,041; `CRSArrTime` 39,348; `ArrTime` 42,528; `FirstDepTime` 323; `Div1WheelsOn` 25; `Div1WheelsOff` 27.

Example rows (3 shown):

| `FlightDate` | `Reporting_Airline` | `Flight_Number_Reporting_Airline` | `Origin` | `Dest` | `CRSDepTime` | CRSDepTime as pandas reads it by default | `OriginStateFips` | OriginStateFips as pandas reads it by default |
|---|---|---|---|---|---|---|---|---|
| 2025-01-01 | AA | 2002 | LAX | LAS | 0930 | 930 | 06 | 6 |
| 2025-01-02 | AA | 2002 | LAX | LAS | 0930 | 930 | 06 | 6 |
| 2025-01-03 | AA | 2002 | LAX | LAS | 0930 | 930 | 06 | 6 |

#### P13. On-time: Whole numbers written with decimals (for example `1.00`), so pandas reads them as decimal numbers

**Count:** 28 columns (of 110 columns).

Columns: `DepDelay`, `DepDelayMinutes`, `DepDel15`, `TaxiOut`, `TaxiIn`, `ArrDelay`, `ArrDelayMinutes`, `ArrDel15`, `Cancelled`, `Diverted`, `CRSElapsedTime`, `ActualElapsedTime`, `AirTime`, `Flights`, `Distance`, `CarrierDelay`, `WeatherDelay`, `NASDelay`, `SecurityDelay`, `LateAircraftDelay`, `TotalAddGTime`, `LongestAddGTime`, `DivReachedDest`, `DivActualElapsedTime`, `DivArrDelay`, `DivDistance`, `Div1TotalGTime`, `Div1LongestGTime`. In every one, all values present end in `.00`. The yes/no indicators among them (dictionary "(1=Yes)"): `DepDel15`, `ArrDel15`, `Cancelled`, `Diverted`, `DivReachedDest`.

Example rows (3 shown):

| `FlightDate` | `Reporting_Airline` | `Flight_Number_Reporting_Airline` | `Origin` | `Dest` | `Cancelled` | `Diverted` | `Flights` | `Distance` |
|---|---|---|---|---|---|---|---|---|
| 2024-12-31 | AA | 1004 | PHL | LAS | 0.00 | 0.00 | 1.00 | 2176.00 |
| 2024-12-31 | F9 | 3645 | AUS | LAS | 0.00 | 0.00 | 1.00 | 1090.00 |
| 2024-12-31 | F9 | 1850 | SFO | LAS | 0.00 | 0.00 | 1.00 | 414.00 |

#### P14. On-time: Identifier and code columns written as numbers, which pandas reads as numbers by default

**Count:** 17 columns (of 110 columns).

Columns, with their dictionary wording in section 1: `DOT_ID_Reporting_Airline`, `Flight_Number_Reporting_Airline`, `OriginAirportID`, `OriginAirportSeqID`, `OriginCityMarketID`, `OriginStateFips`, `OriginWac`, `DestAirportID`, `DestAirportSeqID`, `DestCityMarketID`, `DestStateFips`, `DestWac`, `DepartureDelayGroups`, `ArrivalDelayGroups`, `DistanceGroup`, `Div1AirportID`, `Div1AirportSeqID`.

Example rows (3 shown):

| `FlightDate` | `Reporting_Airline` | `Flight_Number_Reporting_Airline` | `Origin` | `Dest` | `DOT_ID_Reporting_Airline` | `OriginAirportID` | `OriginAirportSeqID` | `OriginCityMarketID` |
|---|---|---|---|---|---|---|---|---|
| 2024-12-31 | AA | 1004 | PHL | LAS | 19805 | 14100 | 1410005 | 34100 |
| 2024-12-31 | F9 | 3645 | AUS | LAS | 20436 | 10423 | 1042302 | 30423 |
| 2024-12-31 | F9 | 1850 | SFO | LAS | 20436 | 14771 | 1477104 | 32457 |

#### P15. T-100: Whole numbers written with decimals (for example `1.00`), so pandas reads them as decimal numbers

**Count:** 4 columns (of 13 columns).

Columns: `DEPARTURES_SCHEDULED`, `DEPARTURES_PERFORMED`, `SEATS`, `PASSENGERS`. In every one, all values present end in `.00`.

Example rows (3 shown):

| `UNIQUE_CARRIER` | `AIRLINE_ID` | `ORIGIN_AIRPORT_ID` | `ORIGIN` | `DEST_AIRPORT_ID` | `DEST` | `YEAR` | `MONTH` | `CLASS` | `DEPARTURES_SCHEDULED` | `DEPARTURES_PERFORMED` | `SEATS` | `PASSENGERS` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| QX | 19687 | 14831 | SJC | 12889 | LAS | 2025 | 11 | F | 0.00 | 1.00 | 76.00 | 9.00 |
| QX | 19687 | 11638 | FAT | 12889 | LAS | 2025 | 2 | F | 0.00 | 1.00 | 76.00 | 33.00 |
| QX | 19687 | 14570 | RNO | 12889 | LAS | 2025 | 8 | F | 0.00 | 1.00 | 76.00 | 61.00 |

#### P16. T-100: Identifier and code columns written as numbers, which pandas reads as numbers by default

**Count:** 3 columns (of 13 columns).

Columns, with their dictionary wording in section 2: `AIRLINE_ID`, `ORIGIN_AIRPORT_ID`, `DEST_AIRPORT_ID`.

Example rows (3 shown):

| `UNIQUE_CARRIER` | `AIRLINE_ID` | `ORIGIN_AIRPORT_ID` | `ORIGIN` | `DEST_AIRPORT_ID` | `DEST` | `YEAR` | `MONTH` | `CLASS` |
|---|---|---|---|---|---|---|---|---|
| QX | 19687 | 14831 | SJC | 12889 | LAS | 2025 | 11 | F |
| QX | 19687 | 11638 | FAT | 12889 | LAS | 2025 | 2 | F |
| QX | 19687 | 14570 | RNO | 12889 | LAS | 2025 | 8 | F |

#### P17. On-time: FlightDate written as yyyy-mm-dd text, while the dictionary says "Flight Date (yyyymmdd)"; pandas reads it as text, not as a date, by default

**Count:** 183,793 rows (of 183,793 kept on-time rows).

Example rows (3 shown):

| `FlightDate` | `Reporting_Airline` | `Flight_Number_Reporting_Airline` | `Origin` | `Dest` |
|---|---|---|---|---|
| 2024-12-31 | AA | 1004 | PHL | LAS |
| 2024-12-31 | F9 | 3645 | AUS | LAS |
| 2024-12-31 | F9 | 1850 | SFO | LAS |

### 3.6 Columns the data dictionary does not explain

#### P18. On-time: Columns not on the field list (UNDOCUMENTED)

**Count:** 1 column (of 110 columns).

Columns: `Unnamed: 109` (values present in 0 kept rows).

**Columns checked against a saved lookup table:**

| Table | Column | Lookup table | Distinct values | Distinct values not in lookup | Rows not in lookup | Examples |
|---|---|---|---:|---:|---:|---|
| On-time | `DayOfWeek` | L_WEEKDAYS | 7 | 0 | 0 |  |
| On-time | `Reporting_Airline` | L_UNIQUE_CARRIERS | 12 | 0 | 0 |  |
| On-time | `DOT_ID_Reporting_Airline` | L_AIRLINE_ID | 12 | 0 | 0 |  |
| On-time | `OriginAirportID` | L_AIRPORT_ID | 128 | 0 | 0 |  |
| On-time | `Origin` | L_AIRPORT | 128 | 0 | 0 |  |
| On-time | `DestAirportID` | L_AIRPORT_ID | 1 | 0 | 0 |  |
| On-time | `Dest` | L_AIRPORT | 1 | 0 | 0 |  |
| On-time | `CancellationCode` | L_CANCELLATION | 3 | 0 | 0 |  |
| On-time | `Div1AirportID` | L_AIRPORT_ID | 49 | 0 | 0 |  |
| On-time | `Div2AirportID` | L_AIRPORT_ID | 0 | 0 | 0 |  |
| On-time | `Div3AirportID` | L_AIRPORT_ID | 0 | 0 | 0 |  |
| On-time | `Div4AirportID` | L_AIRPORT_ID | 0 | 0 | 0 |  |
| On-time | `Div5AirportID` | L_AIRPORT_ID | 0 | 0 | 0 |  |
| T-100 | `UNIQUE_CARRIER` | L_UNIQUE_CARRIERS | 17 | 0 | 0 |  |
| T-100 | `AIRLINE_ID` | L_AIRLINE_ID | 17 | 0 | 0 |  |
| T-100 | `ORIGIN_AIRPORT_ID` | L_AIRPORT_ID | 145 | 0 | 0 |  |
| T-100 | `ORIGIN` | L_AIRPORT | 145 | 0 | 0 |  |
| T-100 | `DEST_AIRPORT_ID` | L_AIRPORT_ID | 1 | 0 | 0 |  |
| T-100 | `DEST` | L_AIRPORT | 1 | 0 | 0 |  |
| T-100 | `CLASS` | L_SERVICE_CLASS | 1 | 0 | 0 |  |

**Columns whose field-list entry names a lookup table that is not saved in `data/raw`,** so their codes were not checked:

| Table | Column | Lookup table named on the field list |
|---|---|---|
| On-time | `Quarter` | L_QUARTERS |
| On-time | `Month` | L_MONTHS |
| On-time | `IATA_CODE_Reporting_Airline` | L_CARRIER_HISTORY |
| On-time | `OriginAirportSeqID` | L_AIRPORT_SEQ_ID |
| On-time | `OriginCityMarketID` | L_CITY_MARKET_ID |
| On-time | `OriginState` | L_STATE_ABR_AVIATION |
| On-time | `OriginStateFips` | L_STATE_FIPS |
| On-time | `OriginWac` | L_WORLD_AREA_CODES |
| On-time | `DestAirportSeqID` | L_AIRPORT_SEQ_ID |
| On-time | `DestCityMarketID` | L_CITY_MARKET_ID |
| On-time | `DestState` | L_STATE_ABR_AVIATION |
| On-time | `DestStateFips` | L_STATE_FIPS |
| On-time | `DestWac` | L_WORLD_AREA_CODES |
| On-time | `DepDel15` | L_YESNO_RESP |
| On-time | `DepartureDelayGroups` | L_ONTIME_DELAY_GROUPS |
| On-time | `DepTimeBlk` | L_DEPARRBLK |
| On-time | `ArrDel15` | L_YESNO_RESP |
| On-time | `ArrivalDelayGroups` | L_ONTIME_DELAY_GROUPS |
| On-time | `ArrTimeBlk` | L_DEPARRBLK |
| On-time | `Cancelled` | L_YESNO_RESP |
| On-time | `Diverted` | L_YESNO_RESP |
| On-time | `DistanceGroup` | link code Y_QVfgNaPR_Tebhc_FID (name not decoded) |
| On-time | `DivAirportLandings` | L_DIVERSIONS |
| On-time | `DivReachedDest` | L_YESNO_RESP |
| On-time | `Div1AirportSeqID` | L_AIRPORT_SEQ_ID |
| On-time | `Div2AirportSeqID` | L_AIRPORT_SEQ_ID |
| On-time | `Div3AirportSeqID` | L_AIRPORT_SEQ_ID |
| On-time | `Div4AirportSeqID` | L_AIRPORT_SEQ_ID |
| On-time | `Div5AirportSeqID` | L_AIRPORT_SEQ_ID |
| T-100 | `MONTH` | L_MONTHS |

### Checks that found nothing

| Kind | Table | Check | Result |
|---|---|---|---|
| Duplicated identifiers | On-time | Rows sharing the flight identifier (FlightDate + Reporting_Airline + Flight_Number_Reporting_Airline + Origin + Dest) | 0 of 183,793 kept on-time rows |
| Duplicated identifiers | On-time | Rows identical in all 110 columns | 0 of 183,793 kept on-time rows |
| Duplicated identifiers | T-100 | Rows identical in all 13 columns | 0 of 7,333 kept T-100 rows |
| Impossible or implausible values | On-time | Time values that are not valid hhmm (not 4 digits, hour above 23 or minute above 59; 2400 counted above) | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | Flights neither cancelled nor diverted with no ArrDelay, ArrTime or DepDelay | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | Diverted flights with DivReachedDest missing | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | CRSElapsedTime zero, negative or missing | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | ActualElapsedTime zero or negative | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | AirTime zero or negative | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | ArrDelay beyond 24 hours (more than 1,440 minutes late or early) | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | DepDelay beyond 24 hours (more than 1,440 minutes late or early) | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | ArrDelay not equal to ArrTime minus CRSArrTime, after allowing for midnight | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | DepDelay not equal to DepTime minus CRSDepTime, after allowing for midnight (same check, for departures) | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | `Cancelled` holding a value other than 0 or 1 (empty excluded) | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | `Diverted` holding a value other than 0 or 1 (empty excluded) | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | `ArrDel15` holding a value other than 0 or 1 (empty excluded) | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | `DepDel15` holding a value other than 0 or 1 (empty excluded) | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | T-100 | Rows with passengers but zero departures performed | 0 of 7,333 kept T-100 rows |
| Impossible or implausible values | T-100 | Rows with more passengers than seats | 0 of 7,333 kept T-100 rows |
| Impossible or implausible values | T-100 | Rows with zero seats | 0 of 7,333 kept T-100 rows |
| Impossible or implausible values | T-100 | Rows with zero in all four counts (departures scheduled, departures performed, seats, passengers) | 0 of 7,333 kept T-100 rows |
| Impossible or implausible values | T-100 | Rows with departures performed but zero seats | 0 of 7,333 kept T-100 rows |
| Impossible or implausible values | T-100 | Negative counts | 0 of 7,333 kept T-100 rows |
| Impossible or implausible values | On-time | `DepDelayMinutes` not equal to `DepDelay` with early times set to 0 | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | `ArrDelayMinutes` not equal to `ArrDelay` with early times set to 0 | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | `DepDel15` not matching `DepDelay` of 15 minutes or more | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | `ArrDel15` not matching `ArrDelay` of 15 minutes or more | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | Rows both cancelled and diverted | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | Cancelled flights with no CancellationCode | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | Flights not cancelled but with a CancellationCode | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | Negative values in time-span, distance or count columns other than those above (`TaxiOut`, `TaxiIn`, `Distance`, `Flights`, the delay-cause columns and the others listed in section 4) | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | AirTime greater than ActualElapsedTime | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | Diverted flights with DivAirportLandings 0 or empty | 0 of 183,793 kept on-time rows |
| Impossible or implausible values | On-time | Rows with Dest = LAS but DestAirportID other than 12889 | 0 of 183,793 kept on-time rows |
| Categories spelled more than one way | Both | Values in one column that differ only in capital letters, spaces or punctuation | 0 of all text columns |
| Categories spelled more than one way | On-time | One `Origin` written with more than one `OriginCityName` | 0 of 128 Origin values |
| Categories spelled more than one way | On-time | One `Origin` written with more than one `OriginAirportID` | 0 of 128 Origin values |
| Categories spelled more than one way | On-time | One `OriginAirportID` written with more than one `Origin` | 0 of 128 OriginAirportID values |
| Categories spelled more than one way | On-time | One `OriginAirportID` written with more than one `OriginCityName` | 0 of 128 OriginAirportID values |
| Categories spelled more than one way | On-time | One `OriginState` written with more than one `OriginStateName` | 0 of 41 OriginState values |
| Categories spelled more than one way | On-time | One `OriginStateName` written with more than one `OriginState` | 0 of 41 OriginStateName values |
| Categories spelled more than one way | On-time | One `OriginStateFips` written with more than one `OriginState` | 0 of 41 OriginStateFips values |
| Categories spelled more than one way | On-time | One `Dest` written with more than one `DestCityName` | 0 of 1 Dest values |
| Categories spelled more than one way | On-time | One `Dest` written with more than one `DestAirportID` | 0 of 1 Dest values |
| Categories spelled more than one way | On-time | One `DOT_ID_Reporting_Airline` written with more than one `Reporting_Airline` | 0 of 12 DOT_ID_Reporting_Airline values |
| Categories spelled more than one way | On-time | One `Reporting_Airline` written with more than one `DOT_ID_Reporting_Airline` | 0 of 12 Reporting_Airline values |
| Categories spelled more than one way | On-time | One `Reporting_Airline` written with more than one `IATA_CODE_Reporting_Airline` | 0 of 12 Reporting_Airline values |
| Categories spelled more than one way | On-time | One `IATA_CODE_Reporting_Airline` written with more than one `Reporting_Airline` | 0 of 12 IATA_CODE_Reporting_Airline values |
| Categories spelled more than one way | T-100 | One `AIRLINE_ID` written with more than one `UNIQUE_CARRIER` | 0 of 17 AIRLINE_ID values |
| Categories spelled more than one way | T-100 | One `UNIQUE_CARRIER` written with more than one `AIRLINE_ID` | 0 of 17 UNIQUE_CARRIER values |
| Categories spelled more than one way | T-100 | One `ORIGIN` written with more than one `ORIGIN_AIRPORT_ID` | 0 of 145 ORIGIN values |
| Categories spelled more than one way | T-100 | One `ORIGIN_AIRPORT_ID` written with more than one `ORIGIN` | 0 of 145 ORIGIN_AIRPORT_ID values |
| Categories spelled more than one way | T-100 | One `DEST` written with more than one `DEST_AIRPORT_ID` | 0 of 1 DEST values |
| Dates outside the stated period | On-time | FlightDate not a valid yyyy-mm-dd date | 0 of 183,793 kept on-time rows |
| Dates outside the stated period | On-time | FlightDate outside 1 December 2024 to 31 December 2025 | 0 of 183,793 kept on-time rows |
| Dates outside the stated period | On-time | `Year` not matching FlightDate | 0 of 183,793 kept on-time rows |
| Dates outside the stated period | On-time | `Quarter` not matching FlightDate | 0 of 183,793 kept on-time rows |
| Dates outside the stated period | On-time | `Month` not matching FlightDate | 0 of 183,793 kept on-time rows |
| Dates outside the stated period | On-time | `DayofMonth` not matching FlightDate | 0 of 183,793 kept on-time rows |
| Dates outside the stated period | On-time | `DayOfWeek` not matching FlightDate (L_WEEKDAYS: 1 = Monday … 7 = Sunday) | 0 of 183,793 kept on-time rows |
| Dates outside the stated period | T-100 | YEAR other than 2025 | 0 of 7,333 kept T-100 rows |
| Dates outside the stated period | T-100 | MONTH outside 1 to 12 | 0 of 7,333 kept T-100 rows |
| Columns stored as the wrong type | On-time | Amount columns holding text that is not a number | 0 of 183,793 kept on-time rows |
| Columns stored as the wrong type | T-100 | Values with leading zeros that pandas would read as numbers | 0 of 7,333 kept T-100 rows |
| Columns stored as the wrong type | T-100 | Amount columns holding text that is not a number | 0 of 7,333 kept T-100 rows |
| Columns stored as the wrong type | On-time | Values pandas treats as missing by default although they are not empty (such as `NA` or `NULL`) | 0 of 183,793 kept on-time rows |
| Columns stored as the wrong type | T-100 | Values pandas treats as missing by default although they are not empty | 0 of 7,333 kept T-100 rows |
| Columns the data dictionary does not explain | T-100 | Columns not on the field list (UNDOCUMENTED) | 0 of 13 columns |
| Columns the data dictionary does not explain | On-time | `DayOfWeek` values not found in its lookup table L_WEEKDAYS | 0 of 183,793 values present |
| Columns the data dictionary does not explain | On-time | `Reporting_Airline` values not found in its lookup table L_UNIQUE_CARRIERS | 0 of 183,793 values present |
| Columns the data dictionary does not explain | On-time | `DOT_ID_Reporting_Airline` values not found in its lookup table L_AIRLINE_ID | 0 of 183,793 values present |
| Columns the data dictionary does not explain | On-time | `OriginAirportID` values not found in its lookup table L_AIRPORT_ID | 0 of 183,793 values present |
| Columns the data dictionary does not explain | On-time | `Origin` values not found in its lookup table L_AIRPORT | 0 of 183,793 values present |
| Columns the data dictionary does not explain | On-time | `DestAirportID` values not found in its lookup table L_AIRPORT_ID | 0 of 183,793 values present |
| Columns the data dictionary does not explain | On-time | `Dest` values not found in its lookup table L_AIRPORT | 0 of 183,793 values present |
| Columns the data dictionary does not explain | On-time | `CancellationCode` values not found in its lookup table L_CANCELLATION | 0 of 1,398 values present |
| Columns the data dictionary does not explain | On-time | `Div1AirportID` values not found in its lookup table L_AIRPORT_ID | 0 of 224 values present |
| Columns the data dictionary does not explain | On-time | `Div2AirportID` values not found in its lookup table L_AIRPORT_ID | 0 of 0 values present |
| Columns the data dictionary does not explain | On-time | `Div3AirportID` values not found in its lookup table L_AIRPORT_ID | 0 of 0 values present |
| Columns the data dictionary does not explain | On-time | `Div4AirportID` values not found in its lookup table L_AIRPORT_ID | 0 of 0 values present |
| Columns the data dictionary does not explain | On-time | `Div5AirportID` values not found in its lookup table L_AIRPORT_ID | 0 of 0 values present |
| Columns the data dictionary does not explain | T-100 | `UNIQUE_CARRIER` values not found in its lookup table L_UNIQUE_CARRIERS | 0 of 7,333 values present |
| Columns the data dictionary does not explain | T-100 | `AIRLINE_ID` values not found in its lookup table L_AIRLINE_ID | 0 of 7,333 values present |
| Columns the data dictionary does not explain | T-100 | `ORIGIN_AIRPORT_ID` values not found in its lookup table L_AIRPORT_ID | 0 of 7,333 values present |
| Columns the data dictionary does not explain | T-100 | `ORIGIN` values not found in its lookup table L_AIRPORT | 0 of 7,333 values present |
| Columns the data dictionary does not explain | T-100 | `DEST_AIRPORT_ID` values not found in its lookup table L_AIRPORT_ID | 0 of 7,333 values present |
| Columns the data dictionary does not explain | T-100 | `DEST` values not found in its lookup table L_AIRPORT | 0 of 7,333 values present |
| Columns the data dictionary does not explain | T-100 | `CLASS` values not found in its lookup table L_SERVICE_CLASS | 0 of 7,333 values present |

## 4. Method notes

- **Reading.** The 13 on-time CSV files and the CSV inside the T-100 zip were read with every column as text; an empty field is the only value counted as missing. Every on-time line ends in a comma, which makes a 110th column with no name; it is listed as `Unnamed: 109`, the name pandas gave it in prompt 2.
- **Quoting** ("Stored as"): taken from the first 2,000 data lines of each on-time file (26,000 lines). Every column was either always or never in quotes. The T-100 file has no quotes.
- **Time columns** are those whose dictionary entry says "hhmm": `CRSDepTime`, `DepTime`, `WheelsOff`, `WheelsOn`, `CRSArrTime`, `ArrTime`, `Div1WheelsOn`, `Div1WheelsOff`, `Div2WheelsOn`, `Div2WheelsOff`, `Div3WheelsOn`, `Div3WheelsOff`, `Div4WheelsOn`, `Div4WheelsOff`, `Div5WheelsOn`, `Div5WheelsOff`. `FirstDepTime` ("First Gate Departure Time at Origin Airport") was checked the same way, although its entry gives no format. A valid hhmm value has 4 digits, an hour from 00 to 23 and a minute from 00 to 59; 2400 is counted on its own.
- **Lookup table names** come from the links on the field-list pages, where BTS writes each name with its letters shifted 13 places (ROT13): `Y_NVecbeg_VQ` reads `L_AIRPORT_ID`. One link, for `DistanceGroup` (`Y_QVfgNaPR_Tebhc_FID`), does not give a clear name this way and is shown as written.
- **Delay against clock times.** ArrDelay was compared with ArrTime − CRSArrTime in minutes, allowing for midnight: the two agree when they differ by a whole number of days (a multiple of 1,440 minutes). 2400 was read as 24:00. DepDelay was checked the same way.
- **Numeric columns:** `DepDelay`, `DepDelayMinutes`, `TaxiOut`, `TaxiIn`, `ArrDelay`, `ArrDelayMinutes`, `CRSElapsedTime`, `ActualElapsedTime`, `AirTime`, `Flights`, `Distance`, `CarrierDelay`, `WeatherDelay`, `NASDelay`, `SecurityDelay`, `LateAircraftDelay`, `TotalAddGTime`, `LongestAddGTime`, `DivAirportLandings`, `DivActualElapsedTime`, `DivArrDelay`, `DivDistance`, `Div1TotalGTime`, `Div1LongestGTime`, `Div2TotalGTime`, `Div2LongestGTime`, `Div3TotalGTime`, `Div3LongestGTime`, `Div4TotalGTime`, `Div4LongestGTime`, `Div5TotalGTime`, `Div5LongestGTime` (on-time); `DEPARTURES_SCHEDULED`, `DEPARTURES_PERFORMED`, `SEATS`, `PASSENGERS` (T-100).
- **Negative-value check** covered: `TaxiOut`, `TaxiIn`, `Distance`, `Flights`, `DepDelayMinutes`, `ArrDelayMinutes`, `CarrierDelay`, `WeatherDelay`, `NASDelay`, `SecurityDelay`, `LateAircraftDelay`, `TotalAddGTime`, `LongestAddGTime`, `DivAirportLandings`, `DivActualElapsedTime`, `DivDistance`, `Div1TotalGTime`, `Div1LongestGTime`, `Div2TotalGTime`, `Div2LongestGTime`, `Div3TotalGTime`, `Div3LongestGTime`, `Div4TotalGTime`, `Div4LongestGTime`, `Div5TotalGTime`, `Div5LongestGTime`. CRSElapsedTime, ActualElapsedTime and AirTime have their own checks.
- **Implied speed** = Distance ÷ AirTime × 60. The limits of 100 and 650 miles per hour were chosen by the assistant, not taken from BTS.
- **Variant spellings** compare values in one column after ignoring capital letters, spaces and punctuation. The code-to-name checks count codes that appear with more than one name or ID in the kept rows.
- **Example rows** are the first rows in file order that show the problem; nothing was sampled at random.
- **The audit code** is `scripts/02_audit.py`. It first ran from a temporary folder outside the project (prompt 14) and was saved as a numbered script in prompt 16. Rerunning it rewrites this file.
