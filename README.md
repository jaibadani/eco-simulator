# Eco

A simulated economy of citizens, households, firms, banks, a government and a reserve bank, linked by graphs. Change one parameter and compare the world with an identical twin where nothing changed.

Every month it follows people who are born, train, work, borrow, retire and die; about a thousand firms in eight linked sectors; twenty banks; homes, shares and UPI; the government; the reserve bank; and trade with the rest of the world. More than 120 things can be changed, one at a time or together.

It runs with up to 10 million citizens. Most results use 100,000, which runs much faster. It starts from published Indian figures where I have them, and from guesses everywhere else. **It shows how a shock can spread. It does not forecast the Indian economy.**

## What changes do

Each change is made in a copy of a calm world. Both worlds then live through the same luck, and the table shows the difference in the second year. 24 worlds of 100,000 citizens, 95% range in brackets.

| Change | Output | Prices | Unemployment, points | Households missing an EMI |
| --- | --- | --- | --- | --- |
| Repo rate 7.5% | -0.8% (±0.5) | -1.3% (±0.5) | +0.8 (±0.2) | +4.8% (±0.4) |
| Repo rate 9.5% | -2.2% (±0.2) | -1.6% (±0.3) | +1.8 (±0.1) | +9.3% (±0.6) |
| GST up 3 points | -1.8% (±0.2) | +0.7% (±0.3) | +0.5 (±0.1) | +4.3% (±0.3) |
| Public spending up 1% of GDP | +0.8% (±0.3) | +1.9% (±0.3) | -0.7 (±0.1) | -5.1% (±0.5) |
| Basic income Rs 500 a month | +5.8% (±0.5) | +5.0% (±0.6) | -1.2 (±0.2) | -27.7% (±0.8) |
| Oil 50% dearer | -1.9% (±0.4) | +1.0% (±0.3) | +0.5 (±0.2) | +3.2% (±0.5) |
| Farm output down 20% | -7.5% (±0.3) | +10.8% (±0.7) | +1.7 (±0.1) | +3.2% (±0.7) |
| Tariffs on our exports up 25 points | -4.7% (±0.5) | -3.4% (±0.6) | +2.6 (±0.2) | +17.4% (±0.8) |
| Rupee pushed 10% weaker | +0.1% (±0.3) | +2.8% (±0.4) | -0.7 (±0.1) | -5.6% (±0.5) |
| Home loans capped at 60% of the price | -1.8% (±0.4) | -1.5% (±0.4) | +0.9 (±0.1) | +9.9% (±0.7) |
| One bank fails | -4.2% (±0.9) | +1.9% (±1.1) | +1.1 (±0.2) | +4.2% (±0.8) |

![What each change does](results/full_levers.png)

All 28 changes, for three years: [results/full_levers.csv](results/full_levers.csv). The full story is in [the step 14 report](docs/reports/step-14-full-economy.md).

**Treat the ranges as a little too narrow.** The website runs the same changes in other worlds, with fintech lenders switched on. Clear effects agree in direction and rough size, but 86 of 399 matching figures differ by more than both ranges allow, where about 20 would be expected. Small effects can change with the set of worlds.

**Does size matter?** Not much. With every feature on, one world of 10 million citizens gives 9.8% more households missing an EMI at a 9.5% repo rate. The 24 small worlds range from 6.4% to 11.0%.

## Does it look like India?

Partly. Of 17 checks that were not used for tuning, 4 are inside the published range in 48 worlds. The website uses another 24 worlds and gets 6. The two that change are borderline: how far growth falls after a rate rise, and when inflation is lowest. [All 25 checks and their sources](docs/features/validation.md).

| | Eco | Published |
| --- | --- | --- |
| Unemployment | 5.6% | 4.7 to 5.5 |
| Household debt, share of GDP | 42.0% | 41.0 to 50.0 |
| Bad loans, share of loans | 1.9% | 1.5 to 2.2 |
| Bank loans, share of GDP | 59.2% | 57.3 to 70.1 |
| Household spending, share of GDP | 88.1% | 51.0 to 62.4 |
| Investment and new homes, share of GDP | 6.4% | 28.7 to 35.1 |
| Household net financial saving, share of GDP | 0.3% | 5.8 to 7.0 |
| Income inequality (Gini, 0 to 100) | 46.4 | 39.5 to 52.8 |
| Lowest yearly growth after a 1-point rise, points | -0.29 (±0.10) | -0.40 to -0.35 |
| Lowest yearly inflation after the same rise, points | -0.47 (±0.21) | -0.25 to -0.15 |

**Fits:** income inequality and bank lending. **Does not fit:** what the economy spends its money on. Households spend far too much of GDP, and firms invest far too little. After a rate rise, growth falls a little less than published, but prices fall more and later than published.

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
| `eco/households.py`, `eco/firms.py`, `eco/finance.py`, `eco/policy.py`, `eco/external.py` | People and jobs, supply chains, banks and homes, government and RBI, the outside world |
| `eco/full_experiment.py`, `eco/full_report.py` | What 28 big changes do, and the chart |
| `eco/validation.py` | 25 checks against published figures |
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

- **The economy does not grow in real terms**, except through more workers. That is one reason why saving and investment are far too low.
- Calm unemployment is just above the published range, and a single world can drift a point or more either way over some years. Trust the averages over many worlds, not one run.
- Very few home loans are late, far fewer than published. Fintech loans also go bad too rarely.
- Dearer oil and extra government payments still seem to have too strong an effect.
- Self-employed people sell at the same price level as firms, so output after a food price shock is hard to read. Use `cpi` for prices that people pay. `price` covers firms' goods only.
- Home prices recover from a crash faster than I would expect.
- About 5% of firms close each year. A published figure for Indian manufacturing is 3.1%.
- Many behaviours are guesses. They were stress-tested in the small version only, one at a time.
- Several published figures come from press summaries, because the original pages could not be opened. The sources say which.
- The credit model and its scores were tested on the small version.
