<!-- writing: allow long-page -->
# Model and validation methods

## Model assumptions

E and W are elk and wolf abundances. Time is in years. The model takes 52 steps a year, holding each population's per capita rate constant during a step.

- Each wolf kills q = m E / (E + 5000) elk per year. At 5,000 elk the kill rate is half its maximum m.
- Elk change at dE/dt = r E (1 − E/K) − q W − h E. Growth slows as elk approach carrying capacity K.
- Optional elk removal h is a continuous rate per elk per year, set with `elk_removal` in `advance`. It defaults to zero. Acting alone, a rate of 0.1 removes 1 − exp(−0.1), about 9.5% of elk in a year. It is a hypothetical scenario input. Do not fit it to the harvest records, which cover a wider herd than the elk index.
- Wolves change at dW/dt = W (0.02 q − loss). The model assumes one additional wolf per 50 elk killed. Loss is a continuous annual rate.
- The comparison sets W to zero and keeps every other input identical.

The four fitted values describe the published series. The two fixed constants are assumptions. Fractional animals represent continuous abundance, so a rounded zero can recover. Hunting is excluded unless a removal rate is set. There is no migration, age structure, weather, other prey or other predator. The gap between scenarios measures the effect of wolves under these assumptions only.

`project` in `src/scenarios.py` repeats `advance` for a chosen number of years and returns every year, starting with the initial state. `compare` subtracts a baseline path from a scenario path year by year. Both paths are deterministic and carry no uncertainty.

## Worked example

### What the four parameters do

- **Growth** (r, per year) is how fast the elk herd would grow with plenty of room and no wolves. At 0.18, a small herd grows by about 20% a year, because exp(0.18) ≈ 1.197.
- **Capacity** (K, elk) is the herd size at which growth stops. Growth slows as the herd approaches it, and a herd above it shrinks even without wolves.
- **Maximum kills** (m, elk per wolf per year) is the most elk one wolf would kill in a year if elk were unlimited. Actual kills are lower: half the maximum at 5,000 elk and two-thirds at 10,000.
- **Wolf loss** (loss, per year) is how fast wolves would decline with no elk to eat. At 0.25, about 22% are lost in a year, because exp(−0.25) ≈ 0.779.

### One weekly step by hand

Start with E = 10,000 elk and W = 50 wolves. Use growth 0.18, capacity 16,000, maximum kills 24 and loss 0.25. These are illustrative values, not the [fitted parameters](../reports/fitted_parameters.csv).

The model works with yearly rates per animal, then applies 1/52 of each rate for one step. Both rates use the populations at the start of the step.

1. **Kills per wolf.** q = 24 × 10,000 / (10,000 + 5,000) = 16 elk per year.
2. **Elk growth.** 0.18 × (1 − 10,000/16,000) = 0.18 × 0.375 = 0.0675 per year.
3. **Elk killed by wolves.** 16 × 50 = 800 elk per year. Per elk, that is 800 / 10,000 = 0.08 per year.
4. **Net elk rate.** 0.0675 − 0.08 = −0.0125 per year. Wolves remove slightly more elk than growth adds.
5. **Net wolf rate.** 0.02 × 16 − 0.25 = 0.32 − 0.25 = 0.07 per year. Wolves gain more from kills than they lose.
6. **Elk after one step.** 10,000 × exp(−0.0125/52) = 10,000 × 0.9997596 = 9,997.60 elk.
7. **Wolves after one step.** 50 × exp(0.07/52) = 50 × 1.0013471 = 50.07 wolves.

In one week the model loses about 2.4 elk and gains about 0.07 wolves. Fractions are expected because the model treats abundance as continuous.

### Check against Python

`advance` returns a whole year, so its result cannot be compared with one weekly step. Setting `steps=1` does not help, because that takes the whole year in a single step. Instead, this code calculates the weekly step from the equations, then repeats it 52 times to compare with `advance`. Run it with `python3` from the repository root.

