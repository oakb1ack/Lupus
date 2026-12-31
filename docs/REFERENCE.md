# Python and data reference

Run modules with `python3 -m src.<module>` from the project root. File locations resolve relative to [validate.py](../src/validate.py). All model states use **elk first, wolves second**. Parameters use **growth, capacity, kills, loss**. See [units and bounds](MODEL.md).

## Computational interfaces

| Function | Contract |
|---|---|
| [model.advance](../src/model.py) | `advance(state, params, steps=52, *, elk_removal=0, half_saturation=5000, conversion=.02)` returns the next annual pair. Invalid rates, states or step counts raise `ValueError`. |
| [model.fit](../src/model.py) | `fit(training, *, extra_starts=(), **constants)` expects at least two consecutive positive annual pairs. Returns four floats. `at_bounds(params)` reports coefficients within one millionth of their range of a limit. |
| [validate.evaluate](../src/validate.py) | `evaluate(data, params, **constants)` takes a year-to-state mapping with complete previous pairs. Skips missing target species. Returns prediction rows. |
| [scenarios.project](../src/scenarios.py) | `project(state, params, years, *, elk_removal=0, **constants)` returns the initial pair and one per year. Years must be a positive integer. |
| [scenarios.compare](../src/scenarios.py) | `compare(scenario, baseline)` subtracts aligned pairs. Lengths must match. |

## Tables

Fields are comma-separated. Published years are calendar labels. Scenario years count from zero. Differences always subtract the baseline.

| File | Row and interpretation |
|---|---|
| [northern_range.csv](../data/northern_range.csv) | Year, wolves and elk. The empty 2023 elk field becomes `None`. No interpolation. |
| [fitted_parameters.csv](../reports/fitted_parameters.csv) | Parameter, value, unit and inclusive training years |
| [predictions.csv](../reports/predictions.csv) | Year and species with published index, one-year forecast, previous count, recursive forecast and constant 2014 value |
| [Wolf](../reports/scenario_wolves.csv) and [removal](../reports/scenario_harvest.csv) | Level, year, two abundances and two signed differences in animals. Explorer exports add baseline elk and wolves. |
| [Summary](../reports/scenario_summary.csv) | Level, final pair, differences, percentage change in elk and first annual elk minimum. Blank level marks the shared baseline. |
| [Sensitivity](../reports/scenario_sensitivity.csv) | Test, case, scenario, level, final baseline and alternative elk, difference and percent of baseline gained or lost |

See [rolling evaluation](METHODS.md#rolling-evaluation) and [interval scoring](METHODS.md#proposed-uncertainty-protocol) for interfaces outside the fixed analysis.
