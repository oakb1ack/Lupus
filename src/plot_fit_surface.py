"""Plot the training error over growth and capacity. Needs matplotlib; see requirements-plots.txt."""
import csv

from src.figures import INK, MUTED, RUST, blank, heading, name_y, write
from src.model import PARAMETER_BOUNDS, training_error
from src.validate import CUTOFF, PARAMETERS, ROOT, read_data

FIGURE = ROOT/'reports/fit_surface.png'
# The grid covers the whole range the fitter searches.
GROWTH = [i*.005 for i in range(81)]
CAPACITY = list(range(5000, 30001, 500))
LEVELS = [0, 1, 2, 5, 10, 20, 50, 100]  # percent above the fitted error
SHADES = ['#c3d3a7', '#dbe0b4', '#efe6c0', '#e9d3a0', '#dcbb81', '#cba168', '#b98a55']  # valley to peak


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
    """Draw the error like the relief on a park map, low ground in green."""
    figure = blank(5)
    ax = figure.subplots()
    ax.contourf(CAPACITY, GROWTH, errors, LEVELS, colors=SHADES)
    contours = ax.contour(CAPACITY, GROWTH, errors, LEVELS[1:-1], colors='#7a5a33', linewidths=.8)
    # One label per contour, all in a column clear of the fitted point.
    column = CAPACITY.index(19000)
    places = [(19000, min(zip(GROWTH, errors), key=lambda row: abs(row[1][column]-level))[0])
              for level in contours.levels]
    ax.clabel(contours, fmt='+%g%%', manual=places, fontsize=9, colors=INK, inline_spacing=6)
    ax.plot(CAPACITY, valley(errors), color=INK, linestyle='--', linewidth=1.6)
    ax.plot(fitted[1], fitted[0], color=RUST, linestyle='None', marker='o', markersize=10,
            markeredgecolor='white', markeredgewidth=1.5)
    ax.annotate('Fitted values', (fitted[1], fitted[0]), (0, 11), textcoords='offset points',
                ha='center', color=INK, fontsize=9.5, fontweight='bold')
    ax.text(29600, .012, 'Best growth for each capacity', ha='right', va='center', color=INK, fontsize=9.5)
    ax.set_xlim(*PARAMETER_BOUNDS['capacity'])
    ax.set_ylim(*PARAMETER_BOUNDS['growth'])
    heading(ax, 'Increase in training error over the fitted values', rule=33)
    ax.set_xlabel('Capacity (elk)', color=MUTED, fontsize=9)
    name_y(ax, 'Growth (per year)')
    ax.locator_params(axis='y', nbins=5)
    ax.xaxis.set_major_formatter('{x:,.0f}')
    ax.tick_params(colors=MUTED, length=0, pad=6, labelsize=9)
    ax.tick_params(axis='x', pad=11)
    ax.spines[:].set_visible(False)
    return figure


def build():
    """Return the figure from the committed data and parameters, for src.lint_figures."""
    fitted = read_fitted()
    return draw(surface(training_counts(), fitted), fitted)


if __name__ == '__main__':
    write(build(), FIGURE)
