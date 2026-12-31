# Lupus · Engineering case study

## Problem

Elk numbers fell as wolves returned to Yellowstone. The two time series alone cannot tell us how much of the decline wolves caused. Lupus asks a narrower question. How much does the response inside a fitted model depend on its assumptions?

## Approach

A [Python solver](../src/model.py) updates two coupled populations using frozen per-capita rates. Logistic growth limits elk abundance. A saturating kill rate links elk losses to wolf gains. A bounded search fits four coefficients against proportional errors over 19 annual transitions.

The hardest engineering problem is keeping comparisons fair. A forecast reset to last year’s published pair has more information than a path running from 2014. Each needs its own unchanged-count comparison. Similarly, changing wolf loss alters the scenario and baseline together.

The [experiment pipeline](ARCHITECTURE.md) makes those differences explicit. CSVs separate fitting, scoring and plotting. The browser reads the same annual outputs as the figures. A source ledger keeps unresolved observations out of the rolling evaluation.

## Results and limits

The model missed by 174 elk on average in one-year tests. Repeating the last count missed by 87. In simulation, halving initial wolves raised year-20 elk by 92% relative to baseline. With wolf loss varied by ±20%, the change ranged from 69% to 128%.

The large shifts justify reporting sensitivity alongside the fitted result. Uncertain survey coverage, omitted migration and weak parameter recovery limit ecological interpretation. [Inspect the experiments](GALLERY.md).

## Portfolio description

Lupus is a Python study of wolf–elk dynamics that pairs a numerical population model with historical error checks and an offline scenario explorer. It shows how similar fits can leave important ecological questions unresolved.

## GitHub description

Explore Yellowstone wolf–elk dynamics with a Python ODE model, historical forecast comparisons, sensitivity analysis and reproducible figures.

## Résumé bullets

- Implemented a coupled predator–prey solver and bounded multistart calibration in standard-library Python, with analytical and step-refinement tests.
- Evaluated one-year and recursive predictions against persistence baselines using 17 species-year targets and documented gaps in the underlying survey evidence.
- Automated 76 matched scenario comparisons and generated publication figures, machine-readable outputs and an offline explorer from the same simulation pipeline.

Use only bullets that reflect your own contributions.
