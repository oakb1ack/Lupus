"""Build a PDF of docs/REPORT.md. Needs pandoc and Typst; see requirements-pdf.txt.

Pandoc reads the Markdown and Typst lays out the pages. Links to files in the project point to
GitHub, because the files are not next to the PDF. Use --ref v1.0 to link to a release.
"""
import argparse
import json
import re

from src.validate import ROOT

REPORT = ROOT/'docs/REPORT.md'
PDF = ROOT/'build/loba-report.pdf'
REPOSITORY = 'https://github.com/oakb1ack/Lupus'
# The list of source files helps us plan the report. Readers of the PDF do not need it.
LEFT_OUT = 'Figures and tables'
CAPTION = re.compile(r'(Figure|Table) \d+\.')
STYLE = r'''
#set document(title: "TITLE", date: none)
#set page(paper: "us-letter", margin: 1in, numbering: "1", footer: context [
  #set text(size: 8pt, fill: luma(90))
  LOBA report, version REF #h(1fr) #counter(page).display()
])
#set text(font: "Libertinus Serif", size: 11pt, lang: "en")
#set par(justify: false, leading: .65em, spacing: 1em)
#show heading: set block(above: 1.5em, below: .8em, sticky: true)
#show link: set text(fill: rgb("#1a5fb4"))
#set table(stroke: (x, y) => (bottom: if y == 0 { .8pt } else { .3pt + luma(190) }), inset: (x: 5pt, y: 4pt))
#show table: set text(size: 9.5pt)
#show table: set align(left)
#show table: set par(justify: false, leading: .5em)
#show table.cell.where(y: 0): strong
'''


def plain(node):
    """Return the text of a pandoc node."""
    if isinstance(node, list):
        return ''.join(map(plain, node))
    if not isinstance(node, dict):
        return ''
    if node['t'] in ('Space', 'SoftBreak'):
        return ' '
    return node['c'] if node['t'] == 'Str' else plain(node.get('c', []))


def absolute(target, ref):
    """Return where a link in docs/REPORT.md goes when it is read outside the repository."""
    if target.startswith(('https://', 'http://', '#')):
        return target
    path, _, anchor = target.partition('#')
    file = (REPORT.parent/path).resolve().relative_to(ROOT).as_posix()
    return f'{REPOSITORY}/blob/{ref}/{file}' + (f'#{anchor}' if anchor else '')


def relink(node, ref):
    """Change every link below a pandoc node, in place."""
    if isinstance(node, list):
        for child in node:
            relink(child, ref)
    elif isinstance(node, dict):
        if node.get('t') == 'Link':
            node['c'][2][0] = absolute(node['c'][2][0], ref)
        relink(node.get('c'), ref)


def without_section(blocks, name):
    """Leave out one second-level section."""
    kept, skipping = [], False
    for block in blocks:
        if block['t'] == 'Header' and block['c'][0] <= 2:
            skipping = plain(block['c'][2]) == name
        if not skipping:
            kept.append(block)
    return kept


def is_image(block):
    return block['t'] == 'Para' and [x['t'] for x in block['c']] == ['Image']


def draw_image(block):
    """Return Typst code for an image with its alt text, which pandoc would leave out."""
    _, alt, (path, _) = block['c'][0]['c']
    # Typst reads paths that start with a slash from the project folder.
    path = '/' + (REPORT.parent/path).resolve().relative_to(ROOT).as_posix()
    quoted = [json.dumps(text, ensure_ascii=False) for text in (path, plain(alt))]
    return raw(f'#image({quoted[0]}, alt: {quoted[1]})')


def keep_captions(blocks):
    """Keep each figure or table on the same page as its caption."""
    kept, i = [], 0
    while i < len(blocks):
        block, following = blocks[i], blocks[i+1] if i+1 < len(blocks) else {'t': None}
        if is_image(block):
            if not CAPTION.match(plain(following.get('c', []))):
                raise ValueError(f'no caption under "{plain(block)}"')
            # A figure moves to the top or bottom of a page so that text can fill the space.
            kept += [raw('#place(auto, float: true, clearance: 1.5em)[#set align(left)'), draw_image(block),
                     following, raw(']')]
            i += 2
        elif following['t'] == 'Table' and block['t'] == 'Para' and CAPTION.match(plain(block)):
            kept += [raw('#block(breakable: false)['), block, following, raw(']')]
            i += 2
        else:
            kept.append(block)
            i += 1
    return kept


def raw(code):
    return {'t': 'RawBlock', 'c': ['typst', code]}


def typst_source(ref='main'):
    """Return the report as Typst code."""
    # Imported here so the rest of the project runs without these packages.
    import pypandoc
    document = json.loads(pypandoc.convert_file(str(REPORT), 'json', format='gfm+tex_math_dollars'))
    blocks = [b for b in document['blocks'] if b['t'] != 'RawBlock']  # Drops the lint comments.
    blocks = keep_captions(without_section(blocks, LEFT_OUT))
    relink(blocks, ref)
    title = plain(blocks[0]['c'][2])
    document['blocks'] = blocks
    body = pypandoc.convert_text(json.dumps(document), 'typst', format='json', extra_args=['--wrap=none'])
    return STYLE.replace('TITLE', title).replace('REF', ref) + body


def save(path, ref='main'):
    import typst
    path.parent.mkdir(parents=True, exist_ok=True)
    # Only the fonts that come with Typst, so every computer gives the same pages.
    path.write_bytes(typst.compile(typst_source(ref).encode(), root=str(ROOT), ignore_system_fonts=True))


def main():
    parser = argparse.ArgumentParser(description='Build a PDF of docs/REPORT.md.')
    parser.add_argument('--ref', default='main', help='branch or tag that links to project files use')
    args = parser.parse_args()
    save(PDF, args.ref)
    print(f'Wrote {PDF.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
