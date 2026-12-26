import csv
import unittest
from unittest.mock import patch

from src.recovery import TRUTH, experiment, simulate
from src.recovery_seeds import HEADER, REPORT, SEEDS, summarize

CASES = [(0, 0), (.05, 0), (0, .05), (.05, .05)]


def rows_for(growth, elk_error, generating_error=1.):
    """One seed's output from experiment, for a single case."""
    return [['process', 'generating', *TRUTH, generating_error, 2.],
            ['process', 'fitted', growth, 10000, 20, .2, elk_error, 4.]]


class SeedTests(unittest.TestCase):
    def test_seeds_do_not_share_random_streams(self):
        # simulate uses seed for process shocks and seed+1 for survey error.
        self.assertGreaterEqual(len(SEEDS), 20)
        streams = [s for seed in SEEDS for s in (seed, seed+1)]
        self.assertEqual(len(streams), len(set(streams)))

    @patch('src.recovery.fit', return_value=TRUTH)
    def test_experiment_uses_the_given_seed(self, mocked):
        list(experiment(44))
        self.assertEqual(mocked.call_count, 4)
        for call, (process, survey) in zip(mocked.call_args_list, CASES):
            _, training = simulate((9000, 40), TRUTH, 20, process, survey, seed=44)
            self.assertEqual(call.args[0], training)

    @patch('src.recovery.fit', return_value=TRUTH)
    def test_default_seed_is_unchanged(self, _):
        self.assertEqual(list(experiment()), list(experiment(42)))
        self.assertNotEqual(list(experiment()), list(experiment(44)))


class SummaryTests(unittest.TestCase):
    def summary(self, runs):
        return {(r[0], r[1], r[2]): r[3:] for r in summarize(runs)}

    def test_median_and_spread(self):
        runs = [rows_for(g, e) for g, e in
                [(.4, 50.), (.1, 10.), (.2, 20.), (.3, 30.), (.25, 40.)]]
        table = self.summary(runs)
        # generating value, seeds, median, lower quartile, upper quartile, minimum, maximum
        self.assertEqual(table['process', 'fitted', 'growth'], [.2, 5, .25, .2, .3, .1, .4])
        self.assertEqual(table['process', 'fitted', 'five_year_elk_mae'],
                         ['', 5, 30, 20, 40, 10, 50])

    def test_generating_rows_keep_only_forecast_errors(self):
        table = self.summary([rows_for(.1, 10., 1.), rows_for(.2, 20., 3.)])
        self.assertEqual([key[2] for key in table if key[1] == 'generating'],
                         ['five_year_elk_mae', 'five_year_wolf_mae'])
        self.assertEqual(table['process', 'generating', 'five_year_elk_mae'][2], 2)

    def test_seed_order_does_not_matter(self):
        runs = [rows_for(g, 10.) for g in (.1, .4, .2)]
        self.assertEqual(summarize(runs), summarize(runs[::-1]))


class ReportTests(unittest.TestCase):
    def test_committed_report_covers_every_case_and_the_original_seed(self):
        with REPORT.open(newline='') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        self.assertEqual(reader.fieldnames, HEADER)
        self.assertEqual(len(rows), 4*(4+2+2))
        self.assertEqual({int(r['seeds']) for r in rows}, {len(SEEDS)})
        self.assertIn(42, SEEDS)
        with (REPORT.parent/'synthetic_recovery.csv').open(newline='') as f:
            original = {(r['synthetic_case'], r['parameters']): r for r in csv.DictReader(f)}
        for r in rows:
            value = float(original[r['synthetic_case'], r['parameters']][r['quantity']])
            low, q1, middle, q3, high = (float(r[k]) for k in (
                'minimum', 'lower_quartile', 'median', 'upper_quartile', 'maximum'))
            self.assertTrue(low <= q1 <= middle <= q3 <= high)
            self.assertTrue(low <= value <= high)
