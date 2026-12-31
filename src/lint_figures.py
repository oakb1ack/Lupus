"""Check the report figures against one shared format. Needs matplotlib; see requirements-plots.txt.

Each src/plot_*.py module defines FIGURE, the PNG it writes, and build(), which returns the
matplotlib figure. The rules and their sources are listed in docs/METHODS.md.
"""
import importlib
import re
import struct
import sys
from itertools import combinations
from math import isfinite
from typing import NamedTuple

from src.figures import DPI, FONT, WIDTH
from src.validate import ROOT

MAX_HEIGHT = 8.75  # inches
TEXT_SIZES = (8, 12)  # points
MIN_LINE_WIDTH = 1  # points
LINE_CONTRAST, TEXT_CONTRAST = 3, 4.5
CAPTION = re.compile(r'\*\*(Caption|Figure \d+)\.\*\* ')


class Finding(NamedTuple):
    figure: str
    rule: str
    message: str


def contrast(first, second):
    """Return the WCAG contrast ratio of two (red, green, blue) colors from 0 to 1."""
    def luminance(color):
        r, g, b = (c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in color)
        return .2126*r + .7152*g + .0722*b
    dark, light = sorted((luminance(first), luminance(second)))
    return (light+.05) / (dark+.05)


def panel_axes(figure):
    """Return the axes that show data, leaving out color bars."""
    return [ax for ax in figure.axes if ax.get_label() != '<colorbar>']


def visible_texts(figure):
    """Return the nonempty text that is drawn, leaving out ticks beyond the axis limits."""
    from matplotlib.text import Text

    hidden = set()
    for ax in figure.axes:
        for axis in (ax.xaxis, ax.yaxis):
            low, high = sorted(axis.get_view_interval())
            for tick in axis.get_major_ticks() + axis.get_minor_ticks():
                if not low <= tick.get_loc() <= high:
                    hidden |= {tick.label1, tick.label2}
    return [t for t in figure.findobj(Text)
            if t.get_visible() and t.get_text().strip() and t not in hidden]


def check_figure(figure):
    """Yield (rule, message) for one matplotlib figure."""
    from matplotlib.colors import to_rgba
    from matplotlib.path import Path

    def ratio(artist, background):
        color = to_rgba(artist.get_color(), artist.get_alpha())
        return contrast([c*color[3] + b*(1-color[3]) for c, b in zip(color, background)],
                        background)

    figure.draw_without_rendering()
    width, height = figure.get_size_inches()
    if abs(width-WIDTH) > .01 or height > MAX_HEIGHT:
        yield 'size', (f'{width:g} × {height:g} in, should be {WIDTH:g} wide and '
                       f'at most {MAX_HEIGHT:g} high')
    if figure.dpi != DPI:
        yield 'resolution', f'{figure.dpi:g} dpi, should be {DPI}'
    white = to_rgba('white')
    if any(to_rgba(part.get_facecolor()) != white for part in [figure, *figure.axes]):
        yield 'background', 'use a plain white background'

    for text in figure.texts:  # Includes suptitle and supxlabel.
        yield 'title-in-image', f'move "{text.get_text()}" to the caption'

    frame = figure.bbox.padded(1)
    boxes = [(t, t.get_window_extent()) for t in visible_texts(figure)]
    for text, box in boxes:
        name = f'"{text.get_text()}"'
        if not TEXT_SIZES[0] <= text.get_fontsize() <= TEXT_SIZES[1]:
            yield 'text-size', (f'{name} is {text.get_fontsize():g} pt, should be '
                                f'{TEXT_SIZES[0]}–{TEXT_SIZES[1]}')
        if text.get_fontname() != FONT:
            yield 'font', f'{name} uses {text.get_fontname()}, should be {FONT}'
        # Annotated heatmaps supply an opaque backing matching each cell.
        patch = text.get_bbox_patch()
        background = patch.get_facecolor() if patch is not None else white
        if (found := ratio(text, background[:3] if background[3] == 1 else white[:3])) < TEXT_CONTRAST:
            yield 'contrast', f'{name} has contrast {found:.2f}, needs {TEXT_CONTRAST}'
        if not (frame.x0 <= box.x0 and box.x1 <= frame.x1
                and frame.y0 <= box.y0 and box.y1 <= frame.y1):
            yield 'text-cut-off', f'{name} runs past the edge of the image'
    for (a, first), (b, second) in combinations(boxes, 2):
        if first.padded(-1).overlaps(second.padded(-1)):
            yield 'text-overlap', f'"{a.get_text()}" overlaps "{b.get_text()}"'

    axes = panel_axes(figure)
    for ax in figure.axes:
        if ax not in axes and not (ax.get_xlabel().strip() or ax.get_ylabel().strip()):
            yield 'axis-label', 'a color bar has no label'
    for number, ax in enumerate(axes):
        letter = chr(ord('A')+number)
        if len(axes) > 1 and ax.get_title('left').split()[:1] != [letter]:
            yield 'panel-letter', f'start the left title of panel {number+1} with "{letter}"'
        for name, shared in (('x', ax.get_shared_x_axes()), ('y', ax.get_shared_y_axes())):
            if not any(getattr(other, f'get_{name}label')().strip()
                       for other in shared.get_siblings(ax)):
                yield 'axis-label', f'panel {letter} has no {name}-axis label'
        if ax.get_ylabel().startswith('Number of') and ax.get_ylim()[0] != 0:
            yield 'count-axis', f'panel {letter} shows counts but does not start at zero'
        if ax.spines['top'].get_visible() or ax.spines['right'].get_visible():
            yield 'frame', f'hide the top and right borders of panel {letter}'

        lines = [line for line in ax.get_lines() if line.get_visible()]
        legend = ax.get_legend()
        for line in lines:
            name = f'"{line.get_label()}" in panel {letter}'
            drawn = line.get_linestyle() != 'None'
            if drawn and line.get_linewidth() < MIN_LINE_WIDTH:
                yield 'line-width', (f'{name} is {line.get_linewidth():g} pt, '
                                     f'should be at least {MIN_LINE_WIDTH}')
            if (found := ratio(line, white[:3])) < LINE_CONTRAST:
                yield 'contrast', f'{name} has contrast {found:.2f}, needs {LINE_CONTRAST}'
            if legend:
                box = legend.get_window_extent()
                points = [tuple(p) for p in line.get_transform().transform(line.get_xydata())]
                pairs = zip(points, points[1:]) if drawn else ()
                if (any(box.contains(*p) for p in points if all(map(isfinite, p)))
                        or any(Path(pair).intersects_bbox(box, filled=False) for pair in pairs
                               if all(isfinite(v) for p in pair for v in p))):
                    yield 'legend-cover', f'the legend covers {name}'
        for a, b in combinations(lines, 2):
            if (a.get_linestyle(), a.get_marker()) == (b.get_linestyle(), b.get_marker()):
                yield 'color-only', (f'"{a.get_label()}" and "{b.get_label()}" in panel {letter} '
                                     'need different line styles or markers')


