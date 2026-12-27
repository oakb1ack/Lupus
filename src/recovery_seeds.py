"""Repeat the synthetic recovery check across random seeds. No Yellowstone observations are read."""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import median, quantiles

from src.recovery import TRUTH, experiment

REPORT = Path(__file__).resolve().parents[1]/'reports'/'synthetic_recovery_seeds.csv'
# simulate uses both seed and seed+1, so a step of two keeps every stream separate.
SEEDS = range(42, 82, 2)
PARAMETERS = ('growth', 'capacity', 'kills', 'loss')
ERRORS = ('five_year_elk_mae', 'five_year_wolf_mae')
HEADER = ['synthetic_case', 'parameters', 'quantity', 'generating_value', 'seeds',
          'median', 'lower_quartile', 'upper_quartile', 'minimum', 'maximum']


def run_seed(seed):
    return list(experiment(seed))


def summarize(runs):
    """Summarize each fitted parameter and forecast error over runs, one run per seed."""
    truth = dict(zip(PARAMETERS, TRUTH))
    values = {}
    for run in runs:
        for case, source, *numbers in run:
            for quantity, value in zip(PARAMETERS + ERRORS, numbers, strict=True):
                # The generating parameters never vary, so only their forecast errors matter.
                if source == 'fitted' or quantity in ERRORS:
                    values.setdefault((case, source, quantity), []).append(value)
    rows = []
    for (case, source, quantity), sample in values.items():
        lower, _, upper = quantiles(sample, n=4, method='inclusive')
        spread = (median(sample), lower, upper, min(sample), max(sample))
        rows.append([case, source, quantity, truth.get(quantity, ''), len(sample),
                     *(round(x, 6) for x in spread)])
    return rows


def main():
    with ProcessPoolExecutor() as pool:
        rows = summarize(pool.map(run_seed, SEEDS))
    with REPORT.open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(HEADER)
        writer.writerows(rows)


if __name__ == '__main__':
    main()
