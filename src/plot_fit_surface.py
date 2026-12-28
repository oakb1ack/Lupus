"""Plot the training error over growth and capacity. Needs matplotlib; see requirements-plots.txt."""
import csv

from src.figures import INK, MUTED, blank, write
from src.model import PARAMETER_BOUNDS, training_error
from src.validate import CUTOFF, PARAMETERS, ROOT, read_data

FIGURE = ROOT/'reports/fit_surface.png'
# The grid covers the whole range the fitter searches.
GROWTH = [i*.005 for i in range(81)]
CAPACITY = list(range(5000, 30001, 500))
LEVELS = [0, 1, 2, 5, 10, 20, 50, 100]  # percent above the fitted error
SHADES = ['#f7fbff', '#deebf7', '#c0d8ed', '#94c0e0', '#5f9fd0', '#3079b8', '#0d4a8c']


def read_fitted():
    with (ROOT/'reports/fitted_parameters.csv').open(newline='') as f:
        saved = {r['parameter']: float(r['value']) for r in csv.DictReader(f)}
    return [saved[name] for name, _ in PARAMETERS]


def training_counts():
    data = read_data()
    return [data[year] for year in sorted(data) if year <= CUTOFF]


def surface(training, fitted):
    """Return the percent increase in error for each growth (row) and capacity (column)."""
    _, _, kills, loss = fitted
    lowest = training_error(fitted, training)
    return [[100*(training_error((growth, capacity, kills, loss), training)/lowest - 1)
             for capacity in CAPACITY] for growth in GROWTH]


def valley(errors):
    """Return the growth value with the lowest error at each capacity."""
    return [GROWTH[min(range(len(GROWTH)), key=lambda i: column[i])] for column in zip(*errors)]


def draw(errors, fitted):
    from matplotlib.colors import BoundaryNorm, ListedColormap

    figure = blank(4.8)
    ax = figure.subplots()
    colors = ListedColormap(SHADES)
    mesh = ax.pcolormesh(CAPACITY, GROWTH, errors, cmap=colors, shading='nearest',
                         norm=BoundaryNorm(LEVELS, colors.N))
    bar = figure.colorbar(mesh, ticks=LEVELS, spacing='uniform')
    bar.set_label('Increase in training error (%)', color=MUTED)
    bar.ax.tick_params(colors=MUTED, length=0)
    bar.outline.set_visible(False)
    ax.plot(CAPACITY, valley(errors), color=INK, linestyle='--', linewidth=1.5,
            label='Best growth for each capacity')
    ax.plot(fitted[1], fitted[0], color=INK, linestyle='None', marker='o', markersize=8,
            markeredgecolor='white', markeredgewidth=1.2, label='Fitted values')
    ax.set_xlim(*PARAMETER_BOUNDS['capacity'])
    ax.set_ylim(*PARAMETER_BOUNDS['growth'])
    ax.set_xlabel('Capacity (elk)', color=MUTED)
    ax.set_ylabel('Growth (per year)', color=MUTED)
    ax.xaxis.set_major_formatter('{x:,.0f}')
    ax.tick_params(colors=MUTED, length=0, pad=7)
    ax.spines[:].set_visible(False)
    ax.legend(loc='upper center', labelcolor=INK, facecolor='white', framealpha=1,
              edgecolor='none')
    return figure


def build():
    """Return the figure from the committed data and parameters, for src.lint_figures."""
    fitted = read_fitted()
    return draw(surface(training_counts(), fitted), fitted)


if __name__ == '__main__':
    write(build(), FIGURE)
