# Eco

A simulated economy of citizens, households, firms, banks, a government and a reserve bank, linked by graphs. Change one parameter and compare the world with an identical twin where nothing changed.

The first question: **when the reserve bank raises interest rates, which households stop paying their EMIs, and does that reach the banks?**

It runs with up to 10 million citizens. Most results use 100,000, which gives the same answer much faster. It starts from published Indian figures where I have them, and from guesses everywhere else. It explains how a shock can spread. It does not forecast the Indian economy.

## Result so far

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

**Is it right?** For a one-quarter, one-point rate rise, [a published estimate for India](https://econpapers.repec.org/paper/pramprapa/70631.htm) finds non-farm growth about 0.40 points lower at its worst. Eco gives 0.33. For inflation the published figure is 0.25 points lower and Eco gives 0.13, about half, even after tuning one wage dial towards it.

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
python -m eco.experiment                            # the table above, about a minute on 4 cores
python -m eco.experiment --to 7.5 --by-channel      # which route does the damage
python -m eco.benchmark                             # compare with published estimates
python -m eco.sensitivity                           # move every guess, about 6 minutes
python -m eco.breaktest                             # try to break the banks
python -m eco.scale 10000000                        # 10 million citizens, about 13 minutes and 6 GB
python -m eco.scale_report                          # compare world sizes
python -m eco.credit                                # train and test the credit model
python -m eco.fintech_experiment                    # compare lending rules, about 2 minutes
python -m eco.web_data                              # rebuild the website's data, about 2 minutes
python -m eco.report                                # redraw the charts
python -m pytest tests                              # the checks
```

## How it works

| File | What it does |
| --- | --- |
| `eco/params.py` | Every dial, marked PUBLISHED or GUESS |
| `eco/world.py` | Who exists, what they own, and one simulated month |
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

Each run has two stages. First a calm world runs for 20 years while four dials (public spending, how many people borrow, how often households hit hard times, the normal level of spare capacity) are tuned until unemployment, household debt and bad loans are close to the published figures. Then the dials freeze, the world is copied, and only one copy gets the rate change. Both copies share the same random draws.

Every month `audit()` checks every bank's books and the reserve bank's. A run stops if money appears or disappears.

## What is missing or doubtful

- Prices react about half as much as published, after tuning.
- Farming is not modelled separately, so the growth comparison is not exactly like for like.
- Banks raise EMIs when rates rise. Real banks often lengthen the loan instead.
- About 82 in 1,000 borrowers miss an EMI in a normal month here. That has not been checked against data.
- No housing market or foreign trade. Fintech lenders are off in the main results.
- A defaulted loan is cut and restructured. Homes are not sold.
- Bank and debt figures come from summaries of the RBI's June 2026 report, not the report itself.
- Only one run at 10 million citizens. Guesses were stress-tested one at a time, not in combination.
