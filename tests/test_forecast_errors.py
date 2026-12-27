import csv
import unittest
from unittest.mock import patch

from src import forecast_errors as fe
from src.validate import CUTOFF, read_data

PARAMS = (.05, 10000, 25, .24)


class ErrorTests(unittest.TestCase):
    def test_sign_is_prediction_minus_published(self):
        below = fe.error_row('test', 2015, 'elk', 210, 200, 150.)
        above = fe.error_row('test', 2015, 'elk', 210, 200, 250.)
        self.assertEqual(below, ['test', 2015, 'elk', 210, 200, 150, -50, -25])
        self.assertEqual(above[-2:], [50, 25])

    def test_summary_keeps_direction(self):
        rows = [fe.error_row('test', y, 'elk', 100, 100, p)
                for y, p in ((2015, 90.), (2016, 80.), (2017, 120.))]
        rows.append(fe.error_row('training', 2014, 'elk', 100, 100, 500.))
        rows.append(fe.error_row('test', 2015, 'wolves', 100, 100, 500.))
        self.assertEqual(fe.summary(rows, 'test', 'elk'), (3, 2, -10/3, -10/3))


class TrainingTests(unittest.TestCase):
    def test_years_and_starting_counts(self):
        data = read_data()
        rows = fe.training_errors(data, PARAMS)
        self.assertEqual([r[1] for r in rows if r[2] == 'elk'], list(range(1996, CUTOFF+1)))
        self.assertEqual({r[0] for r in rows}, {'training'})
        for _, year, species, previous, published, *_ in rows:
            i = fe.SPECIES.index(species)
            self.assertEqual((previous, published), (data[year-1][i], data[year][i]))

    def test_test_years_cannot_affect_the_fit_or_training_errors(self):
        data = read_data()
        changed = {y: pair if y <= CUTOFF else (1, 1) for y, pair in data.items()}
        with patch.object(fe, 'fit', return_value=PARAMS) as mocked:
            self.assertEqual(fe.fitted_training_errors(data), fe.fitted_training_errors(changed))
        for call in mocked.call_args_list:
            self.assertEqual(call.args[0], [data[y] for y in range(1995, CUTOFF+1)])


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with fe.REPORT.open(newline='') as f:
            reader = csv.DictReader(f)
            cls.rows, cls.header = list(reader), reader.fieldnames

    def errors(self, species, years):
        return [float(r['signed_error']) for r in self.rows
                if r['species'] == species and int(r['year']) in years]

    def test_covers_every_forecast(self):
        self.assertEqual(self.header, fe.HEADER)
        keys = [(int(r['year']), r['species']) for r in self.rows]
        # 2023 has no published elk value.
        self.assertEqual(keys, [(y, s) for y in range(1996, 2024) for s in fe.SPECIES
                                if (y, s) != (2023, 'elk')])
        self.assertTrue(all((r['period'] == 'test') == (int(r['year']) > CUTOFF) for r in self.rows))

    def test_test_rows_match_the_committed_forecasts(self):
        with fe.PREDICTIONS.open(newline='') as f:
            expected = [[str(x) for x in row] for row in fe.saved_errors(csv.DictReader(f))]
        self.assertEqual([list(r.values()) for r in self.rows if r['period'] == 'test'], expected)

    def test_documented_elk_pattern(self):
        self.assertTrue(all(e < 0 for e in self.errors('elk', range(2004, 2009))))
        self.assertTrue(all(e > 0 for e in self.errors('elk', range(2009, 2013))))
        self.assertTrue(all(e < 0 for e in self.errors('elk', range(2013, 2023))))
