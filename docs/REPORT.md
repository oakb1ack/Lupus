<!-- writing: allow long-page -->
# Final report

This is an outline. The bullets say what each section will cover and will be replaced by the finished text.

## Question

<!-- writing: allow long-sentence -->
> In a predator–prey model fitted to published counts of wolves (*Canis lupus*) and elk (*Cervus canadensis*) in Yellowstone National Park’s Northern Range, how do simulated populations change with fewer or no wolves, or with added elk removal, and how sensitive are those differences to changes in the model inputs?

- Locate the Northern Range and distinguish it from the wider elk herd area; give sourced dates for wolf reintroduction and summarize the competing explanations for the elk decline (wolves, hunting and climate) ([#67](https://github.com/oakb1ack/Lupus/issues/67)).
- End the context with the research question. Explain that the forecast test checks the model and that the scenarios vary specified inputs while holding the others fixed; neither estimates wolves’ causal effect in Yellowstone.

## Data

- Identify the source and attribution for the annual Northern Range series, its years and population definitions, and the blank 2023 elk value; show the values as published rather than filling the gap ([#58](https://github.com/oakb1ack/Lupus/issues/58)).
- Explain why the values are treated as indices rather than verified abundance: survey coverage and methods, possible smoothing, and the dates observations became public are not confirmed, so independence and real-time availability cannot be assumed.

## Model

- Present the elk and wolf equations; define each state, rate and unit; explain logistic elk growth, saturating kills, wolf gains and losses, and the 52 within-year updates. Mark the four estimated parameters separately from the fixed 5,000-elk half-saturation and 0.02 wolf-per-elk conversion constants ([#58](https://github.com/oakb1ack/Lupus/issues/58)).
- Make calibration reproducible: state the 1995–2014 training interval, 19 one-year transitions, summed squared log-error objective, bounded coordinate search and multiple starts. Then compare fitted values with sourced biological estimates, including unit conversions and parameters without a good published match ([#42](https://github.com/oakb1ack/Lupus/issues/42)).

## Validation

- Define the retrospective forecast test clearly: fit through 2014, then score elk forecasts for 2015–2022 and wolf forecasts for 2015–2023 without refitting to those years. Compare each model method with the matching unchanged-count baseline using MAE, RMSE and signed errors; identify the consecutive elk underestimates and state that the simple baseline is closer on average ([#59](https://github.com/oakb1ack/Lupus/issues/59)).
- Report synthetic parameter-recovery results alongside forecast error, including which parameters the fitter does and does not recover reliably. Explain that recovery diagnoses the calibration procedure and identifiability in these synthetic cases; it does not validate the ecological model or establish real-world parameter values.

## Scenarios

- State the approved baseline’s start year, initial elk and wolf counts, fitted parameters and projection length; define the two one-factor scenarios (reduced or zero wolves, and added elk removal) with their exact levels and duration. Report absolute paths and scenario-minus-baseline changes for both species at the agreed time points, with all other settings held constant ([#49](https://github.com/oakb1ack/Lupus/issues/49)).
- Show sensitivity by changing each fitted parameter and each fixed constant by ±20%, comparing every scenario with a baseline using the same changed values. Rank which inputs alter the direction or size of conclusions; call the tested span a sensitivity range, not a confidence interval ([#54](https://github.com/oakb1ack/Lupus/issues/54)).

## Limitations

- Separate data limits (uncertain survey methods and release dates), predictive limits (the model loses to an unchanged-count baseline), and parameter limits (multiple fits may behave differently); explain how each limits interpretation of the scenarios ([#60](https://github.com/oakb1ack/Lupus/issues/60)).
- Describe omitted processes—migration, age structure, weather, other prey and predators—and clarify that the fitted rates may absorb past hunting. Connect these assumptions to the model’s purpose and avoid implying that a scenario reproduces the full Yellowstone system.

## Conclusion

- Answer the question with the direction and magnitude of each scenario contrast, whether those conclusions persist across the sensitivity runs, and the main validation and data limits. Tie every numerical claim to a committed report file and frame all conclusions as conditional on this model ([#60](https://github.com/oakb1ack/Lupus/issues/60)).
- Prioritize two or three next steps that address the largest limitations, rather than proposing more model complexity by default. For example, verify survey timing and coverage, improve parameter evidence, or test predictions against later independent counts.

## References

- Use one citation style for every dataset and source behind an outside factual claim. Begin with Mech (2024), Table 2, for the population series, and check each DOI or link against the claim it supports ([#61](https://github.com/oakb1ack/Lupus/issues/61)).
- Credit NPS, Montana FWP and NOAA for the specific data they supplied; ensure each in-text citation has a reference and remove uncited references.

## Figures and tables

Ready means the source file is in the repository. The tables still need to be laid out for the report. File names for missing items come from their issues, except those marked with an asterisk, which are suggestions.

| Item | Section | Backing or planned file | Status |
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
