# Model Interpretation

The analyst's interpretation of the two models, word for word.

1. With all else held constant, each additional 100 passengers projected to shift into an hour is associated with a passenger gap about 70 higher.
2. With all else held constant, each additional scheduled flight is associated with a passenger gap about 24 lower.
3. With all else held constant, each additional overdue flight is associated with a passenger gap about 86 lower, which is less than an average planeload of 133 passengers.
4. With all else held constant, the passenger gap at midnight is about 236 lower than at noon, at 6 a.m. about 145 higher, and at 11 p.m. about 325 lower. This differs from the plain hourly averages, where midnight is 608 above noon. Of that 844 swing, scheduled flights account for 548, projected shift for 240 and overdue flights for 56.
5. With all else held constant, each additional overdue flight is associated with a rise of about 7.4 percentage points in the chance that the hour has a cancellation or diversion. Overdue flights include 690 flights that were cancelled and never took off; without them the correlation with the target falls from 0.35 to 0.23. I cannot say how much of the 7.4 points they account for.
6. With all else held constant, each additional scheduled flight is associated with a rise of about 0.07 of a percentage point in the chance of a cancellation or diversion, which cannot be told apart from zero. With all else held constant, a 9 a.m. hour is about 6 percentage points higher than a noon hour and a 5 p.m. hour about 8 lower, while 8 p.m. to 11 p.m. are within 5 points of noon.
7. Model 1 accounts for about 43% of the variation in the passenger gap across the 8,760 hours. In a typical hour it misses by 244 passengers, against 331 for the timetable (root mean squared error 456 against 603). These are measured on the same hours the model was fitted to.
8. Model 2 accounts for about 14% of the variation. Calling 0.5 or more a yes, it classifies 87.63% of hours correctly, against 87.29% by always guessing no, and 735 of 8,760 predictions (8.39%) fall below 0 or above 1. These are measured on the same hours the model was fitted to.
9. Both models were fitted and judged on the same 8,760 hours, so I expect them to predict new hours less well. The signs I expected for projected shift, scheduled flights and overdue flights in Model 1, and for overdue flights in Model 2, came out as expected; projected shift came out at 70 per 100, the top edge of my 50 to 70 range. The sign for scheduled flights in Model 2 is positive as I expected but cannot be told apart from zero. My expectations for hour of day were about plain hourly averages; with the other predictors equal the pattern is different, as sentences 4 and 6 describe.

## First draft, before the check

### Model 1, passenger gap:

1. With all else held constant, for every 100 passengers projected to shift into an hour, about 70 more land than scheduled.
2. With all else held constant, each additional scheduled flight is associated with about 24 fewer passengers landing than scheduled.
3. With all else held constant, each additional overdue flight is associated with about 86 fewer passengers landing than scheduled (less than one planeload).
4. With all else held constant, a midnight hour is associated with about 236 fewer passengers than a noon hour, a 6 a.m. hour with about 145 more, and an 11 p.m. hour with about 325 fewer. These differ from the plain hourly averages, because projected shift already accounts for late flights spilling past midnight.

### Model 2, cancellation or diversion:

5. With all else held constant, each additional overdue flight is associated with a rise of about 7.4 percentage points in the chance that the hour has a cancellation or diversion. Part of this comes from flights that were already cancelled or about to be, which count as overdue.
6. With all else held constant, each additional scheduled flight is associated with a rise of about 0.07 of a percentage point in the chance of a cancellation or diversion, which is very small. Compared with a noon hour, a 9 a.m. hour is about 6 percentage points higher and a 5 p.m. hour about 8 lower. The evening hours no longer stand out once overdue flights are in the model.

### Fit and expectations:

7. Model 1 explains about 43% of the hour-to-hour variation in the passenger gap. In a typical hour it misses by 244 passengers, against 331 for the timetable (root mean squared error 456 against 603).
8. Model 2 explains about 14% of the variation. Calling 0.5 or more a yes, it classifies 87.63% of hours correctly, against 87.29% by always guessing no, and 735 of 8,760 predictions (8.39%) fall below 0 or above 1.
9. Both models were fitted and judged on the same 8,760 hours, so I expect them to predict new hours less well. My expected directions 1, 2, 3, 5 and 6 held. Directions 4 and 7 cannot be compared with the estimates, because the hour amounts are differences from noon with the other predictors equal.
