# Model and validation methods

## Model assumptions

E and W are elk and wolf abundances. Time is in years. The model takes 52 steps a year, holding each population's per capita rate constant during a step.

- Each wolf kills q = m E / (E + 5000) elk per year. At 5,000 elk the kill rate is half its maximum m.
- Elk change at dE/dt = r E (1 − E/K) − q W − h E. Growth slows as elk approach carrying capacity K.
- Optional elk removal h is a continuous rate per elk per year, set with `elk_removal` in `advance`. It defaults to zero. Acting alone, a rate of 0.1 removes 1 − exp(−0.1), about 9.5% of elk in a year. It is a hypothetical scenario input. Do not fit it to the harvest records, which cover a wider herd than the elk index.
- Wolves change at dW/dt = W (0.02 q − loss). The model assumes one additional wolf per 50 elk killed. Loss is a continuous annual rate.
- The comparison sets W to zero and keeps every other input identical.

All parameters are illustrative. Fractional animals represent continuous abundance, so a rounded zero can recover. Hunting is excluded unless a removal rate is set. There is no migration, age structure, weather, other prey or other predator. The gap between scenarios measures the effect of wolves under these assumptions only.

`project` in `src/scenarios.py` repeats `advance` for a chosen number of years and returns every year, starting with the initial state. `compare` subtracts a baseline path from a scenario path year by year. Both paths are deterministic and carry no uncertainty.

## Published counts

![Published Northern Range elk and wolf counts by year, in separate panels. Elk have no 2023 value.](../reports/published_counts.png)

The published elk count fell from 16,274 in 1995 to 1,727 in 2022, a drop of 89%, with 2017 the only year that rose. Most of the fall came before 2012, and the count changed much less from year to year after that. The published wolf count rose from 21 in 1995 to 98 in 2003, reached a second high of 94 in 2007, fell to 34 by 2012, and has varied between 33 and 79 since, ending at 69 in 2023.

These sentences describe the published values and do not say what caused them. The missing 2023 elk value is left as a gap. The figure is the only part of the project that needs a package. To rebuild it, run:

```sh
python3 -m pip install -r requirements-plots.txt
python3 -m src.plot_counts
```

## Historical test

Run `python3 -m src.validate` to print the fitted parameters and error scores and regenerate [the forecasts](../reports/predictions.csv) and [the fitted parameters](../reports/fitted_parameters.csv). No packages required.

