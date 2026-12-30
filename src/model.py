"""Wolf and elk dynamics and calibration, independent of data files and reports."""
from math import exp, isfinite, log

# Fixed assumptions, not fitted; see docs/METHODS.md.
HALF_SATURATION_ELK = 5000  # elk at which the kill rate is half its maximum
WOLVES_PER_ELK_KILLED = .02  # wolves gained per elk killed (one per 50 elk)

# Search limits for the fitted parameters, in the order fit returns them.
PARAMETER_BOUNDS = {'growth': (0, .4), 'capacity': (5000, 30000),
                    'kills': (0, 40), 'loss': (0, .6)}
BOUND_TOLERANCE = 1e-6  # fraction of a parameter's range that counts as at a limit


def advance(state, params, steps=52, *, elk_removal=0):
    """Advance (elk, wolves) one year using simultaneous per-capita updates.

    elk_removal is a hypothetical continuous rate per elk per year, not fitted.
    """
    if type(steps) is not int or steps < 1:
        raise ValueError('steps must be a positive integer')
    e, w = state
    growth, capacity, kills, loss = params
    if not all(isfinite(x) and x >= 0 for x in (e, w, growth, kills, loss, elk_removal)):
        raise ValueError('Populations and rates must be finite and nonnegative')
    if not isfinite(capacity) or capacity <= 0:
        raise ValueError('Carrying capacity must be finite and positive')
    for _ in range(steps):
        rate = kills / (e + HALF_SATURATION_ELK)
        e, w = (e * exp((growth * (1 - e/capacity) - w*rate - elk_removal)/steps),
                w * exp((WOLVES_PER_ELK_KILLED*rate*e - loss)/steps))
    return e, w


def at_bounds(params):
    """List (name, side, limit) for each fitted parameter at a search limit."""
    found = []
    for (name, (low, high)), value in zip(PARAMETER_BOUNDS.items(), params, strict=True):
        for side, limit in (('lower', low), ('upper', high)):
            if abs(value - limit) <= BOUND_TOLERANCE * (high - low):
                found.append((name, side, limit))
    return found


def training_error(params, training):
    """Return the sum of squared log errors over one-year steps, the quantity fit minimizes."""
    # Equal weight for proportional errors across species and years.
    return sum(log(a/b)**2 for x, y in zip(training, training[1:])
               for a, b in zip(advance(x, params), y))


def fit(training):
    if len(training) < 2 or any(
        len(pair) != 2 or any(x is None or not isfinite(x) or x <= 0 for x in pair)
        for pair in training
    ):
        raise ValueError('Log-error fitting requires at least two positive population pairs')

    def objective(p):
        return training_error(p, training)

    bounds = list(PARAMETER_BOUNDS.values())
    def search(start):
        p = start
        best = objective(p)
        for level in range(3, 13):
            for _ in range(100):
                previous = best
                for i, (low, high) in enumerate(bounds):
                    for sign in (-1, 1):
                        candidate = p.copy()
                        candidate[i] = min(high, max(low, p[i]+sign*(high-low)/2**level))
                        score = objective(candidate)
                        if score < best:
                            best, p = score, candidate
                if previous == best:
                    break
        return best, p

    return min(search(p) for p in ([.18,16000,24,.25], [.05,8000,10,.1],
                                   [.3,25000,35,.45]))[1]
