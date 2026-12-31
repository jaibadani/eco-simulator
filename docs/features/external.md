# Trade, the rupee, oil, monsoon and pandemic

**Finding: 12 outside shocks can now hit the economy, each with its own lever, and each pushes output, jobs and missed EMIs in the expected direction. Against the Reserve Bank's own rules of thumb, price effects come out at about half to four fifths of the published size, and oil hurts growth about twice as much.**

Code: `eco/external.py`. Experiment: `python -m eco.external_experiment` (about 40 seconds). Tests: `tests/test_external.py`.

## How it works

The calm world already contains normal trade, paid for by normal flows. This module moves only the *departures* from normal, so with every lever at its default the numbers equal `main` exactly.

- **Oil or import prices rise.** Firms pay more to foreigners, pass part of it on in prices, and households can buy less.
- **Exports fall.** Firms get fewer orders, cut jobs, and incomes fall.
- **Dollars run short.** The rupee weakens. The reserve bank covers a share from its reserves. A weaker rupee makes imports dearer and, over some months, exports more competitive.
- **People want more food than usual.** Crops cannot grow overnight, so most of the extra spending makes food dearer (`farm_supply`, step 16).
- **Rain fails.** Harvests shrink and food gets dearer. Poorer households struggle first, because basic needs cost more. Some farmers lose far more than others.
- **A pandemic** spreads week by week along the social graph. Ill people cannot work, and fear cuts spending. A lockdown slows it and stops part of work and spending.

Money that crosses the border always has two sides. The reserve bank's dollars (`rb_fx`) take one share, and what banks owe or are owed abroad (`nfa`) takes the rest. Both are in `audit()`.

## Levers

All can be changed in a running world. Defaults are neutral, except the last two rows, which only matter once another lever moves.

| Parameter | Label | Unit | Default | Low | High | What it does |
| --- | --- | --- | --- | --- | --- | --- |
| `oil_price` | World oil price | change | 0 | -0.5 | 1.0 | Raises firms' costs and the import bill |
| `rupee_shock` | Push on the rupee | change, + is weaker | 0 | -0.1 | 0.2 | Dearer imports, more exports |
| `world_demand` | Income abroad | change | 0 | -0.1 | 0.05 | Export orders |
| `foreign_tariff` | Tariff on our exports | rate | 0 | 0 | 0.5 | Export orders |
| `import_tariff` | Extra import tariff | rate | 0 | 0 | 0.25 | Import prices, government income |
| `capital_outflow` | Foreign investors leaving | share of GDP a year | 0 | -0.03 | 0.06 | Weaker rupee, fewer reserves, dearer firm loans |
| `outflow_months` | How long they leave for | months | 12 | 3 | 24 | |
| `foreign_rate` | Interest rates abroad | change | 0 | -0.02 | 0.04 | Weaker rupee when rates abroad rise |
| `remittances` | Money sent home | change | 0 | -0.5 | 0.3 | Income of the 20% of households with someone abroad |
| `rain_shortfall` | Monsoon shortfall | share of normal rain | 0 | -0.1 | 0.3 | Harvest, food prices, farm incomes |
| `rain_months` | Length of the bad harvest | months | 12 | 6 | 24 | |
| `food_shock` | Food price shock | change | 0 | -0.2 | 0.3 | Cost of living, farm incomes |
| `pandemic` | Pandemic | people infected by each case | 0 | 0 | 6 | Illness and fear |
| `lockdown` | Lockdown strictness | 0 to 1 | 0 | 0 | 1 | 1 is April to June 2020 |
| `lockdown_months` | Length of the lockdown | months | 3 | 1 | 12 | |
| `fx_intervention` | Rupee defence | share of the dollar gap | 0.5 | 0 | 1 | Uses reserves in place of a weaker rupee |
| `oil_pass` | Oil price passed to buyers | share | 0.7 | 0.2 | 1 | The rest comes out of firms' profits |

`capital_outflow`, `rain_shortfall` and `lockdown` stop by themselves when their months run out. To repeat one, set it to 0 for a month first.

**Switch: `open_economy`, off by default.** When on, a higher repo rate strengthens the rupee, and imports follow demand at home. Off, the rate-rise results stay identical to `main`. I recommend turning it on in the final build: part of any fall in spending then lands on imports, as it does in real life. It changes the rate-rise results, so the calm world and the headline table must be rebuilt with it.

## New monthly outputs

