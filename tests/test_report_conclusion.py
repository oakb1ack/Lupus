"""Check the Summary, Limitations and Conclusion of docs/REPORT.md against issues #60 and #68 and the files in reports/."""
import re
import unittest

from tests.test_report import report_sections
from tests.test_report_results import rows

LEVELS = (('starting_wolves', '30'), ('starting_wolves', '0'), ('removal_rate', '0.02'), ('removal_rate', '0.04'))


def percents(name, column):
    """Return {(scenario, level): [values]} from one results file."""
    found = {}
    for r in rows(name):
        found.setdefault((r['scenario'], r['level']), []).append(float(r[column]))
    return found


class ConclusionTests(unittest.TestCase):
    def setUp(self):
        sections = report_sections()
        self.limits, self.conclusion = sections['Limitations'], sections['Conclusion']
        self.summary = sections['Summary']

    def test_limits_cover_every_omission(self):
        for name in ('Migration', 'Age structure', 'Weather', 'Other prey', 'Other predators', 'Hunting'):
            self.assertIn(f'- **{name}.**', self.limits)

    def test_main_results_match_the_summary(self):
        half, none, low, high = (abs(percents('scenario_summary', 'elk_difference_percent')[k][0]) for k in LEVELS)
        self.assertIn(f'{half:.0f}% above the baseline when starting with 30 wolves and {none:.0f}% above it with none',
                      self.conclusion)
        self.assertIn(f'left {low:.0f}% and {high:.0f}% fewer elk', self.conclusion)
        final = [float(r['final_wolves']) for r in rows('scenario_summary') if float(r['final_wolves']) > 0]
        self.assertEqual({round(n) for n in final}, {2, 3})

    def test_sensitivity_statements(self):
        found = percents('scenario_sensitivity', 'percent_difference')
        for key in LEVELS:
            self.assertEqual(len({value > 0 for value in found[key]}), 1)
        none = found[LEVELS[1]]
        self.assertIn(f'between {min(none):.0f}% and {max(none):.0f}% above the baseline', self.limits)
        self.assertIn(f'from {min(none):.0f}% to {max(none):.0f}%', self.conclusion)
        for key in LEVELS[2:]:
            self.assertLess(max(found[key]) - min(found[key]), 6)

    def test_summary_is_short_and_matches_the_results(self):
        self.assertLessEqual(len(self.summary.split()), 200)
        effects = percents('scenario_summary', 'elk_difference_percent')
        ranges = percents('scenario_sensitivity', 'percent_difference')[LEVELS[1]]
        self.assertIn(f'{effects[LEVELS[1]][0]:.0f}% more elk than the baseline', self.summary)
        self.assertIn(f'between {min(ranges):.0f}% and {max(ranges):.0f}%', self.summary)
        self.assertIn(f'0.04 per year left {-effects[LEVELS[3]][0]:.0f}% fewer', self.summary)
        self.assertIn('describe the model, not the real park', self.summary)

    def test_conclusion_is_about_the_model_and_has_two_or_three_steps(self):
        self.assertIn('describe the model, not Yellowstone', self.conclusion)
        self.assertIn(len(re.findall(r'^\d\. ', self.conclusion, re.M)), (2, 3))


if __name__ == '__main__':
    unittest.main()
