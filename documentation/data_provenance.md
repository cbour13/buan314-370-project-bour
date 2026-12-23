# Data Provenance

Where each source came from and how it was obtained, one section per source.
The parts between the marker lines are written by `scripts/01_download.py`, but
only when it is run with `--update-record` or `--replace-checksum`; a normal run
reads the checksums here and changes nothing. Everything else is written by hand
from the publishers' pages.

Each section has two parts: "Download facts", written by the script, and
"Course fields", the eight fields the course requires, written by hand with a
quote or pointer for each entry.

## 1. On-time data: Reporting Carrier On-Time Performance (1987-present)

<!-- BEGIN ontime: written by scripts/01_download.py; edit the script, not this block -->

### Download facts

Record last updated by `scripts/01_download.py`: started 2026-12-21 23:27:59 PST (07:27:59 UTC), finished 2026-12-21 23:28:55 PST (07:28:55 UTC).

- **Landing page and field list:** https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr
- **Address of each monthly zip:** `https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_YYYY_M.zip`, with the month written without a leading zero.
- **How obtained:** the 13 zips, December 2024 to December 2025, were downloaded by the script. The 14 unzipped CSVs were downloaded by the analyst on 19 December 2026 (the date the analyst gives; no time was recorded). In a new copy of the project the script unzips the 13 CSVs from the zips; the comparison below shows they are the same files.
- **How the files are checked:** each run compares every data file with the SHA-256 checksum recorded here and stops if one differs. A normal run never changes a recorded checksum; that needs the option `--replace-checksum`. The field-list page `BTS_ontime_field_list_DL_SelectFields_FGJ.html` changes with every download (BTS writes new session codes into it), so it is not compared as a whole. The checksum below is that of the analyst's copy.

#### Zip files downloaded by the script

Saved = when the file was written to `data/raw`. BTS Last-Modified = the date BTS's server gives for its copy.

| Month | Address | BTS Last-Modified | Rows × columns of the CSV inside |
|---|---|---|---|
| 2024-12 | https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_12.zip | Fri, 14 Mar 2025 16:19:19 GMT | 590,581 × 110 (109 named + 1 unnamed) |
| 2025-01 | https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_1.zip | Thu, 08 May 2025 14:59:27 GMT | 539,747 × 110 (109 named + 1 unnamed) |
| 2025-02 | https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_2.zip | Wed, 28 May 2025 14:22:03 GMT | 504,884 × 110 (109 named + 1 unnamed) |
| 2025-03 | https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_3.zip | Wed, 18 Jun 2025 14:37:56 GMT | 600,872 × 110 (109 named + 1 unnamed) |
| 2025-04 | https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_4.zip | Wed, 09 Jul 2025 14:33:36 GMT | 583,950 × 110 (109 named + 1 unnamed) |
| 2025-05 | https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_5.zip | Mon, 11 Aug 2025 14:35:30 GMT | 605,648 × 110 (109 named + 1 unnamed) |
| 2025-06 | https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_6.zip | Thu, 11 Sep 2025 14:35:32 GMT | 611,575 × 110 (109 named + 1 unnamed) |
| 2025-07 | https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_7.zip | Tue, 14 Oct 2025 14:36:20 GMT | 631,428 × 110 (109 named + 1 unnamed) |
| 2025-08 | https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_8.zip | Fri, 12 Dec 2025 13:35:36 GMT | 602,378 × 110 (109 named + 1 unnamed) |
| 2025-09 | https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_9.zip | Fri, 12 Dec 2025 13:36:50 GMT | 562,439 × 110 (109 named + 1 unnamed) |
| 2025-10 | https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_10.zip | Tue, 13 Jan 2026 14:50:17 GMT | 605,844 × 110 (109 named + 1 unnamed) |
| 2025-11 | https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_11.zip | Tue, 10 Feb 2026 13:16:23 GMT | 570,550 × 110 (109 named + 1 unnamed) |
| 2025-12 | https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_12.zip | Fri, 20 Mar 2026 12:51:57 GMT | 582,304 × 110 (109 named + 1 unnamed) |

