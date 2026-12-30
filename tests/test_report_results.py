"""Check the Validation and Scenarios results in docs/REPORT.md against the files in reports/."""
import csv
import re
import unittest
from math import sqrt
from statistics import mean

from src.model import HALF_SATURATION_ELK, PARAMETER_BOUNDS, WOLVES_PER_ELK_KILLED
from src.scenario_harvest import REMOVAL_RATES
from src.scenario_wolves import WOLF_LEVELS
from src.scenarios import START_YEAR, YEARS, read_params
from src.validate import ROOT, SPECIES, read_data
from tests.test_report import report_sections
from tests.test_report_methods import table

METHODS = {'One-year forecast': 'one_year', 'Repeating last year’s count': 'previous_count',
           'Forecast from 2014': 'from_2014', 'Repeating the 2014 count': 'constant_2014'}
PAIRS = (('one_year', 'previous_count'), ('from_2014', 'constant_2014'))
NOISY = ('process', 'observation', 'both')
WHY = '### Why the scenarios behave this way'


def rows(name):
    with (ROOT/f'reports/{name}.csv').open(newline='') as f:
        return list(csv.DictReader(f))


def signed(value, digits=0):
    return f'{value:+,.{digits}f}'.replace('-', '−')


def forecast_errors(species, method):
    return [float(r[method]) - int(r['published']) for r in rows('predictions') if r['species'] == species]


def recovered(case, quantity, source='fitted'):
    return next({k: float(r[k]) for k in ('median', 'lower_quartile', 'upper_quartile')}
                for r in rows('synthetic_recovery_seeds')
                if (r['synthetic_case'], r['parameters'], r['quantity']) == (case, source, quantity))


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.text = report_sections()['Validation']

    def test_average_errors(self):
        expected = []
        for species in SPECIES:
            for label, method in METHODS.items():
                errors = forecast_errors(species, method)
                expected.append([species.capitalize(), label, f'{mean(map(abs, errors)):.0f}',
                                 f'{sqrt(mean(e*e for e in errors)):.0f}'])
        self.assertEqual(table(self.text, 'Species'), expected)

    def test_model_loses_on_average_but_not_every_year(self):
        for model, unchanged in PAIRS:
            for species in SPECIES:
                a, b = ([abs(e) for e in forecast_errors(species, m)] for m in (model, unchanged))
                self.assertGreater(mean(a), mean(b))
                animal = 'wolf' if species == 'wolves' else species
                closer = sum(x < y for x, y in zip(a, b))
                self.assertIn(f'{closer} of {len(a)} {animal} years', self.text)
        self.assertIn('lost to the unchanged count in all four comparisons', self.text)

    def test_direction_of_errors(self):
        expected = []
        for species in SPECIES:
            for period in ('training', 'test'):
                found = [r for r in rows('forecast_errors') if (r['species'], r['period']) == (species, period)]
                low = sum(float(r['signed_error']) < 0 for r in found)
                years = [int(r['year']) for r in found]
                expected.append([f'{species.capitalize()}, {period} years, {min(years)} to {max(years)}',
                                 f'{low} of {len(found)}',
                                 signed(mean(float(r['signed_error']) for r in found)),
                                 signed(mean(float(r['percent_error']) for r in found), 1) + '%'])
        self.assertEqual(table(self.text, 'One-year forecasts'), expected)
        for species in SPECIES:
            self.assertTrue(all(e < 0 for e in forecast_errors(species, 'from_2014')))
        self.assertIn('Every forecast from 2014 was too low', self.text)

    def test_recovery_of_known_values(self):
        names = {'Growth': 'growth', 'Capacity': 'capacity', 'Maximum kills': 'kills', 'Wolf loss': 'loss'}
        stated = {names[r[0]]: r[1:] for r in table(self.text, 'Value')}
        self.assertEqual(set(stated), set(PARAMETER_BOUNDS))
        truth = {r['quantity']: float(r['generating_value']) for r in rows('synthetic_recovery_seeds')
                 if r['generating_value']}
        for name, (true, median, middle) in stated.items():
            digits = {'capacity': 0, 'kills': 1}.get(name, 2)
            found = recovered('both', name)
            self.assertEqual(float(true.replace(',', '')), truth[name])
            self.assertEqual(median, f"{found['median']:,.{digits}f}")
            self.assertEqual(middle, f"{found['lower_quartile']:,.{digits}f} to {found['upper_quartile']:,.{digits}f}")

    def test_recovery_statements(self):
        for case in NOISY:
            capacity = recovered(case, 'capacity')
            self.assertTrue(8500 <= capacity['lower_quartile'] <= capacity['upper_quartile'] <= 11500)
            for name, true in (('growth', .2), ('kills', 20), ('loss', .2)):
                self.assertGreater(recovered(case, name)['lower_quartile'], true)
        self.assertIn('within 15% of the true value', self.text)
        self.assertEqual(recovered('both', 'growth')['median'], PARAMETER_BOUNDS['growth'][1])
        self.assertIn(f"{recovered('clean', 'growth')['median']:.2f} instead of 0.20", self.text)
        fitted, true = (recovered('both', 'five_year_elk_mae', s)['median'] for s in ('fitted', 'generating'))
        self.assertIn(f'{fitted:.0f} elk with the fitted values and {true:.0f} with the true ones', self.text)


