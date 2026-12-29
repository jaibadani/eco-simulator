# Eco

A simulated economy of citizens, households, firms, banks, a government and a reserve bank, linked by graphs. Change one parameter and compare the world with an identical twin where nothing changed.

The first question: **when the reserve bank raises interest rates, which households stop paying their EMIs, and does that reach the banks?**

This is a first draft with 100,000 citizens. It starts from published Indian figures where I have them, and from guesses everywhere else. It explains how a shock can spread. It does not forecast the Indian economy.

## First result

Repo rate raised from 5.50% and held there. Effects are averages over the second year, against the twin world that stayed at 5.50%, with 24 random seeds.

| | to 6.00% | to 7.50% | to 9.50% |
| --- | --- | --- | --- |
| Households missing an EMI | +1.3% (±0.4) | +4.5% (±0.5) | +8.6% (±0.7) |
| Unemployment, percentage points | +0.12 (±0.03) | +0.52 (±0.04) | +1.00 (±0.06) |
| New household loans | -1.5% (±0.1) | -5.5% (±0.2) | -10.4% (±0.3) |
| Bank failures | 0 | 0 | 0 |

![Extra missed EMIs over time](results/missed_emis.png)
![Extra missed EMIs by income group](results/by_income.png)

A half-point rise has a small effect. Lower-income borrowers are hit hardest, and bank capital hardly moves in any of the three cases.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py                                # the dashboard
python -m eco.experiment --to 6 7.5 9.5 --seeds 24  # the table above, about a minute on 4 cores
python -m eco.report                                # redraw the charts
python -m pytest tests                              # the checks
```

## How it works

| File | What it does |
| --- | --- |
| `eco/params.py` | Every dial, marked PUBLISHED or GUESS |
| `eco/world.py` | Who exists, what they own, and one simulated month |
| `eco/experiment.py` | Runs twin worlds over many seeds |
| `eco/report.py` | Charts and summary table |
| `app.py` | Dashboard |
| `tests/` | Money adds up, calm stays calm, a failed bank hits its lenders |
| `docs/plan.md` | The full project plan |

Each run has two stages. First a calm world runs for 20 years while three dials (public spending, how many people borrow, how often households hit hard times) are tuned until unemployment, household debt and bad loans are close to the published figures. Then the dials freeze, the world is copied, and only one copy gets the rate change. Both copies share the same random draws.

Every month `audit()` checks every bank's books and the reserve bank's. A run stops if money appears or disappears.

## What is missing or doubtful

- Firms do not cut investment when rates rise, so the effect on jobs is probably too small.
- Banks raise EMIs when rates rise. Real banks often lengthen the loan instead.
- About 86 in 1,000 borrowers miss an EMI in a normal month here. That has not been checked against data.
- No housing market, trade, fintech lenders or credit bureau yet.
- A defaulted loan is cut and restructured. Homes are not sold.
- Bank and debt figures come from summaries of the RBI's June 2026 report, not the report itself.
- Not yet run at 10 million citizens, and the guessed parameters have not been stress-tested.