| File | Bytes | SHA-256 | Saved | This run |
|---|---:|---|---|---|
| `On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_12.zip` | 30,150,370 | `a324577aa76d1f0aa36239f8010b6b5270fea0ff5ac846177753b76a42c5d01c` | 2026-12-21 03:31:14 PST (11:31:14 UTC) | already present; not downloaded again |
| `On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_1.zip` | 27,108,664 | `868387dcedaef1b8d8392e608e642219fde50d594c3cf2094aec858167629ccf` | 2026-12-21 03:33:22 PST (11:33:22 UTC) | already present; not downloaded again |
| `On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_2.zip` | 25,302,583 | `12dc8dbdb3c8b3c20d4c00a8b188196ae202f781a8760871ae502a9c733d0ecd` | 2026-12-21 03:33:44 PST (11:33:44 UTC) | already present; not downloaded again |
| `On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_3.zip` | 30,544,825 | `9c80fbc2112cdbf3f0613ec2001ba019b3ad75511cd69657080736e7eda9cef4` | 2026-12-21 03:35:04 PST (11:35:04 UTC) | already present; not downloaded again |
| `On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_4.zip` | 29,369,186 | `f3718431e988e2afd53a1714dfca37f67355b6fc06b02eb506bffa39300d608c` | 2026-12-21 03:35:28 PST (11:35:28 UTC) | already present; not downloaded again |
| `On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_5.zip` | 30,830,593 | `17c3419d7169b313b2bc8ddd3fd57e1e2d4d959c35f2da17f6a5610d4bac7d63` | 2026-12-21 03:35:53 PST (11:35:53 UTC) | already present; not downloaded again |
| `On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_6.zip` | 31,131,411 | `087b75e4e059516ca1181e58955d062f341933adb2706e5b2404ed10c9ecbdc6` | 2026-12-21 03:37:09 PST (11:37:09 UTC) | already present; not downloaded again |
| `On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_7.zip` | 32,208,704 | `74309a3a734d5104b4c212390c06eb3acacff15124b9cea49ba7d69a609a0d19` | 2026-12-21 03:38:03 PST (11:38:03 UTC) | already present; not downloaded again |
| `On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_8.zip` | 30,864,245 | `405668b8a807266236a635efbc1e9364abfb756db1a5c895e45abc9c7b7684f1` | 2026-12-21 03:38:28 PST (11:38:28 UTC) | already present; not downloaded again |
| `On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_9.zip` | 28,151,630 | `adc722b1c14944451b20ddcdbeec69bbc092310ab8044f758b8f4b82fde8d017` | 2026-12-21 03:38:51 PST (11:38:51 UTC) | already present; not downloaded again |
| `On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_10.zip` | 30,723,803 | `05d14d3fd67fa3e04b97c4d6bc7386f4a6c1cda13d2506cf0e9f0a6c620ed111` | 2026-12-21 03:39:17 PST (11:39:17 UTC) | already present; not downloaded again |
| `On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_11.zip` | 28,847,755 | `6d5b68eea3ebb25f3cb2843e701a6c809b5455301b3bbd7802a20d522ed770c8` | 2026-12-21 03:39:41 PST (11:39:41 UTC) | already present; not downloaded again |
| `On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_12.zip` | 30,337,431 | `a2af96d186bc9997fef47382b8589198281c9a722286d88f30032af8ee7dcd0f` | 2026-12-21 03:40:06 PST (11:40:06 UTC) | already present; not downloaded again |

Files inside each zip:

- On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_12.zip: `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2024_12.csv` (267,887,743 bytes), `readme.html` (12,152 bytes)
- On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_1.zip: `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_1.csv` (243,177,378 bytes), `readme.html` (12,152 bytes)
- On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_2.zip: `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_2.csv` (228,245,475 bytes), `readme.html` (12,152 bytes)
- On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_3.zip: `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_3.csv` (271,623,365 bytes), `readme.html` (12,152 bytes)
- On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_4.zip: `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_4.csv` (264,080,573 bytes), `readme.html` (12,152 bytes)
- On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_5.zip: `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_5.csv` (274,325,754 bytes), `readme.html` (12,152 bytes)
- On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_6.zip: `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_6.csv` (277,398,709 bytes), `readme.html` (12,152 bytes)
- On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_7.zip: `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_7.csv` (286,174,102 bytes), `readme.html` (12,152 bytes)
- On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_8.zip: `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_8.csv` (272,692,924 bytes), `readme.html` (12,152 bytes)
- On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_9.zip: `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_9.csv` (254,072,675 bytes), `readme.html` (12,152 bytes)
- On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_10.zip: `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_10.csv` (274,710,359 bytes), `readme.html` (12,152 bytes)
- On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_11.zip: `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_11.csv` (258,071,953 bytes), `readme.html` (12,152 bytes)
- On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_12.zip: `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_12.csv` (264,519,889 bytes), `readme.html` (12,152 bytes)

#### The CSV inside each zip compared with the analyst's CSV

Compared by SHA-256 checksum. Nothing was replaced.

| Month | Rows in the zip's CSV | Rows in the analyst's CSV | Checksums |
|---|---:|---:|---|
| 2024-12 | 590,581 | 590,581 | same |
| 2025-01 | 539,747 | 539,747 | same |
| 2025-02 | 504,884 | 504,884 | same |
| 2025-03 | 600,872 | 600,872 | same |
| 2025-04 | 583,950 | 583,950 | same |
| 2025-05 | 605,648 | 605,648 | same |
| 2025-06 | 611,575 | 611,575 | same |
| 2025-07 | 631,428 | 631,428 | same |
| 2025-08 | 602,378 | 602,378 | same |
| 2025-09 | 562,439 | 562,439 | same |
| 2025-10 | 605,844 | 605,844 | same |
| 2025-11 | 570,550 | 570,550 | same |
| 2025-12 | 582,304 | 582,304 | same |

