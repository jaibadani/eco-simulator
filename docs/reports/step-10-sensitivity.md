# Step 10: which guesses change the answer?

**Finding: a rate rise led to more missed EMIs in all 670 test worlds, so no single guess reverses the result. The size is much less certain: raising the repo rate from 5.5% to 9.5% adds anywhere from 12% to 31% more households missing an EMI, depending on the guess.**

## What I did

I took 33 guessed parameters and ran each one low and high, 10 paired runs each, with 40,000 citizens. Only one guess moves at a time, so combinations are not tested.

![The guesses that matter most](../../results/sensitivity.png)

| Guess | Low | High |
| --- | --- | --- |
| How strongly firms react to loan cost | +13.6% | +31.3% |
| Savings borrowers keep | +23.7% | +12.1% |
| How hard government leans against slumps | +22.6% | +11.5% |
| How slowly firms change investment | +24.8% | +16.0% |

These are the numbers to replace with real data first. With current settings the answer is +18.4%.

## Inflation: improved, by tuning

Step 9 found that inflation barely reacted. Wages were too slow to respond to unemployment, so I raised that dial (`wage_slope`, 0.5 to 1.5) until inflation moved closer to the published figure.

| One-quarter, one-point rate rise | Eco | [Published estimate](https://econpapers.repec.org/paper/pramprapa/70631.htm) |
| --- | --- | --- |
| Growth, second quarter | -0.33 points | -0.40 |
| Inflation, fifth quarter | -0.13 points | -0.25 |

The timing matches and the size is about half. **Because I tuned to this figure, it no longer counts as an independent check on inflation.** Growth moves with the same dial, so its match is weaker evidence than before too.

## Can a bank be broken?

| Test | Banks that fail |
| --- | --- |
| Repo rate at 25% for three years | None. Weakest bank still has 13.6% capital |
| One bank loses 1.5 times its capital, interbank loans at the default 20% of capital | Only that bank. Its lenders lose at most 2% of their capital |
| Same, interbank loans at 6 times capital | Only that bank. Lenders lose up to 72% |
| Same, interbank loans at 10 times capital | All 20 |

A chain of failures needs bank-to-bank lending about 50 times my guess. No failure at a 25% repo rate is not proof that real banks are safe: losses here come only from household and firm loans, restructured gently, with no falling house prices and no panicking depositors.

## Is it correct?

| Check | Result |
| --- | --- |
| All 8 automatic tests | Pass |
| Calm world: unemployment 5.1%, debt 44.6%, bad loans 1.79% | Close to published 4.7%, 45.5%, 1.8% |
| Growth response | Close |
| Inflation response | **Half the published size** |

## Problems found on the way

- Faster wages pushed calm unemployment to 5.5% and a test failed. I added a calibration dial for the normal level of spare capacity, and it passes again.
- My first bank test was wrong. In some runs the loss was too small to fail the bank, so "nothing spread" proved nothing. The fixed test always fails the bank and records how close its lenders came.
