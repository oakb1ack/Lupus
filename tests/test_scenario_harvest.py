"""Check scenario B with made-up parameters, and its settings against docs/SCENARIOS.md."""
import csv
import math
import tempfile
import unittest
from pathlib import Path

from src.scenario_harvest import REMOVAL_RATES, harvest_rows
from src.scenarios import project, write_rows
from src.validate import ROOT
from tests.test_report_methods import table

PARAMS = (.18, 16000, 24, .25)  # illustrative, not the fitted values
START = (8000, 50)
RATES = (0, .05, .1)


class HarvestScenarioTests(unittest.TestCase):
    def setUp(self):
        self.rows = harvest_rows(START, PARAMS, 5, RATES[1:])

    def test_every_rate_has_every_year(self):
        self.assertEqual([row[:2] for row in self.rows],
                         [(rate, year) for rate in RATES for year in range(6)])

    def test_only_removal_changes(self):
        expected = [state for rate in RATES for state in project(START, PARAMS, 5, elk_removal=rate)]
        for (_, _, elk, wolves, *_), state in zip(self.rows, expected, strict=True):
            self.assertAlmostEqual(elk, state[0], places=5)
            self.assertAlmostEqual(wolves, state[1], places=5)

    def test_differences_are_scenario_minus_baseline(self):
        baseline = self.rows[:6]
        for _, year, elk, wolves, elk_difference, wolf_difference in self.rows:
            self.assertAlmostEqual(elk_difference, elk - baseline[year][2], places=5)
            self.assertAlmostEqual(wolf_difference, wolves - baseline[year][3], places=5)

    def test_removal_alone_shrinks_elk_at_the_stated_rate(self):
        rows = harvest_rows((8000, 0), (0, 16000, 24, .25), 5, (.05,))
        self.assertAlmostEqual(rows[-1][2], 8000 * math.exp(-.05 * 5), places=5)

    def test_saved_file_has_named_columns(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'rows.csv'
            write_rows(path, 'removal_rate', self.rows)
            with path.open(newline='') as f:
                saved = list(csv.DictReader(f))
        self.assertEqual(list(saved[0]), ['removal_rate', 'year', 'elk', 'wolves',
                                          'elk_difference', 'wolf_difference'])
        self.assertEqual(len(saved), len(self.rows))

    def test_rates_match_the_protocol(self):
        page = (ROOT/'docs/SCENARIOS.md').read_text(encoding='utf-8')
        scenario = next(row for row in table(page, 'Scenario') if row[0].startswith('B.'))
        self.assertEqual(scenario[2], '0')
        self.assertEqual(scenario[3], ' and '.join(map(str, REMOVAL_RATES)) + ' per year')


if __name__ == '__main__':
    unittest.main()
