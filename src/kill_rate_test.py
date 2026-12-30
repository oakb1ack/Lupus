"""Test lower half-saturation values for the kill rate. The rules are set in docs/KILL_RATE_PLAN.md.

Forecast errors and the 20-year baseline are saved for the report, but never used to choose.
"""
import csv
from math import expm1
from statistics import mean

from src.model import HALF_SATURATION_ELK, at_bounds, fit, training_error
from src.scenarios import START_YEAR, YEARS, project, read_params
from src.validate import CUTOFF, PARAMETERS, ROOT, SPECIES, evaluate, metrics, read_data

REPORT = ROOT/'reports/kill_rate_test.csv'
VALUES = (500, 1000, 2000, 3000, HALF_SATURATION_ELK)
# Years averaged for the elk count, and the published kills per wolf per year.
PUBLISHED = ((range(1995, 2001), 21.9), (range(2001, 2005), 13.4), (range(CUTOFF, CUTOFF + 1), 12))
MAX_ERROR_RISE = 1  # percent above the training error for 5,000
LOSS_RANGE = (9, 43)  # percent of wolves lost a year
FORECASTS = {'one_year': 3, 'from_2014': 5}  # column in the rows evaluate returns
HEADER = ['half_saturation', *(name for name, _ in PARAMETERS), 'at_limit', 'training_error',
          'training_error_change_percent', 'kill_rate_1995_2000', 'kill_rate_2001_2004',
          'kill_rate_2014', 'average_gap_percent', 'wolf_loss_percent', 'passes_error', 'passes_gap',
          'passes_limits', 'passes_loss', 'passes_all',
          *(f'{species}_mae_{method}' for method in FORECASTS for species in SPECIES),
          'baseline_elk_year_20', 'baseline_wolves_year_20']


def kill_rates(data, kills, half_saturation):
    """Return kills per wolf per year at the average elk count of each published period."""
    counts = [mean(data[year][0] for year in years) for years, _ in PUBLISHED]
    return [kills*elk/(elk + half_saturation) for elk in counts]


def average_gap(rates):
    """Return the average percent difference from the published kill rates, ignoring direction."""
    return mean(100*abs(rate/published - 1) for rate, (_, published) in zip(rates, PUBLISHED, strict=True))


def measure(data, half_saturation, start):
    """Refit the four parameters for one value and return everything the plan asks for."""
    training = [data[year] for year in sorted(data) if year <= CUTOFF]
    params = fit(training, extra_starts=[start], half_saturation=half_saturation)
    rates = kill_rates(data, params[2], half_saturation)
    forecasts = evaluate(data, params, half_saturation=half_saturation)
    return {'half_saturation': half_saturation, 'params': params,
            'at_limit': [f'{name} {side}' for name, side, _ in at_bounds(params)],
            'error': training_error(params, training, half_saturation=half_saturation),
            'rates': rates, 'gap': average_gap(rates), 'loss': -100*expm1(-params[3]),
            'mae': [metrics(forecasts, species, column)[1]
                    for column in FORECASTS.values() for species in SPECIES],
            'final': project(data[START_YEAR], params, YEARS, half_saturation=half_saturation)[-1]}


def judge(result, current):
    """Return the four pass rules in the order of the plan. Neither forecasts nor baselines count."""
    return [error_change(result, current) <= MAX_ERROR_RISE, result['gap'] < current['gap'],
            not result['at_limit'], LOSS_RANGE[0] <= result['loss'] <= LOSS_RANGE[1]]


def error_change(result, current):
    return 100*(result['error']/current['error'] - 1)


def choose(results):
    """Return the passing value with the smallest gap, or the current value if none pass."""
    current = next(r for r in results if r['half_saturation'] == HALF_SATURATION_ELK)
    passing = [r for r in results if r is not current and all(judge(r, current))]
    return min(passing, key=lambda r: r['gap'], default=current)['half_saturation']


def report_rows(results):
    """Round to six significant digits so the file is identical across platforms."""
    current = next(r for r in results if r['half_saturation'] == HALF_SATURATION_ELK)
    def tidy(values):
        return [f'{value:.6g}' for value in values]
    rows = []
    for r in results:
        # The current value is the comparison, so the rules do not apply to it.
        rules = [''] * 5 if r is current else [
            'yes' if passed else 'no' for passed in (*judge(r, current), all(judge(r, current)))]
        rows.append([r['half_saturation'], *tidy(r['params']), '; '.join(r['at_limit']),
                     *tidy((r['error'], error_change(r, current), *r['rates'], r['gap'], r['loss'])),
                     *rules, *tidy((*r['mae'], *r['final']))])
    return rows


def main():
    data, start = read_data(), read_params()
    results = [measure(data, value, start) for value in VALUES]
    with REPORT.open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(HEADER)
        writer.writerows(report_rows(results))
    print('Chosen by the plan:', choose(results))


if __name__ == '__main__':
    main()
