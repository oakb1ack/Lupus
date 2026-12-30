"""Check that citations in docs/REPORT.md and its reference list match."""
import csv
import re
import unittest
from datetime import date

from src.validate import ROOT
from tests.test_report import report_sections

OWN_REPOSITORY = 'https://github.com/oakb1ack/Lupus'
CITATION = re.compile(r'\[([^\]]+)\]\((https?://[^)\s]+)\)')
# Author or agency (year). *Title*. Publisher or journal details. [Link text](URL)
REFERENCE = re.compile(r'- (?P<author>[^(*]+) \((?P<year>\d{4})\)\. \*[^*]+\*\. .+\. '
                       r'\[[^\]]+\]\((?P<url>https?://[^)\s]+)\)(?: Accessed \d{1,2} \w+ \d{4}\.)?')


def citations(sections):
    """Return {(label, URL)} for outside links in every section except References."""
    return {(label, url) for name, body in sections.items() if name != 'References'
            for label, url in CITATION.findall(body) if not url.startswith(OWN_REPOSITORY)}


def reference_lines(text):
    return [line for line in text.splitlines() if line.startswith('- ')]


def label(author, year):
    """Return the in-text form: one surname, 'First & Second', 'First et al.' or the agency name."""
    names = re.findall(r"([\w'’-]+), (?:[A-Z]\. ?)+", author)
    short = author if not names else ' & '.join(names) if len(names) < 3 else f'{names[0]} et al.'
    return f'{short} ({year})'


def years(name, column):
    with (ROOT/'data'/name).open(newline='') as stream:
        return [int(r['year']) for r in csv.DictReader(stream) if r[column]]


class ReportReferenceTests(unittest.TestCase):
    def setUp(self):
        self.sections = report_sections()
        self.lines = reference_lines(self.sections['References'])
        self.entries = [REFERENCE.fullmatch(line) for line in self.lines]

    def test_references_share_one_format_and_are_sorted(self):
        self.assertTrue(self.lines)
        for line, entry in zip(self.lines, self.entries):
            with self.subTest(line=line):
                self.assertIsNotNone(entry)
        self.assertEqual(self.lines, sorted(self.lines, key=str.casefold))

    def test_every_citation_has_a_reference_and_every_reference_is_cited(self):
        listed = [(label(e['author'], e['year']), e['url']) for e in self.entries if e]
        self.assertEqual(len(listed), len(set(listed)))
        self.assertEqual(citations(self.sections), set(listed))

    def test_agencies_are_named_where_their_data_are_used(self):
        for agency in ('National Park Service', 'Montana Fish, Wildlife & Parks',
                       'National Oceanic and Atmospheric Administration'):
            with self.subTest(agency=agency):
                self.assertIn(agency, self.sections['Data'])

    def test_stated_years_match_the_snow_and_harvest_files(self):
        snow, harvest = years('winter.csv', 'snow_mm'), years('harvest.csv', 'total')
        self.assertIn(f'winters ending in {min(snow)} to {max(snow)}', self.sections['Data'])
        self.assertEqual(set(range(min(snow), max(snow) + 1)) - set(snow), {2006})
        self.assertIn('except 2006', self.sections['Data'])
        self.assertIn(f'from {min(harvest)} to {max(harvest)}', self.sections['Data'])
        self.assertEqual(harvest, list(range(min(harvest), max(harvest) + 1)))

    def test_every_reference_has_a_dated_check(self):
        text = (ROOT/'docs/REFERENCES.md').read_text(encoding='utf-8')
        checked = {}
        for row in re.findall(r'^\|(.+)\|$', text, re.M)[2:]:
            source, claim, found, day = (cell.strip() for cell in row.split('|'))
            self.assertTrue(claim and found)
            self.assertLessEqual(date(2026, 12, 30), date.fromisoformat(day))
            checked[CITATION.fullmatch(source)[2]] = day
        self.assertEqual(set(checked), {e['url'] for e in self.entries if e})


class ReferenceRuleTests(unittest.TestCase):
    def test_labels(self):
        self.assertEqual(label('Mech, L. D.', '2024'), 'Mech (2024)')
        self.assertEqual(label('Phillips, M. K., & Smith, D. W.', '1997'), 'Phillips & Smith (1997)')
        self.assertEqual(label('Menne, M. J., Durre, I., & Vose, R. S.', '2012'), 'Menne et al. (2012)')
        self.assertEqual(label('National Park Service', '2025'), 'National Park Service (2025)')

    def test_uncited_and_unlisted_sources_are_different(self):
        sections = {'Data': '[Mech (2024)](https://a.org/1) and [#1](https://github.com/oakb1ack/Lupus/issues/1)',
                    'References': '[Other (2020)](https://a.org/2)'}
        self.assertEqual(citations(sections), {('Mech (2024)', 'https://a.org/1')})

    def test_incomplete_references_are_rejected(self):
        good = '- Mech, L. D. (2024). *Title*. Wildlife Biology. [DOI](https://a.org/1)'
        self.assertTrue(REFERENCE.fullmatch(good))
        for bad in (good.replace(' (2024)', ''), good.replace('*', ''), good.split(' [')[0]):
            self.assertIsNone(REFERENCE.fullmatch(bad))


if __name__ == '__main__':
    unittest.main()
