# Engineering review

Baseline commit `08876dd`. The repository already supported retrospective fitting, scenario protocols, sensitivity tests, seeded recovery and a research paper. The landing page hid most of this work. Its project name differed from GitHub, and its quick start stopped at forecast scores.

## Findings and decisions

| Area | Evidence at review | Decision |
|---|---|---|
| Core | [Two coupled ODEs](../src/model.py), deterministic updates and bounded search | Preserve the solver and parameter order. Expose the numerical assumptions. |
| Data | [Separate review ledger](../data/AUDIT.md), unresolved survey footprints and release dates | Keep the historical input frozen. Retain missing values and report the losing baseline comparison. |
| Experiments | [Approved scenarios](SCENARIOS.md) consume rounded fit CSVs. Individual plot commands can reuse stale outputs. | Chain fit, projections, contrasts and figures. Record input digest and settings. |
| Graphics | Four static PNGs, existing contrast and layout checks, report captions, no interactive display | Preserve panel conventions. Generate a cover from trajectories and export vectors. |
| Quality | 260 tests discovered, 17 skipped without extras. CI already rebuilds reports and the PDF. | Extend scientific checks and run the new workflow in CI. |
| Distribution | Optional plotting and PDF packages, no license, byline placeholder | Retain dependency-free computation. Use collective credit pending confirmation. |

## Reference review

These comparisons concern repository documentation and examples. They do not measure runtime or reproduce the other projects' results.

| Project | Useful pattern and adaptation |
|---|---|
| [Mesa](https://github.com/mesa/mesa) | Put a runnable example near the top. Use population paths in place of individual agents. |
| [Ecosim](https://github.com/schan45/ecosim) | Separate visualization from simulation and retain numerical exports. Spatial frames lack a counterpart here. |
| [CoMSES Wolf–Sheep](https://github.com/comses-education/wolf-sheep) | Connect model output to analysis in a repeatable workflow. One interpreter suffices here. |
| [Rpath](https://github.com/NOAA-EDAB/Rpath) | Pair installation with methods citations and distinguish applications from the model description. |
| [Wolf–Sheep Predation](https://github.com/kelbymace/wolf-sheep-predation-model) | Show the comparison metric and design choices alongside results. |
| [PyBaMM](https://github.com/pybamm-team/PyBaMM) | A short solve-and-plot path leads into examples and API detail. Test examples with the code. |
| [SALib](https://github.com/SALib/SALib) | Name the sensitivity design and make outputs traceable. Our local perturbations cannot estimate global variance contributions. |

## Standards

[Diátaxis](https://diataxis.fr/) guides navigation. [JOSS](https://joss.readthedocs.io/en/latest/review_criteria.html) informs installation, tests and contribution guidance. [FAIR](https://www.go-fair.org/fair-principles/), [FAIR4RS](https://www.rd-alliance.org/wp-content/uploads/2022/03/FAIR4RS20principles20v1.020final.pdf) and [CFF](https://citation-file-format.github.io/) motivate provenance, open formats and citation metadata. Licensing and persistent version identifiers remain unresolved. [ODD](https://www.jasss.org/23/2/7.html) informs initialization and schedule descriptions. This model has no agent decisions to document.
