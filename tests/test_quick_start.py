"""Check that the README quick start works and quotes the current results."""
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.validate import ROOT, evaluate, fit, metrics, read_data, CUTOFF

COMMANDS = ['git clone https://github.com/oakb1ack/Lupus.git', 'cd Lupus',
            'python3 -m unittest', 'python3 -m src.validate', 'git diff --stat reports/']


def quick_start():
    text = (ROOT/'README.md').read_text(encoding='utf-8')
    section = re.search(r'^## Quick start\n(.*?)(?=^## |\Z)', text, re.M | re.S)
    if not section:
        raise AssertionError('README.md has no "Quick start" section')
    return section[1]


class QuickStartTests(unittest.TestCase):
    def test_commands_are_listed_in_order(self):
        blocks = re.findall(r'^```sh\n(.*?)^```', quick_start(), re.M | re.S)
        self.assertEqual([c for block in blocks for c in block.splitlines()][:len(COMMANDS)], COMMANDS)

    def test_every_figure_has_a_command(self):
        listed = re.findall(r'^python3 -m src\.(plot_\w+)$', quick_start(), re.M)
        self.assertEqual(listed, sorted(p.stem for p in (ROOT/'src').glob('plot_*.py')))

    def test_python_version_matches_ci(self):
        workflow = (ROOT/'.github/workflows/tests.yml').read_text(encoding='utf-8')
        oldest = re.search(r"python-version: \['([\d.]+)'", workflow)[1]
        self.assertIn(f'Python {oldest} or newer', quick_start())

    def test_validate_runs_from_a_clean_copy(self):
        # A copy keeps the test from rewriting the committed reports.
        with tempfile.TemporaryDirectory() as folder:
            for name in ('src', 'data', 'reports'):
                shutil.copytree(ROOT/name, Path(folder)/name, ignore=shutil.ignore_patterns('__pycache__'))
            result = subprocess.run([sys.executable, '-m', 'src.validate'], cwd=folder,
                                    capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('species method n MAE RMSE', result.stdout)
        for method in re.findall(r'`(\w+_\w+)`', quick_start()):
            self.assertIn(f'elk {method} ', result.stdout)

    def test_quoted_errors_match_the_model(self):
        data = read_data()
        rows = evaluate(data, fit([data[y] for y in sorted(data) if y <= CUTOFF]))
        table = dict(re.findall(r'^\| (Elk|Wolves) \| (\d+ \| \d+) \|$', quick_start(), re.M))
        expected = {name: ' | '.join(f'{metrics(rows, name.lower(), column)[1]:.0f}' for column in (3, 4))
                    for name in ('Elk', 'Wolves')}
        self.assertEqual(table, expected)


if __name__ == '__main__':
    unittest.main()
