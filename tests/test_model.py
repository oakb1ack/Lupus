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

    def test_zero_removal_changes_nothing(self):
        for state in ((8000, 50), (16000, 0), (0, 50)):
            self.assertEqual(advance(state, PARAMS, elk_removal=0), advance(state, PARAMS))

    def test_removal_lowers_elk_without_wolves(self):
        unhunted, _ = advance((8000, 0), PARAMS)
        hunted, wolves = advance((8000, 0), PARAMS, elk_removal=.1)
        self.assertLess(hunted, unhunted)
        self.assertEqual(wolves, 0)

    def test_removal_is_a_yearly_per_capita_rate(self):
        # With no growth or wolves, only removal acts, whatever the herd or step size.
        for elk in (100, 8000):
            for steps in (1, 52):
                result, _ = advance((elk, 0), (0, 16000, 24, .25), steps, elk_removal=.1)
                self.assertAlmostEqual(result, elk * math.exp(-.1))

    def test_removal_affects_wolves_only_through_elk(self):
        # Updates are simultaneous, so one step changes elk but not yet wolves.
        for steps, compare in ((1, self.assertEqual), (52, self.assertLess)):
            _, hunted = advance((8000, 50), PARAMS, steps, elk_removal=.1)
            _, unhunted = advance((8000, 50), PARAMS, steps)
            compare(hunted, unhunted)

    def test_bad_removal(self):
        for removal in (-.1, math.nan, math.inf, -math.inf):
            with self.subTest(removal=removal), self.assertRaises(ValueError):
                advance((8000, 50), PARAMS, elk_removal=removal)

    def test_convergence_and_positivity(self):
        coarse = fine = (8000, 50)
        for _ in range(30):
            coarse = advance(coarse, PARAMS)
            fine = advance(fine, PARAMS, 104)
            for actual, refined in zip(coarse, fine):
                self.assertGreater(actual, 0)
                self.assertTrue(math.isclose(actual, refined, rel_tol=.01))

    def test_first_order_against_logistic_solution(self):
        growth, capacity, _, _ = PARAMS
        initial = 3000
        exact = capacity / (1 + (capacity/initial - 1)*math.exp(-growth))
        errors = [abs(advance((initial, 0), PARAMS, steps)[0] - exact)
                  for steps in (26, 52, 104)]
        for coarse, fine in zip(errors, errors[1:]):
            self.assertAlmostEqual(coarse/fine, 2, delta=.02)

    def test_positive_equilibrium_at_multiple_step_sizes(self):
        # At half saturation each wolf kills ten elk, balancing both per-capita rates.
        for steps in (1, 52, 104):
            self.assertEqual(advance((5000, 50), (.2, 10000, 20, .2), steps), (5000, 50))
