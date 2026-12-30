"""Build a PDF of docs/REPORT.md in the style of an IEEE conference paper.

Needs pandoc, Typst and matplotlib; see requirements-pdf.txt. Pandoc reads the Markdown and Typst
lays out the pages. Links to files in the project point to GitHub, because the files are not next
to the PDF. Use --ref v1.0 to link to a release.
"""
import argparse
import json
import re

from src.report_references import REFERENCES
from src.validate import ROOT

REPORT = ROOT/'docs/REPORT.md'
PDF = ROOT/'build/loba-report.pdf'
REPOSITORY = 'https://github.com/oakb1ack/Lupus'
TITLE = 'Simulated Effects of Fewer Wolves and Added Elk Removal in a Model of Yellowstone’s Northern Range'
AUTHORS = 'Author names to be added'
INDEX_TERMS = 'Elk, population model, predator–prey model, sensitivity analysis, wolves, Yellowstone'
# This section becomes the abstract. Until it is written, the opening note is used.
ABSTRACT = 'Summary'
# The list of source files helps us plan the report. The references are printed in IEEE form.
LEFT_OUT = ('Figures and tables', 'References', ABSTRACT)
# Tables with at least this many columns, and all figures, run across both columns of the page.
WIDE_TABLE = 5
CAPTION = re.compile(r'(Figure|Table) (\d+)\.')
SMALL_WORDS = {'a', 'an', 'and', 'by', 'for', 'from', 'in', 'of', 'on', 'or', 'the', 'to', 'with'}
STYLE = r'''
// The font has no small capitals, so draw them as smaller capitals.
#let small-caps(body) = {
  show regex("\p{Ll}+"): it => text(size: .8em, upper(it))
  body
}
#set document(title: "TITLE", date: none)
#set text(font: "STIXGeneral", size: 10pt, lang: "en")
#set page(paper: "us-letter", columns: 2, margin: (top: .75in, bottom: 1in, x: .625in), footer: context [
  #set text(size: 8pt)
  LOBA report, version REF #h(1fr) #counter(page).display()
])
#set columns(gutter: .25in)
#set par(justify: true, first-line-indent: 1em, leading: .5em, spacing: .5em)
#set list(indent: 1em, spacing: .6em)
#set enum(indent: 1em, spacing: .6em)
#set math.equation(numbering: "(1)")
#show math.equation.where(block: true): set block(spacing: 1em)
#set heading(numbering: (..n) => numbering(if n.pos().len() == 1 { "I." } else { "A." }, n.pos().last()))
#show heading: set text(size: 10pt, weight: "regular")
#show heading.where(level: 1): it => block(width: 100%, above: 1.4em, below: .8em, sticky: true, align(center, {
  if it.numbering != none [#counter(heading).display() ]
  small-caps(it.body)
}))
#show heading.where(level: 2): it => block(above: 1.1em, below: .7em, sticky: true, emph[
  #numbering("A.", counter(heading).get().last()) #it.body
])
#show link: set text(fill: rgb("#1a4f9c"))
#show raw: set text(size: 8pt)
#show quote: set block(above: 1em, below: 1em)
#set table(stroke: none, inset: (x: 4pt, y: 2.5pt))
#show table: set text(size: 8pt)
#show table: set align(left)
#show table: set par(justify: false, first-line-indent: 0em, leading: .4em)
#show table: it => block(stroke: (y: .8pt), it)
#set table.hline(stroke: .4pt)
#let table-caption(number, body) = align(center, text(size: 8pt, {
  set par(justify: false, first-line-indent: 0em)
  [TABLE #number]
  linebreak()
  body
  v(.3em)
}))
#let figure-caption(number, body) = align(left, text(size: 8pt, {
  set par(first-line-indent: 0em)
  [Fig. #number. ]
  body
}))
// Only wide figures and tables float. A floating table in one column could run off the page.
#let wide(body) = place(top, float: true, scope: "parent", clearance: 1.5em, block(width: 100%, body))
#let narrow(body) = block(width: 100%, breakable: false, above: 1.2em, below: 1.2em, body)
'''


def plain(node):
    """Return the text of a pandoc node."""
    if isinstance(node, list):
        return ''.join(map(plain, node))
    if not isinstance(node, dict):
        return ''
    if node['t'] in ('Space', 'SoftBreak'):
        return ' '
    if node['t'] == 'Str':
        return node['c']
    return node['c'][1] if node['t'] in ('Code', 'Math') else plain(node.get('c', []))


