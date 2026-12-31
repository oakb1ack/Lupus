# Lupus engineering handoff

The project now uses Lupus throughout. The numerical core, approved study designs, observations and existing CSV results are unchanged. The [engineering review](AUDIT.md) records the starting point, seven reference projects and standards. The [case study](CASE_STUDY.md) includes portfolio and résumé copy.

## Changes by area

| Area | Added | Updated |
|---|---|---|
| Identity | `assets/lupus.png`, `assets/social.png`, `src/cover.py` | [README](../README.md), [roadmap](ROADMAP.md), [paper builder](../src/report_pdf.py) |
| Research | [Model](MODEL.md), [gallery](GALLERY.md), [architecture](ARCHITECTURE.md), [reference](REFERENCE.md) | [Methods](METHODS.md) |
| Onboarding | [Guide](README.md), [tutorial](FIRST_RUN.md), [how-to](RUNS.md), [contribution guide](../CONTRIBUTING.md), [citation](../CITATION.cff) | Quick start |
| Experiments | [Rebuild command](../src/reproduce.py), [offline viewer template](../src/explorer.html), [sensitivity plot](../src/plot_sensitivity.py) and PNG | Shared figure style, four plot modules and their PNGs |
| Verification | [Workflow tests](../tests/test_reproduce.py) | [Numerics](../tests/test_model.py), [local links](../tests/test_repository.py), [contrast](../src/lint_figures.py), [CI](../.github/workflows/tests.yml) |

## Reproduce

Run `python3 -m src.reproduce`, then open `build/lupus.html`. The browser selects one of four alternatives against a baseline. For custom parameters, use the [Python example](RUNS.md#change-one-input). Install both optional requirements files for `python3 -m src.reproduce --figures` and `python3 -m src.report_pdf`.

## Verification at handoff

- Python 3.14.4 discovered 265 tests. All passed with extras. The standard-library run skipped 18 optional checks.
- A clean local copy reproduced all 20 report files, both cover assets and six SVGs byte for byte with Matplotlib 3.11.2. The paper built with the pinned Pandoc and Typst packages.
- Halving the step reduced the one-year logistic error from 0.341 to 0.171 to 0.085 elk at 26, 52 and 104 steps. This checks an isolated special case.
- Local Markdown targets and headings, the custom run example, figure checks, writing checks and CFF 1.2 validation passed. Chromium checks covered mobile and desktop, playback, keyboard navigation and CSV/SVG downloads.

## Before release

Confirm individual credits, software license and data reuse terms. The citation and PDF use collective credit. Complete the [independent review](REVIEW.md) before making prospective claims. No release, deployment or GitHub settings change was made.
