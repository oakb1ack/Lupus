# Baseline and scenarios

**Status:** proposed for [issue #49](https://github.com/oakb1ack/Lupus/issues/49). Both collaborators approve this page in PR review before any scenario is run. Later changes need a dated note giving the reason.

These are experiments on the model. They do not show what wolves caused in Yellowstone, and they are not forecasts.

## Baseline

| Setting | Value |
|---|---|
| Starting state (year 0) | 1,727 elk and 60 wolves, the published 2022 counts |
| Fitted parameters | Growth, capacity, maximum kills and wolf loss as saved in [`fitted_parameters.csv`](../reports/fitted_parameters.csv) |
| Fixed constants | Half-saturation 5,000 elk; 0.02 wolves gained per elk killed |
| Added elk removal | 0 |
| Length | 20 years, 52 steps a year |

We start in 2022 because it is the latest year with both counts. We rejected 2014, the last fitted year, because a comparison study interpolated its elk value. The model's path from 2014 has also already been compared with later counts.

## Scenarios

Each run changes one input and is compared with the same baseline.

| Scenario | Input changed | Baseline | Levels |
|---|---|---|---|
| A. Fewer or no wolves | Wolves in year 0 | 60 | 30 and 0 |
| B. Added elk removal | Removal rate `h`, every year | 0 | 0.02 and 0.04 per year |

- **A** is a one-time change. Afterwards wolves follow the model equation, so 30 can rise or fall and 0 stays at 0.
- **B** acting alone would remove about 2.0% or 3.9% of elk a year. Both rates are below fitted growth (0.053), but the counts only loosely determine growth. If growth were at or below the removal rate, elk would decline towards zero even without wolves. The wider sensitivity test includes such cases.

## Outputs

- **Main result:** elk in year 20, as scenario minus baseline, in animals and as a percentage of the baseline.
- **Also report:** both species every year, their differences at years 5, 10 and 20, and the lowest elk number with its year.
- **Sensitivity:** run both tests below, rerunning the baseline with the same changed values. Judge each scenario level separately: its direction holds only if the main result keeps its sign in every run. Report the range of sizes for each test separately.

Report every level, including small or unexpected effects. Describe values below one animal as "below one", not as extinction.

### Sensitivity tests

1. **One at a time:** change each fitted parameter and fixed constant by ±20%.
2. **Wider parameter sets:** use the six sets below. Each raises the total training error by less than 1%, so the fit barely separates them from the fitted values ([#73](https://github.com/oakb1ack/Lupus/issues/73)).

| Growth (per year) | Capacity (elk) | Maximum kills | Wolf loss (per year) | Why |
|---|---|---|---|---|
| 0 | fitted | fitted | fitted | Lowest growth |
| 0.105 | fitted | fitted | fitted | Highest growth within 1% |
| 0.01 | 5,000 | fitted | fitted | Lowest capacity searched, with its best growth |
| 0.025 | 30,000 | fitted | fitted | Highest capacity searched, with its best growth |
| 0.02 | 5,000 | 18 | 0.163 | Low kills, with the other three refitted |
| 0.115 | 14,400 | 33 | 0.33 | High kills, with the other three refitted |

The last two matter most for scenario A. Kills and wolf loss can rise or fall together and still fit well, which changing one at a time misses.

Zero growth is an extreme case, not a realistic herd. It raises the squared elk error by 23%, and the high-kills set raises it by 38%, but wolves supply most of the total error. These sets are test cases, not a confidence interval.

## What stays the same, and the evidence

| Assumption | Evidence and limits |
|---|---|
| Starting counts | [Mech (2024), Table 2](https://doi.org/10.1002/wlb3.01358). The wolf value matches an NPS pack total. The elk value has no matching survey in the [audit](../data/AUDIT.md), and both await review. |
| Fitted parameters | Fitted to 1995–2014 counts only. [Synthetic tests](METHODS.md#synthetic-parameter-recovery) recover capacity best and the other three unreliably. In the Yellowstone fit, all four are loosely determined. |
| Fixed constants | Illustrative. No source is recorded yet ([#42](https://github.com/oakb1ack/Lupus/issues/42)). |
| Wolf levels | Chosen as half and none, not taken from a management plan. |
| Removal levels | Hypothetical, not estimated from harvest records. The fitted rates may already include some past hunting, so B means removal added to whatever they contain. |
| Left out of every run | Migration, age structure, weather, other prey and other predators. |

The model [forecast worse than an unchanged count](METHODS.md#forecasts-against-published-counts) in every historical comparison. Read the results as how this model responds, not as expected animal numbers.
