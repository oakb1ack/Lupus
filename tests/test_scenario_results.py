"""Check the scenario results table in docs/REPORT.md against the saved runs."""
import csv
import unittest

from src.validate import ROOT
from tests.test_report import report_sections
from tests.test_report_methods import table


def runs(name, column):
    found = {}
    with (ROOT/f'reports/scenario_{name}.csv').open(newline='') as f:
        for row in csv.DictReader(f):
            found.setdefault(row[column], []).append({k: float(v) for k, v in row.items()})
    return list(found.values())


class ScenarioResultTests(unittest.TestCase):
    def test_both_scenarios_share_the_baseline(self):
        baselines = [runs('wolves', 'starting_wolves')[0], runs('harvest', 'removal_rate')[0]]
        paths = [[(r['year'], r['elk'], r['wolves']) for r in path] for path in baselines]
        self.assertEqual(*paths)

    def test_report_table_matches_the_saved_runs(self):
        wolves, harvest = runs('wolves', 'starting_wolves'), runs('harvest', 'removal_rate')
        base = wolves[0][-1]['elk']
        for cells, path in zip(table(report_sections()['Scenarios'], 'Run'), wolves + harvest[1:], strict=True):
            with self.subTest(run=cells[0]):
                end, low = path[-1], min(path, key=lambda r: r['elk'])
                change = end['elk_difference']
                expected = f'{change:+,.0f} ({100*change/base:+.0f}%)'.replace('-', '−') if change else ''
                self.assertEqual(cells[1:4], [f"{end['elk']:,.0f}", expected,
                                              f"{low['elk']:,.0f} ({low['year']:.0f})"])
                self.assertEqual(float(cells[4]), round(end['wolves'], 1))

    def test_sensitivity_table_matches_the_saved_runs(self):
        with (ROOT/'reports/scenario_sensitivity.csv').open(newline='') as f:
            saved = list(csv.DictReader(f))
        levels = list(dict.fromkeys((r['scenario'], r['level']) for r in saved))
        for cells, level in zip(table(report_sections()['Scenarios'], 'Scenario level'), levels, strict=True):
            expected = []
            for test in ('fitted', 'one_at_a_time', 'wider'):
                values = [float(r['percent_difference']) for r in saved
                          if r['test'] == test and (r['scenario'], r['level']) == level]
                ends = [f'{x:+.0f}%'.replace('-', '−') for x in (min(values), max(values))]
                expected.append(' to '.join(ends if test != 'fitted' else ends[:1]))
            with self.subTest(level=level):
                self.assertEqual(cells[1:], expected)

    def test_every_run_keeps_the_direction(self):
        with (ROOT/'reports/scenario_sensitivity.csv').open(newline='') as f:
            for row in csv.DictReader(f):
                more = row['scenario'] == 'starting_wolves'
                self.assertEqual(float(row['elk_difference']) > 0, more, row)


if __name__ == '__main__':
    unittest.main()
