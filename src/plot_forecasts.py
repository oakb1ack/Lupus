"""Plot the saved forecasts against published counts. Needs matplotlib; see requirements-plots.txt."""
import csv
from math import isnan, nan

from src.figures import BLUE, INK, MUTED, ORANGE, panels, shade_gap, write
from src.validate import CUTOFF, ROOT, SPECIES

PREDICTIONS = ROOT/'reports/predictions.csv'
FIGURE = ROOT/'reports/published_forecasts.png'
# Line style and marker differ as well as color, so the lines work in black and white.
STYLES = {
    'published': dict(label='Published count', color=INK, linestyle='-', marker='o',
                      zorder=3),
    'one_year': dict(label='One-year forecast', color=BLUE, linestyle='--', marker='s'),
    'from_2014': dict(label=f'Forecast from {CUTOFF}', color=ORANGE, linestyle=':', marker='^'),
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
    figure = panels('Forecasts against published counts',
                    'Parameters fitted to 1995–2014. Published counts: Mech (2024), Table 2. '
                    'Each panel has its own scale.', years)
    for ax, species in zip(figure.axes, SPECIES):
        _, values = lines(rows, species)
        for name, style in STYLES.items():
            ax.plot(years, values[name], linewidth=2, markersize=6, markeredgecolor='white',
                    markeredgewidth=.8, **style)
        ax.set_ylim(0, 1.12*max(n for line in values.values() for n in line if not isnan(n)))
        for year, count in zip(years, values['published']):
            if isnan(count):
                shade_gap(ax, year)
                ax.text(year, .5, f'No {year}\nvalue', transform=ax.get_xaxis_transform(),
                        ha='center', va='center', color=MUTED, fontsize=9)
    ax.set_xticks(years)
    # Forecasts stay well above zero in the elk panel, which leaves room for the legend.
    figure.axes[0].legend(loc='lower left', frameon=False, labelcolor=INK, handlelength=3.5)
    return figure


def save(rows, path):
    write(draw(rows), path)


if __name__ == '__main__':
    save(read_predictions(), FIGURE)
