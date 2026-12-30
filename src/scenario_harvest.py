"""Scenario B: extra elk removal every year. Settings come from docs/SCENARIOS.md.

The rates are hypothetical, not taken from hunting records. The fitted parameters may already
include some past hunting, so these rates add to that and could count some of it twice.
"""
from src.scenarios import START_YEAR, YEARS, project, read_params, scenario_rows, write_rows
from src.validate import ROOT, read_data

REPORT = ROOT/'reports/scenario_harvest.csv'
REMOVAL_RATES = (.02, .04)  # per elk per year


def harvest_rows(start, params, years=YEARS, rates=REMOVAL_RATES):
    """Return the baseline rows, then those for each rate. Only elk removal changes."""
    paths = {rate: project(start, params, years, elk_removal=rate) for rate in (0, *rates)}
    return scenario_rows(paths, paths[0])


def main():
    write_rows(REPORT, 'removal_rate', harvest_rows(read_data()[START_YEAR], read_params()))


if __name__ == '__main__':
    main()
