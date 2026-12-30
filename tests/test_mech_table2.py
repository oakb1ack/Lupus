import unittest

from src.validate import ROOT
from tests.test_data import rows

# (year, species) cells where our copy is known to differ from the paper.
# List a difference here only after recording it in data/AUDIT.md.
RECORDED_DIFFERENCES = set()


def differences(source, copy):
    """Return every (year, species) cell that differs, including missing years."""
    source = {r['year']: r for r in source}
    copy = {r['year']: r for r in copy}
    return {(int(year), species)
            for year in source.keys() | copy.keys()
            for species in ('wolves', 'elk')
            if source.get(year, {}).get(species) != copy.get(year, {}).get(species)}


class MechTable2(unittest.TestCase):
    def test_transcription_covers_every_year_once(self):
        source = rows('mech_table2_check.csv')
        self.assertEqual([int(r['year']) for r in source], list(range(1995, 2024)))
        blanks = {(int(r['year']), s) for r in source for s in ('wolves', 'elk') if not r[s]}
        self.assertEqual(blanks, {(2023, 'elk')})

    def test_model_input_matches_transcription(self):
        found = differences(rows('mech_table2_check.csv'), rows('northern_range.csv'))
        self.assertEqual(found, RECORDED_DIFFERENCES)

    def test_comparison_detects_copying_mistakes(self):
        source = rows('mech_table2_check.csv')
        changed = [dict(r) for r in source]
        changed[1]['wolves'] = '91'
        self.assertEqual(differences(source, changed), {(1996, 'wolves')})
        self.assertEqual(differences(source, source[:-1]), {(2023, 'wolves'), (2023, 'elk')})

    def test_check_is_recorded(self):
        audit = (ROOT/'data/AUDIT.md').read_text(encoding='utf-8')
        self.assertIn('(mech_table2_check.csv)', audit)


if __name__ == '__main__':
    unittest.main()
