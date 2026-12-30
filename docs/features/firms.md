# Firms, sectors and supply chains

**Finding: with supply chains on, trouble in one sector reaches the others. Cutting farm output by 20% lowers total output by 7.9% in the second year, raises all prices by 6.1%, and raises the prices poor households pay by 12.7%. The calm economy swings about twice as much as before, and firms close more often than India's published rate.**

Turn it on with `Params(sectors=True)`. It is off by default, and then every number equals `main`. Turn it on for the final build: without it there are no sectors, no firm-to-firm trade, and no firm ever closes or opens.

Code: `eco/firms.py`. Experiment: `python -m eco.firms_experiment` (about 40 seconds on 4 cores). Tests: `tests/test_firms.py`.

## How it works

- **Eight sectors:** 0 farming, 1 food and consumer goods, 2 energy and mining, 3 materials and machinery, 4 construction, 5 trade, transport and hotels, 6 business services, 7 public services. `world.f_sector` holds each firm's number.
- **Supply chain.** Each firm has a usual supplier in every sector. What a sector needs from the others comes from India's 2019 table in [EXIOBASE 3.8.2](https://doi.org/10.5281/zenodo.5589597) (CC BY-SA 4.0), added up from 163 industries to 8.
- **Production** needs workers, machines and inputs in store. If the usual supplier runs out, buyers go to others in the sector. Firms supply other firms before households.
- **Invoices.** Firms pay suppliers later. If a buyer goes bankrupt, its suppliers lose what they were owed.
- **Prices** cover inputs plus labour with a markup. Rivals' costs limit what a firm can charge. Prices climb while orders go unfilled.
- **Sales tax** works like GST: each firm pays on the value it adds. The total collected is the same as before.
- **Investment** follows value added. A firm deep in debt stops investing.
- **Bankruptcy** comes after three months of unpaid bills. Cash goes to the bank, then to suppliers. Staff lose their jobs and the bank writes off part of the loan.
- **New firms** take over empty plants with their owners' savings and win customers from the rest.
- **Households** buy from one firm in each sector. Poorer households spend a bigger share on food.

## What the levers do

Change against an identical world where nothing moved, averaged over the second year. 100,000 citizens, 8 seeds, 95% range in brackets. Percent, except unemployment.

| Change | Prices | Poor households' prices | Output | Unemployment, points | Missed EMIs |
| --- | --- | --- | --- | --- | --- |
| Markup +5 points | +2.1 (±0.8) | +2.1 (±0.9) | -3.4 (±0.8) | +1.1 (±0.3) | +13.5 (±1.2) |
| Productivity +5% | -6.0 (±0.5) | -6.1 (±0.5) | +1.6 (±0.7) | +1.2 (±0.3) | +10.0 (±2.5) |
| Energy price +50% | +2.8 (±0.7) | +1.9 (±0.7) | -3.3 (±0.8) | +1.1 (±0.3) | +11.2 (±1.7) |
| Farm price +20% | +3.4 (±0.8) | +6.7 (±1.1) | -4.5 (±0.8) | +1.3 (±0.3) | +19.9 (±2.2) |
| Farm output -20% | +6.1 (±0.7) | +12.7 (±1.5) | -7.9 (±0.7) | +2.5 (±0.3) | +22.1 (±5.1) |
| Energy output -20% | +2.7 (±0.3) | +1.4 (±0.5) | -4.4 (±0.4) | +1.5 (±0.2) | +10.8 (±2.4) |
| Materials output -20% | +2.5 (±0.4) | +1.8 (±0.4) | -4.8 (±0.8) | +1.9 (±0.3) | +15.3 (±5.1) |
| Transport output -20% | +5.4 (±0.5) | +3.4 (±1.0) | -8.3 (±0.7) | +2.8 (±0.3) | +20.2 (±4.2) |
| Construction output -20% | -0.3 (±0.2) | -0.4 (±0.3) | -1.8 (±0.4) | +1.0 (±0.2) | +8.9 (±3.1) |
| Business services output -20% | +3.6 (±0.5) | +1.1 (±0.8) | -6.6 (±0.6) | +2.3 (±0.3) | +16.7 (±4.3) |
| Invoices paid after 3 months | -0.5 (±0.7) | -0.5 (±0.8) | -1.2 (±0.6) | +0.5 (±0.3) | +5.3 (±1.8) |
| Bank credit to firms 6 months | -2.5 (±0.6) | -2.3 (±0.7) | -6.7 (±1.8) | +3.0 (±0.8) | +31.8 (±7.0) |
| No new firms | +0.2 (±0.4) | +0.4 (±0.7) | -0.9 (±0.4) | +0.4 (±0.1) | +3.5 (±0.6) |
| 10 largest firms fail | +2.8 (±0.5) | +3.9 (±0.9) | -10.0 (±1.2) | +3.2 (±0.6) | +34.5 (±6.1) |
| Repo rate 7.5% | -0.8 (±0.2) | -0.8 (±0.3) | -1.6 (±0.4) | +1.0 (±0.2) | +9.7 (±0.5) |

