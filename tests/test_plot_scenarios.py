import csv
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src import plot_scenarios as ps
from src.figures import PUBLISHED
from src.validate import ROOT, SPECIES, read_data

HAS_MATPLOTLIB = importlib.util.find_spec('matplotlib') is not None


def rows(name):
    with (ROOT/f'reports/{name}.csv').open(newline='') as f:
        return list(csv.DictReader(f))


class DataTests(unittest.TestCase):
    def test_every_level_is_drawn_for_every_year(self):
        for scenario, name in (('starting_wolves', 'scenario_wolves'), ('removal_rate', 'scenario_harvest')):
            source, found = rows(name), ps.paths(scenario)
            self.assertEqual(set(found), {r[scenario] for r in source})
            for level, path in found.items():
                self.assertEqual(path['year'], list(range(21)))
                for species in SPECIES:
                    self.assertEqual(path[species], [float(r[species]) for r in source if r[scenario] == level])

    def test_both_scenarios_share_one_baseline(self):
        self.assertEqual(ps.paths('starting_wolves')['60'], ps.paths('removal_rate')['0'])

    def test_effects_agree_with_the_summary(self):
        summary = [float(r['elk_difference_percent']) for r in rows('scenario_summary')
                   if r['scenario'] != 'baseline']
        found = ps.effects()
        self.assertEqual(len(found), 4)
        for (_, fitted, ranges), expected in zip(found, summary, strict=True):
            self.assertAlmostEqual(fitted, expected, places=5)
            for low, high in ranges.values():
                self.assertLess(low, high)

    def test_simulations_do_not_look_like_published_counts(self):
        for _, _, styles in ps.SCENARIOS.values():
            self.assertEqual(len({s['linestyle'] for s in styles.values()}), len(styles))
            for style in styles.values():
                self.assertNotEqual(style['linestyle'], PUBLISHED['linestyle'])
                self.assertNotEqual(style.get('marker'), PUBLISHED['marker'])

    def test_caption_gives_the_starting_counts(self):
        text = (ROOT/'docs/REPORT.md').read_text(encoding='utf-8')
        caption = text.split('scenarios.png)')[1].split('\n\n')[1]
        elk, wolves = read_data()[2022]
        self.assertIn(f'{elk:,} elk and {wolves} wolves', caption)
        self.assertIn('Simulations, not observations', caption)

    def test_import_does_not_need_matplotlib(self):
        code = "import sys; sys.modules['matplotlib'] = None; import src.plot_scenarios"
        subprocess.run([sys.executable, '-c', code], cwd=ROOT, check=True)


@unittest.skipUnless(HAS_MATPLOTLIB, 'matplotlib is optional')
class FigureTests(unittest.TestCase):
    def test_panels_draw_every_run(self):
        axes = {ax.get_title('left')[0]: ax for ax in ps.draw().axes}
        self.assertEqual(sorted(axes), list('ABCDE'))
        for letters, scenario in (('AC', 'starting_wolves'), ('BD', 'removal_rate')):
            for letter, species in zip(letters, SPECIES):
                ax = axes[letter]
                self.assertIn(species, ax.get_ylabel())
                expected = [path[species] for path in ps.paths(scenario).values()]
                self.assertEqual([list(line.get_ydata()) for line in ax.get_lines()], expected)
                self.assertLess(max(map(max, expected)), ax.get_ylim()[1])
        diamonds = axes['E'].get_lines()[-1]
        self.assertEqual(list(diamonds.get_xdata()), [fitted for _, fitted, _ in ps.effects()])
        labels = [t.get_text() for t in axes['E'].get_yticklabels()]
        self.assertEqual(labels, [label for label, _, _ in ps.effects()])

    def test_saving_twice_gives_the_same_file(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder)/name for name in ('a.png', 'b.png')]
            for path in paths:
                ps.save(path)
            self.assertEqual(*(p.read_bytes() for p in paths))


if __name__ == '__main__':
    unittest.main()
