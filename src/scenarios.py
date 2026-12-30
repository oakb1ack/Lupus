"""Multi-year model paths and their differences from a baseline. Not fitted or validated."""
import csv

from src.model import advance
from src.validate import PARAMETERS, ROOT

# Shared settings from docs/SCENARIOS.md.
START_YEAR = 2022
YEARS = 20


def read_params():
    """Return the saved fitted parameters in the order advance expects."""
    with (ROOT/'reports/fitted_parameters.csv').open(newline='') as f:
        saved = {r['parameter']: float(r['value']) for r in csv.DictReader(f)}
    return tuple(saved[name] for name, _ in PARAMETERS)


def project(state, params, years, *, elk_removal=0, **constants):
    """Return years + 1 (elk, wolves) rows, starting with the given state.

    elk_removal is the constant rate described in advance, applied every year.
    constants can replace the fixed half_saturation and conversion.
    """
    if type(years) is not int or years < 1:
        raise ValueError('years must be a positive integer')
    path = [tuple(state)]
    for _ in range(years):
        path.append(advance(path[-1], params, elk_removal=elk_removal, **constants))
    return path


def compare(scenario, baseline):
    """Return (elk, wolves) differences for each year, scenario minus baseline."""
    if len(scenario) != len(baseline):
        raise ValueError('Scenario and baseline must cover the same years')
    return [(elk - base_elk, wolves - base_wolves)
            for (elk, wolves), (base_elk, base_wolves) in zip(scenario, baseline)]


def scenario_rows(paths, baseline):
    """Return (level, year, elk, wolves, elk difference, wolf difference) for every level and year.

    paths maps each level to its path. Rounding keeps the files identical across platforms.
    """
    return [(level, year, *(round(x, 6) + 0.0 for x in (*state, *difference)))
            for level, path in paths.items()
            for year, (state, difference) in enumerate(zip(path, compare(path, baseline)))]


def write_rows(path, level_name, rows):
    """Save scenario_rows output, naming the first column after the input that changes."""
    with path.open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow([level_name, 'year', 'elk', 'wolves', 'elk_difference', 'wolf_difference'])
        writer.writerows(rows)
