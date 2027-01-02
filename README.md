# Eco

A simulated economy of citizens, households, firms, banks, a government and a reserve bank, linked by graphs. Change one parameter and compare the world with an identical twin where nothing changed.

Every month it follows people who are born, train, work, borrow, retire and die; about a thousand firms in eight linked sectors; twenty banks; homes, shares and UPI; the government; the reserve bank; and trade with the rest of the world. More than 120 things can be changed, one at a time or together.

It runs with up to 10 million citizens. Most results use 100,000, which runs much faster. It starts from published Indian figures where I have them, and from guesses everywhere else. **It shows how a shock can spread. It does not forecast the Indian economy.**

## What changes do

Each change is made in a copy of a calm world. Both worlds then live through the same luck, and the table shows the difference in the second year. 24 worlds of 100,000 citizens, 95% range in brackets.

| Change | Output | Prices | Unemployment, points | Households missing an EMI |
| --- | --- | --- | --- | --- |
| Repo rate 7.5% | -0.7% (±0.1) | -0.7% (±0.0) | +0.5 (±0.0) | +6.0% (±0.5) |
| Repo rate 9.5% | -1.4% (±0.1) | -1.2% (±0.1) | +1.0 (±0.1) | +12.3% (±0.6) |
| GST up 3 points | -1.2% (±0.1) | +0.4% (±0.0) | +0.4 (±0.0) | +3.1% (±0.5) |
| Public spending up 1% of GDP | +1.4% (±0.1) | +1.0% (±0.1) | -0.8 (±0.0) | -5.2% (±0.4) |
| Basic income Rs 500 a month | +7.5% (±0.1) | +3.5% (±0.1) | -2.0 (±0.0) | -30.5% (±0.5) |
| Oil 50% dearer | -0.4% (±0.1) | +1.0% (±0.1) | +0.1 (±0.0) | -1.1% (±0.4) |
| Farm output down 20% | -5.2% (±0.2) | +10.5% (±0.5) | +0.7 (±0.0) | +5.0% (±0.7) |
| Tariffs on our exports up 25 points | -5.2% (±0.1) | -3.0% (±0.1) | +2.6 (±0.0) | +19.4% (±0.7) |
| Rupee pushed 10% weaker | +1.7% (±0.1) | +2.0% (±0.1) | -1.2 (±0.0) | -6.8% (±0.4) |
| Home loans capped at 60% of the price | -1.8% (±0.1) | -1.0% (±0.1) | +0.9 (±0.0) | +7.6% (±0.5) |
| One bank fails | -2.4% (±0.4) | -1.2% (±0.2) | +1.0 (±0.2) | +6.9% (±1.4) |

![What each change does](results/full_levers.png)

All 28 changes, for three years: [results/full_levers.csv](results/full_levers.csv). The parts are described in [step 14](docs/reports/step-14-full-economy.md), the latest changes in [step 17](docs/reports/step-17-mechanisms.md) and [step 18](docs/reports/step-18-families.md). **Do not trust the size of the basic income effect after the first year.** I found no study of the second year.

**Treat the ranges as a little too narrow.** The website runs the same changes in other worlds, with fintech lenders switched on. Clear effects agree in direction and rough size, but 37 of 420 matching figures differ by more than both ranges allow, where about 20 would be expected. Small effects can change with the set of worlds.

**Does size matter?** Not much. In version 2, one world of 10 million citizens gave 9.8% more households missing an EMI at a 9.5% repo rate. The 24 small worlds ranged from 6.4% to 11.0%. I have not repeated this since growth was added.

## Does it look like India?

On the figures I worked with, mostly. Of 20 checks that were neither tuned to nor typed in, 19 are inside the published range in 48 worlds. The last version had 14 of 21. The website uses another 24 worlds and gets 19 of 20 too. [All 39 checks and their sources](docs/features/validation.md).

**It guesses badly on figures it has never seen.** I locked away 7 published figures before the last changes and scored them once: 2 were in range. Earlier sets gave 1 of 11 and 1 of 4. [Why, and what still misses](docs/reports/step-17-mechanisms.md).

