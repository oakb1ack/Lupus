"""Summarize the saved scenario runs in one table. Reads their CSV files and does not run the model."""
import csv

from src.scenario_harvest import REPORT as HARVEST
from src.scenario_wolves import REPORT as WOLVES
from src.validate import ROOT

REPORT = ROOT/'reports/scenario_summary.csv'
SOURCES = {'starting_wolves': WOLVES, 'removal_rate': HARVEST}  # level column: file
HEADER = ['scenario', 'level', 'final_year', 'final_elk', 'final_wolves', 'elk_difference',
          'elk_difference_percent', 'wolf_difference', 'lowest_elk', 'lowest_elk_year']


def read_runs():
    """Return {scenario: {level: yearly rows}}, keeping the order of the files."""
    runs = {}
    for scenario, path in SOURCES.items():
        levels = runs[scenario] = {}
        with path.open(newline='') as f:
            for row in csv.DictReader(f):
                level = row.pop(scenario)
                levels.setdefault(level, []).append(
                    {name: int(value) if name == 'year' else float(value) for name, value in row.items()})
    return runs


def is_baseline(path):
    return all(row['elk_difference'] == row['wolf_difference'] == 0 for row in path)


def summary_row(scenario, level, path, baseline):
    end = path[-1]
    lowest = min(path, key=lambda row: row['elk'])  # the first year if several tie
    percent = round(100*end['elk_difference']/baseline[-1]['elk'], 6)
    return [scenario, level, end['year'], end['elk'], end['wolves'], end['elk_difference'],
            percent, end['wolf_difference'], lowest['elk'], lowest['year']]


def summarize(runs):
    """Return the shared baseline once, then every other level."""
    baselines, others = [], []
    for scenario, levels in runs.items():
        found = [path for path in levels.values() if is_baseline(path)]
        if len(found) != 1:
            raise ValueError(f'{scenario} must have exactly one baseline')
        baselines.extend(found)
        others.extend((scenario, level, path) for level, path in levels.items() if not is_baseline(path))
    baseline = baselines[0]
    if any(path != baseline for path in baselines):
        raise ValueError('All scenarios must use the same baseline')
    return [summary_row(*run, baseline) for run in [('baseline', '', baseline), *others]]


def main():
    with REPORT.open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(HEADER)
        writer.writerows(summarize(read_runs()))


if __name__ == '__main__':
    main()
