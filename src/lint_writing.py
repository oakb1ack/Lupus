"""Check the Markdown docs for writing that is hard for people to read.

To keep a deliberate exception, put a comment naming the rule on the line above:
<!-- writing: allow long-sentence -->
An exception for long-page covers the whole file, so put it at the top.
"""
import re
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
MAX_SENTENCE_WORDS = 35
MAX_PARAGRAPH_WORDS = 110
MAX_PAGE_WORDS = 500

# Each phrase maps to what to write instead.
PHRASES = {
    'a number of': 'use "several" or give the number',
    'at this point in time': 'use "now"',
    'due to the fact that': 'use "because"',
    'for the purpose of': 'use "to" or "for"',
    'has the ability to': 'use "can"',
    'in order to': 'use "to"',
    'in the event that': 'use "if"',
    'it is important to note that': 'delete it and state the point',
    'it should be noted that': 'delete it and state the point',
    'it is worth noting that': 'delete it and state the point',
    'prior to': 'use "before"',
    'the majority of': 'use "most" or give the share',
    'with regard to': 'use "about"',
    'with respect to': 'use "about" or "for"',
    'commence': 'use "start"',
    'facilitate': 'use "help" or name the action',
    'leverage': 'use "use"',
    'utilize': 'use "use"',
    'utilise': 'use "use"',
    'delve': 'use "look at" or "examine"',
    'basically': 'delete it',
    'obviously': 'delete it, or explain the point',
    'simply': 'delete it',
    'as mentioned above': 'link to the section or repeat the fact',
    'as mentioned earlier': 'link to the section or repeat the fact',
}
VAGUE_LINKS = {'click here', 'here', 'link', 'more', 'read more', 'this', 'this link', 'this page'}
ABBREVIATIONS = r'\b(e\.g|i\.e|et al|vs|cf|Figs?|No|pp?|approx|Dr|St|U\.S)\.(?=\s)'

LINK = re.compile(r'(!?)\[([^\]]*)\]\([^()\s]*(?:\([^()]*\)[^()\s]*)*(?:\s+"[^"]*")?\)')
ALLOW = re.compile(r'<!-- writing: allow ([a-z-]+(?:, [a-z-]+)*) -->')
LIST_ITEM = re.compile(r'\s*(?:[-*+]|\d+[.)])\s+(?:\[[ xX]\]\s+)?')
HEADING = re.compile(r'(#{1,6})\s+(.*?)\s*#*$')


class Finding(NamedTuple):
    line: int
    rule: str
    message: str


def blocks(text):
    """Yield (line, kind, text) for headings, paragraphs, list items, table cells and allow comments."""
    start, kind, lines, fence, comment = 0, None, [], None, False
    # The extra blank line flushes the last block.
    for number, line in enumerate(text.splitlines() + [''], 1):
        bare = line.strip()
        marker = re.match(r'`{3,}|~{3,}', bare)
        heading = HEADING.match(line)
        item = LIST_ITEM.match(line)
        skip = bool(fence or comment or marker or bare.startswith('<!--'))
        table = bare.startswith('|')
        if lines and (skip or not bare or heading or item or table):
            yield start, kind, '\n'.join(lines)
            lines = []
        if skip:
            if not (fence or comment) and ALLOW.fullmatch(bare):
                yield number, 'allow', bare
            if fence:
                if marker and marker[0].startswith(fence) and bare == marker[0]:
                    fence = None
            elif comment or not marker:
                comment = '-->' not in bare
            else:
                fence = marker[0]
        elif heading:
            yield number, 'heading', line
        elif table:
            for cell in re.split(r'(?<!\\)\|', bare.strip('|')):
                if not re.fullmatch(r'[\s:-]*', cell):
                    yield number, 'cell', cell.strip()
        elif bare:
            if not lines:
                start, kind = number, 'item' if item else 'paragraph'
                line = line[item.end():] if item else line
            lines.append(line.strip().removeprefix('> '))


def plain(text):
    """Drop Markdown syntax, keeping line breaks. Inline code becomes one word."""
    text = re.sub(r'(`+)(.+?)\1', 'CODE', text, flags=re.S)
    text = LINK.sub(lambda m: '' if m[1] else m[2], text)
    return re.sub(r'\*\*|__|(?<!\w)[*_]|[*_](?!\w)', '', text)


