# EDA Plan

**Descriptive problem statement** ([proposal.md](proposal.md), section 1):

> A transportation dispatcher staffing limo and taxi drivers at Harry Reid each hour needs to know, for every hour of 2025, how many more or fewer estimated domestic passengers landed than the timetable implied, by time of day, weekday and month, so driver counts match real arrivals.

**Data:** `data/processed/las_hourly_2025.csv`, 8,760 hours and 14 variables ([codebook.md](codebook.md)).
- **Outcome:** `pax_gap`.
- **Yes/no target:** `any_cxl_div`.
- **Not drivers:** `landed_flights` and `est_landed_pax`, which are known only after the hour.

Every summary will give the number of hours behind it. Nothing in this plan has been run yet. The last two columns are for the analyst.

| Sub-question | Variables involved | Summary or comparison that would answer it | Chart form that would show it | What I expect | What I found |
|---|---|---|---|---|---|
| **Q1.** How big is the hourly passenger gap, and how is it spread over the year's 8,760 hours? How often do fewer passengers land than the timetable implied, and how often more? | pax_gap | Count, mean, median, standard deviation, minimum, maximum, and the 10th and 90th percentiles; the number and share of hours with a gap below 0, exactly 0 and above 0 | Histogram of pax_gap, with the median and the 10th and 90th percentiles marked |  |  |
| **Q2.** How does the gap move through 2025, day by day? | pax_gap, hour_start (date) | The gap summed over each date's 24 hours (365 dates), with a 7-day rolling mean; the 10 dates with the largest shortfall and the 10 with the largest surplus | Line chart of the daily total across the 365 dates, with the 7-day rolling mean drawn over it |  |  |
| **Q3.** How does the gap vary by time of day? | pax_gap, hour_of_day | For each of the 24 hours of the day (365 hours each): mean, median, and 10th and 90th percentiles of the gap, and the share of hours below 0 | Box plots of pax_gap for the 24 hours of the day, in clock order |  |  |
| **Q4.** How does the gap vary by weekday and by month? | pax_gap, day_of_week, month | The Q3 summaries for each of the 7 weekdays (1,248 hours each; 1,272 for Wednesday) and each of the 12 months (672 to 744 hours each) | Box plots by weekday (Monday to Sunday) and by month (January to December), side by side |  |  |
| **Q5.** Across the 168 hours of the week, what is the typical gap in each hour, and what is the bad-night gap at each end? | pax_gap, day_of_week, hour_of_day | For each weekday-and-hour cell (52 hours each; 53 on Wednesdays): the median (typical), the 10th percentile (bad nights with a shortfall) and the 90th percentile (bad nights with a surplus) | Three heat maps, 7 weekdays by 24 hours, colored by the median, the 10th and the 90th percentile on one shared scale |  |  |
| **Q6.** How often does an hour have a cancelled or diverted flight, overall and by time of day, weekday and month? | any_cxl_div, hour_of_day, day_of_week, month | The number and share of hours with any_cxl_div = 1, across all 8,760 hours and within each hour of the day, each weekday and each month | Bar charts of the share by hour of day, by weekday and by month, with the all-hours share as a reference line |  |  |
| **Q7.** How do the gap and the cancellation share change with the passengers the timetable implied? | pax_gap, any_cxl_div, est_sched_pax | Pearson correlation of pax_gap with est_sched_pax. The median gap, its 10th and 90th percentiles, and the any_cxl_div share within bands of est_sched_pax: hours with 0 as one band, the rest split into 10 bands with equal numbers of hours | Scatter plot of pax_gap against est_sched_pax (8,760 points, see-through), with the band medians as a line; a second panel showing the any_cxl_div share by band |  |  |
| **Q8.** How do the gap and the cancellation share change with the number of flights overdue at the decision time? | pax_gap, any_cxl_div, overdue_at_decision | Pearson correlation of pax_gap with overdue_at_decision. The median gap, its 10th and 90th percentiles, and the any_cxl_div share for each overdue count, grouping the highest counts so each group holds at least 30 hours | Box plots of pax_gap by overdue count; bar chart of the any_cxl_div share by overdue count |  |  |
| **Q9.** How do the gap and the cancellation share change with projected_shift, the passengers already departed flights move into or out of the hour? | pax_gap, any_cxl_div, projected_shift | Pearson correlation of pax_gap with projected_shift. The median gap and the any_cxl_div share within bands of projected_shift: hours with exactly 0 as one band, the rest split into 10 bands with equal numbers of hours | Scatter plot of pax_gap against projected_shift, with a line where the two are equal and the band medians; bar chart of the any_cxl_div share by band |  |  |
| **Q10.** Does November's high cancellation share fall on the government-shutdown dates? These are taken as 7 to 16 November 2025, the days the FAA flight-reduction order was in force. | any_cxl_div, hour_start (date), month; the shutdown dates (from the FAA sources named here, not in `data/raw`) | The number and share of hours with any_cxl_div = 1 on the 10 shutdown dates (240 hours), compared with the other 20 days of November (480 hours), and the share on each of the 30 November dates. Source for the dates: FAA, "Emergency Order Establishing Operating Limitations on the Use of Navigable Airspace", in force from 7 November 2025 (Federal Register, 90 FR 50884, FR Doc. 2025-19850); and its termination notice, FAA, "Cancellation of Emergency Order Establishing Operating Limitations on the Use of Navigable Airspace", issued 16 November 2025 and effective 6 a.m. EST on 17 November 2025 (FR Doc. 2025-20308) | Daily bar chart of the share across the 30 November dates, with 7 to 16 November shaded |  |  |
| **Q11.** Do the answers change when the 1,508 hours with nothing scheduled are left out? | scheduled_flights, pax_gap, any_cxl_div, and the variables of Q1 and Q3 to Q9 | Repeat the Q1 and Q3 to Q9 summaries on the 7,252 hours with at least one scheduled flight, and set them beside the all-hours results. In the 1,508 empty hours, est_sched_pax is 0 and any_cxl_div is 0 by definition | Paired dot plots, all hours against hours with flights, for each main summary (for example the median gap by hour of day) |  |  |
| **Q12.** Do the 11 federal holidays differ from other days? | pax_gap, any_cxl_div, holiday | Overall, for the 264 holiday hours against the 8,496 other hours: the median gap, its 10th and 90th percentiles, and the any_cxl_div share | Box plots of the gap for holidays and other days, side by side |  |  |

