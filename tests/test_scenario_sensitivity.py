"""Check the sensitivity runs with made-up parameters, and their settings against the plan."""
import unittest

from src.model import advance
from src.scenario_sensitivity import (CHANGE, INPUTS, SCENARIOS, WIDER, cases, final_elk,
                                      ranking_rows, sensitivity_rows)
from src.scenarios import YEARS, project
from src.validate import ROOT
from tests.test_report_methods import table

PARAMS = (.18, 16000, 24, .25)  # illustrative, not the fitted values
FITTED = (*PARAMS, 5000, .02)
START = (8000, 50)


class SensitivityTests(unittest.TestCase):
    def test_constants_default_to_the_fixed_assumptions(self):
        self.assertEqual(advance(START, PARAMS, half_saturation=5000, conversion=.02), advance(START, PARAMS))
        for changed in ({'half_saturation': 4000}, {'conversion': .03}):
            self.assertNotEqual(advance(START, PARAMS, **changed), advance(START, PARAMS))
        for name in ('half_saturation', 'conversion'):
            for value in (0, -1, float('nan')):
                with self.subTest(name=name, value=value), self.assertRaises(ValueError):
                    advance(START, PARAMS, **{name: value})

    def test_one_at_a_time_changes_a_single_input_both_ways(self):
        found = [values for test, _, values in cases(PARAMS) if test == 'one_at_a_time']
        self.assertEqual(len(found), 2*len(INPUTS))
        for i in range(len(INPUTS)):
            for values, factor in zip(found[2*i:2*i+2], (1 - CHANGE, 1 + CHANGE)):
                self.assertAlmostEqual(values[i]/FITTED[i], factor)
                self.assertEqual(values[:i] + values[i+1:], FITTED[:i] + FITTED[i+1:])

    def test_wider_sets_match_the_plan(self):
        page = (ROOT/'docs/SCENARIOS.md').read_text(encoding='utf-8')
        planned = [tuple(None if cell == 'fitted' else float(cell.replace(',', '')) for cell in row[:4])
                   for row in table(page, 'Growth (per year)')]
        self.assertEqual(list(WIDER.values()), planned)
        self.assertIn(f'fixed constant by {CHANGE:.0%}', page)

    def test_each_level_uses_a_baseline_with_the_same_values(self):
        rows = sensitivity_rows(START, PARAMS)
        every = list(cases(PARAMS))
        self.assertEqual(len(rows), len(every)*len(SCENARIOS))
        for i, (_, _, values) in enumerate(every):
            for row in rows[i*len(SCENARIOS):(i + 1)*len(SCENARIOS)]:
                self.assertAlmostEqual(row[4], final_elk(START, values), places=5)
                self.assertAlmostEqual(row[6], row[5] - row[4], places=5)
                self.assertAlmostEqual(row[7], 100*row[6]/row[4], places=4)

    def test_final_elk_matches_the_scenario_runs(self):
        self.assertEqual(final_elk(START, FITTED, wolves=0), project((8000, 0), PARAMS, YEARS)[-1][0])
        self.assertEqual(final_elk(START, FITTED, removal=.04),
                         project(START, PARAMS, YEARS, elk_removal=.04)[-1][0])

    def test_ranking_puts_the_widest_spread_first(self):
        ranked = ranking_rows(sensitivity_rows(START, PARAMS))
        for i in range(0, len(ranked), len(INPUTS)):
            group = ranked[i:i + len(INPUTS)]
            self.assertEqual([row[2] for row in group], list(range(1, len(INPUTS) + 1)))
            self.assertEqual({row[3] for row in group}, set(INPUTS))
            spreads = [row[6] for row in group]
            self.assertEqual(spreads, sorted(spreads, reverse=True))


if __name__ == '__main__':
    unittest.main()
