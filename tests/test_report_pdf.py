import importlib.util
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src import report_pdf as rp
from src.report_references import REFERENCES
from src.validate import ROOT
from tests.test_report import report_sections
from tests.test_report_references import REFERENCE, reference_lines

HAS_TOOLS = all(importlib.util.find_spec(name) for name in ('pypandoc', 'typst', 'matplotlib'))


class LinkTests(unittest.TestCase):
    def test_project_files_link_to_github(self):
        base = 'https://github.com/oakb1ack/Lupus/blob/v1.0'
        self.assertEqual(rp.absolute('../reports/predictions.csv', 'v1.0'), f'{base}/reports/predictions.csv')
        self.assertEqual(rp.absolute('METHODS.md#sources', 'v1.0'), f'{base}/docs/METHODS.md#sources')
        for same in ('#forecast-errors', 'https://doi.org/10.1002/wlb3.01358'):
            self.assertEqual(rp.absolute(same, 'v1.0'), same)

    def test_import_does_not_need_the_tools(self):
        code = "import sys; sys.modules.update(pypandoc=None, typst=None, matplotlib=None); import src.report_pdf"
        subprocess.run([sys.executable, '-c', code], cwd=ROOT, check=True)


def words(text):
    return {'t': 'Str', 'c': text}


def link(text, url):
    return {'t': 'Link', 'c': [['', [], []], [words(text)], [url, '']]}


class IeeeStyleTests(unittest.TestCase):
    def test_citations_become_numbers(self):
        def cited(*inlines):
            return ''.join(x['c'] if x['t'] == 'Str' else x['c'][1] for x in rp.cite(list(inlines), {'u': 2}))
        mark = r'#link(<source-2>)[\[2\]]'
        self.assertEqual(cited(words('('), link('Mech (2024)', 'u'), words(').')), mark + '.')
        self.assertEqual(cited(link('White et al. (2024)', 'u'), words('say')), f'White et al.~{mark}say')

    def test_only_our_own_tables_get_roman_numbers(self):
        def renamed(text):
            parts = [{'t': 'Space'} if part == ' ' else words(part) for part in re.split('( )', text)]
            rp.rename_references(parts)
            return rp.plain(parts)
        self.assertEqual(renamed('Table 10 shows the ranges'), 'Table X shows the ranges')
        self.assertEqual(renamed('see Figure 3.'), 'see Fig. 3.')
        self.assertEqual(renamed('from Table 2 of Mech'), 'from Table 2 of Mech')

    def test_roman_numbers(self):
        self.assertEqual([rp.roman(n) for n in (1, 4, 6, 9, 10, 14)], ['I', 'IV', 'VI', 'IX', 'X', 'XIV'])

    def test_every_source_has_an_ieee_form_with_the_same_author_and_year(self):
        entries = {}
        for line in reference_lines(report_sections()['References']):
            entry = REFERENCE.fullmatch(line)
            entries[entry['url']] = entry
        self.assertEqual(set(REFERENCES), set(entries))
        for url, entry in entries.items():
            self.assertIn(entry['author'].split(',')[0], REFERENCES[url])
            self.assertIn(entry['year'], REFERENCES[url])

    def test_figures_and_tables_are_numbered_in_order(self):
        text = rp.REPORT.read_text(encoding='utf-8')
        for name in ('Figure', 'Table'):
            found = [int(n) for n in re.findall(rf'^\*\*{name} (\d+)\.\*\*', text, re.M)]
            self.assertEqual(found, list(range(1, len(found)+1)))


@unittest.skipUnless(HAS_TOOLS, 'pandoc and Typst are optional')
class PdfTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = rp.typst_source('v1.0')
        cls.report = rp.REPORT.read_text(encoding='utf-8').split('\n## References\n')[0]

    def test_every_heading_figure_table_and_equation_is_kept(self):
        self.assertNotIn('Figures and Tables', self.source)
        # The page title and a Summary section are not printed as headings.
        expected = [h for h in re.findall(r'^##+ (.+)', self.report, re.M) if h != rp.ABSTRACT]
        self.assertEqual(len(re.findall(r'^=+ ', self.source, re.M)), len(expected))
        self.assertEqual(re.findall(r'image\("/(.+?)", width: \d+%, alt: ".+"\)', self.source),
                         re.findall(r'^!\[.+\]\(\.\./(.+)\)$', self.report, re.M))
        self.assertEqual(self.source.count('#table('), len(re.findall(r'^\|(?:-+\|)+$', self.report, re.M)))
        self.assertEqual(len(re.findall(r'^\$ .+ \$$', self.source, re.M)),
                         len(re.findall(r'^\$\$.+\$\$$', self.report, re.M)))

    def test_no_link_depends_on_the_folder(self):
        self.assertNotRegex(self.source, r'\(#link\(<source-')
        self.assertEqual(self.source.count('<source-') - self.source.count('#link(<source-'), len(REFERENCES))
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