| | Eco | Published | Kind |
| --- | --- | --- | --- |
| Household spending, share of GDP | 58.5% | 51.0 to 62.4 | Tuned |
| Investment and new homes, share of GDP | 34.1% | 28.7 to 35.1 | Typed in |
| Government spending, share of GDP | 10.1% | 9.6 to 11.8 | Typed in |
| Unemployment | 4.7% | 4.7 to 5.5 | Tuned |
| Home loans 31 to 90 days late | 2.0% | 1.7 to 2.1 | Tuned |
| Household net financial saving, share of GDP | 6.2% | 5.8 to 7.0 | Real test |
| Bank deposits, share of GDP | 84.7% | 69.8 to 85.4 | Real test |
| Income inequality (Gini, 0 to 100) | 40.1 | 39.5 to 52.8 | Real test |
| Loans by banks and non-bank lenders, share of GDP | 76.3% | 66.8 to 81.6 | Real test |
| Government debt, share of GDP | 77.6% | 73.7 to 90.0 | Typed in: the pandemic's extra deficits |
| Lowest yearly growth after a 1-point rate rise, points | -0.43 | -0.40 to -0.35 | Tuned |
| Oil 10% dearer: prices in the first year, points | 0.32 | 0.20 to 0.40 | Real test |
| Output per rupee of public building, first year | 1.64 | 1.63 to 3.27 | Real test |
| Inequality of household spending (Gini, 0 to 100), official survey | 36.1 | 23.7 to 31.4 | Real test, missed |
| The same, PRICE survey | 36.1 | 32.5 to 46.2 | Not counted |
| Output per rupee paid to all households, first year | 1.19 | 0.65 to 1.31 | Real test |

**Two surveys disagree about spending.** The official one says Eco is too unequal. The PRICE survey, which the income check already uses, gives 35.7 for 2022-23 and agrees with Eco. I found it after seeing the miss, so it is shown but not counted. [What I tried, and why the official figure is out of reach](docs/reports/step-18-families.md).

**Fits:** the split of spending, saving, deposits, loans and income, government debt, and what rate changes, oil, the rupee, world growth and public money do in their first year. **Does not fit:** spending inequality, what a lockdown does, the share of home loans in household debt, bank profits and how food prices spread.

## The first question, on the small version

**When the reserve bank raises interest rates, which households stop paying their EMIs, and does that reach the banks?** This part uses the first, smaller version: `Params()` with every later feature off.

Repo rate raised from 5.50% and held there. Effects are averages over the second year, against the twin world that stayed at 5.50%, with 24 random seeds.

| | to 6.00% | to 7.50% | to 9.50% |
| --- | --- | --- | --- |
| Households missing an EMI | +2.3% (±0.4) | +9.0% (±0.5) | +18.1% (±0.6) |
| Unemployment, percentage points | +0.21 (±0.03) | +0.83 (±0.04) | +1.67 (±0.05) |
| New household loans | -1.6% | -5.9% | -11.1% |
| Firm investment | -1.8% (±0.2) | -8.3% (±0.3) | -18.8% (±0.3) |
| Bank failures | 0 | 0 | 0 |

![Extra missed EMIs over time](results/missed_emis.png)
![Extra missed EMIs by income group](results/by_income.png)
![Which route does the damage](results/by_route.png)

Most of the harm does not come from higher EMIs on old loans. It comes from smaller new loans and lower investment, which cut spending and jobs. No bank fails in any case.

**How sure is this?** The direction held in all 670 worlds where one guess was moved. The size did not: the 9.5% case ranges from +12% to +31% missed EMIs.

![The guesses that matter most](results/sensitivity.png)

**Does size matter?** No. At 10 million citizens the 9.5% case gives +17.9% missed EMIs, against +18.2% at 100,000.

## Credit model

Eco can also add fintech lenders and a credit bureau. A logistic regression trained on simulated loans cut lenders' losses by about 46% compared with a plain score cut-off that approves the same share of applicants. The borrowers are simulated and the score is one I made up, so expect less in real life. Details are in [the step 12 report](docs/reports/step-12-credit.md).

![Model against score](results/credit_model.png)

Each step has a report in [docs/reports](docs/reports).

## See it