#### CSV files downloaded by the analyst (19 December 2026)

| File | Bytes | SHA-256 | Rows × columns | Used |
|---|---:|---|---|---|
| `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2024_12.csv` | 267,887,743 | `7900dd58227dc71e64a0e220000240ad6292e0f8c50ba16fb627b0976ceb68af` | 590,581 × 110 (109 named + 1 unnamed) | yes |
| `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_1.csv` | 243,177,378 | `d7c7d59452cad1215d9605e8ff350a4bad7282750765084fe57928a5ad275453` | 539,747 × 110 (109 named + 1 unnamed) | yes |
| `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_2.csv` | 228,245,475 | `fd6b7aa423cfe89be9d8dfa9374ffe23e6d42ea306b710b58313dba0ca0cfa0e` | 504,884 × 110 (109 named + 1 unnamed) | yes |
| `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_3.csv` | 271,623,365 | `ba031a484a67f743869bc1284a09fa1de61cf35a6da010e87674a3dc128590d0` | 600,872 × 110 (109 named + 1 unnamed) | yes |
| `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_4.csv` | 264,080,573 | `1124d8e68633acc2aeff5e1f1994a6bdc90af18370aa0440ad8bcbd2928f3307` | 583,950 × 110 (109 named + 1 unnamed) | yes |
| `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_5.csv` | 274,325,754 | `644c6d36949a7d563b7dc44a3f5fe4091edfcf12384b7b1cd89324536e57f5f8` | 605,648 × 110 (109 named + 1 unnamed) | yes |
| `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_6.csv` | 277,398,709 | `a5b0b743e01ea5c06fe721f4435923cab6ffc400b714823b614e187a2bea833e` | 611,575 × 110 (109 named + 1 unnamed) | yes |
| `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_7.csv` | 286,174,102 | `8e1889b42eb9a78bad273d7bb415305e4fe86af4d154fe40203484c402081eb5` | 631,428 × 110 (109 named + 1 unnamed) | yes |
| `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_8.csv` | 272,692,924 | `8300437f9b545871a3914fe33e4855fa15e3237c6aa3f6996d7e3f34abe6167f` | 602,378 × 110 (109 named + 1 unnamed) | yes |
| `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_9.csv` | 254,072,675 | `6b189acc187fcb51deb4821f12b87ab68b43a1ea2a34e3bb073a8fd807b1120b` | 562,439 × 110 (109 named + 1 unnamed) | yes |
| `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_10.csv` | 274,710,359 | `1162446fa628fd43729e28f5741bd1ad5b2a8012deace8efff6595c69f1b3070` | 605,844 × 110 (109 named + 1 unnamed) | yes |
| `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_11.csv` | 258,071,953 | `6d6d63f3bb312a6695d4a8b17958bc47e4e71fdf7396ec882c9c9a61faa6efc2` | 570,550 × 110 (109 named + 1 unnamed) | yes |
| `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2025_12.csv` | 264,519,889 | `ed0a645562652fe2d816fbcb13ba46df6e3306344d9c4728c7ce5fe57bbd0db5` | 582,304 × 110 (109 named + 1 unnamed) | yes |
| `On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2026_1.csv` | 244,674,667 | `1eee85bd4987075472df721c6f97e11c68d8db5b8af3a81179afb8f95a06111e` | 544,003 × 110 (109 named + 1 unnamed) | no: present but unused (see below) |

- **January 2026 is present but unused.** The study covers the 8,760 hours of 2025 (proposal, Analysis design), and prompt 4 found that no flight dated January 2026 is scheduled to land in 2025. The file stays in `data/raw` unchanged, because raw files are never edited, renamed or deleted.
- **Columns:** 110 = the 109 fields BTS documents plus one unnamed, empty column, because every line ends with a comma.

#### Data dictionary copies

