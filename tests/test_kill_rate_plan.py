"""Check the current-model numbers in docs/KILL_RATE_PLAN.md. No other value is fitted here."""
import unittest
from statistics import mean

from src.model import HALF_SATURATION_ELK
from src.scenarios import read_params
from src.validate import CUTOFF, ROOT, read_data
from tests.test_report_methods import table

PAGE = (ROOT/'docs/KILL_RATE_PLAN.md').read_text(encoding='utf-8')


class KillRatePlanTests(unittest.TestCase):
    def test_current_kill_rates_and_gaps(self):
        data, kills = read_data(), read_params()[2]
        counts = [mean(data[y][0] for y in years) for years in
                  (range(1995, 2001), range(2001, 2005), [CUTOFF])]
        gaps = []
        for elk, (count, published, model, gap) in zip(counts, table(PAGE, 'Elk count used'), strict=True):
            rate = kills*elk/(elk + HALF_SATURATION_ELK)
            gaps.append(abs(rate/float(published.split()[-1]) - 1))
            with self.subTest(count=count):
                self.assertEqual(count.split()[0], f'{elk:,.0f}')
                self.assertEqual(model, f'{rate:.1f}')
                self.assertEqual(gap, f'{gaps[-1]:.0%}')
        self.assertIn(f'The average gap is now {mean(gaps):.0%}.', PAGE)


if __name__ == '__main__':
    unittest.main()
