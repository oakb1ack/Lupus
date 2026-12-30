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


if __name__ == '__main__':
    unittest.main()