| File | What it is | Address | Bytes | SHA-256 | Saved | Rows × columns |
|---|---|---|---:|---|---|---|
| `BTS_ontime_field_list_DL_SelectFields_FGJ.html` | field list | https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr | 171,810 | `bbdda436625c14af828ae77e0eeb29f11510257126a750ef1ce5474b6c7a815b` | 2026-12-21 03:40:15 PST (11:40:15 UTC) | – |
| `L_AIRPORT.csv` | lookup table for `Dest` | https://www.transtats.bts.gov/Download_Lookup.asp?Y11x72=Y_NVecbeg | 320,457 | `0dd9234457b248f2ab6d1ee32c99cf39034ee7de1d68d4553487e318f03d2740` | 2026-12-21 03:40:20 PST (11:40:20 UTC) | 6,947 × 2 |
| `L_AIRPORT_ID.csv` | lookup table for `DestAirportID` | https://www.transtats.bts.gov/Download_Lookup.asp?Y11x72=Y_NVecbeg_VQ | 333,075 | `f92b5c2b90620432e020ee8a700c825acdf6ee8d306a8e815e79b13a80664ab7` | 2026-12-21 03:40:20 PST (11:40:20 UTC) | 6,923 × 2 |
| `L_CANCELLATION.csv` | lookup table for `CancellationCode` | https://www.transtats.bts.gov/Download_Lookup.asp?Y11x72=Y_PNaPRYYNgVba | 91 | `2082aaa24741903c542ba4d16e51f61030ad43538f251c611795b27f475ae871` | 2026-12-21 03:40:21 PST (11:40:21 UTC) | 4 × 2 |
| `L_WEEKDAYS.csv` | lookup table for `DayOfWeek` | https://www.transtats.bts.gov/Download_Lookup.asp?Y11x72=Y_jRRXQNlf | 139 | `5cf881d99f413939b65470cedfb2ba0c96440ee0ea18be95ce32cd9ba0d3fbf3` | 2026-12-21 03:40:21 PST (11:40:21 UTC) | 8 × 2 |
| `L_AIRLINE_ID.csv` | lookup table for `DOT_ID_Reporting_Airline` | https://www.transtats.bts.gov/Download_Lookup.asp?Y11x72=Y_NVeYVaR_VQ | 66,859 | `a031f9887467c3f0f78ac0b4c09f51d3a4c8068934fa98bbf7a1a7dfbf0687c3` | 2026-12-21 10:12:36 PST (18:12:36 UTC) | 1,781 × 2 |
| `L_UNIQUE_CARRIERS.csv` | lookup table for `Reporting_Airline` | https://www.transtats.bts.gov/Download_Lookup.asp?Y11x72=Y_haVdhR_PNeeVRef | 54,325 | `df81c49b813e1483430b86ab4e3ed81de6893164b6272987b759ac7c5147c8cb` | 2026-12-21 10:13:48 PST (18:13:48 UTC) | 1,781 × 2 |

<!-- END ontime -->

### Course fields

Written by hand from the pages below, all read on 21 December 2026 except [L] and [N], read on 22 December 2026. Quotes are copied from the pages' text. Where no page read answers an entry, the entry says what was checked.

- [A] Field list (landing page): https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr (copy: `data/raw/BTS_ontime_field_list_DL_SelectFields_FGJ.html`)
- [B] Table profile: https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr&V0s1_b0yB=D
- [C] Database profile: https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD&DB_URL=
- [D] TranStats Data Release History: https://www.transtats.bts.gov/releaseinfo.asp
- [E] `readme.html`, inside each monthly zip
- [F] Flight Delays at a Glance, monthly: https://www.transtats.bts.gov/HomeDrillChart_Month.asp, with Filter Year = 2024 and then 2025, All Airports, All Carriers, Operation = Arrivals
- [L] National Transportation Library, U.S. Department of Transportation (DOT), "What is the copyright on Department of Transportation (DOT) publications?": https://transportation.libanswers.com/faq/156950 (last updated 21 October 2025)
- [N] 14 CFR 234, "Airline Service Quality Performance Reports", the DOT rule for on-time reporting, 2025 edition: https://www.govinfo.gov/content/pkg/CFR-2025-title14-vol4/xml/CFR-2025-title14-vol4-part234.xml (read on 22 December 2026)

**Source and publisher.** The table "Reporting Carrier On-Time Performance (1987-present)", in the database "Airline On-Time Performance Data" on TranStats. Published by the Bureau of Transportation Statistics (BTS), U.S. Department of Transportation; the data come from BTS's Office of Airline Information.
- "Reporting Carrier On-Time Performance (1987-present)" ([B]); "Data Profile: Airline On-Time Performance Data" ([C]); "Data Provider Agency OST_R/BTS" ([C]); "Data Provider Office Office of Airline Information" ([C]); page footer "U.S. DEPARTMENT OF TRANSPORTATION Bureau of Transportation Statistics" ([C]).

**Address and date.** The landing page, the address of each monthly zip, and the date and time each file was saved are in "Download facts" above. The analyst's CSVs: 19 December 2026, as the analyst states.

**Version.** The TranStats release current on 21 December 2026: the latest month available is October 2026, and the release history lists no update to 2024 or 2025 months among this table's recent releases. Each zip's own date, as BTS's server reports it (the `Last-Modified` header sent with the file, not text on a page), is in the first table above: 14 March 2025 for December 2024, to 20 March 2026 for December 2025.
- "Latest Available Data: October 2026" ([A]); "Latest Available Data October, 2026" ([B]); "Updated: 12/21/2026" ([D]); "Reporting Carrier On-Time Performance (1987-present) 10/2026 View reporting carriers 12/15/2026: 10/2026 added 11/19/2026: 9/2026 added" ([D]).

