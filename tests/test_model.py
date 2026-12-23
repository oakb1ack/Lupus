import math
import unittest

from src import model
from src.model import advance, fit

PARAMS = (.18, 16000, 24, .25)


class ModelTests(unittest.TestCase):
    def test_boundary_states(self):
        self.assertEqual(advance((0, 0), PARAMS), (0, 0))
        self.assertEqual(advance((16000, 0), PARAMS), (16000, 0))
        elk, wolves = advance((0, 50), PARAMS)
        self.assertEqual(elk, 0)
        self.assertAlmostEqual(wolves, 50 * math.exp(-.25))

    def test_fixed_constants(self):
        self.assertEqual(model.HALF_SATURATION_ELK, 5000)
        self.assertEqual(model.WOLVES_PER_ELK_KILLED, .02)

    def test_half_saturation_and_conversion(self):
        # At 5,000 elk each wolf kills half its maximum of 24, and each kill adds 0.02 wolves.
        elk, wolves = advance((5000, 10), (0, 16000, 24, 0), steps=1)
        self.assertAlmostEqual(elk, 5000 * math.exp(-10 * 12 / 5000))
        self.assertAlmostEqual(wolves, 10 * math.exp(.02 * 12))

    def test_bad_inputs(self):
        for state in ((-1, 0), (100, math.inf), (math.nan, 10)):
            with self.assertRaises(ValueError):
                advance(state, PARAMS)
        for params in ((.1, 0, 1, 1), (.1, 100, -1, 1)):
            with self.assertRaises(ValueError):
                advance((10, 2), params)
        for steps in (0, -1, 1.5, True):
            with self.assertRaises(ValueError):
                advance((10, 2), PARAMS, steps)
        for series in ([], [(1, 1)], [(1, 1), (0, 2)], [(1, 1), (None, 2)]):
            with self.assertRaises(ValueError):
                fit(series)

    def test_convergence_and_positivity(self):
        coarse = fine = (8000, 50)
        for _ in range(30):
            coarse = advance(coarse, PARAMS)
            fine = advance(fine, PARAMS, 104)
            for actual, refined in zip(coarse, fine):
                self.assertGreater(actual, 0)
                self.assertTrue(math.isclose(actual, refined, rel_tol=.01))