Three results may surprise:

- Higher productivity raises unemployment for at least two years. Firms need fewer people before demand catches up.
- The 10 largest of 1,000 firms hold about 14% of company jobs, so their joint failure is a very large shock.
- Longer payment times add few bankruptcies, and the ranges are wide. Invoices matter less here than bank credit does.

## Is it correct?

| Check | Result |
| --- | --- |
| Switched off, every number equals `main` | Pass |
| Money adds up every month, also at 16 extreme settings and 12 combinations with trade, tax and household levers | Pass |
| What buyers owe equals what suppliers are owed | Pass |
| Every unit sold was made, and every input bought was sold by some firm | Pass |
| A price rise in one sector spreads to the other seven as the textbook Leontief price model says | Pass, within 3 points, with wages held still |
| Oil, GST and rupee shocks add as much to prices with the chain as without it | Pass, within 35% (oil 1.5% against 1.7%, GST 4.5% against 4.7%, rupee 1.2% against 1.2%) |
| Repo rate to 7.5%: more households missing an EMI in year 2 | +9.7 (±0.5)% here, +9.0% (±0.5) in the README |
| Ten calm years: unemployment 4.9%, debt 42.0%, bad loans 1.6% (4 seeds, 40,000 citizens) | Close to published 4.7%, 45.5%, 1.8% |
| Firms closing each year | **Too many: about 5%.** Published for Indian formal manufacturing: [3.1%](https://cato.org/research-briefs-economic-policy/effects-exit-barriers-indian-manufacturing) |
| Calm world steady | **Weaker: unemployment moves by 1.9 points around its average, against 0.8 without sectors** |

## What is still wrong or guessed

- The input table is for 2019 but is projected from official 2011 tables. It counts imported inputs as if they were made at home.
- `credit_months` was tuned towards the published exit rate and did not reach it. Most closures are small firms, and the published figure covers registered factories only.
- Every sector has the same markup, machines per rupee of output and speed of changing prices.
- Self-employed people, about half of all workers, are outside the supply chain. They buy no inputs.
- A firm cannot swap one input for another.
- `pricing_<sector>` gives the extra money to that sector's owners. For dearer imported oil use `oil_price`, which sends it abroad.
- Speed: a month at 100,000 citizens takes about 0.019 seconds against 0.013. At 1 million, 0.25 against 0.18. Not run at 10 million.

## Levers

All can be changed in a running world, and all need `sectors=True` except `markup_shift`. The switch itself is fixed when the world is built.

| Parameter | Label | Unit | Default | Low | High | What it does |
| --- | --- | --- | --- | --- | --- | --- |
| `markup_shift` | Firms' extra markup | points | 0 | -0.05 | 0.05 | Firms charge more over cost. Prices rise, pay buys less, and people lose jobs. |
| `productivity` | Output per worker | share of normal | 1 | 0.9 | 1.1 | Workers make more in the same time. Prices fall, but firms need fewer people at first, so unemployment rises for a while. |
| `competition` | Price competition | share | 0.7 | 0 | 1 | How far rivals' costs, not a firm's own, decide what it can charge. High values squeeze inefficient firms. |
| `price_sensitivity` | How strongly buyers prefer cheaper firms | strength | 5 | 1 | 10 | High values send customers to cheaper firms faster. |
| `shortage_pricing` | Price rise in a shortage | share a month | 0.4 | 0.1 | 0.8 | How fast a firm raises its price while it cannot fill orders. |
| `invoice_months` | Time taken to pay suppliers | months | 1.5 | 1 | 3 | Longer waits mean firms owe each other more, so one failure costs its suppliers more. |
| `input_months` | Stores of inputs | months of use | 1 | 0.5 | 2 | Bigger stores protect firms when a supplier fails. Building them takes extra orders first. |
| `input_need` | Output lost when an input runs out | share | 0.7 | 0.3 | 1 | At 100% a firm stops when any important input runs out. |
| `restock_months` | Time taken to rebuild stocks | months | 12 | 6 | 24 | Faster rebuilding makes demand swing more along the chain. |
| `spare_capacity` | Spare machine capacity | share | 0.25 | 0.1 | 0.5 | How much more firms could make with the machines they have. |
| `credit_months` | Most a bank lends a firm | months of value added | 9 | 6 | 15 | Less credit makes more firms fail, and investment falls. |
| `bankrupt_months` | Months of unpaid bills before a firm closes | months | 3 | 2 | 6 | A longer limit keeps weak firms open. |
| `entry_rate` | How easily new firms open | share chance a month | 0.08 | 0 | 0.3 | New owners reopen empty plants with their own savings. |
| `entry_size` | Size of new firms | share of usual | 0.5 | 0.25 | 1 | How big a new firm starts out. |
| `productivity_spread` | Differences between firms | share | 0.1 | 0.05 | 0.2 | A wider gap means more weak firms and more star firms. |
| `basket_rigidity` | How fixed household baskets are | share | 0.5 | 0 | 1 | At 100% households buy the same amounts when a price rises. At 0 they keep spending the same rupees. |
| `supply_<sector>` | Output limit of one sector | share of normal | 1 | 0.7 | 1 | Supply cut: goods run short and their price rises |
| `pricing_<sector>` | Price one sector charges | share of normal | 1 | 0.8 | 1.5 | Buyers pass it on step by step |
| `demand_<sector>` | Household demand for one sector | share of normal | 1 | 0.7 | 1.2 | Moves spending between sectors |

`food_tilt` (extra food share of the poorest, a guess) can also be changed. The same list is in `firms.levers.json`.

## New monthly outputs

| Name | Unit | Meaning |
| --- | --- | --- |
| `firms` | firms | Firms open |
| `bankruptcies` | firms | Firms that closed this month |
| `new_firms` | firms | Firms that opened this month |
| `invoices` | share of yearly GDP | Unpaid invoices between firms |
| `late_payers` | share of firms | Firms paying suppliers late |
| `supplier_losses` | share of yearly GDP | Invoices lost in bankruptcies |
| `shortage` | share | Household orders not filled |
| `poor_prices` | index, start = 1 | Prices of a poor household's basics |
| `output_<sector>` | value added at starting prices | What the sector makes |
| `price_<sector>` | index, start = 1 | What it charges |
| `firm_jobs_<sector>` | share | Its part of company jobs. Named so that it does not clash with `jobs_<sector>` from households |

With sectors on, `gdp` is sales minus inputs, so firm-to-firm sales are not counted twice. `price` is weighted by the average household basket.

## Hooks in `world.py`

All are marked `# hook: firms`.

| Where | Hook | Order |
| --- | --- | --- |
| Setup | `Chain`, `links`, `open_books`, `value_added`, `need` | After firm weights, shops, confidence and capital. They replace starting values, never random draws |
| Plan | `plan`, `credit_limit` | Before the cash limit on hiring. From here on `want` is labour |
| Produce | `produce`, `lose_work` | `made` stays in labour units. `chain.units` is goods. `lose_work` right after `external.lost_work` |
| Needs | `needs_level` | Replaces `level` for basic needs only |
| Shopping | `cart` | Before `order` |
| Invoices | `pay_invoices` | Before firms invest |
| Orders | `wanted`, `other_orders` | `external.orders` and `external.aim` add to the result |
| Sales | `clear`, `served`, `spread_tax`, `deliver` | `clear` before stock falls. `deliver` before firms are paid |
| Interest and profit | `alive`, `cost`, `debts` | Bankruptcy no longer happens at the interest step |
| Prices | `asking` | First. Then minimum wage, trade, GST |
| End of firms' month | `month_end` | After every price change |
| Records | `sold`, `real`, `row`, `audit` | `sold` before `gdp_smooth` |

## For the merge

This branch already contains `integration` at 9fee376, with conflicts solved and all tests passing. Merging it keeps these fixes, which matter only with sectors on:

- **Cost shocks were counted at every step of the chain.** Price factors from minimum wage, trade and GST now go through `firms.once()`, which applies them to the value a firm adds. Any new price factor should do the same.
- **Oil.** The chain already passes energy costs on. With sectors on, `external.py` now charges oil to energy firms only (`OIL_IN_CHAIN`).
- **Sector names.** `households.firm_sector()` maps the 8 sectors to its 5: farming to farming; goods, energy and materials to manufacturing; construction to construction; trade to trade; business and public to services.
- **Budget.** `policy.close` gets sales without firm-to-firm trade, and `policy.infrastructure` gets units of goods.
