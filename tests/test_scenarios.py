import math
import unittest

from src.model import advance
from src.scenarios import compare, project

PARAMS = (.18, 16000, 24, .25)
START = (8000, 50)


class ScenarioTests(unittest.TestCase):
    def test_path_starts_at_the_starting_state_and_has_every_year(self):
        path = project(START, PARAMS, 10)
        self.assertEqual(path[0], START)
        self.assertEqual(len(path), 11)

    def test_each_year_advances_the_one_before(self):
        for removal in (0, .1):
            path = project(START, PARAMS, 5, elk_removal=removal)
            for before, after in zip(path, path[1:]):
                self.assertEqual(after, advance(before, PARAMS, elk_removal=removal))

    def test_zero_wolves_stay_at_zero(self):
        path = project((8000, 0), PARAMS, 30)
        self.assertEqual([wolves for _, wolves in path], [0] * 31)

    def test_removal_applies_every_year(self):
        # With no growth or wolves, only removal acts, so elk decay by the same factor yearly.
        path = project((8000, 0), (0, 16000, 24, .25), 4, elk_removal=.1)
        for year, (elk, _) in enumerate(path):
            self.assertAlmostEqual(elk, 8000 * math.exp(-.1 * year))

    def test_bad_years(self):
        for years in (0, -1, 1.5, True):
            with self.subTest(years=years), self.assertRaises(ValueError):
                project(START, PARAMS, years)

    def test_identical_inputs_give_zero_difference(self):
        difference = compare(project(START, PARAMS, 10), project(START, PARAMS, 10))
        self.assertEqual(difference, [(0, 0)] * 11)

    def test_difference_is_scenario_minus_baseline(self):
        self.assertEqual(compare([(10, 5), (8, 6)], [(10, 5), (11, 4)]), [(0, 0), (-3, 2)])

    def test_unequal_lengths_are_rejected(self):
        with self.assertRaises(ValueError):
            compare(project(START, PARAMS, 3), project(START, PARAMS, 4))
