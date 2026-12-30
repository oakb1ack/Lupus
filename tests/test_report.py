"""Check the structure of docs/REPORT.md and the files it relies on."""
import re
import unittest

from src.validate import ROOT

SECTIONS = ('Introduction', 'Data', 'Model', 'Validation', 'Scenarios',
            'Limitations', 'Conclusion', 'References')
ISSUE = r'\[#\d+\]\(https://github\.com/oakb1ack/Lupus/issues/\d+\)'


def report_sections():
    """Return {heading: body} in page order."""
    text = (ROOT/'docs/REPORT.md').read_text(encoding='utf-8')
    parts = re.split(r'^## (.+)\n', text, flags=re.M)
    return dict(zip(parts[1::2], parts[2::2]))


def planned_items():
    """Return (item, section, files, status) for each figure and table."""
    lines = re.findall(r'^\|(.+)\|$', report_sections()['Figures and tables'], re.M)
    return [tuple(cell.strip() for cell in line.split('|')) for line in lines[2:]]


class ReportTests(unittest.TestCase):
    def test_sections_are_present_in_order_and_not_empty(self):
        sections = report_sections()
        self.assertEqual([name for name in sections if name in SECTIONS], list(SECTIONS))
        for name in SECTIONS:
            with self.subTest(section=name):
                self.assertTrue(sections[name].strip())

    def test_readme_asks_the_same_question(self):
        question = re.search(r'^> (.+\?)$', report_sections()['Introduction'], re.M)
        self.assertIsNotNone(question)
        self.assertIn(question[1], (ROOT/'README.md').read_text(encoding='utf-8'))

    def test_figures_and_tables_name_their_files(self):
        items = planned_items()
        self.assertTrue(items)
        for item, section, files, status in items:
            with self.subTest(item=item):
                self.assertIn(section, SECTIONS)
                paths = re.findall(r'(?:reports|docs|data)/[\w.]+\.(?:csv|png|md)', files)
                self.assertTrue(paths)
                if status == 'Ready':
                    for path in paths:
                        self.assertTrue((ROOT/path).is_file(), path)
                else:
                    self.assertRegex(status, rf'^Missing, {ISSUE}$')


if __name__ == '__main__':
    unittest.main()