```python
from math import exp
from src.model import advance

def weekly_step(elk, wolves):
    kills_per_wolf = 24 * elk / (elk + 5000)
    elk_rate = 0.18 * (1 - elk / 16000) - kills_per_wolf * wolves / elk
    wolf_rate = 0.02 * kills_per_wolf - 0.25
    return elk * exp(elk_rate / 52), wolves * exp(wolf_rate / 52)

state = (10000, 50)
for week in range(1, 53):
    state = weekly_step(*state)
    if week in (1, 52):
        print(f'Week {week}: {state[0]:,.2f} elk, {state[1]:.2f} wolves')

elk, wolves = advance((10000, 50), (0.18, 16000, 24, 0.25), steps=52)
print(f'advance: {elk:,.2f} elk, {wolves:.2f} wolves')
```

```text
Week 1: 9,997.60 elk, 50.07 wolves
Week 52: 9,852.05 elk, 53.59 wolves
advance: 9,852.05 elk, 53.59 wolves
```

Week 1 matches the hand calculation, and week 52 matches `advance`. The yearly elk loss of about 148 is more than 52 times the first week's 2.4, because the rates are recalculated every week as wolves increase and elk decline. `tests/test_worked_example.py` runs this code and checks the numbers.

## Published counts

![Published Northern Range elk and wolf counts by year, in separate panels. Elk have no 2023 value.](../reports/published_counts.png)

**Caption.** Published Northern Range counts of (A) elk, 1995–2022, and (B) wolves, 1995–2023. Shading marks the missing 2023 elk value. Each panel has its own scale. Source: Mech (2024), Table 2.

The published elk count fell from 16,274 in 1995 to 1,727 in 2022, a drop of 89%, with 2017 the only year that rose. Most of the fall came before 2012, and the count changed much less from year to year after that. The published wolf count rose from 21 in 1995 to 98 in 2003, then reached a second high of 94 in 2007. It fell to 34 by 2012 and has varied between 33 and 79 since, ending at 69 in 2023.

These sentences describe the published values and do not say what caused them. The missing 2023 elk value is left as a gap. Plotting requires Matplotlib. To rebuild this one, run:

```sh
python3 -m pip install -r requirements-plots.txt
python3 -m src.plot_counts
```

### Figure checks

[Lupus guide](README.md) · [Equations and units](MODEL.md) · [Experiment gallery](GALLERY.md)

