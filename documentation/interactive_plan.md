# Interactive Page Plan

A plan for `docs/index.html`, the interactive version of the report.

**Status, 22 December 2026:** built. The page has its text, its data, all nine figures and the explorer.

**Reader:** a transportation dispatcher staffing limo and taxi drivers at Harry Reid each hour.

**What the page holds:** the nine figures of the static report, redrawn in the page's own CSS and JavaScript, and one explorer. **The three interactive views that count are Q5, Q9 and the explorer.** The correlation heat map also has hover text, as a convenience, and is not counted. Q3, Q8, Q10 and the three model figures are static. Each figure opens looking like its LaTeX version, with the same title, colors, labels and source note.

## One row per view

"Rows" counts what the page has to hold for that view. The data are built from `data/processed/las_hourly_2025.csv` by `scripts/08_page_data.py`, with the functions behind the tables and figures. The tables named here, in `output/tables/`, hold the same numbers; the script compares the two and stops if one differs. Figure numbers are those of the report.

| View | Sub-question | In the page | What the reader can do | What changes on screen | Data it needs |
|---|---|---|---|---|---|
| **Correlation heat map**, Figure 6 (`correlation_heatmap`) | Q7, Q8 and Q9: the correlation in each, shown together for 10 variables | Hover only: a convenience, not counted as interactive | Hover, tap or arrow to a cell | The cell is outlined, and a line under the chart names both variables in plain words and gives the value: "Passenger gap and Projected passenger shift: correlation 0.44, 8,760 hours" | `correlation_matrix.csv`, all 10 rows and the 10 value columns: 100 values |
| **Q3, gap by hour of day**, Figure 1 (`q03_gap_by_hour_of_day`) | Q3 | Static | Read it | Nothing | `q03_by_hour_of_day.csv`, all 24 rows: hour, hours, mean |
| **Q5, the 168-hour week**, Figure 2 (`q05_week_168`) | Q5 | Interactive | Hover, tap or arrow to a slot | The slot is outlined in both panels, and a line under them gives both values and the hours behind them: "Sunday, 9 p.m. Typical (median): 665 fewer passengers than scheduled. Bad (10th percentile): 1,452 fewer. 52 hours." | `q05_week_168.csv`, all 168 rows: day, hour, hours, median, 10th percentile |
| **Q8, cancellation share by overdue flights**, Figure 3 (`q08_cxl_by_overdue`) | Q8 | Static | Read it | Nothing | `q08_by_overdue.csv`, all 9 rows: group, hours, share with a cancellation or diversion |
| **Q9, projected shift against the gap**, Figure 4 (`q09_gap_by_shift`) | Q9 | Interactive | Switch the hours with a cancellation or diversion on or off. Choose "Whole plot" or "Dense middle" | **Switch, off:** the violet points disappear, and the solid line is redrawn from the hours still showing, labelled "hours without a cancellation or diversion". The report's line stays as a fainter line, labelled "what typically happened, all hours". The note counts the hours showing, and a line under the chart reads: "Without cancellation hours, the gap still falls below the projection in all 10 bands; the two largest surges arrive at 59% and 74%." **Switch, on:** back to the report's version, without that line. **Zoom:** the axes redraw to −500 to 800 across and −1,000 to 1,000 up, about twice as large each way. The lines stay in both views | All 8,760 hours: projected shift, passenger gap, and whether there was a cancellation or diversion, not rounded (see "Fitting Q9 into the page"). `q09_by_shift_band.csv`, bands 1 to 10, for the report's line. `q09_by_shift_band_without_cxl.csv`, bands 1 to 10, for the redrawn line and the two percentages in the line under the chart |
| **Q10, November by date**, Figure 5 (`q10_nov_daily`) | Q10 | Static | Read it | Nothing | `q10_nov_daily.csv`, all 30 rows: date, flight-cut day, share. `q06_cxl_overall.csv`, 1 row, for the 2025 average line |
| **Model 1, predicted against actual**, Figure 7 (`model1_predicted_vs_actual`) | None: Model 1 | Static | Read it | Nothing | All 8,760 hours: actual gap and predicted gap, not rounded. The two root mean squared errors in the note, as in `model1_fit.csv` |
| **Model 1, errors**, Figure 8 (`model1_errors_vs_predicted`) | None: Model 1 | Static | Read it | Nothing | The same 8,760 pairs as Figure 7, stored once: the error is actual minus predicted. For the note, the 47 hours predicted above 1,000 and their average error |
| **Model 2, predicted probability**, Figure 9 (`model2_predicted_probability`) | None: Model 2 | Static | Read it | Nothing | The hours in each step of 0.05 in probability, 31 steps in two groups, with and without a cancellation or diversion. For the ticks, the probability of all 8,760 hours: 2,440 rows, because hours with the same probability and outcome are stored once, with their number. The two averages in the note, as in `model2_fit.csv` |
| **Explorer: your day, your months** (page only) | Q3, Q4, Q5 and Q6 combined: the gap and cancellations by hour of day, for a chosen weekday and months | Interactive | Choose a day of the week and a range of months | The 24 bars, the line giving the hours per bar, and the summary table all redraw | New summary of all 8,760 hours: 2,016 rows, one per month, weekday and hour of day (see "The explorer") |

