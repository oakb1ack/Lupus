# LOBA

<!-- writing: allow long-sentence -->
In a predator–prey model fitted to published counts of wolves (*Canis lupus*) and elk (*Cervus canadensis*) in Yellowstone National Park’s Northern Range, how do simulated populations change with fewer or no wolves, or with added elk removal, and how sensitive are those differences to changes in the model inputs?

The model is exploratory and the population data are under review.

[Report outline](docs/REPORT.md) · [Methods](docs/METHODS.md) · [Data audit](data/AUDIT.md) · [Roadmap](docs/ROADMAP.md)

## Quick start

You need [Git](https://git-scm.com/downloads) and Python 3.10 or newer ([download](https://www.python.org/downloads/)). Nothing else has to be installed. If `python3` does not work on Windows, type `python` instead.

**1. Download the project and open its folder.**

```sh
git clone https://github.com/oakb1ack/Lupus.git
cd Lupus
```

**2. Run the tests.** The last line should start with `OK`. A few tests are skipped unless you install the optional plotting package.

```sh
python3 -m unittest
```

**3. Fit the model and test its forecasts.** This prints the results and rewrites two files in `reports/`.

```sh
python3 -m src.validate
```

The `MAE` column is the mean absolute error: how many animals a forecast was off by, on average. Lower is better. Compare `one_year`, the model, with `previous_count`, which repeats last year’s count:

| Species | Model | Repeating last year’s count |
|---|---|---|
| Elk | 174 | 87 |
| Wolves | 13 | 12 |

Repeating last year’s count was closer for both species. The [methods page](docs/METHODS.md#historical-test) explains the test.

**4. Check that you got the same results.**

```sh
git diff --stat reports/
```

No listed files means that your results match ours exactly. On some computers, including Windows, `predictions.csv` may be listed because the last decimal places can differ, by far less than one animal. Git may also warn about line endings. Both are harmless. To undo any changes in `reports/`, run `git restore reports/`.

To rebuild the other reports, see the [full list of commands](docs/METHODS.md#continuous-integration). To rebuild the figures and the PDF of the report, run:

```sh
python3 -m pip install -r requirements-plots.txt -r requirements-pdf.txt
python3 -m src.plot_counts
python3 -m src.plot_fit_surface
python3 -m src.plot_forecasts
python3 -m src.plot_scenarios
python3 -m src.report_pdf
```

## Structure

- `src/` — models, evaluation and data collection
- `data/` — observations, sources and audit records
- `reports/` — generated forecasts and comparisons
- `tests/` — Python checks
- `docs/` — methods and research plan
