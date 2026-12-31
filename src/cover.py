"""Draw the repository cover directly from scenario A's annual output.

The layout follows the Unigrid used for national park brochures: a black title band above
artwork that runs to the edges. The three ridges are the simulated elk paths, drawn from zero.
"""
from src.figures import INK, use_font
from src.plot_scenarios import paths

SKY = '#dbe6e6'
# Back to front: starting wolves and fill.
RIDGES = [('0', '#d9a55b'), ('30', '#8d9c5c'), ('60', '#22362e')]
BAND = .235  # share of the height
TOP = 4750  # elk at the bottom edge of the band


def build():
    from matplotlib.figure import Figure
    from matplotlib.patches import Rectangle

    use_font()
    fig = Figure(figsize=(12.8, 6.4), dpi=200, facecolor=SKY)
    fig.add_artist(Rectangle((0, 1-BAND), 1, BAND, transform=fig.transFigure, color='black', lw=0))

    def label(x, y, s, size, color=INK, **kwargs):
        fig.text(x, y, s, fontsize=size, color=color, **kwargs)

    label(.036, 1-BAND/2-.008, 'Lupus', 66, 'white', weight='bold', va='center_baseline')
    top = 1-.062
    label(.52, top, 'Wolf–elk population\ndynamics in Python', 14, 'white', weight='bold',
          va='top', linespacing=1.3)
    label(.76, top, 'Northern Range\nYellowstone', 14, 'white', va='top', linespacing=1.3)
    label(.04, .69, 'How does the starting number of wolves\nchange the elk over 20 simulated years?',
          17, weight='bold', va='top', linespacing=1.3)

    ax = fig.add_axes([0, 0, 1, 1-BAND], facecolor='none')
    ax.set(xlim=(0, 20), ylim=(0, TOP))
    ax.axis('off')
    runs = paths('starting_wolves')
    for level, fill in RIDGES:
        run = runs[level]
        ax.plot(run['year'], run['elk'], color=fill, lw=1)
        ax.fill_between(run['year'], run['elk'], color=fill, lw=0)
        wolves = {'0': 'no wolves'}.get(level, f'{level} wolves')
        # Each label stands on its own ridge at the right edge.
        ax.annotate(f'{run["elk"][-1]:,.0f} elk', (19.28, run['elk'][-1]), (0, 25),
                    textcoords='offset points', ha='right', fontsize=20, weight='bold', color=INK)
        ax.annotate(f'starting with {wolves}', (19.28, run['elk'][-1]), (0, 9),
                    textcoords='offset points', ha='right', fontsize=12.5, color=INK)
    ax.annotate('1,727 elk at the start', (.8, 1727), (0, 34), textcoords='offset points',
                fontsize=12.5, color=INK)
    for year in range(5, 20, 5):
        ax.text(year, 120, f'Year {year}', color='white', ha='center', fontsize=12.5)
    return fig
