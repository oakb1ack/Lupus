# Final report

This is an outline. The bullets say what each section will cover and will be replaced by the finished text.

## Question

> In a predator–prey model fitted to published counts of wolves (*Canis lupus*) and elk (*Cervus canadensis*) in Yellowstone National Park’s Northern Range, how do simulated populations change with fewer or no wolves, or with added elk removal, and how much do those results depend on uncertain parameters?

- Introduce the Northern Range, the return of wolves and the disagreement over why elk declined, with sources ([#67](https://github.com/oakb1ack/Lupus/issues/67)).
- Explain that the scenarios are the main focus and the forecast test is a check on the model. The scenarios describe the model and do not show what wolves caused in Yellowstone.

## Data

- Describe the published elk and wolf counts for 1995–2023, their source and the missing 2023 elk value ([#58](https://github.com/oakb1ack/Lupus/issues/58)).
- Explain why they are treated as indices: the survey methods, any smoothing and the release dates are not confirmed.

## Model

- Give the two equations, define each symbol with its unit, and separate the four fitted parameters from the two fixed constants ([#58](https://github.com/oakb1ack/Lupus/issues/58)).
- Explain how the model was fitted to 1995–2014, and compare the fitted values with published estimates ([#42](https://github.com/oakb1ack/Lupus/issues/42)).

## Validation

- Report forecast errors for 2015–2022 (elk) and 2015–2023 (wolves) beside those from an unchanged count, which was closer on average in every comparison. Include the run of elk forecasts that were too low ([#59](https://github.com/oakb1ack/Lupus/issues/59)).
- Show how well the fitting method recovers known parameters from synthetic data, and say what this means for trusting the scenarios.

## Scenarios

- Define the baseline and the two single-change scenarios, wolf numbers and elk removal, then report each difference from the baseline. The starting year, levels and length are still to be agreed ([#49](https://github.com/oakb1ack/Lupus/issues/49)).
- Say whether the direction of each result holds when the parameters change ([#54](https://github.com/oakb1ack/Lupus/issues/54)). Call this a sensitivity range, not a confidence interval.

## Limitations

- Cover the unconfirmed survey methods, the weak forecast results, and parameters that the data may not determine ([#60](https://github.com/oakb1ack/Lupus/issues/60)).
- List what the model leaves out: migration, age structure, weather, other prey and other predators. Note that the fitted baseline may already include some past hunting.

## Conclusion

- Answer the question in one paragraph, for this model only, with the size and direction of each scenario result and how far it can be trusted ([#60](https://github.com/oakb1ack/Lupus/issues/60)).
- Name the two or three most useful next steps.

## References

- List every data source and outside claim in one format, with each link opened and checked ([#61](https://github.com/oakb1ack/Lupus/issues/61)). Start with Mech (2024), Table 2, the source of the counts.
- Credit NPS, Montana FWP and NOAA where their data are used.

## Figures and tables

Ready means the source file is in the repository. The tables still need to be laid out for the report. File names for missing items come from their issues, except those marked with an asterisk, which are suggestions.

| Item | Section | File | Status |
|---|---|---|---|
| Figure 1. Published counts | Data | [`reports/published_counts.png`](../reports/published_counts.png) | Ready |
| Table 1. Fitted parameters | Model | [`reports/fitted_parameters.csv`](../reports/fitted_parameters.csv) | Ready |
| Table 2. Parameters beside published estimates | Model | [`docs/METHODS.md`](METHODS.md) | Missing, [#42](https://github.com/oakb1ack/Lupus/issues/42) |
| Figure 2. Forecasts against published counts | Validation | [`reports/published_forecasts.png`](../reports/published_forecasts.png) | Ready |
| Table 3. Average forecast errors | Validation | [`reports/predictions.csv`](../reports/predictions.csv) | Ready |
| Table 4. Direction of forecast errors | Validation | [`reports/forecast_errors.csv`](../reports/forecast_errors.csv) | Ready |
| Table 5. Recovery of known parameters | Validation | [`reports/synthetic_recovery_seeds.csv`](../reports/synthetic_recovery_seeds.csv) | Ready |
| Table 6. Baseline and scenario settings | Scenarios | `docs/SCENARIOS.md` | Missing, [#49](https://github.com/oakb1ack/Lupus/issues/49) |
| Figure 3. Scenario paths (main figure) | Scenarios | `reports/scenarios.png`*, drawn from `reports/scenario_wolves.csv` and `reports/scenario_harvest.csv` | Missing, [#57](https://github.com/oakb1ack/Lupus/issues/57) |
| Table 7. Scenario outcomes | Scenarios | `reports/scenario_summary.csv` | Missing, [#66](https://github.com/oakb1ack/Lupus/issues/66) |
| Table 8. Sensitivity to parameters | Scenarios | `reports/scenario_sensitivity.csv`* | Missing, [#54](https://github.com/oakb1ack/Lupus/issues/54) |

Figure 3 and Table 7 also need the scenario runs in [#51](https://github.com/oakb1ack/Lupus/issues/51) and [#53](https://github.com/oakb1ack/Lupus/issues/53).
