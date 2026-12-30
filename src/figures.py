"""Shared layout for the report figures. Drawing needs matplotlib; see requirements-plots.txt.

src/lint_figures.py checks every figure against the limits listed there.
"""
from src.validate import SPECIES

WIDTH, DPI, FONT = 7.5, 300, 'DejaVu Sans'  # inches, dots per inch, font shipped with matplotlib
BLUE, ORANGE = '#257de0', '#d55e00'
INK, MUTED, GRID = '#191919', '#666666', '#e4e4e4'
# Published counts look the same in every figure.
PUBLISHED = dict(label='Published count', color=INK, linestyle='-', marker='o', zorder=3)
LINE = dict(linewidth=2, markersize=6, markeredgecolor='white', markeredgewidth=.8)


def blank(height):
    """Return an empty figure of the shared width."""
    # Imported here so the rest of the project runs without matplotlib.
    from matplotlib.figure import Figure
    return Figure(figsize=(WIDTH, height), dpi=DPI, facecolor='white', layout='constrained')


def style_panel(ax, letter, title, grid='y'):
    """Give one lettered panel the shared title, grid and frame."""
    ax.set_title(f'{letter}  {title}', loc='left', color=INK, fontsize=12, fontweight='bold')
    ax.grid(axis=grid, color=GRID, linewidth=.8)
    ax.set_axisbelow(True)
    ax.spines[['top', 'right', 'left']].set_visible(False)
    ax.spines['bottom'].set_color(GRID)
    ax.tick_params(colors=MUTED, length=0, labelbottom=True)


def panels(years):
    """Return a figure with one lettered panel per species, sharing the year axis."""
    figure = blank(6)
    axes = figure.subplots(2, 1, sharex=True)
    for letter, ax, species in zip('AB', axes, SPECIES):
        style_panel(ax, letter, species.capitalize())
        ax.set_ylabel(f'Number of {species}', color=MUTED)
        ax.yaxis.set_major_formatter('{x:,.0f}')
    axes[-1].set_xlim(min(years)-.7, max(years)+.7)
    axes[-1].set_xlabel('Year', color=MUTED)
    return figure


def shade_gap(ax, year):
    ax.axvspan(year-.5, year+.5, color='#f1f1f1', linewidth=0, zorder=0)


def write(figure, path):
    # Leave out the matplotlib version so the file does not change with it alone.
    figure.savefig(path, metadata={'Software': None})
