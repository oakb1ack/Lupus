import csv
import importlib.util
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src import plot_forecasts as pf
from src.validate import ROOT, SPECIES, metrics

HAS_MATPLOTLIB = importlib.util.find_spec('matplotlib') is not None


def same(drawn, expected):
    return len(drawn) == len(expected) and all(
        a == b or math.isnan(a) and math.isnan(b) for a, b in zip(drawn, expected))


class LineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = pf.read_predictions()

    def test_lines_match_the_committed_csv(self):
        with (ROOT/'reports/predictions.csv').open(newline='') as f:
            source = {(int(r['year']), r['species']): r for r in csv.DictReader(f)}
        for species in SPECIES:
            years, lines = pf.lines(self.rows, species)
            self.assertEqual(years, list(range(2014, 2024)))
            self.assertEqual(set(lines), {'published', 'one_year', 'from_2014'})
            for name, values in lines.items():
                for year, value in zip(years[1:], values[1:], strict=True):
                    row = source.get((year, species))
                    if row is None:
                        self.assertTrue(math.isnan(value))
                    else:
                        self.assertEqual(value, float(row[name]))

    def test_lines_start_from_the_2014_count(self):
        for species, count in (('elk', 2179), ('wolves', 42)):
            _, lines = pf.lines(self.rows, species)
            self.assertEqual((lines['published'][0], lines['from_2014'][0]), (count, count))
            # The first one-year forecast is for 2015.
            self.assertTrue(math.isnan(lines['one_year'][0]))

    def test_only_elk_2023_is_missing(self):
        for species in SPECIES:
            years, lines = pf.lines(self.rows, species)
            missing = [y for y, n in zip(years, lines['published']) if math.isnan(n)]
            self.assertEqual(missing, [2023] if species == 'elk' else [])

    def test_caption_scores_match_the_csv(self):
        rows = [(int(r['year']), r['species'], int(r['published']),
                 *(float(r[m]) for m in ('one_year', 'previous_count', 'from_2014', 'constant_2014')))
                for r in self.rows]
        text = (ROOT/'docs/METHODS.md').read_text(encoding='utf-8')
        caption = text.split('published_forecasts.png)')[1].split('\n\n')[1]
        for species in SPECIES:
            model, unchanged, model_2014, unchanged_2014 = (
                f'{metrics(rows, species, column)[1]:.0f}' for column in range(3, 7))
            self.assertIn(f'{model} {species} against {unchanged}', caption)
            self.assertIn(f'{model_2014} {species} against {unchanged_2014}', caption)

    def test_styles_do_not_rely_on_color(self):
        self.assertEqual(len({s['linestyle'] for s in pf.STYLES.values()}), 3)
        self.assertEqual(len({s['marker'] for s in pf.STYLES.values()}), 3)

    def test_import_does_not_need_matplotlib(self):
        code = "import sys; sys.modules['matplotlib'] = None; import src.plot_forecasts"
        subprocess.run([sys.executable, '-c', code], cwd=ROOT, check=True)

    def test_committed_figure_is_a_png(self):
        self.assertEqual(pf.FIGURE.read_bytes()[:8], b'\x89PNG\r\n\x1a\n')


@unittest.skipUnless(HAS_MATPLOTLIB, 'matplotlib is optional')
class FigureTests(unittest.TestCase):
    def test_panels_draw_every_line(self):
        rows = pf.read_predictions()
        figure = pf.draw(rows)
        self.assertEqual(len(figure.axes), 2)
        for ax, species in zip(figure.axes, SPECIES):
            years, lines = pf.lines(rows, species)
            self.assertIn(species, ax.get_ylabel())
            self.assertEqual(ax.get_ylim()[0], 0)
            drawn = ax.get_lines()
            self.assertEqual(len(drawn), 3)
            for line, values in zip(drawn, lines.values()):
                self.assertEqual(list(line.get_xdata()), years)
                self.assertTrue(same(line.get_ydata(), values))
                self.assertLess(max(v for v in values if not math.isnan(v)), ax.get_ylim()[1])
        # The legend must not cover the title or any elk value.
        figure.draw_without_rendering()
        legend = figure.axes[0].get_legend().get_window_extent()
        self.assertFalse(legend.overlaps(figure._suptitle.get_window_extent()))
        for line in figure.axes[0].get_lines():
            points = figure.axes[0].transData.transform(line.get_xydata())
            self.assertFalse(any(legend.contains(x, y) for x, y in points))
        labels = [t.get_text() for t in figure.axes[0].get_legend().get_texts()]
        self.assertEqual(labels, [s['label'] for s in pf.STYLES.values()])

    def test_saving_twice_gives_the_same_file(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder)/name for name in ('a.png', 'b.png')]
            for path in paths:
                pf.save(pf.read_predictions(), path)
            self.assertEqual(*(p.read_bytes() for p in paths))
