"""Check the writing rules, then apply them to every Markdown file."""
import unittest

from src.lint_writing import (MAX_PAGE_WORDS, MAX_PARAGRAPH_WORDS, MAX_SENTENCE_WORDS, PHRASES, ROOT, lint,
                              markdown_files, sentences)


def rules(text):
    return [(finding.line, finding.rule) for finding in lint(text)]


def sentence(words):
    return ' '.join(['Elk'] + [f'w{i}' for i in range(words - 1)]) + '.'


class WritingRuleTests(unittest.TestCase):
    def test_sentence_limit(self):
        self.assertEqual(rules(sentence(MAX_SENTENCE_WORDS)), [])
        self.assertEqual(rules(sentence(MAX_SENTENCE_WORDS + 1)), [(1, 'long-sentence')])

    def test_wrapped_lines_are_one_sentence(self):
        self.assertEqual(rules(sentence(MAX_SENTENCE_WORDS + 1).replace(' ', '\n')), [(1, 'long-sentence')])

    def test_paragraph_limit(self):
        short = sentence(10)
        full = ' '.join([short] * (MAX_PARAGRAPH_WORDS // 10))
        self.assertEqual(rules(full), [])
        self.assertEqual(rules(f'{full} {short}'), [(1, 'long-paragraph')])
        self.assertEqual(rules(f'{full}\n\n{short}'), [])

    def test_page_limit_counts_all_visible_words(self):
        full = '\n\n'.join(['# Elk herds', '| Two words |', *[sentence(8)] * ((MAX_PAGE_WORDS - 4) // 8)])
        self.assertEqual(rules(full), [])
        self.assertEqual(rules(f'{full}\n\nElk.'), [(1, 'long-page')])
        self.assertEqual(rules(f'{full}\n\n```\nsome code\n```\n<!-- a comment -->'), [])
        self.assertEqual(rules(f'<!-- writing: allow long-page -->\n{full}\n\nElk.'), [])
        self.assertEqual(rules(f'<!-- writing: allow long-sentence -->\n{full}\n\nElk.'), [(1, 'long-page')])

    def test_abbreviations_do_not_end_sentences(self):
        self.assertEqual(len(sentences('See Fig. 5 and Smith et al. 2019 for counts. Elk fell.')), 2)

    def test_phrases_match_across_lines_and_report_their_line(self):
        self.assertEqual(rules('Elk moved\nin order\nto graze.'), [(2, 'plain-words')])
        for phrase in PHRASES:
            with self.subTest(phrase=phrase):
                self.assertIn((1, 'plain-words'), rules(f'Elk {phrase} graze.'))

    def test_repeated_words(self):
        self.assertEqual(rules('Count the\nthe elk.'), [(1, 'repeated-word')])
        self.assertEqual(rules('The herd had had a hard winter.'), [])

    def test_links_and_images(self):
        self.assertEqual(rules('Elk [here](a.md).'), [(1, 'vague-link')])
        self.assertEqual(rules('See the [elk counts](a.md).'), [])
        self.assertEqual(rules('![](a.png)'), [(1, 'image-text')])
        self.assertEqual(rules('![Elk counts by year](a.png)'), [])

    def test_headings(self):
        self.assertEqual(rules('# Elk\n\n### Counts'), [(3, 'heading-skip')])
        self.assertEqual(rules('# Elk\n\n## Counts\n\n### 2020\n\n## Wolves'), [])
        self.assertEqual(rules('# Elk\n\n## Counts\n\n## Counts'), [(5, 'heading-repeat')])

    def test_code_and_comments_are_ignored(self):
        for text in ('```sh\n# utilize\n[here](a)\n```', '`utilize`', '`[here](a.md)`', '<!-- utilize -->',
                     '<!--\nutilize\n-->', '````\n```\nutilize\n```\n````'):
            with self.subTest(text=text):
                self.assertEqual(rules(text), [])
        self.assertEqual(rules('```\ncode\n```\nWe utilize it.'), [(4, 'plain-words')])

    def test_lists_and_tables_are_checked(self):
        self.assertEqual(rules('- [ ] Count elk.\n- We utilize it.'), [(2, 'plain-words')])
        self.assertEqual(rules('| A |\n|---|\n| We utilize it |'), [(3, 'plain-words')])

    def test_allow_covers_only_the_named_rule_and_next_block(self):
        long = sentence(MAX_SENTENCE_WORDS + 1)
        allow = '<!-- writing: allow long-sentence -->\n'
        self.assertEqual(rules(allow + long), [])
        self.assertEqual(rules(f'{allow}{long}\n\n{long}'), [(4, 'long-sentence')])
        self.assertEqual(rules(allow + 'We utilize it.'), [(2, 'plain-words')])


class DocumentTests(unittest.TestCase):
    def test_documents_follow_the_rules(self):
        files = markdown_files()
        self.assertIn(ROOT/'README.md', files)
        problems = [f'{path.relative_to(ROOT)}:{line}: {rule}: {message}'
                    for path in files for line, rule, message in lint(path.read_text(encoding='utf-8'))]
        self.assertEqual(problems, [], '\n' + '\n'.join(problems))


if __name__ == '__main__':
    unittest.main()
