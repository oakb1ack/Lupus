"""Plot the saved forecasts against published counts. Needs matplotlib; see requirements-plots.txt."""
import csv
from math import isnan, nan

from src.figures import INK, LAKE, LINE, MUTED, PUBLISHED, RUST, panels, shade_gap, write
from src.validate import CUTOFF, ROOT, SPECIES

PREDICTIONS = ROOT/'reports/predictions.csv'
FIGURE = ROOT/'reports/published_forecasts.png'
# Line style and marker differ as well as color, so the lines work in black and white.
STYLES = {
    'published': PUBLISHED,
    'one_year': dict(label='One-year forecast', color=LAKE, linestyle='--', marker='s'),
    'from_2014': dict(label=f'Forecast from {CUTOFF}', color=RUST, linestyle=':', marker='^'),
}


def read_predictions():
    with PREDICTIONS.open(newline='') as f:
        return list(csv.DictReader(f))


def lines(rows, species):
    """Return the years from 2014 and each line's values, with nan where there is none."""
    years = list(range(CUTOFF, max(int(r['year']) for r in rows)+1))
    found = {int(r['year']): r for r in rows if r['species'] == species}
    values = {name: [float(found[y][name]) if y in found else nan for y in years]
              for name in STYLES}
    # The recursive forecast starts from the published 2014 count.
    start = float(found[CUTOFF+1]['constant_2014'])
    values['published'][0] = values['from_2014'][0] = start
    return years, values


def draw(rows):
    years, _ = lines(rows, SPECIES[0])
    figure = panels(years)
    for ax, species in zip(figure.axes, SPECIES):
        _, values = lines(rows, species)
        for name, style in STYLES.items():
            ax.plot(years, values[name], **LINE, **style)
        ax.set_ylim(0, 1.12*max(n for line in values.values() for n in line if not isnan(n)))
        for year, count in zip(years, values['published']):
            if isnan(count):
                shade_gap(ax, year)
                ax.text(year, .5, f'No {year}\nvalue', transform=ax.get_xaxis_transform(),
                        ha='center', va='center', color=MUTED, fontsize=9)
    ax.set_xticks(years)
    # Forecasts stay well above zero in the elk panel, which leaves room for the legend.
    figure.axes[0].legend(loc='lower left', facecolor='white', framealpha=1, edgecolor='none',
                          labelcolor=INK, handlelength=3, fontsize=9.5, borderaxespad=.8)
    return figure


def build():
    """Return the figure from the committed forecasts, for src.lint_figures."""
    return draw(read_predictions())


def save(rows, path):
    write(draw(rows), path)


if __name__ == '__main__':
    save(read_predictions(), FIGURE)
