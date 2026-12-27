import importlib.util
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src import plot_counts as pc
from src.validate import ROOT, read_data

HAS_MATPLOTLIB = importlib.util.find_spec('matplotlib') is not None


class SeriesTests(unittest.TestCase):
    def test_missing_year_stays_in_place_as_a_gap(self):
        years, counts = pc.series({2021: (10, 1), 2022: (None, 2), 2023: (30, 3)}, 'elk')
        self.assertEqual(years, [2021, 2022, 2023])
        self.assertEqual((counts[0], counts[2]), (10, 30))
        self.assertTrue(math.isnan(counts[1]))

    def test_year_absent_from_the_table_is_also_a_gap(self):
        years, counts = pc.series({2021: (10, 1), 2023: (30, 3)}, 'wolves')
        self.assertEqual(years, [2021, 2022, 2023])
        self.assertTrue(math.isnan(counts[1]))

    def test_published_values_are_unchanged(self):
        data = read_data()
        for i, species in enumerate(('elk', 'wolves')):
            years, counts = pc.series(data, species)
            self.assertEqual(years, list(range(1995, 2024)))
            missing = [y for y, n in zip(years, counts) if math.isnan(n)]
            self.assertEqual(missing, [2023] if species == 'elk' else [])
            self.assertEqual([n for n in counts if not math.isnan(n)],
                             [data[y][i] for y in years if data[y][i] is not None])

    def test_import_does_not_need_matplotlib(self):
        code = "import sys; sys.modules['matplotlib'] = None; import src.plot_counts"
        subprocess.run([sys.executable, '-c', code], cwd=ROOT, check=True)

    def test_committed_figure_is_a_png(self):
        self.assertEqual(pc.FIGURE.read_bytes()[:8], b'\x89PNG\r\n\x1a\n')


@unittest.skipUnless(HAS_MATPLOTLIB, 'matplotlib is optional')
class FigureTests(unittest.TestCase):
    def test_panels_show_the_published_series_with_a_gap(self):
        data = read_data()
        axes = pc.draw(data).axes
        self.assertEqual(len(axes), 2)
        for ax, species in zip(axes, ('elk', 'wolves')):
            years, counts = pc.series(data, species)
            line = ax.get_lines()[0]
            self.assertEqual(list(line.get_xdata()), years)
            for drawn, expected in zip(line.get_ydata(), counts, strict=True):
                self.assertTrue(drawn == expected or math.isnan(drawn) and math.isnan(expected))
            self.assertIn(species, ax.get_ylabel().lower())
            self.assertEqual(ax.get_ylim()[0], 0)
            low, high = ax.get_xlim()
            self.assertTrue(low < 1995 and high > 2023)
            notes = [t.get_text() for t in ax.texts if 'No 2023 value' in t.get_text()]
            self.assertEqual(len(notes), species == 'elk')

    def test_saving_twice_gives_the_same_file(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder)/name for name in ('a.png', 'b.png')]
            for path in paths:
                pc.save(read_data(), path)
            self.assertEqual(*(p.read_bytes() for p in paths))
