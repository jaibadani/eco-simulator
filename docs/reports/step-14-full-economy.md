# Step 14: the full economy

**Finding: all the new parts run together and the money adds up, so more than 120 things can now be changed, alone or together. Most effects point the way you would expect. The economy still does not look like India in what it spends its money on.**

![What each change does](../../results/full_levers.png)

## What was added

| Part | What is new | Report |
| --- | --- | --- |
| People | Ages, births, deaths, retirement, training, migration, pensions, minimum wage | [households](../features/households.md) |
| Firms | Eight sectors that buy from each other, bankruptcies and new firms | [firms](../features/firms.md) |
| Banks and homes | Capital rules, bank runs, lending between banks, home prices, shares, UPI fees and outages | [finance](../features/finance.md) |
| Government and RBI | Tax slabs, GST by item, welfare, public works, debt limits, an RBI that sets its own rate | [policy](../features/policy.md) |
| Outside world | Exports, imports, rupee, oil, monsoon, foreign money, pandemic and lockdown | [external](../features/external.md) |
| Checks | 25 comparisons with published figures | [validation](../features/validation.md) |

## What stands out

- **A bank failure costs output more than a big rate rise.** One failed bank lowers output by 4.2% (±0.9) in the second year. A repo rate of 9.5% lowers it by 2.2% (±0.2).
- **Tariffs hurt borrowers most.** A 25-point tariff on our exports adds 17.4% (±0.8) more households missing an EMI.
- **Supply problems raise prices and cost jobs at once.** With 20% less farm output, output falls 7.5% and prices rise 10.8%.
- **Small effects need many worlds.** Raising the repo rate to 6% changes output by -0.15% (±0.16), which could be chance.

## Is it correct?

| Check | Result |
| --- | --- |
| Money adds up every month, for every lever at both ends and in 12 random mixes | Pass |
| A copy with no change stays identical | Pass |
| Checks against published figures that were not used for tuning | **4 of 17 in range**, one close |
| Growth after a one-point rate rise | -0.29 points (±0.10). Published: -0.35 to -0.40 |
| Inflation after the same rise | **-0.47 points (±0.21)**. Published: -0.15 to -0.25 |
| Household spending and investment, share of GDP | **88% and 6%**. Published: 57% and 32% |

## Does the size of the world matter?

Not much. This is the repo rate at 9.5%, in the second year, with every feature on.

| Citizens | Pairs of worlds | Output | Unemployment, points | Households missing an EMI |
| --- | --- | --- | --- | --- |
| 100,000 | 24 | -2.3% (single worlds: -3.3 to -0.6) | +1.8 (1.3 to 2.2) | +9.2% (6.4 to 11.0) |
| 1 million | 1 | -3.1% | +2.1 | +10.9% |
| 10 million | 1 | -1.6% | +1.6 | +9.8% |

Both large worlds fall inside the spread of the small ones. At 10 million, about 10,700 more households miss an EMI in a typical month. That run took about 65 minutes and 3 GB for each process. It was done once, so it shows that the full size works and agrees, not that it is more exact.

## Problems found on the way

- **The old inflation claim was wrong.** Earlier reports said prices react half as much as published. That test put the rate back after three months, while the study lets it fade over about two years.
- **Unemployment drifted up after calibration.** The dials were set for a workforce that did not grow, and then people started to age. People now age during the last six years of calibration.
- **Extra public spending lowered output.** Firms had almost no spare capacity, so more demand only raised prices. Spare capacity was my guess of 25%. It is now 35%, because the RBI's survey puts factory use at about 74% on average. Spending 1% of GDP more now raises output by 0.8% (±0.3).
- **Dearer oil bankrupted energy firms.** They paid the whole oil bill but could pass on only part of it. Fuel tax cuts and state oil companies now carry the rest, as in India.
- **Food prices looked as if they fell in a food shock.** `price` covers firms' goods only. The results now use `cpi`.

## What to do next

The biggest gap is growth and investment: add rising productivity and more machines per firm, then calibrate again. Without that, saving and investment cannot match India.
