"""Check the scenario summary with small made-up runs, then against the saved files."""
import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import scenario_summary
from src.scenario_summary import HEADER, REPORT, SOURCES, summarize
from src.validate import ROOT
from tests.test_report import report_sections
from tests.test_report_methods import table


def run(elk, wolves, base_elk=None, base_wolves=None):
    """Return yearly rows in the format of the scenario files."""
    return [{'year': y, 'elk': e, 'wolves': w, 'elk_difference': e - be, 'wolf_difference': w - bw}
            for y, (e, w, be, bw) in enumerate(zip(elk, wolves, base_elk or elk, base_wolves or wolves))]


BASE = ([100., 80., 90.], [10., 6., 4.])
FEWER = ([100., 95., 120.], [5., 4., 3.])
REMOVAL = ([100., 70., 45.], [10., 5., 3.])


def made_up():
    return {'starting_wolves': {'10': run(*BASE), '5': run(*FEWER, *BASE)},
            'removal_rate': {'0': run(*BASE), '0.1': run(*REMOVAL, *BASE)}}


class SummaryTests(unittest.TestCase):
    def rows(self, runs):
        return [dict(zip(HEADER, row, strict=True)) for row in summarize(runs)]

    def test_each_run_has_its_main_numbers(self):
        base, fewer, removal = self.rows(made_up())
        self.assertEqual((base['scenario'], base['level']), ('baseline', ''))
        self.assertEqual((base['final_elk'], base['final_wolves'], base['elk_difference']), (90, 4, 0))
        self.assertEqual((fewer['scenario'], fewer['level'], fewer['final_year']), ('starting_wolves', '5', 2))
        self.assertEqual((fewer['elk_difference'], fewer['wolf_difference']), (30, -1))
        self.assertAlmostEqual(fewer['elk_difference_percent'], 100*30/90, places=5)
        self.assertEqual((removal['elk_difference'], removal['elk_difference_percent']), (-45, -50))

    def test_lowest_elk_can_be_before_the_last_year(self):
        lows = [(r['lowest_elk'], r['lowest_elk_year']) for r in self.rows(made_up())]
        self.assertEqual(lows, [(80, 1), (95, 1), (45, 2)])

    def test_first_year_is_used_when_the_lowest_repeats(self):
        runs = made_up()
        runs['removal_rate']['0.1'] = run([100., 50., 50.], [10., 5., 3.], *BASE)
        self.assertEqual(self.rows(runs)[2]['lowest_elk_year'], 1)

    def test_different_baselines_are_rejected(self):
        runs = made_up()
        runs['removal_rate']['0'] = run([100., 80., 91.], BASE[1])
        with self.assertRaisesRegex(ValueError, 'same baseline'):
            summarize(runs)

    def test_each_file_needs_one_baseline(self):
        for change in ('missing', 'extra'):
            runs = made_up()
            if change == 'missing':
                del runs['removal_rate']['0']
            else:
                runs['removal_rate']['0.0'] = run(*BASE)
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, 'one baseline'):
                summarize(runs)

    def test_model_is_not_rerun(self):
        with tempfile.TemporaryDirectory() as folder, \
                patch('src.model.advance', side_effect=AssertionError('model was run')), \
                patch('src.scenarios.advance', side_effect=AssertionError('model was run')), \
                patch.object(scenario_summary, 'REPORT', Path(folder)/'summary.csv'):
            scenario_summary.main()
            self.assertEqual((Path(folder)/'summary.csv').read_text(), REPORT.read_text())


class SavedSummaryTests(unittest.TestCase):
    def setUp(self):
        with REPORT.open(newline='') as f:
            self.saved = list(csv.DictReader(f))

    def test_saved_numbers_match_the_yearly_files(self):
        yearly = {}
        for scenario, path in SOURCES.items():
            with path.open(newline='') as f:
                for r in csv.DictReader(f):
                    yearly.setdefault((scenario, r[scenario]), []).append(r)
        self.assertEqual([(r['scenario'], r['level']) for r in self.saved],
                         [('baseline', ''), ('starting_wolves', '30'), ('starting_wolves', '0'),
                          ('removal_rate', '0.02'), ('removal_rate', '0.04')])
        for r in self.saved[1:]:
            path = yearly[r['scenario'], r['level']]
            for name, column in (('final_year', 'year'), ('final_elk', 'elk'), ('final_wolves', 'wolves'),
                                 ('elk_difference', 'elk_difference'), ('wolf_difference', 'wolf_difference')):
                self.assertEqual(float(r[name]), float(path[-1][column]))
            self.assertEqual(float(r['lowest_elk']), min(float(p['elk']) for p in path))
            self.assertEqual(float(path[int(r['lowest_elk_year'])]['elk']), float(r['lowest_elk']))

    def test_report_table_uses_the_summary(self):
        text = report_sections()['Scenarios']
        self.assertIn('(../reports/scenario_summary.csv)', text)
        for cells, r in zip(table(text, 'Run'), self.saved, strict=True):
            change = f"{float(r['elk_difference']):+,.0f} ({float(r['elk_difference_percent']):+.0f}%)"
            self.assertEqual(cells[1:], [
                f"{float(r['final_elk']):,.0f}",
                '' if r['scenario'] == 'baseline' else change.replace('-', '−'),
                f"{float(r['lowest_elk']):,.0f} ({r['lowest_elk_year']})",
                f"{float(r['final_wolves']):.1f}" if float(r['final_wolves']) else '0'])

    def test_ci_rebuilds_the_summary_after_the_runs(self):
        workflow = (ROOT/'.github/workflows/tests.yml').read_text(encoding='utf-8')
        steps = [workflow.index(f'python -m src.scenario_{name}\n') for name in ('wolves', 'harvest', 'summary')]
        self.assertEqual(steps, sorted(steps))


if __name__ == '__main__':
    unittest.main()