**License and citation.**
- **Terms of use:** "There are no copyright restrictions or charges for use of DOT publications." ([L]) None of [A]–[F] states terms of use. Every page's footer links to the DOT "Web Policies and Notices" page, https://www.transportation.gov/web-policies, which refused automated access (HTTP 403) on 21 December 2026.
- **Citation the publisher asks for:** "Please properly cite any use of DOT publications." ([L]) It gives no form for the citation. None of [A]–[F] gives or asks for a citation. BTS's main site, https://www.bts.gov/, refused automated access (HTTP 403).
- **Suggested citation.** This is built only from the names, addresses and dates on [A]–[C]. It is not in a form the publisher has been seen to ask for:
  Bureau of Transportation Statistics, U.S. Department of Transportation. *Reporting Carrier On-Time Performance (1987-present)* [data set]. Airline On-Time Performance Data, TranStats. Monthly files, December 2024 to December 2025. https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FGJ&QO_fu146_anzr=b0-gvzr. Downloaded 19 and 21 December 2026.

**How obtained.** The 13 zips were downloaded by `scripts/01_download.py`. The analyst downloaded the 14 CSVs earlier. For all 13 months, the CSV inside BTS's zip is byte-for-byte the same as the analyst's CSV, with identical SHA-256 checksums (table above).

**File facts.** Names, sizes, checksums, rows and columns are in "Download facts" above. Every month's row count equals the count BTS publishes in the "Flight Operations" column of [F]: 590,581 for December 2024; 539,747 for January 2025 through 582,304 for December 2025; and the row "2025 (Annual)" ([F]) reads 7,001,619.

**What it covers.**
- **One row:** one flight. "Use Download for individual flight data." ([B]) No page says which fields identify a flight. The project's own test found 0 duplicates on date + carrier + flight number + origin + destination (proposal, section 3.8).
- **Period:** December 2024 to December 2025 in the 13 zips; the analyst's CSVs add January 2026. "The time period is indicated in the name of the compressed file; for example, XXX_XXXXX_2001_1 contains data of the first month of the year 2001." ([E])
- **Place:** non-stop domestic flights. "on-time arrival and departure data for non-stop domestic flights by month and year, by carrier and by origin and destination airport." ([B])
- **Population:** the larger certificated U.S. carriers, for the flights they operate. "Reporting carriers are required to (or voluntarily) report on-time data for flights they operate" ([B]); "Coverage US certified air carriers that account for at least half of one percent of domestic scheduled passenger revenues." ([C])
- **How the publisher collected it:** carriers report, and BTS's Office of Airline Information collects the reports. "This database contains scheduled and actual departure and arrival times reported by certified U.S. air carriers that account for at least half of one percent of domestic scheduled passenger revenues." ([C]) "The data is collected by the Office of Airline Information, Bureau of Transportation Statistics (BTS)." ([C])

**Known limits.**
- **Smaller carriers are missing:** only carriers with at least half of one percent of domestic scheduled passenger revenue report. "certified U.S. air carriers that account for at least half of one percent of domestic scheduled passenger revenues." ([C])
- **Change in definition:** "In 2018 the percent changed from one percent to half of one percent." ([C]) This change predates the files used.
- **International flights are absent:** "non-stop domestic flights" ([B]).
- **Charter flights:** [A]–[F] were checked, and BTS does not state on them whether charter flights are included. The only mention is in the glossary on [B] and [C], which says certificated carriers may run them: "Nonscheduled or charter operations may also be conducted by these carriers." ([B]) The reporting rule covers scheduled flights: "Reportable flight for air transportation taking place on or after January 1, 2018 means any domestic nonstop scheduled passenger flight, including a mechanically delayed flight, held out to the public under the reporting carrier's code, to or from any U.S. large, medium, small, or non-hub airport as defined in 49 U.S.C. 47102." ([N], section 234.2, read on 22 December 2026) This is the reporting rule, not a BTS statement about this dataset.
- **The date format differs from the dictionary:** both [A] and [E] say "Flight Date (yyyymmdd)" ([E]), but the files store dates as YYYY-MM-DD (prompt 2 check).
- **One extra, empty column:** each file has 110 columns, the 109 documented fields plus one unnamed, empty column, because every line ends with a comma (prompt 2 check; tables above).
- **January 2026 is present in `data/raw` but unused.** The study covers the hours of 2025, and prompt 4 found that no flight dated January 2026 is scheduled to land in 2025. The file is kept unchanged.


## 2. Passenger data: T-100 Domestic Segment (U.S. Carriers)

<!-- BEGIN t100: written by scripts/01_download.py; edit the script, not this block -->

### Download facts

Record last updated by `scripts/01_download.py`: started 2026-12-21 23:27:59 PST (07:27:59 UTC), finished 2026-12-21 23:28:55 PST (07:28:55 UTC).