**[jaibadani.github.io/eco-simulator](https://jaibadani.github.io/eco-simulator/)**

The site is published from the `gh-pages` branch, which holds a copy of `web/`.

![The website](results/website.png)

## Run it

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py                                # the dashboard
python -m eco.full_experiment                       # what 28 changes do to the full economy, about 12 minutes on 4 cores
python -m eco.validation --full --seeds 12          # compare the full economy with published figures, about 5 minutes
python -m eco.full_report                           # redraw the chart of the 28 changes
python -m eco.experiment                            # the small version's table, about a minute
python -m eco.experiment --to 7.5 --by-channel      # which route does the damage
python -m eco.benchmark                             # an old comparison with published estimates, replaced by eco.validation
python -m eco.sensitivity                           # move every guess, about 6 minutes
python -m eco.breaktest                             # try to break the banks
python -m eco.scale 10000000                        # 10 million citizens, small version, about 13 minutes and 6 GB
python -m eco.scale 10000000 --full                 # 10 million with every feature on, over an hour and about 9 GB
python -m eco.scale_report                          # compare world sizes
python -m eco.credit                                # train and test the credit model
python -m eco.fintech_experiment                    # compare lending rules, about 2 minutes
python -m eco.web_data                              # rebuild the website's data, about 2 hours on 4 cores; add --keep DIR so it can resume
python -m eco.report                                # redraw the charts
python -m pytest tests                              # the checks
```

Change anything yourself:

```python
from eco import full_world
calm = full_world(citizens=100_000, seed=1)      # about 25 seconds
other = calm.branch()
other.p.oil_price, other.p.extra_spending = 0.5, 0.01
for month in range(24): a, b = calm.step(), other.step()
print(b["unemployment"] - a["unemployment"])
```

## How it works

| File | What it does |
| --- | --- |
| `eco/params.py` | Every dial, marked PUBLISHED or GUESS |
| `eco/world.py` | Who exists, what they own, and one simulated month |
| `eco/full.py` | The full economy: every feature on, with the final values |
| `eco/growth.py` | Growth, building, savings outside banks, late payments |
| `eco/kin.py` | Family money and many small loans, off by default |
| `eco/households.py`, `eco/firms.py`, `eco/finance.py`, `eco/policy.py`, `eco/external.py` | People and jobs, supply chains, banks and homes, government and RBI, the outside world |
| `eco/full_experiment.py`, `eco/full_report.py` | What 28 big changes do, and the chart |
| `eco/validation.py` | 39 checks against published figures |
| `docs/features/` | One report and one list of levers for each part |
| `eco/experiment.py` | Runs twin worlds over many seeds |
| `eco/benchmark.py` | Compares Eco with published estimates |
| `eco/sensitivity.py`, `eco/sensitivity_report.py` | Moves each guess and charts what matters |
| `eco/breaktest.py` | Extreme rates and a failing bank |
| `eco/scale.py`, `eco/scale_report.py` | Runs and compares world sizes |
| `eco/credit.py`, `eco/fintech_experiment.py` | Credit model and lending rules |
| `eco/report.py` | Charts and summary table |
| `web/`, `eco/web_data.py` | The website and the script that fills it |
| `app.py` | Dashboard that runs the model live |
| `tests/` | Money adds up, calm stays calm, a failed bank hits its lenders |
| `docs/plan.md` | The full project plan |

Each run has two stages. First a calm world runs for 20 years (40 in the full economy) while four dials (public spending, how many people borrow, how often households hit hard times, the normal level of spare capacity) are tuned until unemployment, household debt and bad loans are close to the published figures. Then the dials freeze, the world is copied, and only one copy gets the rate change. Both copies share the same random draws.

Every month `audit()` checks every bank's books and the reserve bank's. A run stops if money appears or disappears.

## What is missing or doubtful

- **Growth is a fixed 5.5% per worker.** Investment does not make workers more productive, and nothing speeds growth up or slows it down.
- A single world can drift a point or more either way over some years. Trust the averages over many worlds, not one run.
- In the first year, public building is at the weak edge of the published range and cash support is near the strong edge.
- Personal loans are far larger and rarer than in India, and families do not help each other with money. `eco/kin.py` can add both, but it is off because the whole did not get more accurate.
- Self-employed people sell at the same price level as firms, so output after a food price shock is hard to read. Use `cpi` for prices that people pay. `price` covers firms' goods only.
- Home prices recover from a crash faster than I would expect.
- About 5% of firms close each year. A published figure for Indian manufacturing is 3.1%.
- Many behaviours are guesses. They were stress-tested in the small version only, one at a time.
- Several published figures come from press summaries, because the original pages could not be opened. The sources say which.
- The credit model and its scores were tested on the small version.
