"""Signed one-year forecast errors for the training and test years. Nothing is refitted to test years."""
import csv
from statistics import mean

from src.model import advance, fit
from src.validate import CUTOFF, ROOT, SPECIES, read_data

PREDICTIONS = ROOT/'reports/predictions.csv'
REPORT = ROOT/'reports/forecast_errors.csv'
HEADER = ['period', 'year', 'species', 'previous_count', 'published', 'one_year',
          'signed_error', 'percent_error']


def error_row(period, year, species, previous, published, forecast):
    """Errors are prediction minus published, so a negative value is an underestimate."""
    error = forecast - published
    return [period, year, species, previous, published,
            *(round(x, 2) for x in (forecast, error, 100*error/published))]


def training_errors(data, params):
    rows = []
    for year in sorted(data):
        if year-1 in data and year <= CUTOFF:
            forecast = advance(data[year-1], params)
            rows.extend(error_row('training', year, species, data[year-1][i], data[year][i], forecast[i])
                        for i, species in enumerate(SPECIES))
    return rows


def fitted_training_errors(data):
    """Errors for the years the parameters were fitted to, so they are not a fair test."""
    return training_errors(data, fit([data[y] for y in sorted(data) if y <= CUTOFF]))


def saved_errors(predictions):
    return [error_row('test', int(r['year']), r['species'], int(r['previous_count']),
                      int(r['published']), float(r['one_year'])) for r in predictions]


def summary(rows, period, species):
    """Return the number of years, years underestimated, and mean signed and percent errors."""
    errors = [r[-2:] for r in rows if (r[0], r[2]) == (period, species)]
    return (len(errors), sum(e < 0 for e, _ in errors), *map(mean, zip(*errors)))


def main():
    with PREDICTIONS.open(newline='') as f:
        rows = fitted_training_errors(read_data()) + saved_errors(csv.DictReader(f))
    with REPORT.open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(HEADER)
        writer.writerows(rows)
    print('period species n underestimated mean_error mean_percent_error')
    for species in SPECIES:
        for period in ('training', 'test'):
            print(period, species, *summary(rows, period, species))


if __name__ == '__main__':
    main()
