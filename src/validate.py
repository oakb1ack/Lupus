"""Historical evaluation of the simulator. Python 3, standard library only."""
import csv
import sys
from math import sqrt
from src.model import advance, at_bounds, fit
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
CUTOFF = 2014
SPECIES = ('elk', 'wolves')
# Names and units in the order returned by fit.
PARAMETERS = (('growth', 'per year'), ('capacity', 'elk'),
              ('kills', 'elk per wolf per year'), ('loss', 'per year'))


def read_data():
    with (ROOT/'data/northern_range.csv').open() as f:
        return {int(r['year']): tuple(int(r[s]) if r[s] else None for s in SPECIES)
                for r in csv.DictReader(f)}


def evaluate(data, params, **constants):
    trajectory = data[CUTOFF]
    rows = []
    for year in range(CUTOFF+1, max(data)+1):
        previous = data[year-1]
        step = advance(previous, params, **constants)
        trajectory = advance(trajectory, params, **constants)
        for i, species in enumerate(SPECIES):
            actual = data[year][i]
            if actual is not None:
                rows.append((year, species, actual, step[i], previous[i],
                             trajectory[i], data[CUTOFF][i]))
    return rows


def metrics(rows, species, column):
    errors = [r[column]-r[2] for r in rows if r[1] == species]
    return len(errors), mean(map(abs, errors)), sqrt(mean(x*x for x in errors))


def parameter_rows(params, years):
    """Round to six significant digits so the file is identical across platforms."""
    return [(name, f'{value:.6g}', unit, min(years), max(years))
            for (name, unit), value in zip(PARAMETERS, params, strict=True)]


def main():
    data = read_data()
    years = [y for y in sorted(data) if y <= CUTOFF]
    params = fit([data[y] for y in years])
    print('growth, capacity, kills, loss', params)
    for name, side, limit in at_bounds(params):
        print(f'Warning: fitted {name} is at its {side} limit of {limit}. '
              'The data may not determine its value, or the limit may be too tight.', file=sys.stderr)
    rows = evaluate(data, params)
    methods = ['one_year', 'previous_count', 'from_2014', 'constant_2014']
    with (ROOT/'reports/predictions.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['year','species','published',*methods])
        writer.writerows(rows)
    with (ROOT/'reports/fitted_parameters.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['parameter','value','unit','training_start','training_end'])
        writer.writerows(parameter_rows(params, years))
    print('species method n MAE RMSE')
    for species in SPECIES:
        for col, method in enumerate(methods, 3):
            print(species, method, *metrics(rows, species, col))


if __name__ == '__main__':
    main()
