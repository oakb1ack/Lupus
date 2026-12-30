import importlib.util
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src import report_pdf as rp
from src.validate import ROOT

HAS_TOOLS = all(importlib.util.find_spec(name) for name in ('pypandoc', 'typst'))


class LinkTests(unittest.TestCase):
    def test_project_files_link_to_github(self):
        base = 'https://github.com/oakb1ack/Lupus/blob/v1.0'
        self.assertEqual(rp.absolute('../reports/predictions.csv', 'v1.0'), f'{base}/reports/predictions.csv')
        self.assertEqual(rp.absolute('METHODS.md#sources', 'v1.0'), f'{base}/docs/METHODS.md#sources')
        for same in ('#forecast-errors', 'https://doi.org/10.1002/wlb3.01358'):
            self.assertEqual(rp.absolute(same, 'v1.0'), same)

    def test_import_does_not_need_the_tools(self):
        code = "import sys; sys.modules['pypandoc'] = sys.modules['typst'] = None; import src.report_pdf"
        subprocess.run([sys.executable, '-c', code], cwd=ROOT, check=True)


@unittest.skipUnless(HAS_TOOLS, 'pandoc and Typst are optional')
class PdfTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = rp.typst_source('v1.0')
        cls.report = rp.REPORT.read_text(encoding='utf-8').split(f'## {rp.LEFT_OUT}')[0]

    def test_every_heading_figure_table_and_equation_is_kept(self):
        self.assertNotIn(rp.LEFT_OUT, self.source)
        self.assertEqual(len(re.findall(r'^=+ ', self.source, re.M)), len(re.findall(r'^#+ ', self.report, re.M)))
        self.assertEqual(re.findall(r'#image\("/(.+?)", alt: ".+"\)', self.source),
                         re.findall(r'^!\[.+\]\(\.\./(.+)\)$', self.report, re.M))
        self.assertEqual(self.source.count('#table('), len(re.findall(r'^\|(?:-+\|)+$', self.report, re.M)))
        self.assertEqual(len(re.findall(r'^\$ .+ \$$', self.source, re.M)),
                         len(re.findall(r'^\$\$.+\$\$$', self.report, re.M)))

    def test_no_link_depends_on_the_folder(self):
        for target in re.findall(r'#link\("([^"]+)"\)', self.source):
            self.assertTrue(target.startswith('http'), target)

    def test_building_twice_gives_the_same_pdf(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder)/name for name in ('a.pdf', 'b.pdf')]
            for path in paths:
                rp.save(path)
            first, second = (path.read_bytes() for path in paths)
        self.assertEqual(first[:5], b'%PDF-')
        self.assertEqual(first, second)


if __name__ == '__main__':
    unittest.main()
