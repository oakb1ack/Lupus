import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src import lint_figures as lf
from src.figures import blank, panels, write
from src.validate import ROOT

HAS_MATPLOTLIB = importlib.util.find_spec('matplotlib') is not None
YEARS = [2000, 2001, 2002]


class TextTests(unittest.TestCase):
    def test_contrast_matches_known_values(self):
        self.assertAlmostEqual(lf.contrast((0, 0, 0), (1, 1, 1)), 21)
        self.assertAlmostEqual(lf.contrast((1, 1, 1), (1, 1, 1)), 1)

    def test_import_does_not_need_matplotlib(self):
        code = "import sys; sys.modules['matplotlib'] = None; import src.lint_figures"
        subprocess.run([sys.executable, '-c', code], cwd=ROOT, check=True)

    def captions(self, text):
        return [message for _, message in lf.check_captions('a.png', {'docs/X.md': text}, 'AB')]

    def test_good_captions(self):
        for start in ('**Caption.**', '**Figure 2.**'):
            self.assertEqual(self.captions(f'![Elk](../reports/a.png)\n\n{start} (A) elk (B) wolves\n'), [])

    def test_bad_captions(self):
        for text, expected in (
                ('Nothing', 'no page'),
                ('![](../reports/a.png)\n\n**Caption.** (A) (B)', 'alt text'),
                ('![Elk](../reports/a.png)\n\nOther text', 'needs a paragraph'),
                ('![Elk](../reports/a.png)\n\n**Caption.** (A) elk\n\n(B)', r'\(B\)')):
            with self.subTest(text=text):
                found = self.captions(text)
                self.assertEqual(len(found), 1)
                self.assertRegex(found[0], expected)

    def test_png_size_rejects_other_files(self):
        with self.assertRaises(ValueError):
            lf.png_size(b'GIF89a')


@unittest.skipUnless(HAS_MATPLOTLIB, 'matplotlib is optional')
class FigureTests(unittest.TestCase):
    def setUp(self):
        self.figure = panels(YEARS)
        self.top, self.bottom = self.figure.axes
        for ax in self.figure.axes:
            ax.plot(YEARS, [1, 2, 3], color='black', linewidth=2, label='Count')
            ax.set_ylim(0, 4)
        self.line = self.top.get_lines()[0]

    def rules(self):
        return {rule for rule, _ in lf.check_figure(self.figure)}

    def test_shared_layout_passes(self):
        self.assertEqual(list(lf.check_figure(self.figure)), [])

    def test_each_rule_catches_its_problem(self):
        def second_line(**style):
            self.top.plot(YEARS, [3, 2, 1], color='blue', linewidth=2, **style)

        problems = {
            'size': lambda: self.figure.set_size_inches(8, 6),
            'resolution': lambda: self.figure.set_dpi(200),
            'background': lambda: self.top.set_facecolor('#eeeeee'),
            'title-in-image': lambda: self.figure.suptitle('Title', fontsize=12),
            'text-size': lambda: self.top.set_ylabel('Number of elk', fontsize=7),
            'font': lambda: self.top.set_ylabel('Number of elk', fontfamily='DejaVu Serif'),
            'contrast': lambda: self.line.set_color('#f47230'),
            'text-cut-off': lambda: self.top.text(2002, 1, 'A long note past the edge',
                                                  in_layout=False),
            'text-overlap': lambda: [self.top.text(2001, 1, word) for word in ('one', 'two')],
            'panel-letter': lambda: self.bottom.set_title('Wolves', loc='left'),
            'axis-label': lambda: self.bottom.set_xlabel(''),
            'count-axis': lambda: self.top.set_ylim(1, 4),
            'frame': lambda: self.top.spines['top'].set_visible(True),
            'line-width': lambda: self.line.set_linewidth(.5),
            'color-only': second_line,
            'legend-cover': lambda: self.top.legend(loc='center'),
        }
        for rule, change in problems.items():
            with self.subTest(rule=rule):
                self.setUp()
                change()
                self.assertEqual(self.rules(), {rule})

    def test_faint_text_and_transparent_lines_fail_contrast(self):
        self.top.set_ylabel('Number of elk', color='#999999')
        self.assertEqual(self.rules(), {'contrast'})
        self.setUp()
        self.line.set_alpha(.2)
        self.assertEqual(self.rules(), {'contrast'})

    def test_different_line_style_or_marker_is_enough(self):
        for style in ({'linestyle': '--'}, {'marker': 's'}):
            with self.subTest(style=style):
                self.setUp()
                self.top.plot(YEARS, [3, 2, 1], color='blue', linewidth=2, **style)
                self.assertEqual(self.rules(), set())

    def test_color_bar_needs_a_label_but_no_panel_letter(self):
        figure = blank(4)
        ax = figure.subplots()
        ax.spines[['top', 'right']].set_visible(False)
        ax.set(xlabel='Year', ylabel='Rate')
        bar = figure.colorbar(ax.pcolormesh([[1, 2], [3, 4]]))
        self.assertEqual([rule for rule, _ in lf.check_figure(figure)], ['axis-label'])
        bar.set_label('Error')
        self.assertEqual(list(lf.check_figure(figure)), [])

    def test_saved_file_must_match_the_figure(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'a.png'
            self.assertEqual([rule for rule, _ in lf.check_file(path, self.figure)], ['file'])
            write(self.figure, path)
            self.assertEqual(lf.png_size(path.read_bytes()), (2250, 1800, 300))
            self.assertEqual(list(lf.check_file(path, self.figure)), [])
            self.figure.set_size_inches(7.5, 5)
            self.assertEqual([rule for rule, _ in lf.check_file(path, self.figure)], ['file'])

    def test_project_figures_pass(self):
        self.assertEqual(lf.lint(), [])


if __name__ == '__main__':
    unittest.main()
