"""Multi-year model paths and their differences from a baseline. Not fitted or validated."""
from src.model import advance


def project(state, params, years, *, elk_removal=0):
    """Return years + 1 (elk, wolves) rows, starting with the given state.

    elk_removal is the constant rate described in advance, applied every year.
    """
    if type(years) is not int or years < 1:
        raise ValueError('years must be a positive integer')
    path = [tuple(state)]
    for _ in range(years):
        path.append(advance(path[-1], params, elk_removal=elk_removal))
    return path


def compare(scenario, baseline):
    """Return (elk, wolves) differences for each year, scenario minus baseline."""
    if len(scenario) != len(baseline):
        raise ValueError('Scenario and baseline must cover the same years')
    return [(elk - base_elk, wolves - base_wolves)
            for (elk, wolves), (base_elk, base_wolves) in zip(scenario, baseline)]
