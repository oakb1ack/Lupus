<!-- writing: allow long-page -->
# Plan: test a lower elk number for the wolf kill rate

**Status:** approved on 30 December 2026 by oakb1ack and rom375 in [PR #110](https://github.com/oakb1ack/Lupus/pull/110), for [issue #108](https://github.com/oakb1ack/Lupus/issues/108). No values had been fitted before then. Any later change needs a dated note saying why.

## Why

The model assumes each wolf's kills reach half their maximum at 5,000 elk. We found no source for that number. It makes kill rates drop further than [published ones](METHODS.md#comparison-with-published-estimates) when elk are scarce. That may be why wolves nearly disappear in our baseline.

**Question:** does a lower number match published kill rates better, while fitting the counts about as well?

## Values to test

We test 500, 1,000, 2,000 and 3,000 elk against the current 5,000. A rough calculation from the highest and lowest published kill rates points to about 1,200 to 2,500. These values cover that range and go beyond it on both sides.

## Steps

1. For each value, refit growth, capacity, maximum kills and wolf loss to the 1995–2014 counts. Keep 0.02 wolves gained per elk killed.
2. Use the same fitting method for all five values, including 5,000. Add the current fitted values as an extra starting guess.
3. Calculate the kill rates in the table below for each value.

| Elk count used | Published, elk per wolf per year | Current model | Gap |
|---|---|---|---|
| 13,852 (average, 1995–2000) | 21.9 | 18.2 | 17% |
| 8,439 (average, 2001–2004) | 13.4 | 15.6 | 16% |
| 2,179 (2014) | About 12 | 7.5 | 37% |

The average gap is now 23%. The last row uses the 2014 count because it is the lowest one in the training years. The source for "about 12" gives no exact years.

## How we decide

A new value passes only if all four are true:

1. Its training error is no more than 1% above the error for 5,000.
2. Its average kill rate gap is below the gap for 5,000 after refitting.
3. None of the four fitted values is at a search limit.
4. Fitted wolf loss is between 9% and 43% a year, the range in park reports.

If several pass, choose the one with the smallest average gap. If none pass, keep 5,000. We then both agree on the decision in PR review.

## What we report but do not use to decide

- **Forecast errors for 2015–2023.** We have already looked at those years, so using them would be tuning to the test.
- **Wolves and elk after 20 years in the baseline.** We already know we dislike the current result. Choosing a value because it fixes that would not be a fair test.

Report all five values, including any that fail.

## Limits

- The published kill rates are why we are running this test. A better match is expected, and does not prove the new value is right.
- The rates are based on winter kills, so they are rough.
- Wolves also eat bison, which the model leaves out.

## If the value changes

Add a dated note to the [scenario plan](SCENARIOS.md). Rerun the forecasts, scenarios and sensitivity tests. Keep the current results in the report for comparison, and say that the value was changed after we saw them.
