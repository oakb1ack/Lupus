# Experiment gallery

Run `python3 -m src.reproduce --figures` with [plotting dependencies](../requirements-plots.txt). The first two experiments use the [scenario protocol](SCENARIOS.md). All scenarios start with 1,727 elk and use the saved 1995–2014 fit.

## What changes when initial wolves or elk removal change?

![Elk and wolves over 20 years with fewer wolves or increased removal, followed by ranges of final elk differences.](../reports/scenarios.png)

**Caption.** Simulated elk (A) and wolves (C) after changing initial wolves from 60 to 30 or zero. Simulated elk (B) and wolves (D) under continuous extra removal. Panel (E) compares final elk against each run’s matched baseline.

The baseline reaches its lowest elk abundance around year 11. Starting with 30 wolves moves that low to year 7. Extra removal at 0.04 per year moves it to year 18. Migration could change these dynamics. [Read all five outcomes](../reports/scenario_summary.csv).

## Which inputs matter most for that difference?

![Wolf loss has the largest spread for the two wolf scenarios. Conversion has the largest spread for both removal scenarios.](../reports/sensitivity.png)

**Caption.** Change one input by −20% and +20%. For each setting compute the percentage difference in year-20 elk against its own baseline. Bars show the absolute gap between those percentages, in percentage points, for (A) 30 initial wolves, (B) no wolves, (C) removal at 0.02 and (D) removal at 0.04 per year. Panels A and B share one scale. C and D share another, over 100 times finer.

For zero initial wolves, changing wolf loss moves the contrast from +192% to +523%. Wolf loss acts through the baseline, since wolves never enter the zero-wolf path. The [rankings](../reports/scenario_sensitivity_ranking.csv) omit interactions and give no probabilities.

## Can the model track later counts?

![Elk trajectories diverge below the published series. The recursive wolf path misses a later rise.](../reports/published_forecasts.png)

**Caption.** Published indices for (A) elk and (B) wolves against predictions reset annually or run continuously from the 2014 pair. The missing 2023 elk value stays blank. [Source series](METHODS.md#published-counts).

The recursive path misses the 2020 wolf peak. Both species have larger mean absolute errors than carrying 2014 forward. The [audit](../data/AUDIT.md) leaves historical availability unresolved.

## Does the fit identify carrying capacity?

![A green band of near-minimum error extends across the entire capacity axis.](../reports/fit_surface.png)

**Caption.** Increase in training error over the fitted value. Maximum kills and wolf loss stay fixed. Each column’s best grid point lies on the dashed line.

Every tested capacity admits a growth rate within 1% of the fitted error. This [two-parameter slice](METHODS.md#how-growth-and-capacity-trade-off) cannot resolve all four coefficients.