All report figures share one format, set in `src/figures.py`. The heavy rules, bold headings and map colors follow the [Unigrid](https://www.nps.gov/subjects/hfc/a-brief-history-of-the-unigrid.htm), Massimo Vignelli's layout for national park brochures. With the plotting package installed, run `python3 -m src.lint_figures` to list any problems.

| Rule | What each figure needs | Basis |
|---|---|---|
| `size` | 7.5 inches wide, at most 8.75 high | PLOS maximum |
| `resolution` | 300 dots per inch | PLOS |
| `title-in-image` | Title and source in the caption, not the image | PLOS, Cambridge |
| `text-size` | Text from 8 to 12 points | PLOS |
| `font` | One font, Libre Franklin | Project choice |
| `line-width` | Lines at least 1 point wide | Cambridge |
| `contrast` | Contrast of 3 for lines and 4.5 for text against white or its opaque backing | WCAG |
| `color-only` | Lines in a panel that differ by style or marker, not only color | Cambridge advice on color blindness, made stricter |
| `background` | Plain white background | Cambridge |
| `panel-letter` | A, B and so on at the start of each panel title | Both papers below |
| `axis-label` | A label for every axis; panels may share one | Both papers below |
| `frame` | No top or right border | Project choice |
| `count-axis` | Axes labelled "Number of" start at zero | Project choice |
| `series-style` | The same data drawn the same way in every figure | Project choice |
| `legend-cover`, `text-overlap`, `text-cut-off` | Nothing hidden or cut off | Readability |
| `caption` | Alt text and a caption that describes each panel letter | PLOS |
| `file` | A saved image with the right size, drawn by a `src/plot_*.py` module | Reproducibility |

The limits come from the [PLOS figure rules](https://journals.plos.org/plosone/s/figures), the [Cambridge artwork guide](https://cambridge.org/core/services/authors/journals-artwork-guide) and WCAG contrast rules for [graphics](https://www.w3.org/WAI/WCAG21/Understanding/non-text-contrast.html) and [text](https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum.html). Journals differ, so check the target journal before submitting. PLOS also requires TIFF or EPS files and Arial, Times or Symbol. We keep PNG files for the web. Libre Franklin is in [assets/fonts](../assets/fonts/OFL.txt) under the SIL Open Font License, so figures look the same on every computer.

We also compared the format with figures in two published studies of Yellowstone-area elk: [Tallian et al. (2017)](https://qanr.usu.edu/wild/labs/macnulty-lab/files/tallian-et-al-2017-functional-ecology.pdf#page=5), Figs. 2 and 3, and a [2014 study of elk and wolf colonization](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0102330), Figs. 1 and 4. Both use lettered panels, labelled axes and no overall title in the image. Both also show 95% intervals around fitted lines. Our forecasts have no intervals yet, and this check does not look for them.

The checks cover lines and text. They do not check the contrast of bars, shaded bands or scatter points, whether the saved image matches the latest data, or whether a figure is the right one for its point. Look at each figure before committing it.

To add a figure, create `src/plot_<name>.py` with `FIGURE`, the PNG path, and `build()`, which returns the figure. The check finds it automatically.

## Historical test

Run `python3 -m src.validate` to print the fitted parameters and error scores and regenerate [the forecasts](../reports/predictions.csv) and [the fitted parameters](../reports/fitted_parameters.csv). No packages required.

[Input data](../data/northern_range.csv) transcribed from [Mech (2024), Table 2](https://nsojournals.onlinelibrary.wiley.com/doi/full/10.1002/wlb3.01358), credited to Yellowstone Center for Resources, NPS. Year labels follow the table. The missing 2023 elk entry stays blank. Treat the values as Northern Range indices. The table does not establish that elk observations are independent raw surveys or exclude smoothing using later years. Do not substitute park-wide wolf counts or whole-herd elk counts. [NPS describes detection and migration issues](https://www.nps.gov/yell/learn/nature/elk.htm).

The Python model uses the 52 steps and two fixed constants described above. Bounded coordinate search from three starting points fits the four remaining rates and capacity parameters within fixed bounds (`src/model.py`), minimizing summed squared log forecast errors over 19 one-year transitions ending in 1996–2014. The saved parameters are rounded to six significant digits so the file is identical across platforms. The forecasts use the unrounded values. These are effective coefficients, not field measurements. Several parameter combinations could explain similar changes.

`src.validate` prints a warning when a fitted parameter is at one of its limits. That usually means the data did not determine its value, though the limit could also be too tight. The current fit gives no warning, but this alone does not show that its values are well determined.

Predictions start in 2015. One-year predictions use the previous published pair. Recursive predictions use only the 2014 pair. Each is compared with keeping its own starting counts unchanged. MAE averages absolute errors in animals. RMSE gives more weight to large errors. The short, correlated series does not support precise uncertainty estimates or causal conclusions. This retrospective test assesses prediction of published values only.

### How growth and capacity trade off

![Contour map of training error for growth from 0 to 0.4 and capacity from 5,000 to 30,000 elk. A green band of low error runs across every capacity.](../reports/fit_surface.png)

**Caption.** Increase in the total training error, 1995–2014, compared with the fitted parameters. The circle marks the fitted growth and capacity. The dashed line shows the best growth value for each capacity. Maximum kills and wolf loss stay at their fitted values.

There is one lowest point, but it lies in a long, flat valley rather than a clear dip. Total error stays within 1% of the minimum for some growth value at every capacity tested, and at the fitted capacity for any growth from 0 to 0.105 a year.

This is only one slice of the problem. Letting maximum kills and wolf loss change too could only make the valley wider.

The valley is so flat partly because wolves supply 96% of the total error, and growth and capacity barely affect one-year wolf forecasts. Elk errors are more informative. Setting growth to zero raises the squared elk error by 23%, although the total rises by less than 1%. So the elk counts do favor some growth, but the fit gives that evidence little weight. Treat the fitted growth and capacity as loosely determined.

With the [plotting package](#published-counts) installed, run `python3 -m src.plot_fit_surface` to rebuild the figure.

Run `python3 -m unittest` for model and historical checks. Future model comparisons should use rolling forecast origins and reserve new survey years for independent confirmation. Prioritize survey dates, coverage, detectability, winter severity and harvest before fitting additional species.

See the [winter and hunting comparison](../reports/driver_predictions.csv) and [data source notes](../data/README.md).

### Forecasts against published counts

![Published counts, one-year forecasts and forecasts from 2014 for elk and wolves, in separate panels.](../reports/published_forecasts.png)

**Caption.** Published counts (solid), one-year forecasts (dashed) and forecasts made from the 2014 counts alone (dotted), for (A) elk, 2015–2022, and (B) wolves, 2015–2023. Shading marks the missing 2023 elk value. Each panel has its own scale. Parameters were fitted to 1995–2014. Published counts: Mech (2024), Table 2. An unchanged count was closer on average in every comparison. For one-year forecasts, the mean absolute error is 174 elk against 87 when repeating the previous count, and 13 wolves against 12. For forecasts from 2014, it is 346 elk against 248 when repeating the 2014 count, and 28 wolves against 14.

With the [plotting package](#published-counts) installed, run `python3 -m src.plot_forecasts` to rebuild the figure from the committed forecasts.

### Why one-year elk forecasts are too low

Run `python3 -m src.forecast_errors` after `src.validate` to rebuild the [signed errors by year](../reports/forecast_errors.csv). Errors are prediction minus published, so a negative value is an underestimate. Test errors come from the saved forecasts. Training errors use the same parameters, fitted through 2014. Nothing is refitted to the test years.

| Elk forecasts | Years | Too low | Mean error | Mean error (%) | Published yearly change (%) | Forecast yearly change (%) |
|---|---|---|---|---|---|---|
| Training, 1996–2014 | 19 | 9 | +4 | +0.2 | −9.9 | −9.9 |
| of which 1996–2003 | 8 | 2 | +109 | +1.0 | −8.9 | −8.0 |
| of which 2004–2008 | 5 | 5 | −334 | −6.5 | −9.5 | −15.4 |
| of which 2009–2012 | 4 | 0 | +246 | +8.1 | −15.2 | −8.5 |
| of which 2013–2014 | 2 | 2 | −53 | −2.4 | −4.5 | −6.8 |
| Test, 2015–2022 | 8 | 8 | −174 | −9.1 | −2.8 | −11.8 |

The low forecasts did not start exactly at the 2014 cutoff. Elk forecasts are too low every year from 2013, although the 2013 and 2014 errors are small. An earlier run of low forecasts covers 2004–2008. Training errors average out near zero, but fitting pushes them that way, so this is not evidence that the model was unbiased. Errors in neighboring years tend to share a sign, so the eight test years are not eight independent failures.

In the test years the published index fell by about 3% a year while the model kept forecasting falls of about 12%, close to the training average. Wolf forecasts are less one-sided: 6 of 9 test years are too low, with a mean error of −8 wolves.

The following are hypotheses. None has been tested here, and more than one could apply.

- **Predation is too strong when elk are scarce.** In the model, the risk to each elk from each wolf is highest at low elk numbers. The largest percentage error (−18% in 2021) follows the highest wolf count in the test period (79 in 2020). Eight years are too few to establish a relationship.
- **Wolves use more of other prey.** Elk made up 87% of [detected wolf kills](../data/wolf_kills.csv) in 2000, 65% in 2014 and 58% in 2022. The model has no other prey. These detections cover the whole project area and are not kill rates.
- **Hunting losses are built into the fitted rates.** The fit does not include hunting, so it may have counted it as predation or slow growth. The late-season harvest in the [baseline records](../data/harvest.csv) fell from 457 in 2004 to zero from 2010. These records cover a wider herd than the elk index.
- **The elk index changed.** Migration, detection or processing could make later published values steadier. The [data audit](../data/AUDIT.md) has not established how the index was produced.

Testing these needs independent evidence or new survey years. Do not choose between them by retuning the model on 2015–2022.

## Scenario figure

With the [plotting package](#published-counts) installed, run `python3 -m src.plot_scenarios` to rebuild [Figure 3 of the report](REPORT.md#first-results). It draws the committed scenario and sensitivity files and does not rerun the model.

## Comparison with published estimates

A model can match the counts and still use unrealistic numbers. This section compares the four fitted values and the two fixed constants with published ones.

**Main finding.** Wolf loss agrees well with field data. Kill rates agree while elk were plentiful, but the model's rate falls too far once elk are scarce. That helps explain why wolves nearly disappear in our [scenario runs](REPORT.md#first-results).

| Value in the model | Closest published evidence | Do they agree? |
|---|---|---|
| Growth, 0.053 per year (about 5% a year) | Counts rose about 17% a year from 1969 to 1975, or 0.157 per year [1] | No. The model is about a third of this. |
| Capacity, 10,312 elk | We found no published figure. About 19,000 elk were counted in 1994, when some biologists thought the herd was near its limit [2] | No. The model looks low. |
| Maximum kills, 24.8 elk per wolf per year | No measured maximum. Actual kill rates are compared below. | Cannot be checked directly |
| Wolf loss, 0.239 per year (about 21% a year) | About 20% of collared wolves died each year, ranging from 9% to 43% [3] | Yes |
| Half-saturation, 5,000 elk | None found for Yellowstone | No evidence. Lower values [fit the counts worse](#test-of-lower-half-saturation-values). |
| Conversion, 0.02 wolves per elk killed | None found. Our rough check gives 0.019 to 0.023. | Plausible, but weak evidence |

### Kill rates

The maximum is a limit that wolves never reach in the model, so we compare actual kill rates. The model column uses the average published elk count for each period.

| Period | Average elk count | Model, elk per wolf per year | Published, elk per wolf per year |
|---|---|---|---|
| 1995–2000 | 13,852 | 18.2 | 21.9 [4] |
| 2001–2004 | 8,439 | 15.6 | 13.4 [4] |
| 2015–2022 | 1,931 | 6.9 | About 12 [5] |

The first two published values were 1.8 and 1.1 elk per wolf per 30 days in winter. We multiplied by 365/30. Winter rates may not hold all year, so treat these as rough. The third is an annual figure based on winter kill rates. Its source says kills fell from about 18 to 12 as bison increased, without giving exact years, so matching it to 2015–2022 is our assumption.

This gap matters. In the model, wolves need to kill about 12 elk each per year to hold steady, which takes about 4,600 elk. At the 1,727 elk counted in 2022, each modelled wolf kills only 6.4. A smaller half-saturation would keep kill rates higher when elk are scarce, so we [tested lower values](#test-of-lower-half-saturation-values). None passed.

### How the other values were compared

- **Growth.** A yearly increase of 17% equals a continuous rate of ln(1.17) = 0.157. That period had no wolves and little hunting, and counts may also have risen for other reasons. Our fit covers years with hunting, bears and cougars, which the model leaves out. The fitted rate probably includes some of their effect.
- **Capacity.** The 1994 count missed some elk. The source suggests the true number may have been about 25,000. The model's value describes the declining index after 1995, not how many elk the land can feed.
- **Wolf loss.** A yearly death rate of 20% equals a continuous rate of −ln(1 − 0.20) = 0.223. It covers collared wolves and leaves out pups that die in summer. The model's loss also has to cover wolves that leave. A later [master's thesis](https://t4awstest.cc.ic.ac.uk/media/imperial-college/faculty-of-natural-sciences/department-of-life-sciences/public/postgraduate/masters/cmee/SurvivalOfAnExploitedGreyWolfPopulationInYellowstone.pdf#page=3) found lower survival in the park: 74% a year in 2005–2007 and 61% in 2008–2010. Those equal loss rates of 0.305 and 0.488, so loss was not constant.
- **Half-saturation.** We found no estimate in numbers of elk. In [Banff National Park](https://www.umt.edu/ungulate-ecology-lab/files/pe_hebblewhite_ratiodependencewolfelk_2013.pdf#page=7), kill rates were best described by the number of elk per wolf, not the number of elk alone. The choice between models was uncertain, but our equation may have the wrong form as well as the wrong number.
- **Conversion.** Early wolf numbers in the park grew about 20% a year [6]. Adding back 20% deaths gives a gain of 0.182 + 0.223 = 0.405 per year. Dividing by 18 to 21.9 elk per wolf gives 0.019 to 0.023. This mixes different areas and years, so it shows only that 0.02 is reasonable.

### Test of lower half-saturation values

We tested whether kills should reach half their maximum at fewer than 5,000 elk. The [approved plan](KILL_RATE_PLAN.md) set the values and the pass rules before anything was fitted.

**None of the lower values passed, so the plan says to keep 5,000.** Three of the four match published kill rates better, but all four fit the 1995–2014 counts worse than the plan allows.

| Half-saturation (elk) | Training error compared with 5,000 | Average kill rate gap | At a search limit? | Wolves lost a year | Passes? |
|---|---|---|---|---|---|
| Rule | At most +1% | Below 23% | No | 9% to 43% | All four |
| 500 | +7.8% | 40% | Yes, capacity | 13% | No |
| 1,000 | +6.3% | 21% | No | 19% | No |
| 2,000 | +3.7% | 18% | No | 22% | No |
| 3,000 | +2.1% | 21% | No | 22% | No |
| 5,000 |  | 23% | No | 21% | Current value |

This does not show that 5,000 is right. We still have no source for it, and we did not test higher values. It shows that lower values make this model fit the counts worse.

The 1% limit was a judgement call, and it decided the result for three values. A limit of 2.1% would have let 3,000 pass, and 3.8% would have let 2,000 pass. We set the limit first, so we are not changing it now.

#### Forecasts and baseline

The plan says to report these results but not use them to choose. Forecast errors are average misses for 2015–2022 (elk) and 2015–2023 (wolves). The last two columns are the baseline scenario after 20 years.

| Elk at half the maximum | Kill rate at the 2014 elk count | One-year error, elk | One-year error, wolves | Error from 2014, elk | Error from 2014, wolves | Baseline elk | Baseline wolves |
|---|---|---|---|---|---|---|---|
| 500 | 8.0 | 284 | 12 | 942 | 17 | 1 | 6.6 |
| 1,000 | 9.8 | 278 | 12 | 801 | 21 | 61 | 2.7 |
| 2,000 | 10.2 | 236 | 13 | 533 | 25 | 632 | 2.2 |
| 3,000 | 9.1 | 205 | 13 | 417 | 27 | 909 | 2.4 |
| 5,000 | 7.5 | 174 | 13 | 346 | 28 | 954 | 2.4 |

- **Wolves still nearly disappear.** They fall from 60 to 7 or fewer at every value, so a lower half-saturation does not fix this problem by itself. After refitting, no value brings the 2014 kill rate up to the published 12.
- **Elk nearly disappear too at the lowest values.** The baseline ends with about 1 elk at 500 and 61 at 1,000.
- **Elk forecasts get worse as the value falls, while wolf forecasts from 2014 get better.** One-year wolf forecasts barely change.

Run `python3 -m src.kill_rate_test` to rebuild [all the results](../reports/kill_rate_test.csv). As a check, we refitted every value with a different search method. It gave the same errors to within 0.01 percentage points and the same decision.

### Sources

All are National Park Service reports. Page numbers are PDF pages.

1. [Yellowstone elk book, p. 35](https://www.nps.gov/yell/learn/nature/upload/ELK-BOOK-FOR-WEB_accessible.pdf#page=35), citing Houston (1982) and Eberhardt et al. (2007). Northern herd.
2. [Yellowstone elk book, p. 36](https://www.nps.gov/yell/learn/nature/upload/ELK-BOOK-FOR-WEB_accessible.pdf#page=36), citing Coughenour and Singer (1996) and Taper and Gogan (2002). Northern herd, which also uses land outside the park.
3. [2004 wolf report, p. 9](https://www.nps.gov/yell/learn/nature/upload/wolfrpt04.pdf#page=9). Collared wolves, 10-year average. The [2006 report, p. 12](https://www.nps.gov/yell/learn/nature/upload/wolfrpt06.pdf#page=12) gives the same 20% over 11 years.
4. [2004 wolf report, p. 18](https://www.nps.gov/yell/learn/nature/upload/wolfrpt04.pdf#page=18). Northern Range, winter.
5. [Yellowstone elk book, p. 82](https://www.nps.gov/yell/learn/nature/upload/ELK-BOOK-FOR-WEB_accessible.pdf#page=82), citing Metz et al. (2020). Northern Yellowstone.
6. [Yellowstone elk book, p. 37](https://www.nps.gov/yell/learn/nature/upload/ELK-BOOK-FOR-WEB_accessible.pdf#page=37), citing Eberhardt et al. (2003, 2007). Whole park.

We read these reports, not the journal articles they cite. Several of those are behind paywalls and should be checked before the final report quotes them.

## Report as a PDF

To build a PDF of the [report](REPORT.md), run:

```sh
python3 -m pip install -r requirements-pdf.txt
python3 -m src.report_pdf
```

The file is saved as `build/lupus-report.pdf`. Git ignores that folder, so drafts are not committed. Pandoc reads the Markdown and Typst lays out the pages. The first command installs both.

The pages follow the style of an IEEE conference paper: two columns, a Times-style font, numbered sections and equations, and sources numbered in the order they are cited. We matched the style ourselves and did not use the official IEEE template. The title, authors and index terms are set at the top of `src/report_pdf.py`. A "Summary" section in the report becomes the abstract.

When you add a source to the report, also add its IEEE form to `src/report_references.py`. A test fails if one is missing.

Links to project files open on GitHub. For a release, use its tag, so that the links keep showing the same version:

```sh
python3 -m src.report_pdf --ref v1.0
```

The PDF leaves out the "Figures and tables" list, which is only for planning. Figures and wide tables move to the top of a page, so they may appear slightly before or after the text around them. Each pull request also builds the PDF. To download it, open the "Report PDF" check on GitHub, choose Summary and look under Artifacts.

## Continuous integration

GitHub Actions runs on pull requests and pushes to main or audit branches. Run these checks from the repository root with Python 3.14. The report check uses the committed observations and needs no network access.

```sh
python3 -m unittest discover -v
python3 -m src.validate
python3 -m src.forecast_errors
python3 -m src.drivers
python3 -m src.availability
python3 -m src.survey_calendar
python3 -m src.recovery
python3 -m src.recovery_seeds
python3 -m src.scenario_wolves
python3 -m src.scenario_harvest
python3 -m src.scenario_summary
python3 -m src.scenario_sensitivity
python3 -m src.kill_rate_test
python3 -m src.snow_audit
git diff --exit-code -- data/snow_comparison.csv
git diff --exit-code -- reports/
test -z "$(git ls-files --others --exclude-standard reports/)"
python3 -m pip install -r requirements-plots.txt
python3 -m unittest tests.test_lint_figures tests.test_plot_counts tests.test_plot_fit_surface tests.test_plot_forecasts tests.test_plot_scenarios tests.test_reproduce
python3 -m src.reproduce --figures
python3 -m src.lint_figures
python3 -m pip install -r requirements-pdf.txt
python3 -m unittest tests.test_report_pdf
python3 -m src.report_pdf
```

Review changes to generated reports alongside the inputs or code that caused them. The audit tests preserve known disagreements between sources. Update the corresponding evidence when a discrepancy is resolved.

### Writing checks

The unit tests also check every Markdown file for writing that is hard to read. To list any problems with their line numbers, run `python3 -m src.lint_writing`. Add file names to check only those files.

| Rule | What it flags |
|---|---|
| `long-sentence` | A sentence over 35 words |
| `long-paragraph` | A paragraph or list item over 110 words |
| `long-page` | A file over 500 words, counting headings and tables |
| `plain-words` | Wordy or filler phrases, with a shorter replacement |
| `repeated-word` | The same word twice in a row |
| `vague-link` | Link text such as "here" that does not say where it goes |
| `image-text` | An image without alt text |
| `heading-skip` | A heading that jumps a level |
| `heading-repeat` | Two headings with the same text in one file |

Code blocks and inline code are ignored. The limits catch the worst cases, so passing does not prove that a page reads well. To keep a deliberate exception, such as a quotation, put `<!-- writing: allow long-sentence -->` on the line above it.

An exception for `long-page` covers the whole file and goes on its first line. The files that were too long when the rule was added have one. Remove it once the file is cut or split, and do not add it to new files.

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
