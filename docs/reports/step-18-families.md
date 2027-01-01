# Step 18: spending inequality

**Finding: still 19 of 20 real checks. Spending inequality can be pushed into the official range, but only by breaking the income check, so nothing from this step is switched on and the live site is unchanged.**

## What was wrong in Eco

1. Personal loans are far too large: about 3.4 years of average household spending. In India the average new loan other than a home loan is about Rs 1.4 lakh, and most new unsecured loans go to people who already have three or more ([CRIF, May 2026](https://www.crifscore.com/media/6802/how-india-lends-report-may-2026.pdf); [RBI Financial Stability Report, December 2026](https://www.business-standard.com/finance/news/rbi-financial-stability-report-unsecured-consumption-loans-multiple-borrowings-household-debt-126123100630_1.html)).
2. Families never give each other money. In villages 20% to 25% of households give or receive caste transfers in a year ([Munshi and Rosenzweig](https://economics.yale.edu/sites/default/files/munshi_rosenzweig_july_2014.pdf)), and money sent home adds to that ([India Forum](https://www.theindiaforum.in/economy/what-size-indias-domestic-remittance-flows)).

`eco/kin.py` adds both, off by default.

## What happened (4 worlds each, seeds 0 to 3)

| Change | Spending inequality (23.7 to 31.4) | Income inequality with family money counted (39.5 to 52.8) |
|---|---|---|
| None | 36.1 | 40.1 |
| 14 small loans instead of one large one | 34.4 | 40.1 |
| The same, family money, and a stronger saving tilt (0.7) | **31.2** | **37.7, too low** |
| The same, with wider pay | 32.5, too high | 39.3, too low; public building also slips out |

The third row looked like a full score. It is not one. The income survey counts remittances as income, and measured that way Eco's incomes become too equal. Eco's own income check leaves family money out, so it did not notice.

That survey also finds fewer families living partly on remittances (about 2.1%, with 0.9% of income, in 2021) than the 14% used here, so the family money in this trial was probably too large. Adding caste transfers and remittances together was my assumption.

## Small loans alone, 48 fresh worlds (seeds 6000 to 6047)

| | Live version | Small loans |
|---|---|---|
| Real checks in range | 19 of 20 | 19 of 20 |
| Tuned figures in range | 13 of 14 | 11 of 14 |
| Spending inequality | 36.0 | 34.3 |
| Unemployment, % (4.7 to 5.5) | 4.85 | 4.62 |
| Growth after a 1-point rate rise (-0.40 to -0.35) | -0.40 | -0.44 |
| Output per rupee of public building (at least 1.63) | 1.66 | 1.64 |

Loans are more realistic but the total is not better. Using them would mean tuning unemployment and the rate effect again.

## A last try: family money at the survey's own size

PRICE finds 2.1% of families living partly on remittances, 0.9% of all income. With that, 14 small loans, and richer homes saving more (4 worlds each):

| Saving tilt | Richest fifth saves (36.6% to 47%) | Middle 60% save (17.6%) | Spending inequality | Income inequality, family money counted | Output per rupee of public building (at least 1.63) |
|---|---|---|---|---|---|
| 0.5 | 37.4% | 15.5% | 34.0 | 39.7 | 1.64 |
| 0.9 | 39.9% | 12.4% | 32.8 | 39.8 | 1.63, just out |
| 1.3 | 41.8% | 10.3% | 32.2 | 39.9 | 1.60, out |

Income now holds, but spending inequality never gets to 31.4, and public building and the middle's saving get worse.

## Why it stops there

Take the PRICE survey's 2022-23 incomes (inequality 41.0) and savings (middle 60%: 17.6%, richest fifth: 36.6%), and let everyone with the same income spend exactly the same. Spending inequality is then already about 32.4, above the official limit, and real differences between families only add to it. Only if the richest fifth saves much more, such as the 47% of 2016, does room appear. This is an estimate: it assumes incomes follow a lognormal curve.

So the two surveys do not fit together for the same year. A model that matches the published incomes and savings should be expected to miss the official spending figure. I see no further mechanism worth trying against it.

## Two surveys disagree

| All India unless stated | Income inequality | Spending inequality |
|---|---|---|
| [Official spending survey](https://www.mospi.gov.in/sites/default/files/press_release/HCES_Press_Note_2023-24_27122024_rev.pdf), rural 2023-24 to urban 2022-23 | not measured | 23.7 to 31.4 |
| [PRICE survey](https://price360.in/uploads/publications/pdf/sa_lx_46_151125_rajesh%20shukla_7780.pdf), 2013-14, 2015-16, 2020-21, 2022-23 | 39.9, 39.5, 52.8, 41.0 | 32.5, 32.7, 46.2, 35.7 |
| Eco, live version | 40.1 | 36.0 |

Eco's income check already uses the PRICE survey. Against that survey's own spending figures Eco fits well. I found this only after seeing the miss, so changing the target now would be choosing the source that suits Eco. The official range stays, and it still counts as a miss. The PRICE paper does not say whether its spending figure is per person or per household.

## Correction

Step 17 compared the middle fifth's saving with 17.6%. That published figure is for the middle 60%. In the live version the middle 60% save about 15.7%.

## The official figure for the whole country

The official survey gives no figure for all India, so the range runs from rural to urban. Joining its rural and urban spending tables (with 31% to 35% of people in cities, my assumption) gives 31.6 to 32.0 for 2022-23 and 29.0 to 29.3 for 2023-24. The same tables reproduce its rural and urban figures. Eco's 36.0 would miss that too, so the target is unchanged.
