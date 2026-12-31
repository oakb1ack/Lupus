# Lupus

**Wolf–elk population dynamics in Python** · Fit a predator–prey model to Yellowstone’s Northern Range indices, test it against later counts and explore 20 years of simulated change.

![Three simulated elk paths start at 1,727. After 20 years, starting with 0, 30 or 60 wolves gives 3,781, 1,830 or 954 elk respectively.](assets/lupus.png)

**Starting wolves change the trajectory.** Each line changes only the initial wolf count. Wolves then evolve with the elk. The 60-wolf baseline falls to 2.35 simulated wolves by year 20. [Inspect the annual paths](reports/scenario_wolves.csv).

**The historical test favours a simpler rule.** Repeating the previous count beat the model for both species. Treat these runs as experiments on the equations. They cannot establish what wolves caused in Yellowstone.

[Quick start](#quick-start) · [Experiment gallery](docs/GALLERY.md) · [Guides](docs/README.md) · [Equations](docs/MODEL.md) · [Research report](docs/REPORT.md) · [Data audit](data/AUDIT.md)

## Quick start

Use Git and Python 3.10 or newer. The model runs on the standard library. On Windows, substitute `python` for `python3` if needed.

```sh
git clone https://github.com/oakb1ack/Lupus.git
cd Lupus
python3 -m unittest
python3 -m src.validate
git diff --stat reports/
```

Expect `OK`, with optional graphics and PDF tests skipped. Validation rewrites two CSVs. The diff should be empty apart from possible platform differences in the last decimals or line endings.

Compare mean absolute error in animals for `one_year` and `previous_count`. Lower is better. There are eight elk targets (2015–2022) and nine wolf targets (2015–2023).

| Species | Model | Previous count |
|---|---:|---:|
| Elk | 174 | 87 |
| Wolves | 13 | 12 |

**Rebuild the experiments.** This refits the model, writes [scenario results](reports/scenario_summary.csv) and [sensitivity rankings](reports/scenario_sensitivity_ranking.csv), and records run settings in `build/run.json`.

```sh
python3 -m src.reproduce
```

Open **`build/lupus.html`** offline. Choose an intervention, scrub the timeline and export CSV or SVG.

<details>
<summary>Regenerate the cover, report figures, SVGs and paper</summary>

In an activated virtual environment, run:

```sh
python3 -m pip install -r requirements-plots.txt -r requirements-pdf.txt
python3 -m src.reproduce --figures
python3 -m src.report_pdf
```

Vectors go to `build/figures/`, the paper to `build/lupus-report.pdf`. To redraw individual PNGs:

```sh
python3 -m src.plot_counts
python3 -m src.plot_fit_surface
python3 -m src.plot_forecasts
python3 -m src.plot_scenarios
python3 -m src.plot_sensitivity
```

</details>

## From counts to scenarios

<!-- writing: allow long-sentence -->
> In a predator–prey model fitted to published counts of wolves (*Canis lupus*) and elk (*Cervus canadensis*) in Yellowstone National Park’s Northern Range, how do simulated populations change with fewer or no wolves, or with added elk removal, and how sensitive are those differences to changes in the model inputs?

1. **Fit.** A bounded search fits four coefficients to 19 annual transitions from [Mech (2024), Table 2](https://doi.org/10.1002/wlb3.01358). The [source review](data/AUDIT.md) leaves survey coverage and revisions unresolved.
2. **Simulate.** The [solver](src/model.py) couples logistic elk growth to a saturating kill rate. It updates both populations simultaneously in 52 exponential steps per year.
3. **Compare.** Starting with 30 wolves increases final elk by 92% against baseline. Added removal at 0.04 per year instead lowers final elk by 52%. [Sensitivity ranges](reports/scenarios.png) describe tested inputs, not confidence intervals.

![Published elk and wolf counts from 2014 to 2023 with two model forecasts. Both elk forecasts run below the counts. The forecast from 2014 misses the later rise in wolves.](reports/published_forecasts.png)

**Model against later counts.** The one-year forecast restarts from each published count. The forecast from 2014 never sees one and misses the rise in wolves.

[Historical errors](docs/METHODS.md#historical-test) · [Parameter trade-offs](reports/fit_surface.png) · [Scenario protocol](docs/SCENARIOS.md) · [Verification commands](docs/METHODS.md#continuous-integration)

## How it’s built

```mermaid
flowchart LR
    A["Published counts"] --> B["Fit<br/>1995–2014"]
    B --> C["Test<br/>later counts"]
    B --> D["Simulate<br/>20 years"]
    D --> E["Scenario CSVs"]
    C --> F["Figures and paper"]
    E --> F
    E --> G["Offline explorer"]
```

- **One solver.** Fitting, testing and simulation all call [`advance`](src/model.py), which reads no files.
- **Standard library core.** Only figures and the paper need extra packages.
- **Checked solver.** [Tests](tests/test_model.py) compare it with an exact logistic solution and a known equilibrium.
- **One source of results.** The explorer displays paths saved by Python without recalculating them.

[Full architecture and trade-offs](docs/ARCHITECTURE.md)

## Attribution

[Cite Lupus](CITATION.cff) · [Contribute](CONTRIBUTING.md) · [Project contributors](https://github.com/oakb1ack/Lupus/graphs/contributors) · [Scientific sources](docs/REPORT.md#references)

No software license is declared. Check [data sources](data/README.md) separately for reuse terms.
