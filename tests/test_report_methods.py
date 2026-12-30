"""Check the Data and Model sections of docs/REPORT.md against the code and data."""
import csv
import math
import re
import unittest

from src.model import PARAMETER_BOUNDS, advance
from src.validate import CUTOFF, ROOT, SPECIES, read_data
from tests.test_report import report_sections

SYMBOLS = {'growth': 'r', 'capacity': 'K', 'kills': 'm', 'loss': 'loss'}


def rows(path):
    with (ROOT/path).open(newline='') as stream:
        return list(csv.DictReader(stream))


def tables(text):
    """Return each Markdown table as a list of rows, without the divider."""
    found = []
    for block in re.findall(r'(?:^\|.*\|\n)+', text, re.M):
        lines = [[c.strip() for c in line.strip('|').split('|')] for line in block.splitlines()]
        found.append([lines[0], *lines[2:]])
    return found


def table(text, first_header):
    for found in tables(text):
        if found[0][0] == first_header:
            return found[1:]
    raise AssertionError(f'No table starts with "{first_header}"')


def plain(symbol):
    return re.sub(r'\\text\{(\w+)\}', r'\1', symbol.strip('$'))


def equations(text):
    """Return (name, Python expression) for each display equation, in order."""
    found = []
    for line in re.findall(r'^\$\$(.+)\$\$$', text, re.M):
        name, expression = re.split(r'=|\\leftarrow', plain(line), maxsplit=1)
        expression = re.sub(r'\\left|\\right', '', expression)
        expression = re.sub(r'\\frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', expression)
        tokens = re.findall(r'\d+(?:\.\d+)?|[A-Za-z]+|\S', expression.replace('\\exp', 'exp'))
        code = ''
        for previous, token in zip(['+', *tokens], tokens):
            # Symbols written side by side are multiplied.
            if previous != 'exp' and re.match(r'[\w)]', previous) and re.match(r'[\w(]', token):
                code += '*'
            code += token
        found.append((name.strip(), code))
    return found


class ReportMethodsTests(unittest.TestCase):
    def setUp(self):
        sections = report_sections()
        self.data, self.model = sections['Data'], sections['Model']

    def test_data_section_describes_the_series(self):
        series = read_data()
        self.assertIn('https://doi.org/10.1002/wlb3.01358', self.data)
        self.assertIn(f'{min(series)} to {max(series)}, {len(series)} years', self.data)
        self.assertEqual([(y, s) for y, pair in series.items()
                          for s, value in zip(SPECIES, pair) if value is None], [(2023, 'elk')])
        self.assertRegex(self.data, r'no elk value for 2023')
        stated = {r[0]: r[1:] for r in table(self.data, 'Year')}
        self.assertTrue({str(min(series)), str(CUTOFF), str(max(series))} <= set(stated))
        for year, values in stated.items():
            expected = ['blank' if v is None else f'{v:,}' for v in series[int(year)]]
            self.assertEqual(values, expected, year)

    def test_equations_reproduce_the_model(self):
        steps = equations(self.model)
        self.assertEqual([name for name, _ in steps], ['q', 'a', 'b', 'E', 'W'])
        params = {'growth': .18, 'capacity': 16000, 'kills': 24, 'loss': .25}
        for start in ((10000, 50), (1500, 90), (20000, 5)):
            values = {SYMBOLS[name]: value for name, value in params.items()}
            values.update(E=start[0], W=start[1], exp=math.exp)
            for _ in range(52):
                for name, code in steps:
                    values[name] = eval(code, {'__builtins__': {}}, values)
            for actual, expected in zip((values['E'], values['W']),
                                        advance(start, tuple(params.values()))):
                self.assertTrue(math.isclose(actual, expected, rel_tol=1e-12), (actual, expected))

    def test_every_symbol_is_defined_with_a_unit(self):
        defined = {plain(symbol): (meaning, unit)
                   for symbol, meaning, unit in table(self.model, 'Symbol')}
        used = {word for name, code in equations(self.model)
                for word in re.findall(r'[A-Za-z]+', f'{name} {code}')} - {'exp'}
        self.assertEqual(set(defined), used)
        for symbol, cells in defined.items():
            self.assertTrue(all(cells), symbol)
        for row in rows('reports/fitted_parameters.csv'):
            self.assertEqual(defined[SYMBOLS[row['parameter']]][1], row['unit'])

    def test_fitted_values_and_limits(self):
        stated = {plain(r[0]): r[1:] for r in table(self.model, 'Parameter')}
        fitted = {r['parameter']: float(r['value']) for r in rows('reports/fitted_parameters.csv')}
        self.assertEqual(set(stated), set(SYMBOLS.values()))
        for name, value in fitted.items():
            with self.subTest(parameter=name):
                shown, limits = stated[SYMBOLS[name]]
                digits = len(shown.partition('.')[2])
                self.assertEqual(shown, f'{value:,.{digits}f}')
                self.assertEqual(limits, ' to '.join(f'{x:,}' for x in PARAMETER_BOUNDS[name]))

    def test_training_and_test_years(self):
        fitted = rows('reports/fitted_parameters.csv')[0]
        first, last = int(fitted['training_start']), int(fitted['training_end'])
        self.assertIn(f'{first} to {last}', self.model)
        self.assertIn(f'{last-first} one-year steps', self.model)
        for species in SPECIES:
            years = [int(r['year']) for r in rows('reports/predictions.csv')
                     if r['species'] == species]
            self.assertIn(f'{species} for {min(years)} to {max(years)} ({len(years)} years)',
                          self.model)

    def test_sections_link_to_existing_method_headings(self):
        methods = (ROOT/'docs/METHODS.md').read_text(encoding='utf-8')
        anchors = {re.sub(r'[^\w\- ]', '', h.lower()).replace(' ', '-')
                   for h in re.findall(r'^#+ (.+)$', methods, re.M)}
        for name, text in (('Data', self.data), ('Model', self.model)):
            with self.subTest(section=name):
                linked = re.findall(r'\]\(METHODS\.md#([^)]+)\)', text)
                self.assertTrue(linked)
                self.assertLessEqual(set(linked), anchors)
                self.assertNotIn('issues/58', text)


if __name__ == '__main__':
    unittest.main()