def series_styles(figure):
    """Return {label: (color, line style, marker)} for each labelled line."""
    from matplotlib.colors import to_hex
    return {line.get_label(): (to_hex(line.get_color()), line.get_linestyle(), line.get_marker())
            for ax in figure.axes for line in ax.get_lines()
            if not line.get_label().startswith('_')}


def png_size(data):
    """Return (width, height, dots per inch or None) from the bytes of a PNG."""
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a PNG')
    width, height = struct.unpack('>II', data[16:24])
    dpi, at = None, 8
    while at < len(data):
        length, kind = struct.unpack('>I4s', data[at:at+8])
        if kind == b'pHYs':
            across, _, unit = struct.unpack('>IIB', data[at+8:at+17])
            dpi = round(across*.0254) if unit == 1 else None
        at += length + 12
    return width, height, dpi


def check_file(path, figure):
    """Yield (rule, message) when the saved PNG does not have the size of the figure."""
    if not path.is_file():
        yield 'file', 'the image has not been saved'
        return
    expected = (*(round(n*figure.dpi) for n in figure.get_size_inches()), round(figure.dpi))
    if (found := png_size(path.read_bytes())) != expected:
        yield 'file', (f'saved as {found[0]} × {found[1]} px at {found[2]} dpi, should be '
                       f'{expected[0]} × {expected[1]} at {expected[2]}; rebuild it')


def check_captions(name, pages, letters):
    """Yield (rule, message) for each page {name: Markdown} that shows the image."""
    shown = False
    for page, text in pages.items():
        for match in re.finditer(r'!\[([^\]]*)\]\([^)\s]*/' + re.escape(name) + r'\)', text):
            shown = True
            if not match[1].strip():
                yield 'caption', f'{page} shows it without alt text'
            following = text[match.end():].lstrip().split('\n\n')[0]
            if not CAPTION.match(following):
                yield 'caption', (f'{page} needs a paragraph starting "**Caption.**" or '
                                  '"**Figure 1.**" under the image')
            elif missing := [f'({x})' for x in letters if f'({x})' not in following]:
                yield 'caption', f'the caption in {page} does not describe {", ".join(missing)}'
    if not shown:
        yield 'caption', 'no page in docs/ shows it'


def lint():
    """Return the findings for every figure in the project."""
    pages = {f'docs/{p.name}': p.read_text(encoding='utf-8')
             for p in sorted((ROOT/'docs').glob('*.md'))}
    found, styles, known = [], {}, set()
    for source in sorted((ROOT/'src').glob('plot_*.py')):
        module = importlib.import_module(f'src.{source.stem}')
        figure, name = module.build(), module.FIGURE.name
        known.add(name)
        count = len(panel_axes(figure))
        letters = 'ABCDEFGHIJ'[:count] if count > 1 else ''
        problems = [*check_figure(figure), *check_file(module.FIGURE, figure),
                    *check_captions(name, pages, letters)]
        for label, style in series_styles(figure).items():
            other, expected = styles.setdefault(label, (name, style))
            if style != expected:
                problems.append(('series-style', f'"{label}" looks different in {other}'))
        found += [Finding(name, *problem) for problem in problems]
    found += [Finding(path.name, 'file', 'no src/plot_*.py module draws this image')
              for path in sorted((ROOT/'reports').glob('*.png')) if path.name not in known]
    return found


def main():
    found = lint()
    for finding in found:
        print(f'reports/{finding.figure}: {finding.rule}: {finding.message}')
    print(f'{len(found)} figure problem{"" if len(found) == 1 else "s"} found')
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main())
