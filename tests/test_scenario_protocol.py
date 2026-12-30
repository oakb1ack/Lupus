"""Check the settings in docs/SCENARIOS.md against the code and data, without running a scenario."""
import unittest

from src.model import PARAMETER_BOUNDS, training_error
from src.plot_fit_surface import read_fitted, training_counts
from src.validate import ROOT, read_data
from tests.test_report_methods import table

PAGE = (ROOT/'docs/SCENARIOS.md').read_text(encoding='utf-8')


class ScenarioProtocolTests(unittest.TestCase):
    def test_starting_state_is_the_latest_year_with_both_counts(self):
        data = read_data()
        latest = max(year for year, counts in data.items() if None not in counts)
        elk, wolves = data[latest]
        setting = dict(table(PAGE, 'Setting'))['Starting state (year 0)']
        self.assertEqual(setting, f'{elk:,.0f} elk and {wolves:.0f} wolves, the published {latest} counts')

    def test_wider_sets_are_within_bounds_and_one_percent_of_the_best_fit(self):
        fitted, training = read_fitted(), training_counts()
        best = training_error(fitted, training)
        sets = table(PAGE, 'Growth (per year)')
        self.assertEqual(len(sets), 6)
        for row in sets:
            with self.subTest(row=row):
                params = [value if cell == 'fitted' else float(cell.replace(',', ''))
                          for cell, value in zip(row, fitted)]
                for value, (low, high) in zip(params, PARAMETER_BOUNDS.values(), strict=True):
                    self.assertTrue(low <= value <= high)
                self.assertLess(training_error(params, training), 1.01*best)


if __name__ == '__main__':
    unittest.main()
