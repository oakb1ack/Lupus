# Run and export experiments

## Rebuild the gallery

Use a virtual environment from the repository root. On Windows use `.venv\Scripts\python.exe` in place of `.venv/bin/python`.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-plots.txt
.venv/bin/python -m src.reproduce --figures
.venv/bin/python -m src.lint_figures
```

Without `--figures`, the command needs only Python. Both paths overwrite the fitted values, forecasts and scenario CSVs. Save local edits elsewhere first. The [full CI recipe](METHODS.md#continuous-integration) also runs independent data checks and synthetic experiments.

| Output | Contents |
|---|---|
| `build/lupus.html` | Standalone explorer. Choose a preset, then export all years as CSV or save the selected comparison as SVG. |
| `build/run.json` | Python version, input digest, fit window, initial state, coefficients and intervention settings. A null in a wider set retains the fit. |
| `reports/` | Machine-readable results and 300 dpi PNGs |
| `build/figures/` | SVGs for the plots and cover |
| `assets/` | README cover and 1280 × 640 social preview |

Keep the Git revision with the run settings. Matplotlib versions and font rendering can affect image bytes. Verify the numerical tables separately.

## Change one input

For an exploratory run outside the [approved design](SCENARIOS.md), save the following as a script in the project root. It changes the initial wolf count to 45 and writes the contrast without changing tracked results.

```python
from src.scenario_wolves import wolf_rows
from src.scenarios import START_YEAR, read_params, write_rows
from src.validate import ROOT, read_data

out = ROOT / 'build'
out.mkdir(exist_ok=True)
rows = wolf_rows(read_data()[START_YEAR], read_params(), levels=(45,))
write_rows(out / 'custom.csv', 'starting_wolves', rows)
print(rows[-1])
```

To change a coefficient, unpack `growth, capacity, kills, loss = read_params()`. Pass your new tuple to `wolf_rows`. This changes both paths together. To test added removal, use `src.scenario_harvest.harvest_rows` with `rates=(0.01,)` and label the first column `removal_rate`.

## Repeat the sensitivity analysis

Run `python3 -m src.scenario_sensitivity` after fitting. Inspect [all 76 contrasts](../reports/scenario_sensitivity.csv) and the [ranking](../reports/scenario_sensitivity_ranking.csv). Each change gets its own matched baseline. Keep wider sets separate from single-input changes.
