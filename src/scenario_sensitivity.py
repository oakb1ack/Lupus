"""Repeat both scenarios with other parameter values. The tests are set in docs/SCENARIOS.md.

The spread of results is a sensitivity range, not a confidence interval.
"""
import csv

from src.model import HALF_SATURATION_ELK, WOLVES_PER_ELK_KILLED
from src.scenario_harvest import REMOVAL_RATES
from src.scenario_wolves import WOLF_LEVELS
from src.scenarios import START_YEAR, YEARS, project, read_params
from src.validate import PARAMETERS, ROOT, read_data

REPORT = ROOT/'reports/scenario_sensitivity.csv'
RANKING = ROOT/'reports/scenario_sensitivity_ranking.csv'
CHANGE = .2
INPUTS = (*(name for name, _ in PARAMETERS), 'half_saturation', 'conversion')
# None keeps the fitted value.
WIDER = {'lowest growth': (0, None, None, None),
         'highest growth': (.105, None, None, None),
         'lowest capacity': (.01, 5000, None, None),
         'highest capacity': (.025, 30000, None, None),
         'low kills': (.02, 5000, 18, .163),
         'high kills': (.115, 14400, 33, .33)}
SCENARIOS = tuple(('starting_wolves', level) for level in WOLF_LEVELS) + tuple(
    ('removal_rate', rate) for rate in REMOVAL_RATES)
HEADER = ['test', 'case', 'scenario', 'level', 'baseline_elk', 'elk',
          'elk_difference', 'percent_difference']


def cases(params):
    """Yield (test, case, values), with values in the order of INPUTS."""
    fitted = (*params, HALF_SATURATION_ELK, WOLVES_PER_ELK_KILLED)
    yield 'fitted', 'fitted', fitted
    for i, name in enumerate(INPUTS):
        for sign, change in (('-', -CHANGE), ('+', CHANGE)):
            values = list(fitted)
            values[i] *= 1 + change
            yield 'one_at_a_time', f'{name} {sign}{CHANGE:.0%}', tuple(values)
    for name, changed in WIDER.items():
        kept = [old if new is None else new for old, new in zip(params, changed, strict=True)]
        yield 'wider', name, (*kept, *fitted[4:])


def final_elk(start, values, wolves=None, removal=0):
    """Return elk in the last year, optionally with other starting wolves or added removal."""
    *params, half_saturation, conversion = values
    state = (start[0], start[1] if wolves is None else wolves)
    return project(state, params, YEARS, elk_removal=removal,
                   half_saturation=half_saturation, conversion=conversion)[-1][0]


def sensitivity_rows(start, params):
    """Compare each scenario level with a baseline that uses the same changed values."""
    rows = []
    for test, case, values in cases(params):
        baseline = final_elk(start, values)
        for scenario, level in SCENARIOS:
            option = {'wolves': level} if scenario == 'starting_wolves' else {'removal': level}
            elk = final_elk(start, values, **option)
            rows.append((test, case, scenario, level, *(round(x, 6) for x in (
                baseline, elk, elk - baseline, 100*(elk/baseline - 1)))))
    return rows


def ranking_rows(rows):
    """Rank inputs by how far 20% either way moves the percent difference, for each level."""
    found = []
    for scenario, level in SCENARIOS:
        spreads = []
        for name in INPUTS:
            effects = [row[7] for row in rows if row[0] == 'one_at_a_time'
                       and row[1].split()[0] == name and row[2:4] == (scenario, level)]
            spreads.append((name, min(effects), max(effects), round(max(effects) - min(effects), 6)))
        spreads.sort(key=lambda item: -item[3])
        found.extend((scenario, level, rank, *item) for rank, item in enumerate(spreads, 1))
    return found


def main():
    rows = sensitivity_rows(read_data()[START_YEAR], read_params())
    ranking_header = ['scenario', 'level', 'rank', 'input', 'lowest_percent', 'highest_percent', 'spread']
    for path, header, body in ((REPORT, HEADER, rows), (RANKING, ranking_header, ranking_rows(rows))):
        with path.open('w', newline='') as f:
            writer = csv.writer(f, lineterminator='\n')
            writer.writerow(header)
            writer.writerows(body)


if __name__ == '__main__':
    main()
