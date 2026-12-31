<!-- writing: allow long-page -->
# Lupus | Yellowstone research plan

**Current goal:** publish the [scenario report](REPORT.md) as version 1.0. The target date is 31 December 2026.

The report asks how the fitted model responds to fewer or no wolves, or to added elk removal. It does not try to show what wolves caused in Yellowstone. The [version 1.0 milestone](https://github.com/oakb1ack/Lupus/milestone/1) shows which issues are still open.

## Version 1.0

**Finish the report**

1. Plot the scenario results ([#57](https://github.com/oakb1ack/Lupus/issues/57)).
2. Write the limitations and conclusion ([#60](https://github.com/oakb1ack/Lupus/issues/60)).
3. Write the summary after we agree on the conclusion ([#68](https://github.com/oakb1ack/Lupus/issues/68)).
4. Export the report as a PDF ([#69](https://github.com/oakb1ack/Lupus/issues/69)).

**Check and release it**

1. Agree which older issues are out of scope ([#35](https://github.com/oakb1ack/Lupus/issues/35)).
2. Ask Yellowstone and Montana Fish, Wildlife & Parks how the counts were made ([#38](https://github.com/oakb1ack/Lupus/issues/38)). The report does not wait for replies.
3. Have someone other than the main author reproduce every result from a clean copy ([#63](https://github.com/oakb1ack/Lupus/issues/63)).
4. Both read the whole report, then tag version 1.0 ([#64](https://github.com/oakb1ack/Lupus/issues/64)).

## Out of scope for version 1.0

These need more data or time than this version allows. They stay open as later work.

| Topic | Issues |
|---|---|
| New species, such as bison, and other predators | [#6](https://github.com/oakb1ack/Lupus/issues/6) |
| Extra climate stations, temperature and precipitation | [#5](https://github.com/oakb1ack/Lupus/issues/5) |
| Survival of individual elk and wolves | [#3](https://github.com/oakb1ack/Lupus/issues/3), [#4](https://github.com/oakb1ack/Lupus/issues/4) |

The other older issues are [#1](https://github.com/oakb1ack/Lupus/issues/1), [#2](https://github.com/oakb1ack/Lupus/issues/2), [#7](https://github.com/oakb1ack/Lupus/issues/7) and [#17](https://github.com/oakb1ack/Lupus/issues/17). We will decide in [#35](https://github.com/oakb1ack/Lupus/issues/35) which parts of them version 1.0 needs.

## After version 1.0

Start with the largest weaknesses in the report, not with a more complex model.

- **Data:** trace the counts back to the original surveys ([#1](https://github.com/oakb1ack/Lupus/issues/1)).
- **Forecasts:** check them against the 2024 and 2025 wolf counts ([#48](https://github.com/oakb1ack/Lupus/issues/48)), and test whether including wolves improves the elk forecasts ([#74](https://github.com/oakb1ack/Lupus/issues/74)).
- **Model:** find its long-run balance point, which may help explain why modeled wolves nearly disappear ([#75](https://github.com/oakb1ack/Lupus/issues/75)).

Add new species or drivers one at a time. Keep one only if it has independent evidence and improves forecasts on the same test years.

## First experiment completed

Run `python3 -m src.drivers` offline to print the comparison and rebuild the [year-by-year predictions](../reports/driver_predictions.csv). Run `python3 -B -m unittest` for checks. Python 3.10+ needs no third-party packages.

- [Population series](../data/northern_range.csv) from [Mech 2024, Table 2](https://doi.org/10.1002/wlb3.01358). See [baseline methods](METHODS.md). Treat published annual values as indices until raw survey methods and any smoothing are verified.
- [Snow series](../data/winter.csv) from [NOAA Mammoth USC00489905](https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/USC00489905.dly). Run `python3 -m src.winter` to refresh and inspect changes before replacing the snapshot. [GHCN format](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt). Mean daily snow depth in mm from December through March ending in year t. Reject negative and quality-flagged values. Require 90% coverage. Winter 2006 has 85/121 days and is excluded from corrections. One station misses elevation and spatial variation.
- [Harvest series](../data/harvest.csv) transcribed from [Northern Yellowstone classification survey 2019, Table 4](https://bloximages.chicago2.vip.townnews.com/helenair.com/content/tncms/assets/v3/editorial/2/42/242aa89c-d731-5ca3-aab4-ba9f4d9334a7/5ca685e1acd0e.pdf.pdf#page=4). General and late season elk harvest totals for 2004–2017. Missing later values are unknown. This broader herd includes migrants outside the park. Subtracting those kills directly from the park index could double count mortality or assign it to the wrong animals.

For forecast year t+1 use counts, winter ending and harvest labelled t. This tests lagged predictive information. Report release dates remain unverified, so the experiment is retrospective. It does not test the effect of snow during the forecast year.

Keep the original equations fitted through 2014. For each species, regress log(published/original prediction) on standardized predictors using training means and standard deviations. Minimize mean squared residual plus the sum of squared slopes. This fixed ridge penalty shrinks unstable effects. Multiply the original forecast by exp(predicted log correction). Compare with an intercept alone to separate average bias from predictor effects. Corrections use nine paired training transitions or 18 snow-only transitions. They use in-sample baseline errors and can underestimate future uncertainty.

**Winter and harvest data did not improve the elk forecasts.** On the four test years with both kinds of data, the average elk error was 155 with them and 149 without. Repeating last year's count was closer than either, at 106. On the longer test, adding snow alone raised the elk error from 174 to 188. For wolves, both together also made the four-year error slightly worse, and snow alone made the longer test slightly worse. Keep the extension experimental. Earlier analysis already examined these test years, so future tuning needs fresh evaluation.
