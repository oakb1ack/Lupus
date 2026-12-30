"""Plot the saved scenario runs and their sensitivity ranges. Needs matplotlib; see requirements-plots.txt."""
import csv

from src.figures import BLUE, INK, LINE, MUTED, ORANGE, blank, style_panel, write
from src.scenario_sensitivity import REPORT as SENSITIVITY
from src.validate import ROOT, SPECIES

FIGURE = ROOT/'reports/scenarios.png'
GREEN, PURPLE = '#00795c', '#8a4fbf'
BASELINE = dict(label='Baseline (60 wolves)', color=INK, linestyle='-.')
# Each scenario: file, level column, panel title and the look of each level.
# Every line is broken, because solid lines with circles mean published counts.
SCENARIOS = {
    'starting_wolves': (ROOT/'reports/scenario_wolves.csv', 'fewer wolves', {
        '60': BASELINE,
        '30': dict(label='Start with 30 wolves', color=BLUE, linestyle='--', marker='s'),
        '0': dict(label='Start with no wolves', color=ORANGE, linestyle=':', marker='^')}),
    'removal_rate': (ROOT/'reports/scenario_harvest.csv', 'added removal', {
        '0': BASELINE,
        '0.02': dict(label='Removal rate 0.02', color=GREEN, linestyle='--', marker='D'),
        '0.04': dict(label='Removal rate 0.04', color=PURPLE, linestyle=':', marker='v')}),
}
# Test name in the sensitivity file: label, color, line style, height above the row's center.
RANGES = {'one_at_a_time': ('One input changed by 20%', INK, '-', .24),
          'wider': ('Wider sets of values', MUTED, '--', -.24)}


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def paths(scenario):
    """Return {level: {'year': [...], 'elk': [...], 'wolves': [...]}} from the committed run."""
    file, _, styles = SCENARIOS[scenario]
    rows = read(file)
    return {level: {name: [float(r[name]) for r in rows if r[scenario] == level]
                    for name in ('year', *SPECIES)} for level in styles}


def effects():
    """Return (label, fitted, {test: (lowest, highest)}) for each level, in percent of baseline elk."""
    rows, found = read(SENSITIVITY), []
    for scenario, (_, _, styles) in SCENARIOS.items():
        for level, style in list(styles.items())[1:]:
            values = {}
            for r in rows:
                if (r['scenario'], r['level']) == (scenario, level):
                    values.setdefault(r['test'], []).append(float(r['percent_difference']))
            found.append((style['label'], values['fitted'][0],
                          {test: (min(values[test]), max(values[test])) for test in RANGES}))
    return found


def draw_paths(axes, letters, scenario):
    """Draw elk above wolves for one scenario."""
    _, title, styles = SCENARIOS[scenario]
    for ax, letter, species in zip(axes, letters, SPECIES):
        style_panel(ax, letter, f'{species.capitalize()}, {title}')
        for level, path in paths(scenario).items():
            ax.plot(path['year'], path[species], markevery=5, clip_on=False,
                    **LINE, **styles[level])
        ax.set_ylabel(f'Number of {species}', color=MUTED)
        ax.set_xlabel('Simulated year', color=MUTED)
        ax.set_xticks(range(0, 21, 5))
        ax.set_xlim(0, 20)
        ax.yaxis.set_major_formatter('{x:,.0f}')


def draw_effects(ax, letter):
    """Draw the difference in final elk for each level, with one range per sensitivity test."""
    found = effects()
    style_panel(ax, letter, 'Elk in year 20 compared with the baseline', grid='x')
    rows = range(len(found)-1, -1, -1)
    ax.axvline(0, color=MUTED, linewidth=1, label='_zero')
    for test, (label, color, linestyle, shift) in RANGES.items():
        low, high = zip(*(ranges[test] for _, _, ranges in found))
        heights = [y+shift for y in rows]
        ax.hlines(heights, low, high, color=color, linestyle=linestyle, linewidth=2, label=label)
        for ends in (low, high):  # Caps keep the narrow ranges visible.
            ax.vlines(ends, [y-.1 for y in heights], [y+.1 for y in heights], color=color, linewidth=2)
    ax.plot([fitted for _, fitted, _ in found], rows, color=INK, linestyle='None', marker='D',
            markersize=5, label='Result with fitted values')
    ax.set_yticks(rows, [label for label, _, _ in found])
    ax.set_ylim(-.5, len(found)-.5)
    ax.set_ylabel('Scenario', color=MUTED)
    ax.set_xlabel('Difference from the baseline (%)', color=MUTED)
    ax.xaxis.set_major_formatter(lambda x, _: f'{x:+.0f}%' if x else '0%')
    ax.legend(loc='lower right', frameon=False, labelcolor=INK, handlelength=3, fontsize=9)


def draw():
    figure = blank(8.5)
    # Separate parts keep the long labels in panel E from narrowing the panels above.
    upper, lower = figure.subfigures(2, 1, height_ratios=(2.3, 1))
    # The same scale on both sides lets the two scenarios be compared directly.
    elk, wolves = upper.subplots(2, 2, sharey='row', height_ratios=(1.25, 1))
    for column, letters, scenario in zip(zip(elk, wolves), ('AC', 'BD'), SCENARIOS):
        draw_paths(column, letters, scenario)
        column[0].legend(loc='upper left', frameon=False, labelcolor=INK, handlelength=3, fontsize=9)
    elk[0].set_ylim(0, 5500)  # Leaves room for the legends.
    wolves[0].set_ylim(0, 65)
    draw_effects(lower.subplots(), 'E')
    return figure


def build():
    """Return the figure from the committed runs, for src.lint_figures."""
    return draw()


def save(path):
    write(draw(), path)


if __name__ == '__main__':
    save(FIGURE)
