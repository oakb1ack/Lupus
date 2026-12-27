"""Synthetic parameter recovery checks. No Yellowstone observations are read."""
import csv
from math import exp
from pathlib import Path
from random import Random
from statistics import mean

from src.model import advance, fit

TRUTH = (.2, 10000, 20, .2)
TRAIN_YEARS = 20
TEST_YEARS = 5


def simulate(initial, params, years, process_sd=0., observation_sd=0., seed=42):
    """Independent lognormal shocks with mean multiplier one."""
    process, observation = Random(seed), Random(seed+1)

    def perturb(state, rng, sd):
        return tuple(v * exp(rng.gauss(0, sd) - sd**2/2) for v in state)

    latent = [initial]
    for _ in range(years):
        latent.append(perturb(advance(latent[-1], params), process, process_sd))
    measured = [perturb(state, observation, observation_sd) for state in latent]
    return latent, measured


def future_mae(initial, params, targets):
    errors = []
    state = initial
    for target in targets:
        state = advance(state, params)
        errors.append([abs(x-y) for x,y in zip(target, state)])
    return tuple(mean(col) for col in zip(*errors))


def experiment(seed=42):
    for label, process_sd, observation_sd in (
        ('clean', 0, 0), ('process', .05, 0), ('observation', 0, .05), ('both', .05, .05)
    ):
        latent, measured = simulate((9000, 40), TRUTH, TRAIN_YEARS + TEST_YEARS,
                                    process_sd, observation_sd, seed)
        inferred = fit(measured[:TRAIN_YEARS+1])
        # Give both forecasts the same observed starting point. Score latent abundance.
        initial = measured[TRAIN_YEARS]
        targets = latent[TRAIN_YEARS+1:]
        for name, params in [('generating', TRUTH), ('fitted', inferred)]:
            errors = future_mae(initial, params, targets)
            yield [label, name, *(round(x, 6) for x in (*params, *errors))]


if __name__ == '__main__':
    path = Path(__file__).resolve().parents[1]/'reports'/'synthetic_recovery.csv'
    results = list(experiment())
    with path.open('w', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(['synthetic_case','parameters','growth','capacity','kills','loss',
                         'five_year_elk_mae','five_year_wolf_mae'])
        writer.writerows(results)
