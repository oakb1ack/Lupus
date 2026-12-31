"""Exercise the README workflow without touching a developer's reports."""
import csv
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src import cover, plot_sensitivity, scenario_summary
from src.validate import ROOT


class ReproductionTests(unittest.TestCase):
    def test_clean_run_and_custom_example(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for directory in ('src', 'data', 'assets'):
                shutil.copytree(ROOT/directory, root/directory,
                                ignore=shutil.ignore_patterns('__pycache__'))
            subprocess.run([sys.executable, '-m', 'src.reproduce'], cwd=root,
                           check=True, capture_output=True, timeout=120)
            for name in ('fitted_parameters', 'scenario_wolves', 'scenario_harvest',
                         'scenario_summary', 'scenario_sensitivity', 'scenario_sensitivity_ranking'):
                path = f'reports/{name}.csv'
                self.assertEqual((root/path).read_text(), (ROOT/path).read_text(), name)
            meta = json.loads((root/'build/run.json').read_text())
            self.assertEqual(meta['fit_years'], [1995, 2014])
            self.assertEqual(meta['initial_elk_wolves'], [1727, 60])
            page = (root/'build/lupus.html').read_text(encoding='utf-8')
            data = json.loads(re.search(r'<script id="runs" type="application/json">(.+?)</script>', page)[1])
            self.assertEqual(data, scenario_summary.read_runs())
            self.assertNotIn('FONT_', page)
            example = (ROOT/'docs/RUNS.md').read_text(encoding='utf-8').split('```python\n')[1].split('```')[0]
            subprocess.run([sys.executable, '-c', example], cwd=root, check=True, capture_output=True)
            with (root/'build/custom.csv').open() as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 42)
            self.assertEqual(rows[-1]['starting_wolves'], '45')

    def test_sensitivity_grid_matches_perturbations(self):
        with (ROOT/'reports/scenario_sensitivity.csv').open() as stream:
            cases = [row for row in csv.DictReader(stream) if row['test'] == 'one_at_a_time']
        for name, row in zip(plot_sensitivity.LABELS, plot_sensitivity.spreads(), strict=True):
            for (scenario, level), value in zip(plot_sensitivity.SCENARIOS, row, strict=True):
                pair = [float(r['percent_difference']) for r in cases if r['case'].split()[0] == name
                        and r['scenario'] == scenario and float(r['level']) == level]
                self.assertEqual(len(pair), 2)
                self.assertAlmostEqual(value, abs(pair[0]-pair[1]))

    @unittest.skipUnless(importlib.util.find_spec('matplotlib'), 'matplotlib is optional')
    def test_cover_lines_are_the_saved_paths(self):
        chart = cover.build().axes[-1]
        paths = scenario_summary.read_runs()['starting_wolves']
        for line, level in zip(chart.lines, ('0','30','60'), strict=True):
            self.assertEqual(list(line.get_ydata()), [r['elk'] for r in paths[level]])