| Name | Unit | Meaning |
| --- | --- | --- |
| `cpi` | index | Prices including food. `price` is still the price of firms' goods |
| `exports`, `imports` | share of GDP | |
| `current_account` | share of GDP | Negative means more dollars go out than come in |
| `rupee` | index | 1 is normal, 1.05 is 5% weaker |
| `fx_reserves` | share of yearly GDP | |
| `foreign_debt` | share of yearly GDP | Extra borrowing from abroad by banks since the start |
| `food_price` | index | |
| `infected` | share | Households ill at some point in the month |

When food levers are active, `output` and `spending` are corrected for the crops lost, so dearer food does not count as more output.

## Effects

12 paired worlds of 100,000 citizens, `open_economy` on, against a twin without the shock. Brackets show the 95% range over seeds.

| Shock | Output, year 1 | Output, year 2 | Prices, year 1 | Unemployment, year 1, points | Missed EMIs, year 1 |
| --- | --- | --- | --- | --- | --- |
| Oil 10% dearer | -0.35% (±0.04) | -0.66% | +0.18% | +0.13 | +1.0% |
| Oil 50% dearer | -1.72% (±0.05) | -2.91% | +0.92% | +0.65 | +5.8% |
| Oil 30% cheaper | +1.09% (±0.04) | +1.84% | -0.54% | -0.42 | -3.9% |
| Rupee pushed 5% weaker | +0.22% (±0.03) | +0.77% | +0.28% | -0.19 | -1.3% |
| Income abroad 5% lower | -2.09% (±0.03) | -2.87% | -0.42% | +1.14 | +8.9% |
| 25% tariff on our exports | -3.52% (±0.04) | -4.83% | -0.70% | +1.88 | +15.2% |
| Import tariff 10 points higher | -0.44% (±0.04) | -1.51% | +0.23% | +0.19 | +1.4% |
| Investors pull out 3% of GDP | -0.38% (±0.03) | +0.77% | +0.03% | +0.27 | +1.6% |
| Interest rates abroad 2 points higher | +0.08% (±0.04) | +0.30% | +0.12% | -0.07 | -0.5% |
| Remittances 30% lower | -1.19% (±0.04) | -2.27% | -0.04% | +0.26 | +6.9% |
| Rain 10% short | -1.14% (±0.02) | -0.29% | +0.89% | +0.27 | +3.9% |
| Food 20% dearer | -0.85% (±0.05) | +0.70% | +6.50% | +1.64 | +9.0% |
| Lockdown, 3 months | -9.84% (±0.08) | +0.76% | -1.04% | +1.77 | +33.1% |
| Pandemic, no lockdown | -5.34% (±0.05) | +0.18% | -0.35% | +0.82 | +10.0% |
| Pandemic and lockdown | -13.09% (±1.30) | +0.41% | -1.11% | +2.25 | +41.2% |

No bank failed in any of them.

## Is it correct?

| Check | Result |
| --- | --- |
| Defaults give the same numbers as `main` | Pass, exactly, over 186 months with and without fintech lenders, including a rate rise |
| Money adds up | Pass at 20 extreme settings, with `open_economy` on and off |
| Money crossing the border equals the current account plus interest | Pass |
| Each lever moves things in the expected direction | Pass, 14 cases |
| Earlier tests | Pass, all 18 |
| Speed, 100,000 citizens | 11 ms a month with levers off, 13 ms with oil, rain and a pandemic at once |

Against the Reserve Bank's scenarios (Monetary Policy Report, [October 2023](https://www.rbi.org.in/Scripts/PublicationsView.aspx?id=22050), same figures in [April 2025](https://www.fidcindia.org.in/wp-content/uploads/2025/04/RBI-MONETARY-POLICY-REPORT-APRIL-2025.pdf)):

| Shock | Growth, published | Growth, Eco | Inflation, published | Inflation, Eco |
| --- | --- | --- | --- | --- |
| Oil 10% dearer | -0.15 | **-0.35** | +0.30 | +0.18 |
| Rupee 5% weaker | +0.25 | +0.22 | +0.35 | +0.28 |
| Growth abroad 1 point lower | -0.30 | -0.39 | -0.15 | -0.08 |

Eco's figures are first-year averages of output and price levels, in percent. The Reserve Bank does not state its exact horizon, so this is a rough comparison. I chose the two pass-through dials (`oil_pass`, `import_pass`) with its price figures in view, so the price comparison is not independent evidence. I did not tune the growth effects.

The lockdown dials were tuned: the worst quarter is 26% below normal. India's output was [23.9% below the year before](https://www.business-standard.com/amp/article/economy-policy/first-economic-contraction-in-4-decades-india-gdp-shrinks-23-9-in-q1fy21-120083101301_1.html) in April to June 2020, when some growth would have been normal.

## What is wrong or doubtful

