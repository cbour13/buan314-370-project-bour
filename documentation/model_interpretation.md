# Model Interpretation

The analyst's interpretation of the two models, word for word.

## Model 1, passenger gap:

1. With all else held constant, for every 100 passengers projected to shift into an hour, about 70 more land than scheduled.
2. With all else held constant, each additional scheduled flight is associated with about 24 fewer passengers landing than scheduled.
3. With all else held constant, each additional overdue flight is associated with about 86 fewer passengers landing than scheduled (less than one planeload).
4. With all else held constant, a midnight hour is associated with about 236 fewer passengers than a noon hour, a 6 a.m. hour with about 145 more, and an 11 p.m. hour with about 325 fewer. These differ from the plain hourly averages, because projected shift already accounts for late flights spilling past midnight.

## Model 2, cancellation or diversion:

5. With all else held constant, each additional overdue flight is associated with a rise of about 7.4 percentage points in the chance that the hour has a cancellation or diversion. Part of this comes from flights that were already cancelled or about to be, which count as overdue.
6. With all else held constant, each additional scheduled flight is associated with a rise of about 0.07 of a percentage point in the chance of a cancellation or diversion, which is very small. Compared with a noon hour, a 9 a.m. hour is about 6 percentage points higher and a 5 p.m. hour about 8 lower. The evening hours no longer stand out once overdue flights are in the model.

## Fit and expectations:

7. Model 1 explains about 43% of the hour-to-hour variation in the passenger gap. In a typical hour it misses by 244 passengers, against 331 for the timetable (root mean squared error 456 against 603).
8. Model 2 explains about 14% of the variation. Calling 0.5 or more a yes, it classifies 87.63% of hours correctly, against 87.29% by always guessing no, and 735 of 8,760 predictions (8.39%) fall below 0 or above 1.
9. Both models were fitted and judged on the same 8,760 hours, so I expect them to predict new hours less well. My expected directions 1, 2, 3, 5 and 6 held. Directions 4 and 7 cannot be compared with the estimates, because the hour amounts are differences from noon with the other predictors equal.