[Input data](../data/northern_range.csv) transcribed from [Mech (2024), Table 2](https://nsojournals.onlinelibrary.wiley.com/doi/full/10.1002/wlb3.01358), credited to Yellowstone Center for Resources, NPS. Year labels follow the table. The missing 2023 elk entry stays blank. Treat the values as Northern Range indices. The table does not establish that elk observations are independent raw surveys or exclude smoothing using later years. Do not substitute park-wide wolf counts or whole-herd elk counts. [NPS describes detection and migration issues](https://www.nps.gov/yell/learn/nature/elk.htm).

The Python model uses the 52 steps and two fixed constants described above. Bounded coordinate search from three starting points fits the four remaining rates and capacity parameters within fixed bounds (`src/model.py`), minimizing summed squared log forecast errors over 19 one-year transitions ending in 1996–2014. The saved parameters are rounded to six significant digits so the file is identical across platforms. The forecasts use the unrounded values. These are effective coefficients, not field measurements. Several parameter combinations could explain similar changes.

`src.validate` prints a warning when a fitted parameter is at one of its limits. That usually means the data did not determine its value, though the limit could also be too tight. The current fit gives no warning, but this alone does not show that its values are well determined.

Predictions start in 2015. One-year predictions use the previous published pair. Recursive predictions use only the 2014 pair. Each is compared with keeping its own starting counts unchanged. MAE averages absolute errors in animals. RMSE gives more weight to large errors. The short, correlated series does not support precise uncertainty estimates or causal conclusions. This retrospective test assesses prediction of published values only.

Run `python3 -m unittest` for model and historical checks. Future model comparisons should use rolling forecast origins and reserve new survey years for independent confirmation. Prioritize survey dates, coverage, detectability, winter severity and harvest before fitting additional species.

See the [winter and hunting comparison](../reports/driver_predictions.csv) and [data source notes](../data/README.md).

## Continuous integration

GitHub Actions runs on pull requests and pushes to main or audit branches. Run these checks from the repository root with Python 3.14. The report check uses the committed observations and needs no network access.

```sh
python3 -m unittest discover -v
python3 -m src.validate
python3 -m src.drivers
python3 -m src.availability
python3 -m src.survey_calendar
python3 -m src.recovery
python3 -m src.recovery_seeds
git diff --exit-code -- reports/
```

Review changes to generated reports alongside the inputs or code that caused them. The audit tests preserve known disagreements between sources. Update the corresponding evidence when a discrepancy is resolved.

### Training data availability

The [training input report](../reports/training_availability.csv) checks both populations for each year used by the fixed fit. Every value must agree with the historical input file and have reviewed evidence available by the proposed 31 December 2014 cutoff. Evidence released later cannot validate that fit, even for forecasts made years afterwards. Run `python3 -m src.availability` to rebuild both availability reports. This audit does not refit the model.

### Rolling evaluation

Run `python3 -m unittest tests.test_rolling -v` for synthetic examples. The original retrospective reports still use the fixed fit. The rolling framework is not used to make Yellowstone claims until the source review is complete.

1. Call `src.rolling.forecast(records, start, origins)` with audit rows. Each origin uses a new fit from the first training year through that December. Any missing, nonpositive, delayed or unapproved population blocks all three methods for that origin. Inspect the returned exclusions before scoring.
2. Compare the last observation, a linear trend over up to three recent annual changes (floored at zero), and a recursive predator–prey simulation. The default horizons are one, three and five years. No later observations reset the simulations.
3. Supply independently reviewed outcomes to `score(predictions, outcomes)` using (target year, species) keys. Missing outcomes are skipped for every method. Report sample size, MAE and RMSE separately by species and horizon. Overlapping forecast windows share data and should not be treated as independent replicates.

The input ledger records a single value per species and year. Historical revisions require separate dated snapshots before evaluating forecasts as they would have been issued in real time.

### Proposed uncertainty protocol

For [issue #17](https://github.com/oakb1ack/Lupus/issues/17), evaluate central 80% and 95% prediction intervals for published counts at each horizon. Choose the method for generating intervals using training data alone. Freeze that choice before opening held-out outcomes. The current implementation scores supplied intervals only.

Use `src.intervals.evaluate_intervals` to compare methods on shared target years within each species, horizon and level. Report those years, sample size, inclusive coverage, mean width and mean interval score. A single observation changes empirical coverage by 1/n. Avoid claims of calibration from a handful of years.

The interval score equals width plus twice the distance outside the interval divided by one minus the nominal coverage. Lower scores are better. An overly broad interval incurs a width cost even when it covers every observation. Missing observations are excluded. A comparison with no shared observations has undefined metrics.

Before interpreting scenarios, test recovery on synthetic populations with known parameters. Vary observation error (survey detection), process variation (annual demographic shocks) and parameter uncertainty separately. If multiple parameter combinations produce similar predictions, report that ambiguity. A scenario needs a stated baseline, one documented intervention, assumptions about other drivers and evidence independent of the fit. The score evaluates predictive uncertainty only.

### Matched targets

Both scoring functions intersect the target years supplied by the methods present for each species and horizon. Intervals are also grouped by nominal level. Supply each intended method in every comparison group. A completely absent method cannot be inferred from other groups. The point scorer returns signed errors (prediction minus observation) keyed by year. It omits groups without any matched observations. Duplicate forecasts, negative counts and nonfinite values fail validation. A recorded zero remains an observation.

### Synthetic parameter recovery

Run `python3 -m src.recovery` to reproduce the [synthetic diagnostic](../reports/synthetic_recovery.csv). It reads no Yellowstone observations. Starting with 9,000 elk and 40 wolves, simulate 25 annual transitions. Fit to the first 20 transitions. From the last measured training state, recursively predict the next five years with both the generating parameters and the fitted parameters. MAE averages the five errors against the simulated true populations, separately for elk and wolves.

The four cases switch independent process and observation shocks on and off. Both use mean-one lognormal multipliers with log standard deviation 0.05. Process shocks change the population after each annual step. Observation shocks change only what the fitter sees. Separate random streams keep the underlying population identical when only observation error changes. This single seeded example is a diagnostic, not a distribution of expected errors.

In the clean case, the generating parameters reproduce the trajectory exactly. The existing coordinate search estimates growth at about 0.222 instead of 0.200 despite small forecast errors. This demonstrates imperfect recovery by the current fitter. It does not establish that the moving trajectory has multiple exact solutions. With observation error alone the fitted growth reaches the upper bound of 0.4. Check bounds before interpreting coefficients.

Run `python3 -m src.recovery_seeds` to repeat the four cases over 20 seeds and save the [median, quartiles and range](../reports/synthetic_recovery_seeds.csv) of each fitted parameter and forecast error. Seeds are two apart because each run uses its seed and the next one. The clean case has no shocks, so it is the same for every seed.

Capacity is recovered most reliably: with shocks, the middle half of its estimates stays within 15% of the true 10,000. Growth, maximum kills and wolf loss are not recovered reliably. They usually come out too high, with even the lower quartile above the true value in all three cases with shocks. With both kinds of shock, median growth is at the upper limit of 0.4, twice the true value. In those three cases, the median elk forecast error is also larger with the fitted parameters than with the true ones. These results apply to this synthetic setup, not to the Yellowstone fit.

A separate exact counterexample illustrates why intervention claims need independent evidence. At 5,000 elk and 50 wolves, growth/capacity pairs (0.2, 10,000) and (0.3, 7,500) both give a constant population with maximum kills 20 and loss 0.2. Halving initial wolves while leaving everything else unchanged produces different elk trajectories. No length of observation at that equilibrium alone identifies which response is correct.