def sentences(text):
    """Split plain text into sentences, ignoring common abbreviations."""
    text = re.sub(ABBREVIATIONS, r'\1', ' '.join(text.split()))
    return re.split(r'(?<=[.!?])["”’)]*\s+(?=["“‘(]*[A-Z0-9])', text)


def count_words(text):
    """Count tokens containing a letter or digit, so symbols are not words."""
    return sum(any(c.isalnum() for c in token) for token in text.split())


def excerpt(text, words=8):
    parts = text.split()
    return ' '.join(parts[:words]) + ('…' if len(parts) > words else '')


def lint(text):
    """Return the findings for one Markdown document, in line order."""
    found, level, titles, allowed, total = [], 0, {}, {}, 0

    def add(line, rule, message):
        if rule not in allowed.get(start, ()):
            found.append(Finding(line, rule, message))

    for line, kind, raw in blocks(text):
        start = line
        if kind == 'allow':
            allowed[line + 1] = ALLOW.fullmatch(raw)[1].split(', ')
            continue
        if kind == 'heading':
            marks, title = HEADING.match(raw).groups()
            if level and len(marks) > level + 1:
                add(line, 'heading-skip', f'"{title}" jumps from level {level} to {len(marks)}')
            level = len(marks)
            if title.lower() in titles:
                add(line, 'heading-repeat', f'"{title}" is also the heading on line {titles[title.lower()]}')
            titles.setdefault(title.lower(), line)

        for match in LINK.finditer(re.sub(r'(`+)(.+?)\1', lambda m: re.sub(r'[^\n]', 'x', m[0]), raw, flags=re.S)):
            at, label = line + raw[:match.start()].count('\n'), match[2].strip()
            if match[1] and not label:
                add(at, 'image-text', 'describe the image in its alt text')
            elif not match[1] and label.lower().strip('.') in VAGUE_LINKS:
                add(at, 'vague-link', f'"{label}" does not say where the link goes')

        words = plain(raw)
        total += count_words(words)
        for phrase, advice in PHRASES.items():
            pattern = r'\b' + phrase.replace(' ', r'\s+') + r'\b'
            for match in re.finditer(pattern, words, re.I):
                add(line + words[:match.start()].count('\n'), 'plain-words', f'"{phrase}": {advice}')
        for match in re.finditer(r'\b([a-z]+)\s+\1\b', words, re.I):
            if match[1].lower() not in {'had', 'that'}:
                add(line + words[:match.start()].count('\n'), 'repeated-word', f'"{match[1]}" appears twice in a row')

        for sentence in sentences(words):
            if count_words(sentence) > MAX_SENTENCE_WORDS:
                add(line, 'long-sentence', f'{count_words(sentence)} words (limit {MAX_SENTENCE_WORDS}), '
                                           f'split it: "{excerpt(sentence)}"')
        if kind in ('paragraph', 'item') and count_words(words) > MAX_PARAGRAPH_WORDS:
            add(line, 'long-paragraph', f'{count_words(words)} words (limit {MAX_PARAGRAPH_WORDS}), '
                                        f'break it up: "{excerpt(words)}"')
    if total > MAX_PAGE_WORDS and not any('long-page' in rules for rules in allowed.values()):
        found.append(Finding(1, 'long-page', f'{total} words (limit {MAX_PAGE_WORDS}), '
                                             'cut it or split it into separate files'))
    return sorted(found)


def markdown_files():
    """List Markdown files that are tracked or new, leaving out ignored ones."""
    listed = subprocess.run(['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard', '*.md'],
                            cwd=ROOT, capture_output=True, check=True, encoding='utf-8').stdout
    return [path for name in sorted(set(listed.split('\0')) - {''}) if (path := ROOT/name).exists()]


def main(names):
    count = 0
    for path in [Path(name) for name in names] or markdown_files():
        shown = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
        for finding in lint(path.read_text(encoding='utf-8')):
            print(f'{shown}:{finding.line}: {finding.rule}: {finding.message}')
            count += 1
    print(f'{count} writing problem{"" if count == 1 else "s"} found')
    return 1 if count else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
