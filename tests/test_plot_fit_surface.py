import importlib.util
import subprocess
import sys
import unittest

from src import plot_fit_surface as ps
from src.model import training_error
from src.validate import ROOT

HAS_MATPLOTLIB = importlib.util.find_spec('matplotlib') is not None


class SurfaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.training, cls.fitted = ps.training_counts(), ps.read_fitted()
        cls.errors = ps.surface(cls.training, cls.fitted)

    def test_grid_covers_the_search_range(self):
        self.assertEqual((ps.GROWTH[0], ps.GROWTH[-1]), (0, .4))
        self.assertEqual((ps.CAPACITY[0], ps.CAPACITY[-1]), (5000, 30000))
        self.assertEqual((len(self.errors), len(self.errors[0])),
                         (len(ps.GROWTH), len(ps.CAPACITY)))

    def test_training_stops_at_the_cutoff(self):
        self.assertEqual((len(self.training), self.training[-1]), (20, (2179, 42)))

    def test_every_value_fits_the_color_scale(self):
        values = [e for row in self.errors for e in row]
        # No grid point beats the fitted parameters.
        self.assertGreaterEqual(min(values), 0)
        self.assertLess(max(values), ps.LEVELS[-1])

    def test_documented_valley(self):
        # Some growth value stays within 1% at every capacity.
        self.assertTrue(all(min(column) < 1 for column in zip(*self.errors)))
        _, capacity, kills, loss = self.fitted
        lowest = training_error(self.fitted, self.training)
        near = [g for g in ps.GROWTH
                if training_error((g, capacity, kills, loss), self.training) < 1.01*lowest]
        self.assertEqual(near[0], 0)
        self.assertAlmostEqual(near[-1], .105)
        self.assertEqual(near, ps.GROWTH[:len(near)])

    def test_documented_share_of_error(self):
        from math import log
        from src.model import advance

        def error(params, i):
            return sum(log(advance(x, params)[i]/y[i])**2
                       for x, y in zip(self.training, self.training[1:]))
        elk, wolves = (error(self.fitted, i) for i in (0, 1))
        self.assertAlmostEqual(elk+wolves, training_error(self.fitted, self.training))
        self.assertEqual(f'{wolves/(elk+wolves):.0%}', '96%')
        self.assertEqual(f'{error((0, *self.fitted[1:]), 0)/elk - 1:.0%}', '23%')

    def test_import_does_not_need_matplotlib(self):
        code = "import sys; sys.modules['matplotlib'] = None; import src.plot_fit_surface"
        subprocess.run([sys.executable, '-c', code], cwd=ROOT, check=True)


@unittest.skipUnless(HAS_MATPLOTLIB, 'matplotlib is optional')
class FigureTests(unittest.TestCase):
    def test_figure_marks_the_fitted_point(self):
        fitted = ps.read_fitted()
        ax = ps.build().axes[0]
        point = ax.get_lines()[1]
        self.assertEqual(point.get_xydata().tolist(), [[fitted[1], fitted[0]]])


if __name__ == '__main__':
    unittest.main()
