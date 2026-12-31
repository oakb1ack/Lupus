# Wolf–elk equations

[Implementation](../src/model.py) · [Worked example](METHODS.md#worked-example) · [Evidence for parameter choices](METHODS.md#comparison-with-published-estimates)

## State and rates

The deterministic, continuous-time model tracks elk $E$ and wolves $W$ in animals. Time $t$ is in years. Each population occupies one well-mixed region. There are no individual agents, spatial boundaries, age classes or migration.

$$
q(E)=\frac{m E}{E+H}
$$

$$
\frac{dE}{dt}=rE(1-E/K)-q(E)W-hE,\qquad
\frac{dW}{dt}=W(cq(E)-d).
$$

The per-wolf kill rate $q$ saturates as prey become plentiful (Holling type II). Logistic growth limits elk abundance. Kills feed wolf growth immediately. Wolf loss combines all departures. Added removal acts on elk alone.

## Scenario inputs

[Saved coefficients](../reports/fitted_parameters.csv) have six significant digits. Brackets give **search bounds**, not plausible ecological limits. The solver allows finite nonnegative rates and populations, with strictly positive capacity and fixed constants.

| Symbol | Python name and meaning | Units | Scenario baseline | Basis |
|---|---|---|---:|---|
| $r$ | `growth`, low-density elk growth | 1/year | 0.0528516 | Fit [0, 0.4] |
| $K$ | `capacity`, carrying capacity | elk | 10,311.5 | Fit [5,000, 30,000] |
| $m$ | `kills`, limiting kill rate | elk/wolf/year | 24.7715 | Fit [0, 40] |
| $d$ | `loss`, wolf loss | 1/year | 0.238574 | Fit [0, 0.6] |
| $H$ | `half_saturation`, prey at half maximum | elk | 5,000 | Fixed assumption |
| $c$ | `conversion`, wolf gain per kill | wolves/elk | 0.02 | Fixed assumption |
| $h$ | `elk_removal`, extra removal | 1/year | 0 | Hypothetical 0.02 or 0.04 |
| $N$ | `steps`, updates per year | 1/year | 52 | Positive integer |

## Time stepping

With $\Delta t=1/N$ years, freeze both per-capita rates at the start of step $i$.

$$
E_{i+1}=E_i\exp\left[\Delta t\left(r(1-E_i/K)-\frac{mW_i}{E_i+H}-h\right)\right]
$$

$$
W_{i+1}=W_i\exp\left[\Delta t(cq(E_i)-d)\right]
$$

This first-order exponential update avoids division by elk abundance. Zero stays zero. Positive states stay positive in exact arithmetic, though extreme rates risk floating-point overflow or underflow. Positivity alone does not guarantee accuracy. Check step refinement before extending a run.

## Calibration and initialization

[Calibration](METHODS.md#historical-test) minimizes the sum of squared log ratios of predicted to published counts, using each annual pair from 1995–2013 to predict the next. A bounded coordinate search tries three starts and halves its step sizes. The search gives no global guarantee.

Recursive evaluation starts at 2,179 elk and 42 wolves in 2014. [Scenarios](SCENARIOS.md) start at the 2022 indices of 1,727 elk and 60 wolves. Only [synthetic recovery](METHODS.md#synthetic-parameter-recovery) injects random shocks.
