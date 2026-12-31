"""Plot the saved scenario runs and their sensitivity ranges. Needs matplotlib; see requirements-plots.txt."""
import csv

from src.figures import (DEEP, INK, LAKE, LINE, MUTED, OCHRE, RUST, blank, name_y, style_panel,
                         write)
from src.scenario_sensitivity import REPORT as SENSITIVITY
from src.validate import ROOT, SPECIES

FIGURE = ROOT/'reports/scenarios.png'
LONG, MEDIUM, SHORT = (0, (7, 1)), (0, (3.2, 1)), (0, (1, .8))  # dash, gap
BASELINE = dict(label='Baseline (60 wolves)', color=INK, linestyle=LONG, marker='D')
# Each scenario: file, level column, panel title and the look of each level.
# Every line is broken, because solid lines with circles mean published counts.
SCENARIOS = {
    'starting_wolves': (ROOT/'reports/scenario_wolves.csv', 'fewer wolves', {
        '60': BASELINE,
        '30': dict(label='Start with 30 wolves', color=OCHRE, linestyle=MEDIUM, marker='s'),
        '0': dict(label='Start with no wolves', color=RUST, linestyle=SHORT, marker='^')}),
    'removal_rate': (ROOT/'reports/scenario_harvest.csv', 'added removal', {
        '0': BASELINE,
        '0.02': dict(label='Removal rate 0.02', color=LAKE, linestyle=MEDIUM, marker='s'),
        '0.04': dict(label='Removal rate 0.04', color=DEEP, linestyle=SHORT, marker='^')}),
}
# Test name in the sensitivity file: label, color, height above the row's center.
RANGES = {'one_at_a_time': ('One input changed by 20%', '#8d8a82', .2),
          'wider': ('Wider sets of values', '#c9c5ba', -.2)}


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
            # Only the last year has a marker. It ties the line to its label.
            ax.plot(path['year'], path[species], markevery=[-1], clip_on=False,
                    **LINE, **styles[level])
        name_y(ax, f'Number of {species}')
        ax.set_xlabel('Simulated year', color=MUTED, fontsize=9)
        ax.set_xticks(range(0, 21, 5))
        ax.set_xlim(0, 20)
        ax.locator_params(axis='y', nbins=4)
        ax.yaxis.set_major_formatter('{x:,.0f}')


def label_lines(ax, scenario, places):
    """Write each line's name beside it: {level: (year, animals, horizontal alignment)}."""
    for level, (x, y, side) in places.items():
        style = SCENARIOS[scenario][2][level]
        ax.text(x, y, style['label'], color=style['color'], fontsize=9, fontweight='bold',
                ha=side, va='center')


def draw_effects(ax, letter):
    """Draw the difference in final elk for each level, with one range per sensitivity test."""
    found = effects()
    style_panel(ax, letter, 'Elk in year 20 compared with the baseline', grid='x', rule=22)
    rows = range(len(found)-1, -1, -1)
    ax.axvline(0, color=INK, linewidth=1, label='_zero')
    for test, (label, color, shift) in RANGES.items():
        low, high = zip(*(ranges[test] for _, _, ranges in found))
        ax.barh([y+shift for y in rows], [b-a for a, b in zip(low, high)], .3, left=low,
                color=color, label=label)
    ax.plot([fitted for _, fitted, _ in found], rows, color=INK, linestyle='None', marker='D',
            markersize=6, markeredgecolor='white', markeredgewidth=.8, label='Result with fitted values')
    ax.set_yticks(rows, [label for label, _, _ in found])
    ax.tick_params(axis='y', labelcolor=INK)
    ax.set_ylim(-.55, len(found)-.45)
    ax.set_xlim(-75, 555)
    ax.set_ylabel('Scenario', color=MUTED, fontsize=9)
    ax.set_xlabel('Difference from the baseline (%)', color=MUTED, fontsize=9)
    ax.xaxis.set_major_formatter(lambda x, _: f'{x:+.0f}%' if x else '0%')
    ax.legend(loc='lower right', facecolor='white', framealpha=1, edgecolor='none',
              labelcolor=INK, handlelength=1.6, fontsize=9)


def draw():
    figure = blank(8.6)
    # Separate parts keep the long labels in panel E from narrowing the panels above.
    upper, lower = figure.subfigures(2, 1, height_ratios=(2.35, 1))
    # The same scale on both sides lets the two scenarios be compared directly.
    elk, wolves = upper.subplots(2, 2, sharey='row', height_ratios=(1.35, 1))
    for column, letters, scenario in zip(zip(elk, wolves), ('AC', 'BD'), SCENARIOS):
        draw_paths(column, letters, scenario)
    elk[0].set_ylim(0, 4200)
    wolves[0].set_ylim(0, 65)
    label_lines(elk[0], 'starting_wolves', {'0': (12.4, 3150, 'right'), '30': (20, 2130, 'right'),
                                            '60': (20, 480, 'right')})
    # The line for no wolves lies on the axis, so it needs no second label.
    label_lines(wolves[0], 'starting_wolves', {'60': (4.7, 35.5, 'left'), '30': (.4, 7.5, 'left')})
    # These lines run too close together for labels beside them.
    elk[1].legend(loc='upper left', bbox_to_anchor=(0, .92), frameon=False, labelcolor=INK,
                  handlelength=3, fontsize=9, borderaxespad=.2)
    draw_effects(lower.subplots(), 'E')
    return figure


def build():
    """Return the figure from the committed runs, for src.lint_figures."""
    return draw()


def save(path):
    write(draw(), path)


if __name__ == '__main__':
    save(FIGURE)
