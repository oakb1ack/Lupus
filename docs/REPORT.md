# Final report

This report is in progress. The Introduction, Data and Model sections are written, and the references cover the sources cited so far. The remaining bullets say what is still to come and will be replaced by the finished text.

## Introduction

### The Northern Range

The Northern Range is low grassland and shrubland along the Yellowstone River and its tributaries, in the north of Yellowstone National Park ([MacNulty et al. (2016)](https://www.nps.gov/yell/learn/ys-24-1-the-challenge-of-understanding-northern-yellowstone-elk-dynamics-after-wolf-reintroduction.htm)). It covers about a tenth of the park and is the winter home of the park’s largest elk herd ([National Park Service (2025)](https://www.nps.gov/yell/learn/nature/elk.htm)).

The herd’s winter range does not stop at the park boundary. It covers about 1,500 square kilometers, of which about two-thirds is inside the park. The rest is to the north in Montana, mostly on national forest and private land. Elk that leave the park can be hunted, while those that stay inside cannot ([White et al. (2024)](https://www.nps.gov/yell/learn/nature/upload/ELK-BOOK-FOR-WEB_accessible.pdf)).

This matters for reading the numbers. Counts of the whole herd were between 4,800 and 5,400 elk from 2015 to 2017 ([White et al. (2024)](https://www.nps.gov/yell/learn/nature/upload/ELK-BOOK-FOR-WEB_accessible.pdf)). The published series we use gives only 1,982 to 2,119 for the same years ([Mech (2024)](https://doi.org/10.1002/wlb3.01358)). The two should not be mixed. The share of the herd wintering inside the park also fell, from about 80% in 2000 to 20% in 2020 ([White et al. (2024)](https://www.nps.gov/yell/learn/nature/upload/ELK-BOOK-FOR-WEB_accessible.pdf)). We could not confirm what area our series covers. If it covers only the park, part of its decline could be elk that moved, not elk that died.

### The return of wolves

People shot, trapped and poisoned wolves in Yellowstone from the park’s founding in 1872 until 1933. By the mid-1930s the last pack was gone. A federal plan to recover wolves across the northern Rocky Mountains later called for returning them to the park ([Phillips & Smith (1997)](https://www.nps.gov/yell/learn/nature/upload/wolfreport_95-96_508.pdf)).

Wolves were captured in Canada and brought to Yellowstone in two groups: 14 wolves in January 1995 and 17 in January 1996. Each group spent about ten weeks in pens. The first wolves were released in March 1995 and the second group in April 1996 ([Phillips & Smith (1997)](https://www.nps.gov/yell/learn/nature/upload/wolfreport_95-96_508.pdf)). Counting later additions, 41 wolves had been released by 1997 ([White et al. (2024)](https://www.nps.gov/yell/learn/nature/upload/ELK-BOOK-FOR-WEB_accessible.pdf)).

### Why did elk decline?

In the series we use, elk fell from 16,274 in 1995 to 1,727 in 2022 ([Mech (2024)](https://doi.org/10.1002/wlb3.01358)). Wolves returned at the start of that period, but other things changed too. Researchers disagree about how much each cause contributed. Smith and Stahler are authors on all three sources below, so these are not fully independent views.

- **Hunting and climate.** [Vucetich et al. (2005)](https://doi.org/10.1111/j.0030-1299.2005.14180.x) built models from the years before wolves returned. Their best model used hunting, precipitation, snowfall and elk numbers. Without any wolves, it predicted a decline of 7.9% a year from 1995 to 2004, close to the actual 8.1%. They concluded that hunting and climate could explain most of the decline, while noting considerable uncertainty.
- **Wolves and other predators.** [MacNulty et al. (2016)](https://www.nps.gov/yell/learn/ys-24-1-the-challenge-of-understanding-northern-yellowstone-elk-dynamics-after-wolf-reintroduction.htm) say there is little doubt that wolves contributed, but that the size of their effect is unsettled. Bears, cougars and hunters were killing elk in the same years, and the return of wolves was not a controlled experiment.
- **Different causes at different times.** [White et al. (2024)](https://www.nps.gov/yell/learn/nature/upload/ELK-BOOK-FOR-WEB_accessible.pdf) say that the decline began before wolves had much effect. In their account, wolves became a primary factor by about 2003, alongside bears and cougars, but hunting still had the larger effect because it removed more elk of breeding age.

### Research question

Our model cannot settle that debate. The forecast test checks how well the model predicts later counts. The scenarios change one input at a time and hold the others fixed. Neither measures how much wolves changed elk numbers in the real Yellowstone. We ask a narrower question about the model itself:

<!-- writing: allow long-sentence -->
> In a predator–prey model fitted to published counts of wolves (*Canis lupus*) and elk (*Cervus canadensis*) in Yellowstone National Park’s Northern Range, how do simulated populations change with fewer or no wolves, or with added elk removal, and how sensitive are those differences to changes in the model inputs?

## Data

The model uses one published elk count and one published wolf count per year for Yellowstone’s Northern Range. Both come from Table 2 of [Mech (2024)](https://doi.org/10.1002/wlb3.01358), which credits the Yellowstone Center for Resources, National Park Service. The series covers 1995 to 2023, 29 years. We copied the values without adjusting them and kept the table’s year labels. Our copy is [`data/northern_range.csv`](../data/northern_range.csv).

| Year | Elk | Wolves |
|---|---|---|
| 1995 | 16,274 | 21 |
| 2014 | 2,179 | 42 |
| 2023 | blank | 69 |

![Published Northern Range elk and wolf counts by year, in separate panels. Elk have no 2023 value.](../reports/published_counts.png)

**Figure 1.** Published Northern Range counts of (A) elk, 1995 to 2022, and (B) wolves, 1995 to 2023. The [methods page](METHODS.md#published-counts) describes the trends.

The table gives no elk value for 2023. We left it blank instead of estimating it, so elk results stop in 2022 while wolf results continue to 2023.

We treat these numbers as indices, meaning that they track the size of each population but may not be exact totals. Three things are not confirmed:

- **How the elk values were produced.** The source does not say whether they are separate raw surveys or were smoothed or filled in using other years. If they were, neighboring years are not independent.
- **What each survey covered.** The source does not document the survey areas or dates behind the elk values, or whether they were corrected for missed animals. They are not counts of the whole northern herd, which also uses land outside the park ([National Park Service (2025)](https://www.nps.gov/yell/learn/nature/elk.htm)).
- **When each value became public.** The table was published in 2024, so we cannot assume that a forecaster had these exact values in earlier years.

The [data audit](../data/AUDIT.md) records what has been checked against other sources.

### Winter and harvest data

Two more data sets are used only in a [side test](ROADMAP.md#first-experiment-completed) of whether they improve one-year forecasts. The model described below does not use them.

- **Snow.** Average December to March snow depth at Mammoth, Wyoming, for winters ending in 1995 to 2022, except 2006, which has too few readings. We calculated it from daily records published by the National Oceanic and Atmospheric Administration (NOAA) ([Menne et al. (2012)](https://doi.org/10.7289/V5D21VHZ)).
- **Elk harvest.** Yearly totals from 2004 to 2017, from Table 4 of a report prepared by Montana Fish, Wildlife & Parks ([Loveless (2019)](https://bloximages.chicago2.vip.townnews.com/helenair.com/content/tncms/assets/v3/editorial/2/42/242aa89c-d731-5ca3-aab4-ba9f4d9334a7/5ca685e1acd0e.pdf.pdf#page=4)). They cover the whole northern herd, not only elk counted in the park.

## Model

### Equations

The model follows two numbers, elk $E$ and wolves $W$. Elk grow toward a limit and are killed by wolves. Wolves gain from the elk they kill and are lost at a constant rate, so they increase only when kills are high enough.

First, the number of elk each wolf kills per year depends on how many elk there are:

$$q = \frac{m E}{E + 5000}$$

With few elk, kills rise almost in step with elk numbers. With many elk, kills level off near the maximum $m$. At 5,000 elk they are half the maximum.

Next, the kill rate sets the yearly rate of change per animal, $a$ for elk and $b$ for wolves:

$$a = r \left(1 - \frac{E}{K}\right) - \frac{q W}{E}$$

$$b = 0.02 q - \text{loss}$$

The first part of $a$ is elk growth, which slows as the herd nears the capacity $K$ and turns negative above it. The second part is the share of elk killed by wolves. In $b$, wolves gain from kills and lose at a constant rate.

Each year is split into 52 equal steps. At every step the model calculates $q$, $a$ and $b$ from the current populations, then updates both populations together:

$$E \leftarrow E \exp\left(\frac{a}{52}\right)$$

$$W \leftarrow W \exp\left(\frac{b}{52}\right)$$

| Symbol | Meaning | Unit |
|---|---|---|
| $E$ | Elk population | elk |
| $W$ | Wolf population | wolves |
| $q$ | Elk killed by each wolf | elk per wolf per year |
| $a$ | Net rate of change per elk | per year |
| $b$ | Net rate of change per wolf | per year |
| $r$ | Elk growth rate with plenty of room and no wolves | per year |
| $K$ | Elk capacity, where growth stops | elk |
| $m$ | Most elk one wolf would kill in a year | elk per wolf per year |
| $\text{loss}$ | Rate at which wolves decline without elk | per year |

Two numbers are fixed assumptions and are not fitted: 5,000 elk, where kills reach half their maximum, and 0.02 wolves gained per elk killed, or one wolf per 50 elk. The [worked example](METHODS.md#worked-example) calculates one step by hand. The [model assumptions](METHODS.md#model-assumptions) list what is left out and describe the extra term used for added elk removal.

### Fitting

Four values are estimated from the counts: $r$, $K$, $m$ and $\text{loss}$. We look for the values that best predict each year’s counts from the year before:

1. Start from the published elk and wolf counts for one year and run the model for one year.
2. Compare the prediction with the next published counts. The error is the difference between their logarithms, so being 10% too high counts the same for 50 wolves as for 5,000 elk.
3. Repeat for every pair of neighboring training years, then square the errors and add them up, with elk and wolves weighted equally.
4. Change one value at a time, keep any change that lowers the total, and use smaller and smaller changes. Do this from three different starting guesses and keep the best result.

The search stays inside limits set in advance.

**Table 1.** Fitted values, rounded from [`reports/fitted_parameters.csv`](../reports/fitted_parameters.csv), and the limits of the search.

| Parameter | Fitted value | Search limits |
|---|---|---|
| $r$ | 0.053 | 0 to 0.4 |
| $K$ | 10,312 | 5,000 to 30,000 |
| $m$ | 24.8 | 0 to 40 |
| $\text{loss}$ | 0.239 | 0 to 0.6 |

None of the fitted values is at a limit. They are the values that make this model follow these counts, not field measurements, and other combinations could fit about as well. For example, hunting is not in the model, so the fitted rates may include some of its effect.

### Are the values realistic?

Partly. The [methods page](METHODS.md#comparison-with-published-estimates) compares each value with published ones and gives page numbers.

- **Wolf loss** agrees with field data: about 21% a year in the model and about 20% for collared wolves in the park ([Smith et al. (2005)](https://www.nps.gov/yell/learn/nature/upload/wolfrpt04.pdf)).
- **Growth and capacity** look low. Elk counts grew about 17% a year from 1969 to 1975, compared with about 5% in the model. The model levels off at about 10,300 elk, but about 19,000 were counted in 1994 ([White et al. (2024)](https://www.nps.gov/yell/learn/nature/upload/ELK-BOOK-FOR-WEB_accessible.pdf)).
- **Kill rates** are close to published ones while elk were plentiful ([Smith et al. (2005)](https://www.nps.gov/yell/learn/nature/upload/wolfrpt04.pdf)). When elk are scarce, the model's rate falls to about 7 elk per wolf per year, compared with a published figure of about 12 ([White et al. (2024)](https://www.nps.gov/yell/learn/nature/upload/ELK-BOOK-FOR-WEB_accessible.pdf)).
- **The two fixed numbers** have no direct published source. We [tested lower values](METHODS.md#test-of-lower-half-saturation-values) than 5,000 elk. Three of the four matched published kill rates better, but all four fitted the counts worse than our plan allowed, so we kept 5,000. Wolves still nearly disappeared at every value.

### Training and test years

The model is fitted to the counts from 1995 to 2014, which give 19 one-year steps. Later counts are kept out of the fit and used to test it: elk for 2015 to 2022 (8 years) and wolves for 2015 to 2023 (9 years). Testing on years the model has not been fitted to shows whether it can predict, not just whether it can match counts it was given.

We make two kinds of forecast for the test years, both with the same fitted values:

- **One-year forecasts** start from the previous year’s published counts.
- **Forecasts from 2014** start from the 2014 counts and run forward without using any later count.

Each is compared with repeating its starting count. This is a test on past data, not a record of forecasts made at the time. The [historical test](METHODS.md#historical-test) section of the methods page gives the command that rebuilds the fit and forecasts.

## Validation

- Define the retrospective forecast test clearly: fit through 2014, then score elk forecasts for 2015–2022 and wolf forecasts for 2015–2023 without refitting to those years. Compare each model method with the matching unchanged-count baseline using MAE, RMSE and signed errors; identify the consecutive elk underestimates and state that the simple baseline is closer on average ([#59](https://github.com/oakb1ack/Lupus/issues/59)).
- Report synthetic parameter-recovery results alongside forecast error, including which parameters the fitter does and does not recover reliably. Explain that recovery diagnoses the calibration procedure and identifiability in these synthetic cases; it does not validate the ecological model or establish real-world parameter values.

## Scenarios

### First results

These are the first runs of the [approved plan](SCENARIOS.md). The [sensitivity tests](#sensitivity-tests) below check how much they depend on the parameter values. They show how this model behaves, not what would happen in Yellowstone.

**Table 7.** Scenario outcomes, rounded from [`scenario_summary.csv`](../reports/scenario_summary.csv).

| Run | Elk in year 20 | Difference from baseline | Lowest elk (year) | Wolves in year 20 |
|---|---|---|---|---|
| Baseline, 60 wolves | 954 | | 760 (11) | 2.4 |
| A. 30 wolves | 1,830 | +875 (+92%) | 1,382 (7) | 2.6 |
| A. No wolves | 3,781 | +2,827 (+296%) | 1,727 (0) | 0 |
| B. Removal rate 0.02 | 664 | −290 (−30%) | 608 (13) | 1.9 |
| B. Removal rate 0.04 | 459 | −495 (−52%) | 458 (18) | 1.6 |

**Fewer or no wolves.** In this model, starting with fewer wolves leaves more elk in every later year. With no wolves, elk grow from the start. With 30, they first fall and then recover.

**Added elk removal.** In this model, removing more elk leaves fewer elk and slightly fewer wolves. The rates are hypothetical. The fitted parameters may already include some past hunting, so some of it could be counted twice.

**Wolves nearly disappear in every run that starts with them.** There are too few elk to support them in the model, so even the baseline falls from 60 wolves to about 2. Published wolf counts did not do this: they rose from 42 in 2014 to 69 in 2023. This is a reason to doubt the baseline as a picture of the real park.

The yearly numbers are in [`scenario_wolves.csv`](../reports/scenario_wolves.csv) and [`scenario_harvest.csv`](../reports/scenario_harvest.csv).

### Sensitivity tests

We repeated both scenarios with 18 other sets of values: 12 that change one input by 20%, and the six wider sets in the [plan](SCENARIOS.md#sensitivity-tests). Each run is compared with a baseline that uses the same values.

**The direction held in every run.** Fewer wolves always meant more elk than the baseline, and added removal always meant fewer. This is not strong evidence about Yellowstone. The model's equations have wolves and removal reduce elk, so these directions are expected.

**The size of the wolf effect is uncertain. The size of the removal effect barely changes.** The table shows the difference in year 20 elk from the baseline.

| Scenario level | Fitted values | One input changed by 20% | Wider sets |
|---|---|---|---|
| A. 30 wolves | +92% | +64% to +128% | +67% to +102% |
| A. No wolves | +296% | +172% to +523% | +198% to +351% |
| B. Removal rate 0.02 | −30% | −31% to −30% | −32% to −28% |
| B. Removal rate 0.04 | −52% | −53% to −51% | −54% to −48% |

These are sensitivity ranges, not confidence intervals. They cover only the values we tried.

**What matters most.** For the wolf scenario, wolf loss changes the result most, followed closely by maximum kills and the elk number where kills reach half their maximum. That last number is an assumption, and we found [no published source](METHODS.md#comparison-with-published-estimates) for it. Growth and capacity matter least. For added removal, no input changes the result by more than 2 percentage points.

The percentages hide large differences in elk numbers. Across all these runs, the baseline itself ends anywhere from 383 to 2,786 elk.

All runs are in [`scenario_sensitivity.csv`](../reports/scenario_sensitivity.csv), and the order of the inputs is in [`scenario_sensitivity_ranking.csv`](../reports/scenario_sensitivity_ranking.csv).

### Still to write

- State the approved baseline’s start year, initial elk and wolf counts, fitted parameters and projection length; define the two one-factor scenarios (reduced or zero wolves, and added elk removal) with their exact levels and duration. Report absolute paths and scenario-minus-baseline changes for both species at the agreed time points, with all other settings held constant ([#49](https://github.com/oakb1ack/Lupus/issues/49)).

## Limitations

- Separate data limits (uncertain survey methods and release dates), predictive limits (the model loses to an unchanged-count baseline), and parameter limits (multiple fits may behave differently); explain how each limits interpretation of the scenarios ([#60](https://github.com/oakb1ack/Lupus/issues/60)).
- Describe omitted processes—migration, age structure, weather, other prey and predators—and clarify that the fitted rates may absorb past hunting. Connect these assumptions to the model’s purpose and avoid implying that a scenario reproduces the full Yellowstone system.

## Conclusion

- Answer the question with the direction and magnitude of each scenario contrast, whether those conclusions persist across the sensitivity runs, and the main validation and data limits. Tie every numerical claim to a committed report file and frame all conclusions as conditional on this model ([#60](https://github.com/oakb1ack/Lupus/issues/60)).
- Prioritize two or three next steps that address the largest limitations, rather than proposing more model complexity by default. For example, verify survey timing and coverage, improve parameter evidence, or test predictions against later independent counts.

## References

The [reference checks](REFERENCES.md) record when each source was opened and what it supports.

- Loveless, K. (2019). *2019 late winter classification of northern Yellowstone elk*. Montana Fish, Wildlife & Parks, for the Northern Yellowstone Cooperative Wildlife Working Group. [Report, p. 4](https://bloximages.chicago2.vip.townnews.com/helenair.com/content/tncms/assets/v3/editorial/2/42/242aa89c-d731-5ca3-aab4-ba9f4d9334a7/5ca685e1acd0e.pdf.pdf#page=4)
- MacNulty, D. R., Stahler, D. R., Wyman, C. T., Ruprecht, J., & Smith, D. W. (2016). *The challenge of understanding northern Yellowstone elk dynamics after wolf reintroduction*. Yellowstone Science, 24(1). [Article](https://www.nps.gov/yell/learn/ys-24-1-the-challenge-of-understanding-northern-yellowstone-elk-dynamics-after-wolf-reintroduction.htm)
- Mech, L. D. (2024). *Wolf population density: prey biomass limits via intrinsic factors*. Wildlife Biology, 2024(6), e01358. [https://doi.org/10.1002/wlb3.01358](https://doi.org/10.1002/wlb3.01358)
- Menne, M. J., Durre, I., Korzeniewski, B., McNeill, S., Thomas, K., Yin, X., Anthony, S., Ray, R., Vose, R. S., Gleason, B. E., & Houston, T. G. (2012). *Global Historical Climatology Network - Daily (GHCN-Daily), Version 3*. NOAA National Climatic Data Center, station USC00489905. [https://doi.org/10.7289/V5D21VHZ](https://doi.org/10.7289/V5D21VHZ) Accessed 30 December 2026.
- National Park Service (2025). *Elk*. Yellowstone National Park, updated 18 April 2025. [Web page](https://www.nps.gov/yell/learn/nature/elk.htm) Accessed 30 December 2026.
- Phillips, M. K., & Smith, D. W. (1997). *Yellowstone Wolf Project: Biennial report, 1995 and 1996*. National Park Service, Yellowstone Center for Resources, YCR-NR-97-4. [Report](https://www.nps.gov/yell/learn/nature/upload/wolfreport_95-96_508.pdf)
- Smith, D. W., Stahler, D. R., & Guernsey, D. S. (2005). *Yellowstone Wolf Project: Annual report, 2004*. National Park Service, Yellowstone Center for Resources, YCR-2005-02. [Report](https://www.nps.gov/yell/learn/nature/upload/wolfrpt04.pdf)
- Vucetich, J. A., Smith, D. W., & Stahler, D. R. (2005). *Influence of harvest, climate and wolf predation on Yellowstone elk, 1961–2004*. Oikos, 111(2), 259–270. [https://doi.org/10.1111/j.0030-1299.2005.14180.x](https://doi.org/10.1111/j.0030-1299.2005.14180.x)
- White, P. J., Stahler, D. R., Smith, D. W., MacNulty, D. R., & Garrott, R. A. (2024). *Northern Yellowstone elk: Resilience and adaptation to changes in management policies and the ecosystem*. National Park Service. [Book](https://www.nps.gov/yell/learn/nature/upload/ELK-BOOK-FOR-WEB_accessible.pdf)

## Figures and tables

Ready means the source file is in the repository. The tables still need to be laid out for the report. File names for missing items come from their issues, except those marked with an asterisk, which are suggestions.

| Item | Section | Backing or planned file | Status |
|---|---|---|---|
| Figure 1. Published counts | Data | [`reports/published_counts.png`](../reports/published_counts.png) | Ready |
| Table 1. Fitted parameters | Model | [`reports/fitted_parameters.csv`](../reports/fitted_parameters.csv) | Ready |
| Table 2. Parameters beside published estimates | Model | [`docs/METHODS.md`](METHODS.md#comparison-with-published-estimates) | Ready |
| Figure 2. Forecasts against published counts | Validation | [`reports/published_forecasts.png`](../reports/published_forecasts.png) | Ready |
| Table 3. Average forecast errors | Validation | [`reports/predictions.csv`](../reports/predictions.csv) | Ready |
| Table 4. Direction of forecast errors | Validation | [`reports/forecast_errors.csv`](../reports/forecast_errors.csv) | Ready |
| Table 5. Recovery of known parameters | Validation | [`reports/synthetic_recovery_seeds.csv`](../reports/synthetic_recovery_seeds.csv) | Ready |
| Table 6. Baseline and scenario settings | Scenarios | [`docs/SCENARIOS.md`](SCENARIOS.md) | Ready |
| Figure 3. Scenario paths (main figure) | Scenarios | `reports/scenarios.png`*, drawn from `reports/scenario_wolves.csv` and `reports/scenario_harvest.csv` | Missing, [#57](https://github.com/oakb1ack/Lupus/issues/57) |
| Table 7. Scenario outcomes | Scenarios | [`reports/scenario_summary.csv`](../reports/scenario_summary.csv) | Ready |
| Table 8. Sensitivity to parameters | Scenarios | [`reports/scenario_sensitivity.csv`](../reports/scenario_sensitivity.csv) | Ready |
