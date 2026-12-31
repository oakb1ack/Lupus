"""Rebuild the fitted model, scenario tables and optional graphical outputs."""
import argparse
import base64
import hashlib
import json
import platform

from src import scenario_harvest, scenario_sensitivity, scenario_summary, scenario_wolves, validate
from src.model import HALF_SATURATION_ELK, WOLVES_PER_ELK_KILLED
from src.scenarios import START_YEAR, YEARS, read_params
from src.validate import PARAMETERS, ROOT, read_data


def graphics():
    import matplotlib
    from src import (cover, plot_counts, plot_fit_surface, plot_forecasts,
                     plot_scenarios, plot_sensitivity)
    from src.figures import write

    assets = ROOT/'assets'
    vectors = ROOT/'build/figures'
    assets.mkdir(exist_ok=True)
    vectors.mkdir(parents=True, exist_ok=True)
    with matplotlib.rc_context({'svg.hashsalt': 'Lupus'}):
        for module in (plot_counts, plot_fit_surface, plot_forecasts,
                       plot_scenarios, plot_sensitivity, cover):
            figure = module.build()
            path = assets/'lupus.png' if module is cover else module.FIGURE
            write(figure, path)
            figure.savefig(vectors/f'{path.stem}.svg', metadata={'Date': None})
            if module is cover:
                figure.savefig(assets/'social.png', dpi=100, metadata={'Software': None})
    return matplotlib.__version__


def manifest():
    data = read_data()
    return dict(python=platform.python_version(),
                input_sha256=hashlib.sha256((ROOT/'data/northern_range.csv').read_bytes()).hexdigest(),
                fit_years=[min(data), validate.CUTOFF], initial_year=START_YEAR,
                initial_elk_wolves=data[START_YEAR], years=YEARS,
                parameters=dict(zip((p[0] for p in PARAMETERS), read_params(), strict=True)),
                half_saturation=HALF_SATURATION_ELK, conversion=WOLVES_PER_ELK_KILLED,
                starting_wolves=scenario_wolves.WOLF_LEVELS, removal_rates=scenario_harvest.REMOVAL_RATES,
                relative_change=scenario_sensitivity.CHANGE, wider=scenario_sensitivity.WIDER)


def explorer():
    """Embed the simulation results and the figure font so the viewer works offline."""
    template = (ROOT/'src/explorer.html').read_text(encoding='utf-8')
    data = json.dumps(scenario_summary.read_runs(), allow_nan=False)
    for weight in ('Regular', 'Bold'):
        font = (ROOT/f'assets/fonts/LibreFranklin-{weight}.ttf').read_bytes()
        template = template.replace(f'FONT_{weight.upper()}', base64.b64encode(font).decode())
    return template.replace('RUN_DATA', data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figures', action='store_true', help='also write PNG and SVG (needs Matplotlib)')
    args = parser.parse_args()
    (ROOT/'reports').mkdir(exist_ok=True)
    for module in (validate, scenario_wolves, scenario_harvest, scenario_summary, scenario_sensitivity):
        module.main()
    settings = manifest()
    if args.figures:
        settings['matplotlib'] = graphics()
    output = ROOT/'build/run.json'
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(settings, indent=2)+'\n', encoding='utf-8')
    (ROOT/'build/lupus.html').write_text(explorer(), encoding='utf-8')
    print('Wrote reports/scenario_summary.csv and build/run.json')
    print('Open build/lupus.html to compare scenarios.')


if __name__ == '__main__':
    main()
