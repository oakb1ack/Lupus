import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from src import validate as v
from src.model import PARAMETER_BOUNDS, advance, at_bounds, fit

INTERIOR = (.18, 16000, 24, .25)


class AtBoundsTest(unittest.TestCase):
    def test_bounds_are_unchanged(self):
        self.assertEqual(list(PARAMETER_BOUNDS.items()), [
            ('growth', (0, .4)), ('capacity', (5000, 30000)),
            ('kills', (0, 40)), ('loss', (0, .6))])

    def test_interior_parameters(self):
        self.assertEqual(at_bounds(INTERIOR), [])

    def test_each_parameter_at_each_bound(self):
        for i, (name, limits) in enumerate(PARAMETER_BOUNDS.items()):
            for side, limit in zip(('lower', 'upper'), limits):
                with self.subTest(name=name, side=side):
                    params = list(INTERIOR)
                    params[i] = limit
                    self.assertEqual(at_bounds(params), [(name, side, limit)])

    def test_several_parameters_at_bounds(self):
        self.assertEqual(at_bounds((.4, 5000, 24, .25)),
                         [('growth', 'upper', .4), ('capacity', 'lower', 5000)])

    def test_tolerance_scales_with_each_range(self):
        for i, (name, (low, high)) in enumerate(PARAMETER_BOUNDS.items()):
            for side, limit, inward in (('lower', low, 1), ('upper', high, -1)):
                for fraction, expected in ((1e-9, [(name, side, limit)]), (1e-3, [])):
                    with self.subTest(name=name, side=side, fraction=fraction):
                        params = list(INTERIOR)
                        params[i] = limit + inward*fraction*(high-low)
                        self.assertEqual(at_bounds(params), expected)

    def test_wrong_number_of_parameters(self):
        with self.assertRaises(ValueError):
            at_bounds(INTERIOR[:3])

    def test_fit_that_needs_growth_above_its_limit(self):
        series = [(6000, 10)]
        for _ in range(8):
            series.append(advance(series[-1], (.8, 16000, 24, .25)))
        self.assertIn(('growth', 'upper', .4), at_bounds(fit(series)))


class ValidateWarningTest(unittest.TestCase):
    def run_main(self, params):
        data = v.read_data()
        out, err = io.StringIO(), io.StringIO()
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder)/'reports').mkdir()
            with (mock.patch.object(v, 'ROOT', Path(folder)),
                  mock.patch.object(v, 'read_data', return_value=data),
                  mock.patch.object(v, 'fit', return_value=list(params)),
                  contextlib.redirect_stdout(out), contextlib.redirect_stderr(err)):
                v.main()
        return err.getvalue()

    def test_warns_at_a_bound(self):
        warning = self.run_main((.4, 16000, 24, .25))
        self.assertEqual(len(warning.splitlines()), 1)
        self.assertIn('growth', warning)
        self.assertIn('upper limit of 0.4', warning)

    def test_silent_away_from_bounds(self):
        self.assertEqual(self.run_main(INTERIOR), '')

    def test_silent_for_the_published_series(self):
        data = v.read_data()
        params = fit([data[y] for y in sorted(data) if y <= v.CUTOFF])
        self.assertEqual(at_bounds(params), [])
