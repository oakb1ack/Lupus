"""Shared layout for the report figures. Drawing needs matplotlib; see requirements-plots.txt."""
from src.validate import SPECIES

BLUE, ORANGE = '#257de0', '#f47230'
INK, MUTED, GRID = '#191919', '#666666', '#e4e4e4'


def panels(title, note, years):
    """Return a figure with one styled panel per species, sharing the year axis."""
    # Imported here so the rest of the project runs without matplotlib.
    from matplotlib.figure import Figure

    figure = Figure(figsize=(8, 6.4), dpi=200, facecolor='white', layout='constrained')
    axes = figure.subplots(2, 1, sharex=True)
    for ax, species in zip(axes, SPECIES):
        ax.set_title(species.capitalize(), loc='left', color=INK, fontsize=12, fontweight='bold')
        ax.set_ylabel(f'Number of {species}', color=MUTED)
        ax.yaxis.set_major_formatter('{x:,.0f}')
        ax.grid(axis='y', color=GRID, linewidth=.8)
        ax.set_axisbelow(True)
        ax.spines[['top', 'right', 'left']].set_visible(False)
        ax.spines['bottom'].set_color(GRID)
        ax.tick_params(colors=MUTED, length=0, labelbottom=True)
    axes[-1].set_xlim(min(years)-.7, max(years)+.7)
    axes[-1].set_xlabel('Year', color=MUTED)
    figure.suptitle(title, x=.01, ha='left', color=INK, fontsize=14, fontweight='bold')
    figure.supxlabel(note, x=.01, ha='left', color=MUTED, fontsize=9)
    return figure


def shade_gap(ax, year):
    ax.axvspan(year-.5, year+.5, color='#f1f1f1', linewidth=0, zorder=0)


def write(figure, path):
    # Leave out the matplotlib version so the file does not change with it alone.
    figure.savefig(path, metadata={'Software': None})