- **Landing page and field list:** https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45
- **How obtained:** by hand, through the form on the landing page; BTS builds the file on request. The analyst's steps, on 21 December 2026: Geography = All, Year = 2025, Period = All Months; fields Passengers, DepPerformed, DepScheduled, Seats, AirlineID, UniqueCarrier, OriginAirportID, Origin, DestAirportID, Dest, Year, Month, Class; then download. BTS named the file `T_T100D_SEGMENT_US_CARRIER_ONLY_20261221_042945.zip`.
- **In a new copy of the project:** the script fills in the same form with the same choices. BTS puts the date and time in the zip's name, so any zip named `T_T100D_SEGMENT_US_CARRIER_ONLY*.zip` is accepted, but only if its data file has 455,832 rows and the checksum recorded below. BTS sometimes sends an incomplete file. If the script stops, it prints the steps by hand; they are in the README too.
- **How the files are checked:** each run compares every data file with the SHA-256 checksum recorded here and stops if one differs. A normal run never changes a recorded checksum; that needs the option `--replace-checksum`. The field-list page `BTS_T100_field_list_DL_SelectFields_FIM.html` changes with every download (BTS writes new session codes into it), so it is not compared as a whole. The checksum below is that of the analyst's copy.

| File | Bytes | SHA-256 |
|---|---:|---|
| `T_T100D_SEGMENT_US_CARRIER_ONLY_20261221_042945.zip` | 3,974,320 | `1ba8cd2ba47cca69bfbafdb540fcaf9bba68227e368d673e2787681740f936e9` |

| File inside the zip | Bytes | SHA-256 | Rows × columns |
|---|---:|---|---|
| T_T100D_SEGMENT_US_CARRIER_ONLY.csv | 29,261,414 | 15b454d5280239bd3327f72cde3f5482a021baf14cc972cd048bb487bb0efe7e | 455,832 × 13 |

#### Data dictionary copies

| File | What it is | Address | Bytes | SHA-256 | Saved | Rows × columns |
|---|---|---|---:|---|---|---|
| `BTS_T100_field_list_DL_SelectFields_FIM.html` | field list | https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45 | 148,294 | `46dde8daf2fa85ced430db463d24fe0de39ab418ae59489a970e53990b07cbd0` | 2026-12-21 03:40:19 PST (11:40:19 UTC) | – |
| `L_SERVICE_CLASS.csv` | lookup table for `Class` | https://www.transtats.bts.gov/Download_Lookup.asp?Y11x72=Y_fReiVPR_PYNff | 744 | `4408e0f43144d0aa490d0e00f5b8e95b45551c87de4a34aee6b2c7dd69b411ff` | 2026-12-21 03:40:22 PST (11:40:22 UTC) | 14 × 2 |

Four lookups saved under section 1 also decode T-100 columns, because the T-100 field list links them to the same tables. Column names are as in the T-100 file, with the field list's names in brackets: `L_AIRPORT.csv` decodes `ORIGIN` and `DEST` (Origin, Dest); `L_AIRPORT_ID.csv` decodes `ORIGIN_AIRPORT_ID` and `DEST_AIRPORT_ID` (OriginAirportID, DestAirportID); `L_AIRLINE_ID.csv` decodes `AIRLINE_ID` (AirlineID); `L_UNIQUE_CARRIERS.csv` decodes `UNIQUE_CARRIER` (UniqueCarrier).

<!-- END t100 -->

### Course fields

Written by hand from the pages below, all read on 21 December 2026 except [L] and [M], read on 22 December 2026. Quotes are copied from the pages' text. Where no page read answers an entry, the entry says what was checked.

- [G] Field list (landing page): https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45 (copy: `data/raw/BTS_T100_field_list_DL_SelectFields_FIM.html`)
- [H] Table profile: https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45&V0s1_b0yB=D
- [I] Database profile: https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EED&Yv0x=D
- [D] TranStats Data Release History: https://www.transtats.bts.gov/releaseinfo.asp
- [J] Service-class lookup table: https://www.transtats.bts.gov/Download_Lookup.asp?Y11x72=Y_fReiVPR_PYNff (copy: `data/raw/L_SERVICE_CLASS.csv`)
- [L] National Transportation Library, U.S. Department of Transportation (DOT), "What is the copyright on Department of Transportation (DOT) publications?": https://transportation.libanswers.com/faq/156950 (last updated 21 October 2025)
- [M] 14 CFR 241, the reporting rule that [I] points to, 2025 edition: https://www.govinfo.gov/content/pkg/CFR-2025-title14-vol4/xml/CFR-2025-title14-vol4-part241.xml

**Source and publisher.** The table "T-100 Domestic Segment (U.S. Carriers)", in the database "Air Carrier Statistics (Form 41 Traffic)- U.S. Carriers", also called the T-100 data bank, on TranStats. Published by BTS, U.S. Department of Transportation; the data come from BTS's Office of Airline Information.
- "T-100 Domestic Segment (U.S. Carriers)" ([H]); "Data Profile: Air Carrier Statistics (Form 41 Traffic)- U.S. Carriers" ([I]); "The Air Carrier Statistics database, also known as the T-100 data bank, contains domestic and international airline market and segment data." ([I]); "Data Provider Office Office of Airline Information" ([I]).

**Address and date.** Landing page [G]. The analyst downloaded the file through the page's form on 21 December 2026; BTS stamped its name with `20261221_042945`. Details are in "Download facts" above.

