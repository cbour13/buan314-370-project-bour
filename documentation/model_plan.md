# Model Plan

The analyst's choices of predictors and expected directions, word for word, saved on 21 December 2026 before any model was fitted.

## My choices

- Model 1, target pax_gap (estimated passengers per hour): projected_shift, scheduled_flights, overdue_at_decision and hour_of_day.
- Model 2, target any_cxl_div: overdue_at_decision, scheduled_flights and hour_of_day.

## My expected directions, all taken from my exploration results

1. projected_shift raises the gap, by about 50 to 70 passengers per 100 projected;
2. scheduled_flights lowers the gap;
3. overdue_at_decision lowers the gap, by less than a planeload per flight;
4. for the gap, midnight and 6 a.m. are higher and 9 a.m., 11 a.m., 2 p.m. and 11 p.m. are lower;
5. scheduled_flights raises the chance of a cancellation or diversion;
6. overdue_at_decision raises it;
7. for cancellations, 8 to 10 p.m. are highest and 1 to 4 a.m. lowest.

## To disclose

"keep overdue_at_decision for any_cxl_div and I will disclose that part of its strength comes from flights already cancelled or about to be"
