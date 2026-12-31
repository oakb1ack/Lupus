# From published counts to experiments

```mermaid
flowchart TD
    A["Mech Table 2 · annual indices"] --> B["read_data · preserve gaps"]
    B --> C["1995–2014 pairs"]
    C --> D["fit · bounded coordinate search"]
    D --> E["Full precision · evaluate"]
    B -->|later counts| E
    E --> F["Compare with persistence"]
    D --> G["Six significant digits · saved fit"]
    B -->|2022 pair| H["project · annual states"]
    G --> H
    I["Wolf levels or removal rates"] --> H
    H --> J["Matched baselines and differences"]
    G --> K["Sensitivity cases"]
    K --> H
    J --> L["Scenario CSVs"]
    L --> M["Offline explorer"]
    L --> N["Matplotlib · PNG and SVG"]
    F --> N
    N --> O["Markdown and report PDF"]
```

## One transition, several uses

[advance](../src/model.py) works on a pair of numbers without reading files. The fitter calls it once per training transition per candidate. One-year evaluation resets to a published pair each year. Recursive evaluation and [projection](../src/scenarios.py) carry the simulated pair forward.

A projection takes 52 updates per year by default and stores only annual states. A single update uses constant space. The fit repeats this work from three starting guesses. The [fit surface](../src/plot_fit_surface.py) separately evaluates 4,131 growth and capacity combinations. [Synthetic recovery](../src/recovery_seeds.py) distributes independent seed pairs across processes.

## Boundaries between analyses

The [workflow](../src/reproduce.py) passes rounded parameters to scenario modules through CSV. This preserves the published experiment contract. Replaying a forecast with saved coefficients can differ slightly from the full-precision evaluation.

The [viewer](../src/explorer.html) embeds the annual tables. Its controls select simulated paths. A single Python implementation determines every state. New parameter sets require rerunning Python.

The [data review](../data/README.md) has a separate scope. NOAA daily station data are filtered for quality and grouped by winter ending year. A [secondary comparison](../src/drivers.py) adjusts log errors with ridge regression on lagged snow and harvest. Neither input drives the coupled equations. [Availability checks](../src/availability.py) test eligibility independently.