**Version.** The release current on 21 December 2026: the latest month available is September 2026. The release history shows a release on 12 November 2026 that added August 2026 and updated October 2025 to July 2026. The file was downloaded on 21 December 2026, after that release, so it holds the updated figures for October to December 2025.
- "Latest Available Data: September 2026" ([G]); "Latest Available Data September, 2026" ([H]); "T-100 Domestic Segment (U.S. Carriers) 9/2026 View reporting carriers 12/10/2026: 9/2026 added 11/12/2026: 8/2026 added 10/2025 - 7/2026 updated" ([D]).

**License and citation.**
- **Terms of use:** as for the on-time data: "There are no copyright restrictions or charges for use of DOT publications." ([L]) None of [G]–[J] or [D] states terms of use, and the DOT "Web Policies and Notices" page their footers link to refused automated access (HTTP 403).
- **Citation the publisher asks for:** "Please properly cite any use of DOT publications." ([L]) It gives no form for the citation. None of [G]–[J] or [D] gives or asks for a citation.
- **Suggested citation.** This is built only from the names, addresses and dates on [G]–[I]. It is not in a form the publisher has been seen to ask for:
  Bureau of Transportation Statistics, U.S. Department of Transportation. *T-100 Domestic Segment (U.S. Carriers)* [data set]. Air Carrier Statistics (Form 41 Traffic) – U.S. Carriers, TranStats. Year 2025, all months. https://www.transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=FIM&QO_fu146_anzr=Nv4%20Pn44vr45. Downloaded 21 December 2026.

**How obtained.** By hand, with the analyst's steps listed in "Download facts" above. The script measures the file and never changes it.

**File facts.** These are in "Download facts" above: 455,832 rows × 13 columns, covering the 12 months of 2025. Rows by service class: F 358,904; G 33,488; L 53,905; P 9,535.

**What it covers.**
- **One row:** the reporting rule says how carriers add up each month's flights: "The nonstop segment information that must be summarized by equipment type, within class of service, within pair-of-points, without regard to individual flight numbers." ([M], section 19-2(d)) [H] lists what the data are broken down by: "This table contains domestic non-stop segment data reported by U.S. air carriers, including carrier, origin, destination, aircraft type and service class" ([H]). The project's check found that up to 9 rows share the same carrier, origin, destination, month and class among the 13 downloaded fields; aircraft type was not downloaded (proposal, section 2).
- **Period:** 2025, all months: the analyst's form choices, and the `YEAR` and `MONTH` columns.
- **Place:** "when both origin and destination airports are located within the boundaries of the United States and its territories." ([H])
- **Population:** "Certificated U.S. air carriers report monthly air carrier traffic information using Form T-100." ([I]) Under "Coverage": "Large certified carriers hold Certificates of Public Convenience and Necessity issued by the U.S. Department of Transportation authorizing the performance of air transportation with annual operating revenues of $20 million or more." ([I])
- **How the publisher collected it:** "The data is collected by the Office of Airline Information, Bureau of Transportation Statistics." ([I]) "For reporting requirements, please see 14 CFR 241." ([I])

**Known limits.**
- **BTS revised the data from October 2025 onward in its November 2026 release:** "11/12/2026: 8/2026 added 10/2025 - 7/2026 updated" ([D]). This file postdates that release (see Version). A copy downloaded before 12 November 2026 would hold the earlier figures for October to December 2025.
- **International flights are absent:** "when both origin and destination airports are located within the boundaries of the United States and its territories." ([H])
- **Non-scheduled flights are NOT absent from this file.** It holds 53,905 rows of class L, `"L","Non-Scheduled Civilian Passenger/ Cargo Service L"` ([J]), carrying 3,311,351 passengers, as well as cargo classes G and P. The project uses class F only, `"F","Scheduled Passenger/ Cargo Service F"` ([J]) (prompt 6). No page read uses the word "charter" for these classes.
- **Monthly totals, not single flights:** carriers "report monthly air carrier traffic information" ([I]). So the project's passengers per flight is a route-month average (proposal, section 4).
- **Which carriers are missing:** the reporting rule covers "Each large certificated U.S. air carrier" ([M], section 19-1(a)), and the "Coverage" sentence describes large certified carriers with $20 million or more in annual operating revenue. [G]–[J] and [M] were checked, and they do not state whether smaller carriers appear in this table.
- **Rows are not unique in the 13 downloaded fields,** because aircraft type was not downloaded (proposal, section 2).


## 3. Holidays: U.S. federal holidays, 2025

<!-- BEGIN holidays: written by scripts/01_download.py; edit the script, not this block -->

### Download facts

Record last updated by `scripts/01_download.py`: started 2026-12-21 23:27:59 PST (07:27:59 UTC), finished 2026-12-21 23:28:55 PST (07:28:55 UTC).

