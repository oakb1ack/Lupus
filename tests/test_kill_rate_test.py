"""Check the pass rules for the kill rate test, and its table in docs/METHODS.md."""
import csv
import re
import unittest

from src.kill_rate_test import FORECASTS, HEADER, REPORT, VALUES, average_gap, choose, judge, kill_rates
from src.model import advance, fit, training_error
from src.validate import ROOT, SPECIES, read_data
from tests.test_report_methods import table

TEXT = (ROOT/'docs/METHODS.md').read_text(encoding='utf-8')
SECTION = re.search(r'^### Test of lower half-saturation values\n(.*?)(?=^#{2,3} )', TEXT, re.M | re.S)[1]


def result(half_saturation, error=1., gap=20., loss=21., at_limit=()):
    return {'half_saturation': half_saturation, 'error': error, 'gap': gap, 'loss': loss,
            'at_limit': list(at_limit)}


def saved():
    with REPORT.open(newline='') as f:
        return list(csv.DictReader(f))


class RuleTests(unittest.TestCase):
    current = result(5000, gap=23)

    def test_each_rule_can_fail_alone(self):
        self.assertEqual(judge(result(2000), self.current), [True]*4)
        for i, change in enumerate(({'error': 1.011}, {'gap': 23.}, {'at_limit': ['kills upper']},
                                    {'loss': 43.1})):
            with self.subTest(change=change):
                self.assertEqual(judge(result(2000, **change), self.current), [j != i for j in range(4)])

    def test_smallest_gap_wins_among_passing_values(self):
        best_but_failing = result(500, gap=1, error=2)
        self.assertEqual(choose([best_but_failing, result(1000, gap=9), result(2000, gap=8), self.current]), 2000)

    def test_current_value_stays_if_none_pass(self):
        self.assertEqual(choose([result(500, error=2), self.current]), 5000)


class CalculationTests(unittest.TestCase):
    def test_gap_ignores_direction(self):
        self.assertAlmostEqual(average_gap([21.9*1.1, 13.4*.9, 12]), 20/3)

    def test_kill_rate_is_half_the_maximum_at_half_saturation(self):
        elk = read_data()[2014][0]
        self.assertAlmostEqual(kill_rates(read_data(), 24, elk)[2], 12)

    def test_fit_uses_the_half_saturation_and_extra_start(self):
        truth = (.18, 16000, 24, .25)
        path = [(9000, 40)]
        for _ in range(6):
            path.append(advance(path[-1], truth, half_saturation=1000))
        self.assertEqual(training_error(truth, path, half_saturation=1000), 0)
        self.assertGreater(training_error(truth, path), .01)
        off_grid = (.171, 15321, 23.7, .247)
        path = [(9000, 40)]
        for _ in range(6):
            path.append(advance(path[-1], off_grid, half_saturation=1000))
        self.assertEqual(fit(path, extra_starts=[off_grid], half_saturation=1000), list(off_grid))


class ResultTests(unittest.TestCase):
    def test_file_reports_every_value(self):
        self.assertEqual([int(r['half_saturation']) for r in saved()], list(VALUES))
        self.assertEqual(list(saved()[0]), HEADER)

    def test_no_lower_value_passes(self):
        self.assertEqual([r['passes_all'] for r in saved()], ['no']*4 + [''])
        self.assertIn('**None of the lower values passed, so the plan says to keep 5,000.**', SECTION)

    def test_rules_table_matches_the_file(self):
        for cells, r in zip(table(SECTION, 'Half-saturation (elk)')[1:], saved(), strict=True):
            change = float(r['training_error_change_percent'])
            limit = r['at_limit'].split()
            with self.subTest(value=cells[0]):
                self.assertEqual(cells, [
                    f"{int(r['half_saturation']):,}", f'+{change:.1f}%' if change else '',
                    f"{float(r['average_gap_percent']):.0f}%",
                    f'Yes, {limit[0]}' if limit else 'No', f"{float(r['wolf_loss_percent']):.0f}%",
                    {'yes': 'Yes', 'no': 'No', '': 'Current value'}[r['passes_all']]])

    def test_other_results_table_matches_the_file(self):
        names = [f'{s}_mae_{m}' for m in FORECASTS for s in SPECIES]
        for cells, r in zip(table(SECTION, 'Elk at half the maximum'), saved(), strict=True):
            with self.subTest(value=cells[0]):
                self.assertEqual(cells, [
                    f"{int(r['half_saturation']):,}", f"{float(r['kill_rate_2014']):.1f}",
                    *(f'{float(r[name]):.0f}' for name in names),
                    f"{float(r['baseline_elk_year_20']):,.0f}",
                    f"{float(r['baseline_wolves_year_20']):.1f}"])


if __name__ == '__main__':
    unittest.main()
