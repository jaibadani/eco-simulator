# Step 15: closer to India

**Finding: Eco now splits its spending much like India does, mostly because I gave it real growth and set several settings to published figures. On the 22 checks I did not tune to, it improved less: 10 are in range, against 8 for version 2, and the average miss halved from 29% to 14%.**

![What each change does](../../results/full_levers.png)

## Before and after

| Share of GDP | Published | Version 2 | Now |
| --- | --- | --- | --- |
| Household spending | 51.0% to 62.4% | 88.0% | 58.2% |
| Investment and new homes | 28.7% to 35.1% | 6.5% | 32.7% |
| Government spending | 9.6% to 11.8% | 7.9% | 11.1% |
| Household net financial saving | 5.8% to 7.0% | 0.5% | 5.9% |
| Bank deposits | 69.8% to 85.4% | 61.3% | 71.7% |

Late home loans rose from 0.1% to 2.0%, and 1.7% to 2.1% is published. All 39 checks, with version 2 beside them, are in the [validation report](../features/validation.md).

## What changed

- **Real growth.** Workers make 5.5% more each year, so machines, homes and roads must be added all the time.
- **Households build and save.** They put money into homes, tools, provident funds and insurance.
- **The state builds**, and taxes on goods are counted.
- **Some borrowers pay late although they have money.** Before, only an empty account made anyone late.
- **Banks share large loans.** One closing firm could sink a bank in a calm world: 1 failure in 24 worlds over five years, now 0.
- **Self-employed people were counted wrongly.** The old check counted empty places in the worker list, so it showed too few of them.

Details and sources: [growth report](../features/growth.md).

## How honest is "10 of 22"?

- The original list had 17 real tests. I used 8 of them to build this version, so they count no longer. Of the 9 left, 6 are in range, against 5 in version 2.
- I added 13 new tests from published studies. 4 of them are in range, against 3 in version 2.
- One pass is weaker than it looks. I typed in how much households hold in provident funds, insurance and small savings, and most of their net saving follows from that.
- The website uses another 24 worlds and gets 9 of 22, so one test is borderline.
- I looked at the tests while working, on other worlds, so they are not completely blind. The final numbers come from 48 worlds I had not used before.

## What is still wrong

- **Public building creates too little output in the first year:** Rs 0.49 per rupee, published 2.45. Builders must hire first, and firms' own orders are pushed back.
- **Cash support creates too much:** Rs 1.40 per rupee, published 0.98. That is why a basic income of Rs 500 lifts output by 7.9%. Do not trust the size of that effect.
- **Dearer oil moves prices too little:** +0.08 points for 10% dearer oil, published 0.30. A weaker rupee helps growth too little.
- **Bank loans are 77% of GDP**, published 64%. Eco's banks also stand for lenders that are not banks.
- **Too many households borrow:** 41%. The survey says 22% to 35%, but it is from 2018.
- Growth is lowest in quarter 5 after a rate rise, published 2 to 4.
- Government debt is too low (63%, published 82%), and companies save a little too much.

## What I tried and took out

I let extra demand for self-employed people's goods raise their prices, not only their output. Cash support then fitted (0.95), but oil, rupee, world growth and public spending all reacted more weakly, and only 4 real tests stayed in range. So it is not in the model.

## Tested

| Check | Result |
| --- | --- |
| Money adds up every month | Pass |
| Calm worlds, 24 worlds of 60,000 citizens for five years | No bank fails |
| 28 big changes in 24 worlds of 100,000 citizens | Expected direction in most, no unplanned bank failure |
| Growth switched off | Nothing changes |
| Spending split as in India (`tests/test_growth.py`) | Pass |

Not repeated: the run with 10 million citizens was done with version 2.
