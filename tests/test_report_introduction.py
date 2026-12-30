"""Check the Introduction of docs/REPORT.md against issue #67 and the data."""
import re
import unittest

from src.validate import read_data
from tests.test_report import report_sections
from tests.test_report_references import OWN_REPOSITORY, citations

PARTS = ('The Northern Range', 'The return of wolves', 'Why did elk decline?', 'Research question')


def introduction():
    """Return {subheading: body} in page order."""
    parts = re.split(r'^### (.+)\n', report_sections()['Introduction'], flags=re.M)
    return dict(zip(parts[1::2], parts[2::2]))


def paragraphs(text):
    text = re.sub(r'^<!--.*-->\n', '', text, flags=re.M)
    return re.split(r'\n\s*\n', text.strip())


def sources(text):
    return {label for label, _ in citations({'Introduction': text})}


class ReportIntroductionTests(unittest.TestCase):
    def setUp(self):
        self.parts = introduction()

    def test_parts_are_in_order_and_finished(self):
        self.assertEqual(tuple(self.parts), PARTS)
        # Planning bullets link to the issue that will replace them.
        self.assertNotIn(f'{OWN_REPOSITORY}/issues/', report_sections()['Introduction'])

    def test_every_background_paragraph_has_a_citation(self):
        for name in PARTS[:-1]:
            for paragraph in paragraphs(self.parts[name]):
                with self.subTest(part=name, paragraph=paragraph[:50]):
                    self.assertTrue(sources(paragraph))

    def test_park_and_wider_herd_are_separated(self):
        text = self.parts['The Northern Range']
        for words in ('Montana', 'Yellowstone River', 'two-thirds', 'park boundary'):
            self.assertIn(words, text)

    def test_reintroduction_dates_are_sourced(self):
        dated = [p for p in paragraphs(self.parts['The return of wolves']) if '1995' in p]
        self.assertTrue(dated)
        text = ' '.join(dated)
        for words in ('14 wolves in January 1995', '17 in January 1996', 'March 1995', 'Canada'):
            self.assertIn(words, text)
        self.assertIn('Phillips & Smith (1997)', sources(text))

    def test_disagreement_covers_each_cause_with_two_sources(self):
        text = self.parts['Why did elk decline?']
        for cause in ('wolves', 'hunting', 'climate'):
            self.assertIn(cause, text.lower())
        self.assertGreaterEqual(len(sources(text)), 2)

    def test_index_values_match_the_data(self):
        elk = {year: pair[0] for year, pair in read_data().items()}
        text = report_sections()['Introduction']
        self.assertIn(f'{elk[1995]:,} in 1995 to {elk[2022]:,} in 2022', text)
        middle = [elk[year] for year in (2015, 2016, 2017)]
        self.assertIn(f'{min(middle):,} to {max(middle):,}', text)

    def test_ends_with_the_question_after_stating_its_limits(self):
        *limits, question = paragraphs(self.parts['Research question'])
        self.assertRegex(question, r'^> .+\?$')
        self.assertRegex(' '.join(limits), r'[Nn]either .*Yellowstone')


if __name__ == '__main__':
    unittest.main()
