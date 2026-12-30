"""Scenario A: fewer or no wolves in year 0. Settings come from docs/SCENARIOS.md.

These are experiments on the model, not forecasts or evidence of what wolves caused.
"""
from src.scenarios import START_YEAR, YEARS, project, read_params, scenario_rows, write_rows
from src.validate import ROOT, read_data

REPORT = ROOT/'reports/scenario_wolves.csv'
WOLF_LEVELS = (30, 0)


def wolf_rows(start, params, years=YEARS, levels=WOLF_LEVELS):
    """Return the baseline rows, then those for each level. Only starting wolves change."""
    elk, wolves = start
    paths = {level: project((elk, level), params, years) for level in (wolves, *levels)}
    return scenario_rows(paths, paths[wolves])


def main():
    write_rows(REPORT, 'starting_wolves', wolf_rows(read_data()[START_YEAR], read_params()))


if __name__ == '__main__':
    main()
