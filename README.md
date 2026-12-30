# Eco

A simulated economy of citizens, households, firms, banks, a government and a reserve bank, linked by graphs. Change one parameter and compare the world with an identical twin where nothing changed.

The first question: **when the reserve bank raises interest rates, which households stop paying their EMIs, and does that reach the banks?**

This is a first draft with 100,000 citizens. It starts from published Indian figures where I have them, and from guesses everywhere else. It explains how a shock can spread. It does not forecast the Indian economy.

## Result so far

Repo rate raised from 5.50% and held there. Effects are averages over the second year, against the twin world that stayed at 5.50%, with 24 random seeds.

| | to 6.00% | to 7.50% | to 9.50% |
| --- | --- | --- | --- |
| Households missing an EMI | +2.1% (±0.6) | +8.4% (±0.7) | +16.5% (±0.8) |
| Unemployment, percentage points | +0.22 (±0.04) | +0.95 (±0.04) | +1.82 (±0.05) |
| New household loans | -1.6% (±0.1) | -6.1% (±0.2) | -11.5% (±0.3) |
| Firm investment | -2.6% (±0.1) | -10.6% (±0.2) | -22.0% (±0.3) |
| Bank failures | 0 | 0 | 0 |

![Extra missed EMIs over time](results/missed_emis.png)
![Extra missed EMIs by income group](results/by_income.png)
![Which route does the damage](results/by_route.png)

Most of the harm does not come from higher EMIs on old loans. It comes from smaller new loans and lower investment, which cut spending and jobs. No bank fails in any case.

**Is it right?** For a one-quarter, one-point rate rise, [a published estimate for India](https://econpapers.repec.org/paper/pramprapa/70631.htm) finds non-farm growth about 0.40 points lower at its worst. Eco gives 0.34. Inflation is a different story: published 0.25 points lower, Eco only 0.05. Do not use Eco for inflation questions yet.

Each step has a report in [docs/reports](docs/reports).

## Run it

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py                                # the dashboard
python -m eco.experiment                            # the table above, about a minute on 4 cores
python -m eco.experiment --to 7.5 --by-channel      # which route does the damage
python -m eco.benchmark                             # compare with published estimates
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
| `eco/report.py` | Charts and summary table |
| `app.py` | Dashboard |
| `tests/` | Money adds up, calm stays calm, a failed bank hits its lenders |
| `docs/plan.md` | The full project plan |

Each run has two stages. First a calm world runs for 20 years while three dials (public spending, how many people borrow, how often households hit hard times) are tuned until unemployment, household debt and bad loans are close to the published figures. Then the dials freeze, the world is copied, and only one copy gets the rate change. Both copies share the same random draws.

Every month `audit()` checks every bank's books and the reserve bank's. A run stops if money appears or disappears.

## What is missing or doubtful

- Prices react about five times too weakly to a rate change.
- Farming is not modelled separately, so the growth comparison is not exactly like for like.
- Banks raise EMIs when rates rise. Real banks often lengthen the loan instead.
- About 85 in 1,000 borrowers miss an EMI in a normal month here. That has not been checked against data.
- No housing market, trade, fintech lenders or credit bureau yet.
- A defaulted loan is cut and restructured. Homes are not sold.
- Bank and debt figures come from summaries of the RBI's June 2026 report, not the report itself.
- Not yet run at 10 million citizens, and the guessed parameters have not been stress-tested.