## Trace to the problem statement

| Sub-question | Words in the statement it serves |
|---|---|
| Q1 | "how many more or fewer estimated domestic passengers landed than the timetable implied" |
| Q2 | "for every hour of 2025" |
| Q3 | "by time of day" |
| Q4 | "weekday and month" |
| Q5 | "each hour"; "by time of day, weekday"; "so driver counts match real arrivals" (staffing must cover the bad nights, not only the typical one) |
| Q6 | "fewer … landed than the timetable implied" (a cancelled or diverted flight is a timetable arrival that does not land as planned); "by time of day, weekday and month" |
| Q7 | "than the timetable implied" (est_sched_pax is the timetable's passengers) |
| Q8 | "real arrivals" against "the timetable" (an overdue flight is a timetable arrival running late) |
| Q9 | "so driver counts match real arrivals" (projected_shift moves passengers from the timetable hour to the hour they are expected) |
| Q10 | "month"; "fewer … landed than the timetable implied" |
| Q11 | "for every hour of 2025" (the statement covers every hour, including those with nothing scheduled) |
| Q12 | "weekday" (a holiday may not behave like its weekday); "for every hour of 2025" |

## Kinds of question covered

- **One variable:** Q1 (pax_gap); Q6 (the all-hours share of any_cxl_div).
- **Two variables:**
  - **Numeric by numeric:** Q7 (pax_gap by est_sched_pax), Q8 (pax_gap by overdue_at_decision) and Q9 (pax_gap by projected_shift).
  - **Numeric by category:** Q3 (pax_gap by hour of day), Q4 (by weekday and by month) and Q12 (by holiday).
  - **Category by category:** Q6 (any_cxl_div by hour of day, weekday and month), Q10 (any_cxl_div by shutdown date) and Q12 (any_cxl_div by holiday).
- **Three variables:** Q5 (pax_gap by weekday and hour of day) and Q12 (pax_gap by holiday and hour of day).
- **Time:** Q2 (the gap through the year, day by day) and Q10 (October to December, date by date).

## Before running

- **Q10** needs the shutdown dates from a cited source; they are not in `data/raw`. The analyst should also decide which dates count: the whole shutdown, or only the days of any flight cuts ordered during it.
- **Small groups:**
  - Q5's percentiles rest on 52 or 53 hours per cell.
  - Q12's hour-of-day lines rest on 11 hours per point.
