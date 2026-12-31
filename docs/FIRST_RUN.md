# First simulation

What happens if you start with half as many wolves? You will compare two paths under the same fitted rates.

## Rebuild the results

From the [cloned repository](../README.md#quick-start), use Python 3.10 or newer. No downloads are needed after cloning.

```sh
python3 -m src.reproduce
```

The first lines report the fitted rates and errors against published counts. For elk, look for a one-year mean absolute error near 174 animals. The previous count misses by 87 on average. Keep this comparison in mind as you explore.

## Follow the paths

Open `build/lupus.html` in a browser. Leave **Start with 30 wolves** selected. Move the slider to year 0. The baseline and alternative both have 1,727 elk. The only difference is 30 fewer wolves.

Press **Play** or use the arrow keys on the slider. Elk initially decline on both paths. The alternative reaches its lowest annual value in year 7. The baseline keeps falling until year 11.

At year 20 the alternative has about 1,830 elk. The baseline has about 954. The displayed difference of 875.45 comes from subtracting before rounding. Subtracting the rounded whole animals gives a slightly different result.

## Check the interpretation

Select **Start with no wolves**. Wolves stay at zero because every growth term for wolves requires wolves already present. This boundary condition excludes recolonization.

Use **Export CSV** to inspect all 21 rows, including the initial state. Without a browser, find the same trajectories in [scenario_wolves.csv](../reports/scenario_wolves.csv). Compare the [sensitivity results](GALLERY.md) before interpreting the size of the gap.