- **Page:** https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/
- **Calendar file linked from the page:** https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/holidays.ics
- **How obtained:** downloaded by the script.
- **How the files are checked:** each run compares every data file with the SHA-256 checksum recorded here and stops if one differs. A normal run never changes a recorded checksum; that needs the option `--replace-checksum`. The calendar file `OPM_federal_holidays.ics` changes with every download (OPM writes new time stamps and codes into it), so it is not compared as a whole. The script checks its 2025 holiday dates against the 11 dates in the table below instead. The checksum below is that of the analyst's copy.

| File | Bytes | SHA-256 | Saved | This run |
|---|---:|---|---|---|
| `OPM_federal_holidays.html` | 152,457 | `d1b08173e028983252e3cb0c09154b1236767448606b99cb62da01e987ec01b0` | 2026-12-21 03:40:22 PST (11:40:22 UTC) | already present; not downloaded again |
| `OPM_federal_holidays.ics` | 44,322 | `b403b626eb8a8d5d9a3df9325442d0f94e1e139b2dfd6d90b81721d7dd9dd28a` | 2026-12-21 03:40:22 PST (11:40:22 UTC) | already present; not downloaded again |

#### The 2025 holiday table on the page

| Date | Holiday, as OPM names it | In the calendar file |
|---|---|---|
| 2025-01-01 (Wednesday) | New Year’s Day | yes |
| 2025-01-20 (Monday) | Birthday of Martin Luther King, Jr. | yes |
| 2025-01-20 (Monday) | Inauguration Day * | yes |
| 2025-02-17 (Monday) | Washington’s Birthday ** | yes |
| 2025-05-26 (Monday) | Memorial Day | yes |
| 2025-06-19 (Thursday) | Juneteenth National Independence Day | yes |
| 2025-07-04 (Friday) | Independence Day | yes |
| 2025-09-01 (Monday) | Labor Day | yes |
| 2025-10-13 (Monday) | Columbus Day | yes |
| 2025-11-11 (Tuesday) | Veterans Day | yes |
| 2025-11-27 (Thursday) | Thanksgiving Day | yes |
| 2025-12-25 (Thursday) | Christmas Day | yes |

12 rows on 11 distinct dates. Inauguration Day (marked *) shares 20 January with the Birthday of Martin Luther King, Jr.; the page's note says it applies to Federal employees in the Washington, DC, area.
The calendar file lists 12 events dated 2025.

<!-- END holidays -->

### Course fields

Written by hand from the page below, read on 21 December 2026. Quotes are copied from the page's text. Where the page does not answer an entry, the entry says what was checked.

- [K] Federal Holidays: https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/ (copies: `data/raw/OPM_federal_holidays.html` and `data/raw/OPM_federal_holidays.ics`)

**Source and publisher.** The page "Federal Holidays", 2025 tab, published by the U.S. Office of Personnel Management (OPM). Its header reads "U.S. Office of Personnel Management" ([K]), and its table is captioned "2025 Holiday Schedule" ([K]).

**Address and date.** The page and its calendar file were downloaded by the script; addresses and times are in "Download facts" above. The calendar file is the page's own download: "Download iCalendar (.ICS) file for displayed years" ([K]).

**Version.** The page was checked, and OPM does not state a release, "last updated" or review date on it. The 2025 tab is one of 20 years shown, 2011 to 2030.

**License and citation.**
- **Terms of use:** the page was checked, footer included, and OPM does not state terms of use on it.
- **Citation the publisher asks for:** the page was checked, and OPM does not state one on it.
- **Suggested citation.** This is built only from the page's title, caption and address. It is not in a form the publisher has been seen to ask for:
  U.S. Office of Personnel Management. "Federal Holidays: 2025 Holiday Schedule." https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/. Accessed 21 December 2026.

**How obtained.** Downloaded by `scripts/01_download.py`: the page, and the calendar file it links to.

**File facts.** These are in "Download facts" above: 2 files. The 2025 table has 12 rows on 11 distinct dates, with 2 columns, "Date" and "Holiday". All 12 dates also appear in the calendar file.

**What it covers.**
- **One row:** one holiday on one date.
- **Period:** 2025.
- **Place and population:** Federal employees. "Federal law (5 U.S.C. 6103) establishes the public holidays listed in these pages for Federal employees." ([K])
- **How the publisher compiled it:** from the law, as quoted above.

**Known limits.**
- **The list is for Federal employees,** not for travellers or other employers. The page notes only that other institutions may name the days differently: "Though other institutions such as state and local governments and private businesses may use other names, it is our policy to always refer to holidays by the names designated in the law." ([K])
- **Inauguration Day is a local holiday:** "Federal employees in the Washington, DC, area are entitled to a holiday on the day a President is inaugurated on January 20th for each fourth year after 1965." ([K]) In 2025 it falls on the same date as the Birthday of Martin Luther King, Jr.
- **Observed days can differ from the dates listed:** "when a holiday falls on a nonworkday -- Saturday or Sunday -- the holiday usually is observed on Monday (if the holiday falls on Sunday) or Friday (if the holiday falls on Saturday)." ([K]) None of the 12 dates in 2025 falls on a Saturday or Sunday (table above).

