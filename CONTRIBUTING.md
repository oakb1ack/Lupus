# Contributing to Lupus

[Open an issue](https://github.com/oakb1ack/Lupus/issues) for help, proposed experiments or bugs. For bugs, include Python version, Git revision, command, expected result and what you saw. For a data correction, include a source, page, date, survey area and units.

## Before a pull request

1. Use a branch and keep changes focused. Add a test that demonstrates the change. Keep the model and CSV workflow runnable on Python 3.10 with the standard library.
2. Run the checks below. The reproduction command rewrites tracked tables. Explain differences in the pull request.
3. For graphics, follow the [figure workflow](docs/RUNS.md) and [style checks](docs/METHODS.md#figure-checks). Inspect the rendered output and captions, including gaps. For the paper, [build the PDF](docs/METHODS.md#report-as-a-pdf).
4. State which assumptions, tests and outputs changed. Include commands to reproduce the result.

```sh
python3 -m unittest
python3 -m src.lint_writing
python3 -m src.reproduce
git diff --stat
```

## Protect the evidence

Keep the [review ledger](data/AUDIT.md) separate from the fitted series. Follow the [independent review](docs/REVIEW.md) before changing eligibility. Record proposed design changes separately from the [approved protocol](docs/SCENARIOS.md). Avoid tuning to the historical test years.

The project has no declared software license. Include provenance and reuse terms with proposed third-party data or code. Confirm attribution with the contributors before any release.
