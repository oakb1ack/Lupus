"""Check the worked weekly step in docs/METHODS.md against the model."""
import contextlib
import io
import math
import re
import unittest

from src.model import advance
from src.validate import ROOT

START = (10000, 50)
GROWTH, CAPACITY, KILLS, LOSS = PARAMS = (.18, 16000, 24, .25)


def section():
    text = (ROOT/'docs/METHODS.md').read_text(encoding='utf-8')
    match = re.search(r'^## Worked example\n(.*?)(?=^## )', text, re.M | re.S)
    if match is None:
        raise AssertionError('docs/METHODS.md has no "Worked example" section')
    return match[1]


def weekly_step(state):
    """The documented equations, written out separately from advance."""
    elk, wolves = state
    kills_per_wolf = KILLS * elk / (elk + 5000)
    elk_rate = GROWTH * (1 - elk/CAPACITY) - kills_per_wolf * wolves / elk
    wolf_rate = .02 * kills_per_wolf - LOSS
    return elk * math.exp(elk_rate/52), wolves * math.exp(wolf_rate/52)


class WorkedExampleTests(unittest.TestCase):
    def assertStatesClose(self, actual, expected):
        for a, b in zip(actual, expected, strict=True):
            self.assertTrue(math.isclose(a, b, rel_tol=1e-12), (a, b))

    def test_hand_calculation(self):
        # Yearly rates worked by hand: elk 0.0675 - 0.08, wolves 0.32 - 0.25.
        elk, wolves = weekly_step(START)
        self.assertAlmostEqual(elk, 10000 * math.exp(-.0125/52))
        self.assertAlmostEqual(wolves, 50 * math.exp(.07/52))

    def test_first_step_matches_model(self):
        # Yearly rates divided by 52 make advance's single step one week long.
        weekly = (GROWTH/52, CAPACITY, KILLS/52, LOSS/52)
        self.assertStatesClose(weekly_step(START), advance(START, weekly, steps=1))

    def test_52_steps_match_a_year(self):
        state = START
        for _ in range(52):
            state = weekly_step(state)
        self.assertStatesClose(state, advance(START, PARAMS, steps=52))

    def test_documented_hand_steps(self):
        elk, wolves = START
        kills_per_wolf = KILLS * elk / (elk + 5000)
        growth = GROWTH * (1 - elk/CAPACITY)
        killed = kills_per_wolf * wolves / elk
        wolf_rate = .02 * kills_per_wolf - LOSS
        next_elk, next_wolves = weekly_step(START)
        results = (
            f'= {kills_per_wolf:.0f} elk per year.',
            f'= {growth:.4f} per year.',
            f'= {killed:.2f} per year.',
            f'= \N{MINUS SIGN}{abs(growth - killed):.4f} per year.',
            f'= {wolf_rate:.2f} per year.',
            f'= {next_elk:,.2f} elk.',
            f'= {next_wolves:.2f} wolves.',
        )
        steps = re.findall(r'^\d\. .*', section(), re.M)
        self.assertEqual(len(steps), len(results))
        for step, result in zip(steps, results):
            with self.subTest(step=step):
                self.assertIn(result, step)

    def test_documented_code_prints_documented_output(self):
        text = section()
        code = re.search(r'```python\n(.*?)```', text, re.S)
        output = re.search(r'```text\n(.*?)```', text, re.S)
        self.assertIsNotNone(code)
        self.assertIsNotNone(output)
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            exec(code[1], {})
        self.assertEqual(printed.getvalue(), output[1])