- **Oil hurts growth about twice as much as published.** Eco has no fuel tax cut to soften the blow. With the supply chain on, the state carries the part of the oil bill that buyers do not pay, through fuel tax cuts and state oil companies. Before that fix energy firms carried it and went bankrupt.
- **Rain is probably too harmful to output.** The 0.3% of harvest lost per 1% less rain is a guess, and the whole shortfall is imported at once. Without the harvest loss, output falls 0.14% rather than 1.14%.
- **Whether investors leaving hurts depends on a guess.** With loan rates rising 1 point per 1% of GDP withdrawn, output falls in year 1 and then recovers through exports. At 0.25 points it does not fall at all. At 2 points it falls 0.9%. Foreign-currency debt of firms, which would make it worse, is missing.
- **Unemployment rises too little in a lockdown.** People sent home without pay still count as employed.
- **Prices fall in year 2 after most shocks**, because weak demand slows wages. Nobody asks for higher wages to catch up with prices.
- **Pandemic with lockdown varies a lot between seeds.** In some worlds the lockdown ends the outbreak, in others it only delays it. Deaths, vaccines and hospitals are not modelled.
- Most reactions are guesses, marked GUESS in `eco/params.py`. The trade elasticities matter most and should be replaced with estimates.

## Sources for published inputs

| Input | Value | Source |
| --- | --- | --- |
| Exports, imports, farming | 22.2%, 24.4%, 18% | [National accounts, June 2026](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/jun/doc202665884801.pdf) |
| Oil imports | $173.9 billion, 4.4% of GDP at about ₹88 a dollar (my conversion) | [Trade release, June 2026](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/jun/doc2026615894001.pdf) |
| Refined oil exports | $23.2 billion in April to October 2025, scaled to a year: 1.0% of GDP | [PSU Watch](https://psuwatch.com/newsupdates/indias-crude-import-bill-for-april-october-nears-full-year-2025-26-total) |
| Current account, remittances, reserves | -0.6%, 4.0%, $689.4 billion | [Monthly Economic Review, June 2026](https://dea.gov.in/files/monthly_economic_report_documents/Monthly%20Economic%20Review%20June%202026.pdf) |
| Food in consumer prices | 36.75% (the article's own breakdown adds to 36.54%) | [Down To Earth](https://www.downtoearth.org.in/food/new-cpi-series-cuts-food-weight-after-base-year-revision) |
| Rain and food prices | 10% less rain adds up to 1 point to inflation | [Business Standard, quoting QuantEco](https://www.business-standard.com/india-news/weak-monsoon-emerges-as-india-s-next-economic-problem-after-crude-oil-126062600113_1.html) |

## Hooks in `eco/world.py`

Every line ends in `# hook: external`. Order matters where noted.

| Where | Call | Must run |
| --- | --- | --- |
| Imports, end of `__init__` | `external.setup` | After jobs, incomes and `gdp0`, before the first `audit()` |
| `audit()` | adds `nfa` and `rb_fx` | Before the error is computed |
| Step 1-2 | `external.begin`, then `firm_rate + x.risk` | After `firm_rate` is set, before any use of it |
| Step 4 | `external.lost_work` | After hiring and `slack`, before the wage bill |
| Step 4 | `external.lost_pay` | Right after `pay`, before income tax |
| Step 5a | `plain * x.need` | Before `needs` |
| Step 5c | `external.contact` | After `spend` is clipped |
| Step 6 | `external.food_bill` | After `informal`, before `basket` |
| Step 6 | `external.orders`, `external.aim` | Around the line that sets `orders`, after everything else has joined `block` |
| Step 6 | `external.payments` | After firms receive revenue |
| Step 6 | `external.farm_luck`, `earned * x.keep` | Around the line that sets `earned` |
| Step 6b | `profit - x.firm_cost` | Before profit tax |
| Step 6b | `external.cost` | Right after prices are set |
| Step 7 | `external.settle` | Before bond coupons and reserve bank interest |
| Step 9 | `gdp + x.gdp_fix`, `external.row` | `gdp` before `gdp_smooth`; `row` after the row is built |

## Notes for merging

- **Sectors.** When `world.f_sector` exists, export changes and oil costs go to the sectors that export and burn oil (`SELLS_ABROAD`, `BURNS_OIL`, both guesses). Tested only with made-up sectors. If the supply chain already passes oil costs from firm to firm, set `BURNS_OIL` higher for energy and close to 0 elsewhere, or costs count twice.
- **Size of trade** comes from `gdp_smooth`, so that must be GDP and not summed revenue.
- **Repo rule.** A rule that reacts to inflation should read `cpi`, which includes food.
- **Import tariff.** If the policy branch adds its own, keep one of the two.
- **New holders of money.** Nothing was added to `deposits()` or `loans()`.
