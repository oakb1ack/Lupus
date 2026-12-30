<!-- writing: allow long-page -->
# Loba | Yellowstone research plan

## First prediction test

Can the previous year's Northern Range wolf and elk indices plus available winter and harvest information predict next year's published indices better than repeating the latest values? Treat causal questions about wolf reintroduction as a separate study requiring a defensible counterfactual.

## First experiment completed

Run `python3 -m src.drivers` offline to print the comparison and rebuild the [year-by-year predictions](../reports/driver_predictions.csv). Run `python3 -B -m unittest` for checks. Python 3.10+ needs no third-party packages.

- [Population series](../data/northern_range.csv) from [Mech 2024, Table 2](https://doi.org/10.1002/wlb3.01358). See [baseline methods](METHODS.md). Treat published annual values as indices until raw survey methods and any smoothing are verified.
- [Snow series](../data/winter.csv) from [NOAA Mammoth USC00489905](https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/USC00489905.dly). Run `python3 -m src.winter` to refresh and inspect changes before replacing the snapshot. [GHCN format](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt). Mean daily snow depth in mm from December through March ending in year t. Reject negative and quality-flagged values. Require 90% coverage. Winter 2006 has 85/121 days and is excluded from corrections. One station misses elevation and spatial variation.
- [Harvest series](../data/harvest.csv) transcribed from [Northern Yellowstone classification survey 2019, Table 4](https://bloximages.chicago2.vip.townnews.com/helenair.com/content/tncms/assets/v3/editorial/2/42/242aa89c-d731-5ca3-aab4-ba9f4d9334a7/5ca685e1acd0e.pdf.pdf#page=4). General and late season elk harvest totals for 2004–2017. Missing later values are unknown. This broader herd includes migrants outside the park. Subtracting those kills directly from the park index could double count mortality or assign it to the wrong animals.

For forecast year t+1 use counts, winter ending and harvest labelled t. This tests lagged predictive information. Report release dates remain unverified, so the experiment is retrospective. It does not test the effect of snow during the forecast year.

Keep the original equations fitted through 2014. For each species, regress log(published/original prediction) on standardized predictors using training means and standard deviations. Minimize mean squared residual plus the sum of squared slopes. This fixed ridge penalty shrinks unstable effects. Multiply the original forecast by exp(predicted log correction). Compare with an intercept alone to separate average bias from predictor effects. Corrections use nine paired training transitions or 18 snow-only transitions. They use in-sample baseline errors and can underestimate future uncertainty.

Both predictors together increased mean absolute error on the four shared test years. Snow alone also failed to improve the longer test against the original model. Keep the extension experimental. Earlier analysis already examined these test years, so future tuning needs fresh evaluation.

## Work plan for two collaborators

| Phase | Field data lead | Modelling lead | Completion check |
|---|---|---|---|
| 1. Define scope | Map park Northern Range, winter herd and HD313 boundaries. | Write forecast date, target, units, error metrics and comparisons before fitting. | Both sign off on a one-page protocol. |
| 2. Audit populations | Request original survey dates, raw counts, effort, sightability corrections and smoothing methods from Yellowstone Center for Resources and Montana FWP. | Reconcile each year against the published table. Flag imputed values and future-informed smoothing. | Every record has geography, method, date, source and uncertainty status. |
| 3. Extend drivers | Obtain pre-2004 and post-2017 district harvest by season, age and sex. Collect additional snow stations, temperature and snow water equivalent. | Build a dated join using only information available at forecast issue. Compare station coverage, document missing winters and separate herd-wide from park counts. | A reviewed input table with no silent zero fills or future information. |
| 4. Establish benchmarks | Independently check a sample of source rows. | Compare persistence, recent trend and original equations using expanding training windows. Refit all transformations within each window. | Publish one- and three-year errors by year and species on identical test windows. |
| 5. Test mechanisms | Find independent estimates of recruitment, survival, kills per wolf and migration. | Test one change at a time. Start with winter-dependent elk survival and spatially allocated harvest. Separate observation error from latent population change if data allow. | Parameters have units and evidence. Simulated data tests show which parameters can be recovered. |
| 6. Quantify uncertainty | Review anomalous winters, policy changes and population shifts. | Check interval coverage, bias, MAE, RMSE and sensitivity to missing years, lags and individual winters. | Report failures as well as improvements. Reserve genuinely unseen years for confirmation. |
| 7. Release | Document provenance, reuse permissions and limitations. | Version code and inputs, automate tests, regenerate reports from a clean checkout and label forecasts separately from scenarios. | Each collaborator can reproduce the other's results. |
| 8. Expand | Prioritize bison or other predators where matched counts and diet data exist. | Add one species at a time and rerun the same comparisons. | Keep added complexity only with independent biological support and repeatable predictive benefit. |

**First working session** agree on a forecast date and request survey metadata. Start a shared data dictionary with columns for species, spatial unit, observation date, publication date, source, method, value, uncertainty and quality flags. Exchange roles for review before fitting another model.
