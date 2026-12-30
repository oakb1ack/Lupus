"""Check the numbers calculated for the published estimates section of docs/METHODS.md."""
import math
import re
import unittest
from statistics import mean

from src.model import HALF_SATURATION_ELK, WOLVES_PER_ELK_KILLED
from src.scenarios import START_YEAR, read_params
from src.validate import ROOT, read_data
from tests.test_report_methods import table

TEXT = (ROOT/'docs/METHODS.md').read_text(encoding='utf-8')
SECTION = re.search(r'^## Comparison with published estimates\n(.*?)(?=^## )', TEXT, re.M | re.S)[1]
GROWTH, CAPACITY, KILLS, LOSS = read_params()


def kill_rate(elk):
    return KILLS*elk/(elk + HALF_SATURATION_ELK)


class PublishedEstimateTests(unittest.TestCase):
    def test_model_values(self):
        for text in (f'Growth, {GROWTH:.3f} per year (about {100*math.expm1(GROWTH):.0f}% a year)',
                     f'Capacity, {CAPACITY:,.0f} elk', f'Maximum kills, {KILLS:.1f} elk',
                     f'Wolf loss, {LOSS:.3f} per year (about {-100*math.expm1(-LOSS):.0f}% a year)',
                     f'Half-saturation, {HALF_SATURATION_ELK:,} elk',
                     f'Conversion, {WOLVES_PER_ELK_KILLED} wolves'):
            self.assertIn(text, SECTION)

    def test_model_kill_rates_use_the_average_count(self):
        data = read_data()
        for period, average, model, _ in table(SECTION, 'Period'):
            first, last = map(int, period.split('–'))
            elk = mean(data[year][0] for year in range(first, last + 1))
            with self.subTest(period=period):
                self.assertEqual(average, f'{elk:,.0f}')
                self.assertEqual(model, f'{kill_rate(elk):.1f}')

    def test_kills_needed_for_steady_wolves(self):
        needed = LOSS/WOLVES_PER_ELK_KILLED
        self.assertEqual(round(needed), 12)
        self.assertEqual(round(HALF_SATURATION_ELK*needed/(KILLS - needed), -2), 4600)
        elk = read_data()[START_YEAR][0]
        self.assertIn(f'At the {elk:,} elk counted in {START_YEAR}, each modelled wolf kills only '
                      f'{kill_rate(elk):.1f}.', SECTION)

    def test_unit_conversions(self):
        for winter, yearly in ((1.8, '21.9 [4]'), (1.1, '13.4 [4]')):
            self.assertEqual(f'{winter*365/30:.1f} [4]', yearly)
            self.assertIn(yearly, SECTION)
        self.assertIn(f'ln(1.17) = {math.log(1.17):.3f}', SECTION)
        self.assertIn(f'−ln(1 − 0.20) = {-math.log(.8):.3f}', SECTION)
        self.assertIn(f'{-math.log(.737):.3f} and {-math.log(.614):.3f}', SECTION)
        gain = math.log(1.2) - math.log(.8)
        self.assertIn(f'= {gain:.3f} per year', SECTION)
        self.assertIn(f'gives {gain/21.9:.3f} to {gain/18:.3f}', SECTION)


if __name__ == '__main__':
    unittest.main()
