# Step 9: firms react to interest rates

**Finding: with firms reacting, a rate rise costs about twice as many jobs, and most of the harm reaches households through jobs and spending, not through higher EMIs.**

## What changed

Firms now own machines and buildings, which wear out at 8% a year. They order replacements from other firms, 30% of it on loans. When loans cost more they want less capital, so they order less.

## What I found

Raising the repo rate from 5.5% to 7.5%, average over year 2, 24 paired runs:

| Only this route is open | Households missing an EMI |
| --- | --- |
| All routes | +8.4% (±0.7) |
| New household loans get smaller | +7.1% (±0.7) |
| Firms invest less | +3.1% (±0.4) |
| EMIs rise on old floating loans | +1.2% (±0.4) |
| Savers and lenders earn more interest | -2.9% (±0.4) |

No bank failed.

## Is it correct?

| Check | Result |
| --- | --- |
| Money adds up every month | Pass |
| A rate cut does the opposite of a rate rise | Pass |
| With every route closed, a rate rise changes nothing | Pass |
| The calm world matches published unemployment, debt and bad loans | Pass: 5.0%, 44.3% and 1.83%, against 4.7%, 45.5% and 1.8% |
| Growth reacts like a [published estimate for India](https://econpapers.repec.org/paper/pramprapa/70631.htm) | Close: 0.34 points lower, published 0.40 |
| Inflation reacts like the same estimate | **Fail: 0.05 points lower, published 0.25** |

The growth figure was not tuned to match. Farming is not separate in Eco, and the published figure excludes it, so the match is approximate.

## Problems found on the way

- My first version of investment made firm debt grow without limit, because firms short of cash never repaid. They now repay from whatever cash they hold.
- The calm world then swung between boom and slump every eight years or so. Firms were chasing short-term sales and the calibration was over-correcting. Firms now plan on three-year average sales, and calibration nudges shrink over time.
- Both fixes changed the calm world, so the step 6 numbers should no longer be used.
