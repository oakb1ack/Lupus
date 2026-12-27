"""Plot the published elk and wolf counts. Needs matplotlib; see requirements-plots.txt."""
from math import isnan, nan

from src.validate import ROOT, SPECIES, read_data

FIGURE = ROOT/'reports/published_counts.png'
COLORS = {'elk': '#257de0', 'wolves': '#f47230'}
INK, MUTED, GRID = '#191919', '#666666', '#e4e4e4'


def series(data, species):
    """Return every year in the range, with nan where there is no published value."""
    i = SPECIES.index(species)
    years = list(range(min(data), max(data)+1))
    counts = [data.get(year, (None, None))[i] for year in years]
    return years, [nan if n is None else n for n in counts]


def draw(data):
    # Imported here so the rest of the project runs without matplotlib.
    from matplotlib.figure import Figure

    figure = Figure(figsize=(8, 6.4), dpi=200, facecolor='white', layout='constrained')
    axes = figure.subplots(2, 1, sharex=True)
    for ax, species in zip(axes, SPECIES):
        years, counts = series(data, species)
        ax.plot(years, counts, color=COLORS[species], linewidth=2, marker='o', markersize=5,
                markeredgecolor='white', markeredgewidth=.8, solid_capstyle='round')
        ax.set_title(species.capitalize(), loc='left', color=INK, fontsize=12, fontweight='bold')
        ax.set_ylabel(f'Number of {species}', color=MUTED)
        ax.set_ylim(0, 1.12*max(n for n in counts if not isnan(n)))
        ax.yaxis.set_major_formatter('{x:,.0f}')
        ax.grid(axis='y', color=GRID, linewidth=.8)
        ax.set_axisbelow(True)
        ax.spines[['top', 'right', 'left']].set_visible(False)
        ax.spines['bottom'].set_color(GRID)
        ax.tick_params(colors=MUTED, length=0, labelbottom=True)
        for year, count in zip(years, counts):
            if isnan(count):
                ax.axvspan(year-.5, year+.5, color='#f1f1f1', linewidth=0, zorder=0)
                ax.annotate(f'No {year} value', (year+.5, .5), xycoords=('data', 'axes fraction'),
                            xytext=(-24, 0), textcoords='offset points',
                            ha='right', va='center', color=MUTED, fontsize=9)
    axes[-1].set_xlim(min(data)-.7, max(data)+.7)
    axes[-1].set_xlabel('Year', color=MUTED)
    figure.suptitle('Published Northern Range elk and wolf counts', x=.01, ha='left',
                    color=INK, fontsize=14, fontweight='bold')
    figure.supxlabel('Source: Mech (2024), Table 2. Each panel has its own scale.',
                     x=.01, ha='left', color=MUTED, fontsize=9)
    return figure


def save(data, path):
    # Leave out the matplotlib version so the file does not change with it alone.
    draw(data).savefig(path, metadata={'Software': None})


if __name__ == '__main__':
    save(read_data(), FIGURE)
