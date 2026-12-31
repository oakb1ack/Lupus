"""Absolute change in the year-20 elk contrast between paired input perturbations."""
import csv

from src.figures import INK, MUTED, blank, style_panel, write
from src.plot_scenarios import SCENARIOS as STYLES
from src.scenario_sensitivity import RANKING, SCENARIOS
from src.validate import ROOT

FIGURE = ROOT/'reports/sensitivity.png'
LABELS = {'loss': 'Wolf loss', 'kills': 'Maximum kills', 'half_saturation': 'Half-saturation',
          'conversion': 'Conversion', 'growth': 'Elk growth', 'capacity': 'Capacity'}


def spreads():
    with RANKING.open(newline='') as stream:
        values = {(row['input'], row['scenario'], row['level']): float(row['spread'])
                  for row in csv.DictReader(stream)}
    return [[values[name, scenario, str(level)] for scenario, level in SCENARIOS]
            for name in LABELS]


def build():
    figure = blank(3.5)
    axes = figure.subplots(1, 4, sharey=True)
    names = ['30 wolves', 'No wolves', 'Removal 0.02', 'Removal 0.04']
    rows = range(len(LABELS))
    columns = dict(zip(SCENARIOS, zip(*spreads()), strict=True))
    for ax, letter, name, ((scenario, level), values) in zip(axes, 'ABCD', names, columns.items(),
                                                             strict=True):
        style_panel(ax, letter, name, grid='x', rule=22)
        ax.grid(False)
        ax.barh(rows, values, .62, color=STYLES[scenario][2][str(level)]['color'])
        # The removal effects are over 100 times smaller, so each pair has its own scale.
        full = max(max(v) for (other, _), v in columns.items() if other == scenario)
        ax.set_xlim(0, full*1.42)
        for y, value in zip(rows, values):
            ax.text(value+full*.05, y, f'{value:.0f}' if full > 10 else f'{value:.1f}',
                    va='center', color=INK, fontsize=9.5)
        ax.set_xticks([])
        ax.spines['bottom'].set_visible(False)
        ax.axvline(0, color=INK, linewidth=1)
        ax.set_xlabel('Percentage points', color=MUTED, fontsize=9)
    axes[0].set_yticks(rows, list(LABELS.values()))
    axes[0].tick_params(axis='y', labelcolor=INK, labelsize=9.5)
    axes[0].set_ylabel('Input changed by ±20%', color=MUTED, fontsize=9)
    axes[0].invert_yaxis()
    return figure


if __name__ == '__main__':
    write(build(), FIGURE)
