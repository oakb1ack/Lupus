<!-- writing: allow long-page -->
# Baseline and scenarios

**Status:** approved by both collaborators on 30 December 2026, before any scenario was run ([issue #49](https://github.com/oakb1ack/Lupus/issues/49)). Any later change needs a dated note saying why.

We will run the model with fewer wolves, then with extra elk removal, and see how the elk numbers change. This tests the model. It does not show what wolves caused in Yellowstone, and it does not predict the future.

## Baseline

Every scenario is compared with this run.

| Setting | Value |
|---|---|
| Starting state (year 0) | 1,727 elk and 60 wolves, the published 2022 counts |
| Fitted parameters | Growth, capacity, maximum kills and wolf loss from [`fitted_parameters.csv`](../reports/fitted_parameters.csv) |
| Fixed constants | Kills reach half their maximum at 5,000 elk; 0.02 wolves gained per elk killed |
| Added elk removal | 0 |
| Length | 20 years, 52 steps a year |

We start in 2022 because it is the latest year with both counts. We did not use 2014, the last fitted year, because another study estimated its elk value from nearby years. We have also already compared the model's path from 2014 with later counts.

## Scenarios

Each scenario changes one thing.

| Scenario | What changes | Baseline | Levels |
|---|---|---|---|
| A. Fewer or no wolves | Wolves in year 0 | 60 | 30 and 0 |
| B. Added elk removal | Removal rate, every year | 0 | 0.02 and 0.04 per year |

**Scenario A** changes wolves once, at the start. After that, the model decides whether 30 wolves become more or fewer. Zero wolves stay at zero.

**Scenario B** removes about 2% or 4% of the elk each year. Both rates are below the fitted growth rate of 0.053. However, the true growth rate is uncertain. If it were no higher than the removal rate, elk would decline towards zero even without wolves. The second sensitivity test includes such cases.

## What we report

- **Main result:** elk in year 20, as the difference from the baseline. Give it in animals and as a percentage of the baseline.
- **Every year:** elk and wolves.
- **Years 5, 10 and 20:** the difference from the baseline for both species.
- **Lowest point:** the smallest elk number and its year.

Report every level, even if the effect is small or surprising. Write values under one animal as "below one", not as extinction.

## Sensitivity tests

Other parameter values fit the counts almost as well, so we repeat everything with different values. Each time, we rerun the baseline with the same values.

1. **One at a time:** raise and lower each fitted parameter and fixed constant by 20%.
2. **Wider parameter sets:** use the six sets below. Each raises the total training error by less than 1%.

| Growth (per year) | Capacity (elk) | Maximum kills | Wolf loss (per year) | Why |
|---|---|---|---|---|
| 0 | fitted | fitted | fitted | Lowest growth |
| 0.105 | fitted | fitted | fitted | Highest growth within 1% |
| 0.01 | 5,000 | fitted | fitted | Lowest capacity, with its best growth |
| 0.025 | 30,000 | fitted | fitted | Highest capacity, with its best growth |
| 0.02 | 5,000 | 18 | 0.163 | Low kills, with the rest refitted |
| 0.115 | 14,400 | 33 | 0.33 | High kills, with the rest refitted |

The last two sets matter most for scenario A. Kills and wolf loss can rise or fall together and still fit well. Changing one at a time misses that.

Some sets fit elk noticeably worse. The squared elk error is 23% higher with zero growth and 38% higher with high kills. The total hides this because most of it comes from wolves. Zero growth is an extreme case, not a realistic herd.

**How we judge the results:** look at each scenario level separately. We say a scenario leads to more or fewer elk than the baseline only if every run agrees. Report the range of sizes for each test separately. These ranges are not confidence intervals.

## Where the numbers come from

| Choice | Evidence and limits |
|---|---|
| Starting counts | [Mech (2024), Table 2](https://doi.org/10.1002/wlb3.01358). The wolf count matches a National Park Service total. We found no matching survey for the elk count in the [audit](../data/AUDIT.md). Both still need review. |
| Fitted parameters | Fitted to the 1995–2014 counts. All four are uncertain. In [tests on made-up data](METHODS.md#synthetic-parameter-recovery), only capacity was recovered well. |
| Fixed constants | Assumed. We have no source for them yet ([#42](https://github.com/oakb1ack/Lupus/issues/42)). |
| Wolf levels | Half and none. They do not come from a management plan. |
| Removal rates | Hypothetical, not taken from hunting records. The fitted parameters may already include some past hunting, so scenario B adds to that. |

Every run leaves out migration, age structure, weather, other prey and other predators.

The model [forecast worse than an unchanged count](METHODS.md#forecasts-against-published-counts) in every historical comparison. The results show how this model behaves, not how many animals to expect.
