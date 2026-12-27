import csv
import unittest
from src import validate as v


class HistoricalTest(unittest.TestCase):
    def test_split_and_missing_data(self):
        data = v.read_data()
        training = [data[y] for y in range(1995, 2015)]
        params = v.fit(training)
        rows = v.evaluate(data, params)
        self.assertEqual(len(rows), 17)
        self.assertEqual(rows[-1][:3], (2023, 'wolves', 69))
        self.assertEqual(v.metrics(rows, 'elk', 4)[:2], (8, 87))
        self.assertAlmostEqual(v.metrics(rows, 'elk', 3)[1], 173.87, places=2)
        self.assertAlmostEqual(v.metrics(rows, 'wolves', 3)[1], 13.41, places=2)
        data[2015] = (3000, 80)
        changed = v.evaluate(data, params)
        self.assertEqual(rows[0][3], changed[0][3])
        self.assertNotEqual(rows[2][3], changed[2][3])
        self.assertEqual([r[5] for r in rows], [r[5] for r in changed])


class FittedParametersTest(unittest.TestCase):
    # Capacity is a tie at six decimals, so rounding there could differ by platform.
    PARAMS = [0.0528515625, 10311.5234375, 24.771484375, 0.23857421875]

    def test_rows_have_units_and_training_years(self):
        self.assertEqual(v.parameter_rows(self.PARAMS, range(1995, 2015)), [
            ('growth', '0.0528516', 'per year', 1995, 2014),
            ('capacity', '10311.5', 'elk', 1995, 2014),
            ('kills', '24.7715', 'elk per wolf per year', 1995, 2014),
            ('loss', '0.238574', 'per year', 1995, 2014),
        ])

    def test_rounding_ignores_floating_point_noise(self):
        expected = v.parameter_rows(self.PARAMS, range(1995, 2015))
        for factor in (1 - 1e-12, 1 + 1e-12):
            noisy = [x*factor for x in self.PARAMS]
            self.assertEqual(v.parameter_rows(noisy, range(1995, 2015)), expected)

    def test_committed_file_matches_the_fit(self):
        data = v.read_data()
        years = [y for y in sorted(data) if y <= v.CUTOFF]
        rows = v.parameter_rows(v.fit([data[y] for y in years]), years)
        with (v.ROOT/'reports/fitted_parameters.csv').open(newline='') as f:
            header, *saved = csv.reader(f)
        self.assertEqual(header, ['parameter', 'value', 'unit', 'training_start', 'training_end'])
        self.assertEqual(saved, [[str(x) for x in row] for row in rows])