class ScenarioTests(unittest.TestCase):
    def setUp(self):
        self.text = report_sections()['Scenarios']

    def test_settings(self):
        elk, wolves = read_data()[START_YEAR]
        stated = {r[0]: r[1] for r in table(self.text, 'Setting')}
        self.assertEqual(stated['Starting counts'], f'{elk:,} elk and {wolves} wolves, published for {START_YEAR}')
        self.assertEqual(stated['Length'], f'{YEARS} years')
        self.assertEqual(stated['Scenario A'], 'Start with {} or {} wolves'.format(*WOLF_LEVELS))
        self.assertEqual(stated['Scenario B'], 'Remove elk at a rate of {} or {} per year, every year'.format(*REMOVAL_RATES))

    def test_differences_in_the_planned_years(self):
        expected = []
        for name, column, label in (('scenario_wolves', 'starting_wolves', 'A. {} wolves'),
                                    ('scenario_harvest', 'removal_rate', 'B. Removal rate {}')):
            levels = {}
            for r in rows(name):
                levels.setdefault(r[column], {})[int(r['year'])] = r
            for level, path in list(levels.items())[1:]:
                expected.append([label.format('No' if level == '0' else level),
                                 *(signed(float(path[y]['elk_difference'])) for y in (5, 10, 20)),
                                 *(signed(float(path[y]['wolf_difference']), 1) for y in (5, 10, 20))])
        self.assertEqual(table(self.text, 'Difference from baseline'), expected)

    def test_elk_needed_to_keep_wolves_steady(self):
        _, _, kills, loss = read_params()
        needed = loss/WOLVES_PER_ELK_KILLED
        elk = HALF_SATURATION_ELK*needed/(kills - needed)
        self.assertIn(f'about {needed:.0f} elk per wolf per year', self.text)
        self.assertIn(f'about {round(elk, -2):,.0f} elk', self.text)
        highest = max(float(r['elk']) for name in ('scenario_wolves', 'scenario_harvest')
                      for r in rows(name) if float(r['wolves']) > 0)
        self.assertLess(highest, elk)

    def test_explanations_are_kept_apart_from_results(self):
        results, explanations = self.text.split(WHY)
        for word in ('because', 'too few elk', 'equations'):
            self.assertNotIn(word, results)
            self.assertIn(word, explanations)


class TraceTests(unittest.TestCase):
    def test_results_link_to_their_files_and_no_notes_remain(self):
        sections = report_sections()
        for name, files in (('Validation', ('predictions', 'forecast_errors', 'synthetic_recovery_seeds')),
                            ('Scenarios', ('scenario_wolves', 'scenario_harvest', 'scenario_sensitivity',
                                           'scenario_sensitivity_ranking', 'fitted_parameters'))):
            for file in files:
                self.assertIn(f'(../reports/{file}.csv)', sections[name])
            self.assertNotRegex(sections[name], r'issues/(59|49)\)|Still to write')

    def test_links_to_the_methods_page_exist(self):
        for page in ('METHODS', 'SCENARIOS'):
            headings = re.findall(r'^#+ (.+)$', (ROOT/f'docs/{page}.md').read_text(encoding='utf-8'), re.M)
            anchors = {re.sub(r'[^\w\- ]', '', h.lower()).replace(' ', '-') for h in headings}
            for name in ('Validation', 'Scenarios'):
                linked = set(re.findall(rf'\]\({page}\.md#([^)]+)\)', report_sections()[name]))
                self.assertLessEqual(linked, anchors)


if __name__ == '__main__':
    unittest.main()