## The explorer

**The two controls**

| Control | What it is | Starting value |
|---|---|---|
| Day of the week | Seven buttons, Monday to Sunday; one is always chosen | Sunday |
| Range of months | Two lists, "From" and "To", January to December. If "From" is set later than "To", "To" moves to the same month | January to December |

**The chart:** 24 bars, one per hour of the day, showing the mean gap for the selection in the Q3 colors. The scale stays at −1,250 to 1,250 and widens only when a bar needs more room, so that selections can be compared by eye.

**The summary table that updates**, with its values at the starting selection:

| Row | Sunday, January to December |
|---|---|
| Hours in the selection | 1,248 (52 Sundays, 52 hours behind each bar) |
| Hours short of schedule | 580 (46.5%) |
| Hours with a cancellation or diversion | 176 (14.1%) |
| Three hours of the day with the largest shortfall (mean gap) | 9 p.m.: 603 fewer; 11 a.m.: 470 fewer; 11 p.m.: 457 fewer |

**The data:** for each month, weekday and hour of day, the page holds four numbers: the hours, the sum of the gap, the hours with a gap below 0, and the hours with a cancellation or diversion. Adding rows together gives the exact mean and shares for any selection, the same as from all 8,760 hours.

**What is lost:** medians, percentiles and single hours cannot be worked out from sums. The explorer therefore shows means only, and one extreme hour can pull a bar when the selection is small.

**Mean or median:** Q5 shows medians and the explorer shows means, so the same slot can differ: Sunday at 9 p.m. is 665 short in Q5 and 603 short here. The explorer's axis and table both say "mean", and a sentence under it says why its numbers differ from Q5's.

### Selections too small to trust

At the narrowest selection, one day of the week in one month, **each bar rests on 4 or 5 hours**, and the whole selection on 4 or 5 dates.

The rule follows the project's existing cutoff, which flags any group under 30 hours. The page shows the hours per bar at all times.

| Hours behind each bar | Months chosen | Selections (of 546) | What the page does |
|---|---|---|---|
| 30 or more | 7 to 12 | 147 | Shows everything normally |
| 10 to 29 | 3 to 6 | 238 | Draws the bars paler, says "Few hours: 13 behind each bar. Treat as a hint", and marks the three hours "uncertain" |
| Under 10 | 1 or 2 | 161 | Draws the bars as outlines only, says "Too few hours to plan on: 4 behind each bar. Choose at least 3 months", and leaves the three hours blank |

The number of hours and the two shares stay visible in every case, next to the number of dates they rest on.

**Why these cutoffs:** each of the 546 selections was compared with the same weekday over the full year.

| Hours behind each bar | Typical change in a bar, in passengers | Bars that switch between short and over | Of the three largest shortfalls, how many are the same hours |
|---|---|---|---|
| 30 or more | 45 | 9% | 2.4 of 3 |
| 10 to 29 | 102 | 17% | 1.7 of 3 |
| Under 10 | 172 | 27% | 1.2 of 3 |

For scale, a typical full-year bar is 164 passengers from zero. Some of the change is real, because months differ; the comparison cannot separate that from chance.

## Fitting Q9 into the page

**Every hour is one dot at its exact place, as in the report's figure.** The page holds all 8,760 hours; the 8,690 inside the axes are drawn, and the 70 outside are counted in the note, as in the report. The dense middle covers 7,506 of the 8,760 hours (86%), and its note counts the 1,254 outside it.

- **Data:** the projected shift of every hour and whether it had a cancellation or diversion, 163 KB with the band medians. The passenger gaps are those already stored for Figures 7 and 8, in the same order. Nothing is sampled or rounded.
- **Drawing:** the dots are painted on a canvas, so the switch and the zoom redraw at once.

**The two lines:** both use the report's 10 bands. The redrawn line rests on 6,442 hours without a cancellation or diversion, 582 to 688 in each band (the other 1,205 have a projected shift of exactly 0). Its median gaps are 3 to 59 passengers higher than the report's. Where they run that close, the fainter line will be partly covered; the dense middle separates them better.

**Changed on 22 December 2026.** The first plan kept each view to about 5,000 points, so it grouped the hours into 4,747 squares of 20 by 20 passengers. That moved each hour by up to 10 passengers each way, merged hours in the same square, and did not look like the report's figure. The analyst chose exact dots instead, above the limit, because the page draws 8,760 points without trouble. A random sample of 5,000 had been rejected earlier.

## Fitting the model figures into the page

Figures 7 and 8 show all 8,760 hours, like Figure 4. That is more than the 5,000 points first planned for a view, and it causes no trouble:

- **Size:** the 8,760 pairs take 317 KB and the whole page 684 KB, about as much as one photo. Nothing is sampled and nothing is rounded.
- **Speed:** the points are not interactive, so the page can paint them in one go, as a picture it draws itself (a canvas), instead of holding 8,760 separate objects.

**If a smaller file is ever wanted:** rounding both numbers to 2 decimals, as in the tables, would bring the pairs from 317 KB to about 123 KB, and no point would move by more than 0.005 passengers. That is the analyst's choice, and would be recorded in `wrangling_log.md`.

Figure 9's bars need only counts. Its ticks need every hour's probability, but many hours share one: a probability depends only on the hour of day, the overdue flights and the scheduled flights.

## Why each view is interactive

| View | Reason for the interaction | Could a static version show it as well? |
|---|---|---|
| Correlation heat map | Hovering names both variables, so the reader need not match a column number to a row label. | **Yes. Flagged.** Every cell already prints its value, and every variable is named in the rows. Kept as a convenience. |
| Q5 | Only 4 of the 168 slots have printed values, so hovering is how the dispatcher reads the exact gap for the shift being staffed. | Not as well. Printing all 336 values would bury the pattern. |
| Q9, zoom | The middle of the plot holds 86% of the hours in under a quarter of its area, and enlarging it separates the points and the two lines. | **Yes. Flagged.** A second static panel of the middle would show the same thing, at the cost of space. |
| Q9, switch | Switching the cancellation hours off shows whether the gap still falls below the projection without them. | **Partly. Flagged.** Two side-by-side panels would come close, but would not lay one line over the other. |
| Explorer | The dispatcher staffs one weekday in one season, and there are 546 possible selections, too many to print. | No. |

The correlation heat map is not one of the three interactive views the page needs. Those are Q5, Q9 and the explorer.

## Rules for every view

- **Touch:** a tap does what hovering does. Every slot, cell and button is at least 24 pixels on its shorter side. On a phone, the two Q5 panels stack.
- **After Back:** the charts are drawn again for the settings the browser puts back in the controls.
- **Keyboard:** Tab moves between controls and charts. Inside a grid, the arrow keys move from cell to cell and Escape clears the choice. The day buttons use the arrow keys, and the month lists, Q9 switch and zoom buttons are standard page controls. The current position always has a visible outline.
- **Where hover text goes:** in a line under the chart. In Q5 and the correlation heat map that line stays at the bottom of the screen, as a strip, while the chart is in view, because the chart is often taller than the screen. The strip covers a few rows of the chart but never the slot or cell the reader has chosen: choosing one scrolls the page just enough to show it, and if the reader scrolls it under the strip, the strip steps aside. (The analyst's choice, 22 December 2026; the first plan kept the line under the chart only.)
- **Wording:** short plain labels and units only, such as "Passenger gap" and "665 fewer passengers than scheduled". No raw variable names. Hover text in Q5 says "typical" and "bad", not "night", because most slots are in the daytime.
- **One file:** the page loads nothing from the web. All its data come from `scripts/08_page_data.py`, which writes them into a marked block in the page and stops if the page would load anything from the internet.

## Check: no report figure is missing

| Figure in the report | File in `output/figures` | In the plan |
|---|---|---|
| 1 | `q03_gap_by_hour_of_day` | Yes, static |
| 2 | `q05_week_168` | Yes, interactive |
| 3 | `q08_cxl_by_overdue` | Yes, static |
| 4 | `q09_gap_by_shift` | Yes, interactive |
| 5 | `q10_nov_daily` | Yes, static |
| 6 | `correlation_heatmap_report` (and `correlation_heatmap`, the same figure at slide size) | Yes, hover only |
| 7 | `model1_predicted_vs_actual` | Yes, static |
| 8 | `model1_errors_vs_predicted` | Yes, static |
| 9 | `model2_predicted_probability` | Yes, static |

The only other image there, `palette_sample`, is a color reference and not a report figure.

## Decisions made

1. **Q9 solid line:** redrawn from the hours still showing when the cancellation hours are switched off, with the report's all-hours line kept as a fainter line.
2. **Correlation heat map:** the hover stays, as a convenience that is not counted.
3. **Q9 title (closed):** the title stays, and it describes all hours. When the cancellation hours are switched off, the line quoted in the Q9 row appears under the chart.
   - **Percentages:** the script that builds the page works them out from `q09_by_shift_band_without_cxl.csv`, as median gap divided by median shift in bands 9 and 10. They are never typed by hand. Today they are 58.9% (617 hours) and 73.7% (582 hours).
   - **"All 10 bands":** the same script checks that the median gap is below the median shift in each of the 10 bands, and stops if it is not. It holds today, by 3 to 196 passengers; the margin is 3 in bands 2 and 6.
4. **Model figures:** Figures 7, 8 and 9 are in the page as static views, with every hour kept.
5. **Q9 points:** every hour is an exact dot, as in the report, instead of the 4,747 squares planned first (22 December 2026).

No question is open.
