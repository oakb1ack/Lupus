<!-- writing: allow long-page -->
# Final report

## Summary

We asked how simulated elk and wolf numbers in Yellowstone’s Northern Range change with fewer wolves or added elk removal. We fitted a predator–prey model to published yearly counts from 1995 to 2014, then ran it for 20 years from the 2022 counts. With no wolves, the model ended with 296% more elk than the baseline, which starts with 60 wolves. Changing the model’s inputs moved that figure between 172% and 523%. Removing elk at a rate of 0.04 per year left 52% fewer elk. The biggest limitation is that the model predicted later counts worse than repeating an earlier count. The results describe the model, not the real park.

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

**Table 1.** Published counts in the first and last years of the series and in 2014, the last year used for fitting.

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

**Table 2.** Symbols used in the equations.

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

**Table 3.** Fitted values, rounded from [`reports/fitted_parameters.csv`](../reports/fitted_parameters.csv), and the limits of the search.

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

This section asks whether the model can predict counts it was not fitted to. It cannot do so reliably: on average, it lost to the unchanged count in all four comparisons.

### Forecast errors

The model was fitted to counts through 2014 and tested on [later years](#training-and-test-years). Each forecast is compared with repeating the count it started from. Table 4 shows two measures of error, in animals. Mean absolute error (MAE) is the average size of the misses. Root mean squared error (RMSE) is similar but gives large misses more weight. Lower is better for both.

**Table 4.** Average forecast errors for elk, 2015 to 2022, and wolves, 2015 to 2023, calculated from [`predictions.csv`](../reports/predictions.csv).

| Species | Forecast | MAE | RMSE |
|---|---|---|---|
| Elk | One-year forecast | 174 | 201 |
| Elk | Repeating last year’s count | 87 | 93 |
| Elk | Forecast from 2014 | 346 | 363 |
| Elk | Repeating the 2014 count | 248 | 282 |
| Wolves | One-year forecast | 13 | 15 |
| Wolves | Repeating last year’s count | 12 | 14 |
| Wolves | Forecast from 2014 | 28 | 35 |
| Wolves | Repeating the 2014 count | 14 | 18 |

The model was closer in some single years. Its one-year forecasts beat last year’s count in 3 of 8 elk years and 3 of 9 wolf years. Its forecasts from 2014 beat the 2014 count in 2 of 8 elk years and 1 of 9 wolf years.

![Published counts, one-year forecasts and forecasts from 2014 for elk and wolves, in separate panels.](../reports/published_forecasts.png)

**Figure 2.** Published counts (solid), one-year forecasts (dashed) and forecasts from 2014 (dotted) for (A) elk and (B) wolves. Shading marks the missing 2023 elk value. Each panel has its own scale.

### Direction of the errors

**Table 5.** Average errors with their sign, from [`forecast_errors.csv`](../reports/forecast_errors.csv). A minus sign means that the forecast was too low.

| One-year forecasts | Too low | Average error (animals) | Average error (%) |
|---|---|---|---|
| Elk, training years, 1996 to 2014 | 9 of 19 | +4 | +0.2% |
| Elk, test years, 2015 to 2022 | 8 of 8 | −174 | −9.1% |
| Wolves, training years, 1996 to 2014 | 10 of 19 | +1 | +3.9% |
| Wolves, test years, 2015 to 2023 | 6 of 9 | −8 | −12.3% |

One-year elk forecasts were too low in all eight test years. Every forecast from 2014 was too low, for both species. The training years are not a fair test, because the model was fitted to them.

The methods page lists [possible reasons](METHODS.md#why-one-year-elk-forecasts-are-too-low) for the low elk forecasts. None has been tested.

### Can the fitting method find known values?

We also tested the fitting method on made-up data, where the true values are known. We created 20 sets of data with random changes in the populations and random counting errors, then fitted the model to each.

**Table 6.** True and fitted values with both kinds of random error, from [`synthetic_recovery_seeds.csv`](../reports/synthetic_recovery_seeds.csv).

| Value | True | Median fitted | Middle half of the fits |
|---|---|---|---|
| Growth | 0.2 | 0.40 | 0.30 to 0.40 |
| Capacity | 10,000 | 9,656 | 8,565 to 10,493 |
| Maximum kills | 20 | 26.7 | 22.6 to 32.3 |
| Wolf loss | 0.2 | 0.27 | 0.23 to 0.33 |

- **Capacity was recovered best.** The middle half of its fits stayed within 15% of the true value, whether the data had one or both kinds of random error.
- **Growth, maximum kills and wolf loss usually came out too high.** With both kinds of error, median growth was at the top of its search limits. Even with no random error, growth came out as 0.22 instead of 0.20.
- **Wrong values made forecasts worse.** With both kinds of error, the median five-year elk error was 494 elk with the fitted values and 238 with the true ones.

This test checks the fitting method only. It does not show that the model describes Yellowstone, or how far off our own fitted values are. It is a reason not to read them as measurements.

## Scenarios

### What we ran

Each scenario changes one thing and is compared with a baseline that keeps everything else the same.

**Table 7.** Baseline and scenario settings, from the [approved plan](SCENARIOS.md).

| Setting | Value |
|---|---|
| Starting counts | 1,727 elk and 60 wolves, published for 2022 |
| Model values | The fitted values in [`fitted_parameters.csv`](../reports/fitted_parameters.csv) and the two fixed numbers |
| Length | 20 years |
| Baseline | No other change |
| Scenario A | Start with 30 or 0 wolves |
| Scenario B | Remove elk at a rate of 0.02 or 0.04 per year, every year |

In scenario A, only the starting number of wolves is set. The model then decides whether they increase or decline. The removal rates in scenario B are hypothetical and do not come from hunting records.

### First results

These are the first runs of the [approved plan](SCENARIOS.md). The [sensitivity tests](#sensitivity-tests) below check how much they depend on the parameter values. They show how this model behaves, not what would happen in Yellowstone.

**Table 8.** Scenario outcomes, rounded from [`scenario_summary.csv`](../reports/scenario_summary.csv).

| Run | Elk in year 20 | Difference from baseline | Lowest elk (year) | Wolves in year 20 |
|---|---|---|---|---|
| Baseline, 60 wolves | 954 | | 760 (11) | 2.4 |
| A. 30 wolves | 1,830 | +875 (+92%) | 1,382 (7) | 2.6 |
| A. No wolves | 3,781 | +2,827 (+296%) | 1,727 (0) | 0 |
| B. Removal rate 0.02 | 664 | −290 (−30%) | 608 (13) | 1.9 |
| B. Removal rate 0.04 | 459 | −495 (−52%) | 458 (18) | 1.6 |

![Simulated elk and wolves over 20 years for the baseline and four scenario levels, and the range of year 20 elk differences in the sensitivity tests.](../reports/scenarios.png)

**Figure 3.** Simulations, not observations or forecasts. Every run starts from the published 2022 counts of 1,727 elk and 60 wolves, unless it changes the wolves. The left panels show (A) elk and (C) wolves when the model starts with 30 or no wolves. The right panels show (B) elk and (D) wolves when elk are removed at a rate of 0.02 or 0.04 per year. Panel (E) shows how far elk in year 20 are above or below the baseline. Diamonds use the fitted values, and bars show the lowest and highest results in each [sensitivity test](#sensitivity-tests). The bars are not confidence intervals.

The size of the difference changes over time.

**Table 9.** Differences from the baseline over time, from [`scenario_wolves.csv`](../reports/scenario_wolves.csv) and [`scenario_harvest.csv`](../reports/scenario_harvest.csv). A plus sign means more animals than the baseline in the same year.

| Difference from baseline | Elk, year 5 | Elk, year 10 | Elk, year 20 | Wolves, year 5 | Wolves, year 10 | Wolves, year 20 |
|---|---|---|---|---|---|---|
| A. 30 wolves | +496 | +645 | +875 | −13.3 | −4.2 | +0.2 |
| A. No wolves | +1,227 | +1,863 | +2,827 | −29.6 | −12.7 | −2.4 |
| B. Removal rate 0.02 | −88 | −133 | −290 | −0.5 | −0.7 | −0.4 |
| B. Removal rate 0.04 | −167 | −242 | −495 | −1.0 | −1.4 | −0.8 |

**Fewer or no wolves.** In this model, starting with fewer wolves leaves more elk in every later year. With no wolves, elk grow from the start. With 30, they first fall and then recover.

**Added elk removal.** In this model, removing more elk leaves fewer elk and slightly fewer wolves.

**Wolves nearly disappear in every run that starts with them.** Even the baseline falls from 60 wolves to about 2. Published wolf counts did not do this: they rose from 42 in 2014 to 69 in 2023. This is a reason to doubt the baseline as a picture of the real park.

The yearly numbers are in [`scenario_wolves.csv`](../reports/scenario_wolves.csv) and [`scenario_harvest.csv`](../reports/scenario_harvest.csv). The methods page gives the [command that rebuilds Figure 3](METHODS.md#scenario-figure).

### Sensitivity tests

We repeated both scenarios with 18 other sets of values: 12 that change one input by 20%, and the six wider sets in the [plan](SCENARIOS.md#sensitivity-tests). Each run is compared with a baseline that uses the same values.

**The direction held in every run.** Fewer wolves always meant more elk than the baseline, and added removal always meant fewer. This was [expected](#why-the-scenarios-behave-this-way) and is not strong evidence about Yellowstone.

**The size of the wolf effect is uncertain. The size of the removal effect barely changes.** Table 10 shows the ranges.

**Table 10.** Difference in year 20 elk from the baseline, from [`scenario_sensitivity.csv`](../reports/scenario_sensitivity.csv).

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

### Why the scenarios behave this way

These explanations come from how the model is built. They are not findings about Yellowstone.

- **The directions are expected.** The model's equations have both wolves and removal reduce elk.
- **Wolves decline because there are too few elk.** With the fitted values, wolves hold steady only if they kill about 12 elk per wolf per year. That takes about 4,600 elk, and no run that included wolves had that many.
- **Fewer wolves at the start can mean slightly more at the end.** The run that starts with 30 wolves keeps more elk, so its wolves decline more slowly than in the baseline.
- **Removal may count some hunting twice.** The fitted values may already include the effect of past hunting.

## Limitations

Each limit below affects how far the scenario results can be trusted.

### The data

We do not know how the elk values were surveyed, what area they cover, or whether they were smoothed or corrected. If the area is only the park, the model reads elk that moved away as elk that died. If the values were smoothed, neighboring years are not separate evidence, and the fit rests on less information than it seems to.

We also could not confirm when each value was released. Our forecast test therefore uses past data, but does not show what someone could have predicted at the time.

The scenarios depend on these counts twice: the model is fitted to them, and every run starts from the 2022 values.

### What the model leaves out

- **Migration.** Elk cannot leave or arrive, although most of the herd now winters outside the park ([White et al. (2024)](https://www.nps.gov/yell/learn/nature/upload/ELK-BOOK-FOR-WEB_accessible.pdf)).
- **Age structure.** Every elk is treated the same. In reality, losing elk of breeding age affects the herd more than losing old ones.
- **Weather.** Every year has the same conditions, with no hard winters or droughts.
- **Other prey.** Wolves in the model can eat only elk. Real wolves also eat other animals, including bison ([White et al. (2024)](https://www.nps.gov/yell/learn/nature/upload/ELK-BOOK-FOR-WEB_accessible.pdf)), so the model may make them decline too quickly.
- **Other predators.** Bears and cougars also kill elk, but the model has no separate place for them.
- **Hunting.** Past hunting is not in the fit. The fitted growth and kill rates may have absorbed some of its effect, and some of the effect of bears and cougars.

A scenario therefore changes one part of a simplified system. It does not reproduce Yellowstone.

### The fitted values

Several sets of values fit the counts almost equally well, but give scenario effects of different sizes. With no wolves, elk in year 20 were between 172% and 523% above the baseline, depending on the values used. The counts alone cannot tell us which size is right.

The true uncertainty could be larger. Our tests cover only the values we chose, and all of them use the same equations. Two of the model’s numbers are assumptions with no direct published source.

### Prediction

The model lost to an unchanged count in all four [forecast comparisons](#forecast-errors), and those forecasts looked at most nine years ahead. The scenarios run for 20 years. Wolves also nearly disappear in the baseline, which published counts do not show. Every scenario is measured against that baseline, so its problems carry over to the results.

## Conclusion

### Answer to the research question

**In this model, fewer wolves lead to more elk, and added removal leads to fewer.** After 20 years, elk were 92% above the baseline when starting with 30 wolves and 296% above it with none. Removal rates of 0.02 and 0.04 per year left 30% and 52% fewer elk. These directions held in every sensitivity run, but they follow from the model’s equations. The size of the wolf effect is uncertain: with no wolves, the increase ranged from 172% to 523%. The removal results moved by only a few percentage points. These results describe the model, not Yellowstone, and do not show how much wolves changed elk numbers there.

They should not be used to predict either population or to set hunting levels. The numbers are in [`scenario_summary.csv`](../reports/scenario_summary.csv) and [`scenario_sensitivity.csv`](../reports/scenario_sensitivity.csv).

### Next steps

These come before adding more detail to the model.

1. **Find out how the counts were made.** Ask Yellowstone and Montana wildlife staff for survey dates, areas, raw counts and corrections ([#38](https://github.com/oakb1ack/Lupus/issues/38)).
2. **Find better evidence for how many elk wolves kill when elk are scarce.** Maximum kills is one of the inputs that changes the wolf scenario most, and low kill rates may explain why modeled wolves nearly disappear. The evidence should come from field studies, not from refitting the same counts.
3. **Test the model on new counts.** Compare its forecasts with counts from after 2023, once their methods are known to match ([#48](https://github.com/oakb1ack/Lupus/issues/48)).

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

Ready means the source file is in the repository. The tables still need to be laid out for the report.

| Item | Section | Backing or planned file | Status |
|---|---|---|---|
| Figure 1. Published counts | Data | [`reports/published_counts.png`](../reports/published_counts.png) | Ready |
| Table 1. Counts in three years | Data | [`data/northern_range.csv`](../data/northern_range.csv) | Ready |
| Table 2. Symbols | Model | [`docs/METHODS.md`](METHODS.md#model-assumptions) | Ready |
| Table 3. Fitted parameters | Model | [`reports/fitted_parameters.csv`](../reports/fitted_parameters.csv) | Ready |
| Figure 2. Forecasts against published counts | Validation | [`reports/published_forecasts.png`](../reports/published_forecasts.png) | Ready |
| Table 4. Average forecast errors | Validation | [`reports/predictions.csv`](../reports/predictions.csv) | Ready |
| Table 5. Direction of forecast errors | Validation | [`reports/forecast_errors.csv`](../reports/forecast_errors.csv) | Ready |
| Table 6. Recovery of known parameters | Validation | [`reports/synthetic_recovery_seeds.csv`](../reports/synthetic_recovery_seeds.csv) | Ready |
| Table 7. Baseline and scenario settings | Scenarios | [`docs/SCENARIOS.md`](SCENARIOS.md) | Ready |
| Figure 3. Scenario paths (main figure) | Scenarios | [`reports/scenarios.png`](../reports/scenarios.png) | Ready |
| Table 8. Scenario outcomes | Scenarios | [`reports/scenario_summary.csv`](../reports/scenario_summary.csv) | Ready |
| Table 9. Scenario differences over time | Scenarios | [`reports/scenario_wolves.csv`](../reports/scenario_wolves.csv), [`reports/scenario_harvest.csv`](../reports/scenario_harvest.csv) | Ready |
| Table 10. Sensitivity to parameters | Scenarios | [`reports/scenario_sensitivity.csv`](../reports/scenario_sensitivity.csv) | Ready |