def raw(code, inline=False):
    return {'t': 'RawInline' if inline else 'RawBlock', 'c': ['typst', code]}


def string(text):
    return json.dumps(text, ensure_ascii=False)


def roman(number):
    text = ''
    for value, letters in ((10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while number >= value:
            text, number = text+letters, number-value
    return text


def title_case(words):
    """Capitalize a heading, apart from short linking words."""
    return ' '.join(w if i and w in SMALL_WORDS else w[:1].upper()+w[1:]
                    for i, w in enumerate(words.split(' ')))


def absolute(target, ref):
    """Return where a link in docs/REPORT.md goes when it is read outside the repository."""
    if target.startswith(('https://', 'http://', '#')):
        return target
    path, _, anchor = target.partition('#')
    file = (REPORT.parent/path).resolve().relative_to(ROOT).as_posix()
    return f'{REPOSITORY}/blob/{ref}/{file}' + (f'#{anchor}' if anchor else '')


def number_citations(text):
    """Return {URL: number} for the cited sources, in the order they first appear."""
    found = re.findall(r'\]\((https?://[^)\s]+)\)', text.split('\n## References\n')[0])
    return {url: i for i, url in enumerate(dict.fromkeys(u for u in found if u in REFERENCES), 1)}


def cite(inlines, numbers):
    """Change "([Mech (2024)](URL))" to "[2]" and "[Mech (2024)](URL) says" to "Mech [2] says"."""
    done, i = [], 0
    while i < len(inlines):
        node = inlines[i]
        number = numbers.get(node['c'][2][0]) if node['t'] == 'Link' else None
        if number is None:
            done.append(node)
            i += 1
            continue
        mark = raw(f'#link(<source-{number}>)[\\[{number}\\]]', inline=True)
        before = done[-1] if done and done[-1]['t'] == 'Str' else None
        after = inlines[i+1] if i+1 < len(inlines) and inlines[i+1]['t'] == 'Str' else None
        if before and after and before['c'].endswith('(') and after['c'].startswith(')'):
            done[-1] = {'t': 'Str', 'c': before['c'][:-1]}
            done += [mark, {'t': 'Str', 'c': after['c'][1:]}]
            i += 2
        else:
            author = re.sub(r' \(\d{4}\)$', '', plain(node['c'][1]))
            done += [{'t': 'Str', 'c': author}, raw('~', inline=True), mark]
            i += 1
    return done


def rename_references(inlines):
    """Write "Table 3" as "Table III" and "Figure 3" as "Fig. 3", apart from tables in other sources."""
    for i in range(len(inlines)-2):
        name, space, number = inlines[i:i+3]
        if (name['t'], space['t'], number['t']) != ('Str', 'Space', 'Str') or name['c'] not in ('Table', 'Figure'):
            continue
        match = re.match(r'\d+', number['c'])
        if match and plain(inlines[i+3:i+5]) != ' of':
            if name['c'] == 'Figure':
                name['c'] = 'Fig.'
            else:
                number['c'] = roman(int(match[0])) + number['c'][match.end():]


def rewrite(node, ref, numbers):
    """Return a pandoc node with IEEE citations and links that work outside the repository."""
    if isinstance(node, list):
        if node and all(isinstance(x, dict) and 't' in x for x in node):
            rename_references(node)
            node = cite(node, numbers)
        return [rewrite(child, ref, numbers) for child in node]
    if isinstance(node, dict) and 'c' in node:
        node = {**node, 'c': rewrite(node['c'], ref, numbers)}
        if node['t'] == 'Link':
            attributes, words, (target, title) = node['c']
            node['c'] = [attributes, words, [absolute(target, ref), title]]
    return node


def sections(blocks):
    """Return (opening blocks, {second-level heading: blocks}) without the page title."""
    opening, found = [], {}
    current = opening
    for block in blocks:
        if block['t'] == 'Header' and block['c'][0] == 1:
            continue
        if block['t'] == 'Header' and block['c'][0] == 2:
            current = found.setdefault(plain(block['c'][2]), [])
        current.append(block)
    return opening, found


def heading(block):
    level, attributes, words = block['c']
    return {'t': 'Header', 'c': [level-1, attributes, [{'t': 'Str', 'c': title_case(plain(words))}]]}


def is_image(block):
    return block['t'] == 'Para' and [x['t'] for x in block['c']] == ['Image']


def draw_image(block):
    """Return Typst code for an image with its alt text, which pandoc would leave out."""
    _, alt, (path, _) = block['c'][0]['c']
    # Typst reads paths that start with a slash from the project folder.
    path = '/' + (REPORT.parent/path).resolve().relative_to(ROOT).as_posix()
    return raw(f'#align(center, image({string(path)}, width: 75%, alt: {string(plain(alt))}))')


def caption(block):
    """Return (number, caption without its label), or None for other blocks."""
    match = CAPTION.match(plain(block.get('c', []))) if block['t'] == 'Para' else None
    if match:
        words = block['c'][1:]  # The label is one bold item.
        return int(match[2]), {'t': 'Plain', 'c': words[1:] if words[0]['t'] == 'Space' else words}


def place_figures(blocks):
    """Put figures and tables with their captions where a page has room."""
    placed, i = [], 0
    while i < len(blocks):
        block, following = blocks[i], blocks[i+1] if i+1 < len(blocks) else {'t': None}
        if is_image(block):
            if not (found := caption(following)):
                raise ValueError(f'no caption under "{plain(block)}"')
            placed += [raw('#wide['), draw_image(block), raw(f'#figure-caption[{found[0]}]['), found[1], raw(']]')]
            i += 2
        elif following['t'] == 'Table':
            if not (found := caption(block)):
                raise ValueError(f'no caption above the table after "{plain(block)}"')
            size = 'wide' if len(following['c'][2]) >= WIDE_TABLE else 'narrow'
            placed += [raw(f'#{size}[#table-caption[{roman(found[0])}]['), found[1], raw(']'), following, raw(']')]
            i += 2
        else:
            placed.append(heading(block) if block['t'] == 'Header' else block)
            i += 1
    return placed


def reference_list(numbers):
    """Return the numbered references as Typst code."""
    rows = ''.join(f'[#metadata(none) <source-{n}> \\[{n}\\]], [{REFERENCES[url]} [Online]. Available: '
                   f'#link({string(url)})],\n' for url, n in numbers.items())
    return ('#heading(level: 1, numbering: none)[References]\n#[\n#set text(size: 8pt)\n'
            '#set par(first-line-indent: 0em, justify: false)\n'
            f'#grid(columns: (auto, 1fr), column-gutter: .5em, row-gutter: .6em,\n{rows})\n]\n')


def typst_source(ref='main'):
    """Return the report as Typst code."""
    # Imported here so the rest of the project runs without these packages.
    import pypandoc
    text = REPORT.read_text(encoding='utf-8')
    numbers = number_citations(text)
    document = json.loads(pypandoc.convert_text(text, 'json', format='gfm+tex_math_dollars'))

    def convert(blocks):
        content = {**document, 'blocks': rewrite(place_figures(blocks), ref, numbers)}
        return pypandoc.convert_text(json.dumps(content), 'typst', format='json', extra_args=['--wrap=none'])

    # Dropping raw blocks removes the lint comments.
    opening, found = sections([b for b in document['blocks'] if b['t'] != 'RawBlock'])
    abstract = convert(found[ABSTRACT][1:] if ABSTRACT in found else opening)
    body = convert([block for name, part in found.items() if name not in LEFT_OUT for block in part])
    front = (f'#place(top, float: true, scope: "parent", clearance: 2em, block(width: 100%, align(center)[\n'
             f'#set par(justify: false, first-line-indent: 0em)\n'
             f'#text(size: 22pt)[{TITLE}]\n#v(.8em)\n#text(size: 11pt)[{AUTHORS}]\n]))\n'
             f'#[\n#set text(size: 9pt, weight: "bold")\n_Abstract_—{abstract.strip()}\n\n'
             f'_Index Terms_—{INDEX_TERMS}\n]\n')
    style = STYLE.replace('TITLE', TITLE).replace('REF', ref)
    return style + front + body + reference_list(numbers)


def save(path, ref='main'):
    import typst
    from matplotlib import get_data_path
    path.parent.mkdir(parents=True, exist_ok=True)
    # The Times-style font comes with matplotlib. Fonts installed on the computer are ignored, so
    # everyone gets the same pages.
    path.write_bytes(typst.compile(typst_source(ref).encode(), root=str(ROOT), ignore_system_fonts=True,
                                   font_paths=[f'{get_data_path()}/fonts/ttf']))


def main():
    parser = argparse.ArgumentParser(description='Build a PDF of docs/REPORT.md.')
    parser.add_argument('--ref', default='main', help='branch or tag that links to project files use')
    args = parser.parse_args()
    save(PDF, args.ref)
    print(f'Wrote {PDF.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
