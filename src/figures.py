"""Shared layout for the report figures. Drawing needs matplotlib; see requirements-plots.txt.

The look borrows from the Unigrid, Massimo Vignelli's layout for national park brochures:
heavy black rules, one bold sans serif and flat landscape colors. src/lint_figures.py checks
every figure against the limits listed there.
"""
from src.validate import ROOT, SPECIES

WIDTH, DPI = 7.5, 300  # inches, dots per inch
FONT, FONT_FILES = 'Libre Franklin', ROOT/'assets/fonts'  # Open Font License, kept in the repository.
INK, MUTED, GRID = '#141414', '#5a5a57', '#dcdad4'
RUST, OCHRE, LAKE, DEEP = '#b0421a', '#86651a', '#38749f', '#1d4568'
# Published counts look the same in every figure.
PUBLISHED = dict(label='Published count', color=INK, linestyle='-', marker='o', zorder=3)
LINE = dict(linewidth=2, markersize=5, markeredgecolor='white', markeredgewidth=.7)


def use_font():
    """Make matplotlib draw with the font in the repository, not one from the computer."""
    from matplotlib import font_manager, rcParams
    if FONT not in font_manager.fontManager.get_font_names():
        for path in sorted(FONT_FILES.glob('*.ttf')):
            font_manager.fontManager.addfont(path)
    rcParams['font.family'] = FONT


def blank(height):
    """Return an empty figure of the shared width."""
    # Imported here so the rest of the project runs without matplotlib.
    from matplotlib.figure import Figure
    use_font()
    return Figure(figsize=(WIDTH, height), dpi=DPI, facecolor='white', layout='constrained')


def heading(ax, title, rule=30):
    """Set the title under a heavy rule, `rule` points above the panel."""
    from matplotlib.patches import Rectangle
    from matplotlib.transforms import ScaledTranslation

    ax.set_title(title, loc='left', color=INK, fontsize=11.5, fontweight='bold', pad=rule-14)
    # A box with no height, so the rule keeps its 3 point thickness at any panel size.
    ax.add_patch(Rectangle((0, 1), 1, 0, facecolor='none', edgecolor=INK, linewidth=3, clip_on=False,
                           transform=ax.transAxes + ScaledTranslation(0, rule/72, ax.figure.dpi_scale_trans)))


def style_panel(ax, letter, title, grid='y', rule=30):
    """Give one lettered panel the shared heading, grid and frame."""
    heading(ax, f'{letter}  {title}', rule)
    ax.grid(axis=grid, color=GRID, linewidth=.7)
    ax.set_axisbelow(True)
    ax.spines[['top', 'right', 'left']].set_visible(False)
    ax.spines['bottom'].set(color=INK, linewidth=.8)
    ax.tick_params(colors=MUTED, length=0, pad=5, labelsize=9, labelbottom=True)


def name_y(ax, text):
    """Write the y-axis label level, above the numbers, where it reads without turning the page."""
    ax.set_ylabel(text, color=MUTED, fontsize=9, rotation=0, ha='left', va='bottom')
    ax.yaxis.set_label_coords(0, 1.015)


def panels(years):
    """Return a figure with one lettered panel per species, sharing the year axis."""
    figure = blank(6)
    figure.get_layout_engine().set(hspace=.06)
    axes = figure.subplots(2, 1, sharex=True)
    for letter, ax, species in zip('AB', axes, SPECIES):
        style_panel(ax, letter, species.capitalize())
        name_y(ax, f'Number of {species}')
        ax.yaxis.set_major_formatter('{x:,.0f}')
        ax.locator_params(axis='y', nbins=5)
    axes[-1].set_xlim(min(years)-.7, max(years)+.7)
    axes[-1].set_xlabel('Year', color=MUTED, fontsize=9, labelpad=5)
    return figure


def shade_gap(ax, year):
    ax.axvspan(year-.5, year+.5, color='#efede7', linewidth=0, zorder=0)


def write(figure, path):
    # Leave out the matplotlib version so the file does not change with it alone.
    figure.savefig(path, metadata={'Software': None})
