"""Retrospective one-year forecasts using lagged environmental indicators."""
import csv
from math import exp, log
from statistics import mean, pstdev
from src.validate import ROOT, SPECIES, CUTOFF, read_data
from src.model import advance, fit


def series(file, field):
    with (ROOT/'data'/file).open() as f:
        return {int(r['year']): float(r[field]) for r in csv.DictReader(f) if r[field]}


def adjustment(errors, features):
    """Ridge regression of log forecast errors, with an unpenalized intercept."""
    years = sorted(errors)
    intercept = mean(errors.values())
    columns = []
    for feature in features:
        values = [feature[y] for y in years]
        center, scale = mean(values), pstdev(values)
        columns.append({y: (v-center)/scale for y, v in feature.items()})
    # Coordinate descent, penalty equal to sample size for standardized columns.
    beta = [0.] * len(columns)
    def predict(y):
        return intercept + sum(b*x[y] for b, x in zip(beta, columns))
    for _ in range(40):
        for i, col in enumerate(columns):
            beta[i] = 0
            beta[i] = mean(col[y]*(errors[y]-predict(y)) for y in years)/2
    return predict


def experiment(data, snow, hunt):
    params = fit([data[y] for y in sorted(data) if y <= CUTOFF])
    for window, years in [('paired', sorted(snow.keys() & hunt.keys())),
                          ('snow_only', sorted(snow))]:
        base = {y: advance(data[y], params) for y in years}
        methods = {'bias_only': [], 'snow': [snow]}
        if window == 'paired':
            methods.update(harvest=[hunt], both=[snow, hunt])
        for i, species in enumerate(SPECIES):
            errors = {y: log(data[y+1][i]/base[y][i]) for y in years if y+1 <= CUTOFF}
            corrections = {name: adjustment(errors, xs) for name, xs in methods.items()}
            for y in years:
                actual = data[y+1][i]
                if y+1 <= CUTOFF or actual is None:
                    continue
                forecasts = {'unchanged': data[y][i], 'original': base[y][i]}
                forecasts.update({name: base[y][i]*exp(fn(y)) for name, fn in corrections.items()})
                for method, prediction in forecasts.items():
                    yield (window, species, y+1, method, actual, prediction, abs(actual-prediction))


def main():
    rows = list(experiment(read_data(), series('winter.csv','snow_mm'), series('harvest.csv','total')))
    with (ROOT/'reports/driver_predictions.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['window','species','year','method','published','forecast','absolute_error'])
        writer.writerows(rows)
    for window in ('paired', 'snow_only'):
        for species in SPECIES:
            groups = {}
            for w, s, year, method, actual, prediction, error in rows:
                if (w,s) == (window,species):
                    groups.setdefault(method, []).append(error)
            print(window,species,{k:round(mean(v),2) for k,v in groups.items()})


if __name__ == '__main__':
    main()
