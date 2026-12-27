"""Plot the published elk and wolf counts. Needs matplotlib; see requirements-plots.txt."""
from math import isnan, nan

from src.figures import BLUE, MUTED, ORANGE, panels, shade_gap, write
from src.validate import ROOT, SPECIES, read_data

FIGURE = ROOT/'reports/published_counts.png'
COLORS = {'elk': BLUE, 'wolves': ORANGE}


def series(data, species):
    """Return every year in the range, with nan where there is no published value."""
    i = SPECIES.index(species)
    years = list(range(min(data), max(data)+1))
    counts = [data.get(year, (None, None))[i] for year in years]
    return years, [nan if n is None else n for n in counts]


def draw(data):
    figure = panels('Published Northern Range elk and wolf counts',
                    'Source: Mech (2024), Table 2. Each panel has its own scale.', data)
    for ax, species in zip(figure.axes, SPECIES):
        years, counts = series(data, species)
        ax.plot(years, counts, color=COLORS[species], linewidth=2, marker='o', markersize=5,
                markeredgecolor='white', markeredgewidth=.8, solid_capstyle='round')
        ax.set_ylim(0, 1.12*max(n for n in counts if not isnan(n)))
        for year, count in zip(years, counts):
            if isnan(count):
                shade_gap(ax, year)
                ax.annotate(f'No {year} value', (year+.5, .5), xycoords=('data', 'axes fraction'),
                            xytext=(-24, 0), textcoords='offset points',
                            ha='right', va='center', color=MUTED, fontsize=9)
    return figure


def save(data, path):
    write(draw(data), path)


if __name__ == '__main__':
    save(read_data(), FIGURE)
