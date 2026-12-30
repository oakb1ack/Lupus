"""Check scenario A with made-up parameters, and its settings against docs/SCENARIOS.md."""
import unittest

from src.scenario_wolves import WOLF_LEVELS, wolf_rows
from src.scenarios import START_YEAR, YEARS, project
from src.validate import ROOT, read_data
from tests.test_report_methods import table

PARAMS = (.18, 16000, 24, .25)  # illustrative, not the fitted values
START = (8000, 50)
HEADER = ['starting_wolves', 'year', 'elk', 'wolves', 'elk_difference', 'wolf_difference']


class WolfScenarioTests(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(zip(HEADER, row, strict=True)) for row in wolf_rows(START, PARAMS, 5, (25, 0))]

    def level(self, wolves):
        return [row for row in self.rows if row['starting_wolves'] == wolves]

    def test_every_level_has_every_year(self):
        self.assertEqual([(r['starting_wolves'], r['year']) for r in self.rows],
                         [(level, year) for level in (50, 25, 0) for year in range(6)])

    def test_only_starting_wolves_change(self):
        for level in (50, 25, 0):
            path = project((START[0], level), PARAMS, 5)
            for row, (elk, wolves) in zip(self.level(level), path, strict=True):
                self.assertAlmostEqual(row['elk'], elk, places=5)
                self.assertAlmostEqual(row['wolves'], wolves, places=5)

    def test_differences_are_scenario_minus_baseline(self):
        for level in (50, 25, 0):
            for row, base in zip(self.level(level), self.level(50), strict=True):
                self.assertAlmostEqual(row['elk_difference'], row['elk'] - base['elk'], places=5)
                self.assertAlmostEqual(row['wolf_difference'], row['wolves'] - base['wolves'], places=5)

    def test_no_wolves_stay_at_zero(self):
        self.assertEqual({row['wolves'] for row in self.level(0)}, {0})

    def test_settings_match_the_protocol(self):
        page = (ROOT/'docs/SCENARIOS.md').read_text(encoding='utf-8')
        settings = dict(table(page, 'Setting'))
        self.assertIn(f'the published {START_YEAR} counts', settings['Starting state (year 0)'])
        self.assertEqual(settings['Length'], f'{YEARS} years, 52 steps a year')
        scenario = next(row for row in table(page, 'Scenario') if row[0].startswith('A.'))
        self.assertEqual(scenario[2], str(read_data()[START_YEAR][1]))
        self.assertEqual(scenario[3], ' and '.join(map(str, WOLF_LEVELS)))


if __name__ == '__main__':
    unittest.main()
