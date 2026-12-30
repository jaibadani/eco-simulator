# Government and Reserve Bank

**Eco now has 29 policy levers for taxes, GST, spending, welfare, government debt and the RBI. Tax, spending, welfare, CRR, SLR and repo changes all push jobs in the expected direction, and money adds up at extreme settings. But Eco reacts too strongly: most changes move output about 1.3 to 2.2 times as much per rupee as a published Indian study finds, except works and profit tax.**

With every lever at its default, Eco gives exactly the same numbers as `main`.

## What this adds

- **Taxes:** a flat or progressive income tax, India's real tax slabs, GST with a lower rate for essentials and a higher one for luxuries, and taxes on profits and dividends.
- **Spending and welfare:** day-to-day spending, public works that make later work more productive, cash for poor households, a basic income, pay for the jobless and public jobs.
- **Debt:** bonds that reprice slowly, a risk premium, and limits on the deficit or on debt.
- **RBI:** a rate rule that reacts to inflation and jobs, CRR, SLR, bond buying, and an overnight rate that stays between the deposit facility rate and the emergency lending rate.

## Levers

| Parameter | Label | Default | Values to try | What it does |
| --- | --- | --- | --- | --- |
| `income_tax` | Income tax rate (%) | 0.05 | 0, 0.05, 0.1, 0.15 | Average tax taken from pay. A higher rate leaves households less to spend, which costs firms sales and then jobs. |
| `tax_progressive` | Shift income tax to higher pay (%) | 0.0 | 0.0, 0.5, 1.0 | Collects the same total from people paid more than the middle worker. Lower-paid workers keep more, and they spend most of it. |
| `tax_slabs` | Use India's income tax slabs | False | False, True | Swaps the flat rate for the FY 2026-27 slabs, with no tax up to Rs 12 lakh. Very few people in Eco earn that much, so this works as a large tax cut. |
| `sales_tax` | GST rate (%) | 0.1 | 0.05, 0.1, 0.15, 0.2 | Average GST inside the prices households pay. Firms pass about 70% of a change on to prices, so a higher rate raises prices once and cuts what incomes can buy. |
| `gst_essentials_cut` | GST cut on essentials (points) | 0.0 | 0.0, 0.05, 0.1 | Takes GST off the first rupees each household spends, up to its basic needs. It helps poorer households most. |
| `gst_luxury` | Extra GST on luxuries (points) | 0.0 | 0.0, 0.1, 0.22 | Extra tax on spending beyond five times basic needs. The highest value is the gap between India's 18% and 40% rates. |
| `profit_tax` | Company profit tax (%) | 0.25 | 0.15, 0.25, 0.35 | Tax on firms' profits. It lowers dividends to owners, who then spend less. Firms do not cut investment because of it. |
| `dividend_tax` | Tax on dividends (%) | 0.0 | 0.0, 0.1, 0.3 | Tax on what firms and banks pay their owners, who are the richest tenth of households. |
| `extra_spending` | Extra day-to-day spending (% of GDP) | 0.0 | -0.02, 0.0, 0.01, 0.02 | Government buys more, or less, from firms every month. Firms hire, workers spend, and the government borrows the difference. |
| `public_works` | Extra roads and power (% of GDP) | 0.0 | 0.0, 0.01, 0.02 | Creates jobs while it is built. What is built then lets the same workers make more, and it wears out slowly. |
| `stabiliser` | How hard spending leans against slumps | 4.0 | 0.0, 2.0, 4.0, 6.0 | Percent rise in public spending for each point of extra unemployment. It matters when something else goes wrong. |
| `transfer` | Cash to poor households (Rs a month) | 1000.0 | 0.0, 1000.0, 2000.0, 3000.0 | Paid to each household in the poorest fifth, rising with inflation. |
| `transfer_reach` | Share of households that get the cash (%) | 0.2 | 0.1, 0.2, 0.4, 0.6 | Sends the same monthly cash to more, or fewer, of the poorest households. |
| `basic_income` | Basic income for everyone (Rs a person a month) | 0.0 | 0.0, 250.0, 500.0 | Every person gets the same amount, rich or poor. It is expensive, and Eco pays for it by borrowing. |
| `jobless_pay` | Pay for people without work (Rs a month) | 0.0 | 0.0, 2000.0, 4000.0 | A monthly payment to every worker without a job. It grows by itself in a slump. |
| `public_jobs` | Public jobs for people without work (% of workers) | 0.0 | 0.0, 0.01, 0.02 | The government offers this many jobs a month to people firms did not hire. They stay free to take a firm's job next month. |
| `deficit_limit` | Limit on the yearly deficit (% of GDP) | 1.0 | 1.0, 0.015, 0.0 | Above the limit, spending is cut until the deficit is back under it. 100% means no limit. Eco's normal deficit is only about 0.5%, so India's own limits would rarely matter here. |
| `debt_limit` | Debt level to steer back to (% of GDP) | 10.0 | 10.0, 0.1, 0.08 | Spending is trimmed each year in line with how far debt is above this level. 1000% means no limit. Eco starts near 11%, far below India. |
| `fiscal_by_tax` | Meet limits by raising tax | False | False, True | Uses an extra tax on pay instead of spending cuts. It only acts with a deficit or debt limit. |
| `bond_years` | Years for government debt to reprice (years) | 0.0 | 0.0, 4.0, 8.0 | At 0 all debt follows the repo rate at once. With longer debt, a rate rise reaches the government's interest bill slowly. |
| `bond_margin` | Government borrowing cost above repo (points) | 0.007 | 0.0, 0.007, 0.02 | A higher margin costs the government more interest and pays banks more. |
| `repo_shift` | Change in the repo rate (points) | 0.0 | -0.02, -0.01, 0.0, 0.01, 0.02 | Added to the repo rate, whether it is fixed or the RBI rule sets it. |
| `rbi_rule` | RBI sets the repo rate by rule | False | False, True | The RBI meets every two months, raises the rate when inflation is above target and cuts it when unemployment is high. It only acts when the simulator is not given a fixed repo rate. |
| `rbi_target` | RBI inflation target (%) | 0.04 | 0.02, 0.04, 0.06 | What the rule aims for. A lower target means higher rates for a while. Needs the RBI rule on. |
| `rbi_inflation_weight` | RBI reaction to inflation | 1.5 | 1.0, 1.5, 2.5 | Points the rate finally moves for each point of inflation away from target. Needs the RBI rule on. |
| `rbi_jobs_weight` | RBI reaction to unemployment | 0.5 | 0.0, 0.5, 1.5 | Points the rate finally falls for each point of extra unemployment. Needs the RBI rule on. |
| `crr` | Cash reserve ratio (CRR) (% of deposits) | 0.03 | 0.02, 0.03, 0.045, 0.08 | Deposits banks must park at the RBI. A higher ratio leaves less to lend and nudges the overnight rate up. |
| `slr` | Statutory liquidity ratio (SLR) (% of deposits) | 0.18 | 0.1, 0.18, 0.25 | Deposits banks must keep in government bonds. A higher ratio leaves less to lend. |
| `bond_buying` | RBI bond buying (% of GDP a year) | 0.0 | -0.01, 0.0, 0.01, 0.02 | The RBI buys government bonds from banks with new reserves. Spare cash pulls the overnight rate down, but never by more than 0.25 points. A minus sign means selling. |

The same list, for the website, is in `policy.levers.json`. A lever with `needs` does nothing without the other setting named there. Four more dials shape these levers and are guesses: `gst_pass_through`, `works_return`, `liquidity_scale` and `buying_effect`. The rest are in the last block of `eco/params.py`.

`outside_debt` is not a lever. It is fixed when the world is built, and puts government debt in savings schemes, provident funds and insurers. `Params(outside_debt=0.7)` brought debt to about 60% of GDP and the deficit to about 3% in a trial run.

## What each lever does

Average of the second year against a twin world without the change, 24 paired runs of 40,000 citizens. Unemployment, deficit and debt are in points. Output, prices and households missing an EMI are in percent. Brackets show the 95% margin.

| Lever | Set to | unemployment | output | price | missed | gov_deficit | gov_debt |
| --- | --- | --- | --- | --- | --- | --- | --- |
| income_tax | 0 | -3.07 (±0.07) | +8.75 (±0.15) | +3.16 (±0.05) | -33.09 (±0.98) | +1.25 (±0.02) | +1.45 (±0.04) |
| income_tax | 0.1 | +2.63 (±0.09) | -7.49 (±0.12) | -2.78 (±0.07) | +37.52 (±1.61) | -1.14 (±0.02) | -1.51 (±0.05) |
| income_tax | 0.15 | +4.91 (±0.10) | -13.94 (±0.15) | -5.28 (±0.10) | +79.59 (±3.71) | -2.19 (±0.02) | -3.04 (±0.08) |
| tax_progressive | 0.5 | -0.07 (±0.05) | +0.21 (±0.09) | +0.11 (±0.04) | -1.95 (±0.60) | -0.04 (±0.01) | -0.08 (±0.02) |
| tax_progressive | 1.0 | -0.14 (±0.05) | +0.45 (±0.09) | +0.16 (±0.05) | -3.72 (±0.63) | -0.07 (±0.02) | -0.13 (±0.03) |
| tax_slabs | True | -2.96 (±0.07) | +8.44 (±0.14) | +3.05 (±0.05) | -32.21 (±1.04) | +1.18 (±0.02) | +1.37 (±0.04) |
| sales_tax | 0.05 | -3.01 (±0.08) | +7.68 (±0.15) | +0.21 (±0.06) | -27.32 (±0.97) | +1.04 (±0.03) | +1.39 (±0.04) |
| sales_tax | 0.15 | +2.74 (±0.09) | -6.94 (±0.14) | -0.05 (±0.08) | +30.61 (±1.77) | -0.93 (±0.02) | -1.35 (±0.05) |
| sales_tax | 0.2 | +5.29 (±0.09) | -13.20 (±0.15) | +0.33 (±0.12) | +63.82 (±2.84) | -1.84 (±0.03) | -2.86 (±0.08) |
| gst_essentials_cut | 0.05 | -0.49 (±0.05) | +1.45 (±0.07) | +0.52 (±0.04) | -7.37 (±0.66) | +0.22 (±0.02) | +0.27 (±0.03) |
| gst_essentials_cut | 0.1 | -1.04 (±0.06) | +2.99 (±0.09) | +1.04 (±0.03) | -14.88 (±0.68) | +0.42 (±0.01) | +0.53 (±0.02) |
| gst_luxury | 0.1 | +1.58 (±0.06) | -4.41 (±0.11) | -1.48 (±0.05) | +21.71 (±1.25) | -0.91 (±0.02) | -1.29 (±0.02) |
| gst_luxury | 0.22 | +3.00 (±0.10) | -8.49 (±0.16) | -2.87 (±0.08) | +44.30 (±2.10) | -1.89 (±0.02) | -2.79 (±0.04) |
| profit_tax | 0.15 | -0.74 (±0.06) | +1.54 (±0.10) | +0.74 (±0.06) | -6.56 (±0.62) | +0.38 (±0.02) | +0.54 (±0.03) |
| profit_tax | 0.35 | +0.89 (±0.07) | -1.80 (±0.11) | -0.82 (±0.06) | +7.53 (±0.74) | -0.34 (±0.03) | -0.48 (±0.04) |
| dividend_tax | 0.1 | +0.41 (±0.06) | -1.19 (±0.08) | -0.38 (±0.04) | +4.85 (±0.90) | -0.24 (±0.02) | -0.32 (±0.02) |
| dividend_tax | 0.3 | +1.17 (±0.06) | -3.33 (±0.10) | -1.06 (±0.05) | +13.87 (±0.92) | -0.77 (±0.03) | -1.05 (±0.04) |
| extra_spending | -0.02 | +2.84 (±0.07) | -5.84 (±0.11) | -3.63 (±0.05) | +29.76 (±1.61) | -0.72 (±0.02) | -0.81 (±0.04) |
| extra_spending | 0.01 | -1.47 (±0.05) | +3.09 (±0.09) | +1.92 (±0.04) | -13.59 (±0.58) | +0.36 (±0.01) | +0.37 (±0.02) |
| extra_spending | 0.02 | -3.02 (±0.07) | +6.37 (±0.14) | +3.91 (±0.06) | -26.14 (±0.90) | +0.72 (±0.02) | +0.72 (±0.04) |
| public_works | 0.01 | -1.47 (±0.05) | +3.26 (±0.08) | +1.70 (±0.04) | -13.67 (±0.67) | +0.38 (±0.02) | +0.39 (±0.03) |
| public_works | 0.02 | -3.05 (±0.07) | +6.83 (±0.14) | +3.53 (±0.05) | -26.71 (±0.76) | +0.72 (±0.02) | +0.72 (±0.04) |
| stabiliser | 0.0 | +0.00 (±0.23) | -0.04 (±0.44) | -0.04 (±0.21) | -0.51 (±2.28) | -0.01 (±0.07) | -0.02 (±0.06) |
| stabiliser | 2.0 | +0.05 (±0.10) | -0.12 (±0.19) | -0.00 (±0.09) | +0.22 (±0.95) | +0.00 (±0.04) | -0.01 (±0.04) |
| stabiliser | 6.0 | +0.03 (±0.09) | -0.03 (±0.16) | -0.00 (±0.09) | -0.04 (±1.06) | +0.02 (±0.02) | +0.03 (±0.02) |
| transfer | 0.0 | +0.52 (±0.06) | -1.46 (±0.08) | -0.58 (±0.05) | +9.34 (±1.04) | -0.13 (±0.02) | -0.14 (±0.03) |
| transfer | 2000.0 | -0.45 (±0.05) | +1.36 (±0.06) | +0.51 (±0.05) | -8.36 (±0.63) | +0.16 (±0.02) | +0.18 (±0.03) |
| transfer | 3000.0 | -1.01 (±0.06) | +2.87 (±0.08) | +1.12 (±0.04) | -16.08 (±0.84) | +0.29 (±0.02) | +0.30 (±0.02) |
| transfer_reach | 0.1 | +0.31 (±0.05) | -0.81 (±0.09) | -0.29 (±0.05) | +5.24 (±0.83) | -0.06 (±0.02) | -0.06 (±0.03) |
| transfer_reach | 0.4 | -0.49 (±0.04) | +1.44 (±0.08) | +0.53 (±0.04) | -8.79 (±0.53) | +0.16 (±0.02) | +0.17 (±0.02) |
| transfer_reach | 0.6 | -0.97 (±0.05) | +2.78 (±0.09) | +1.03 (±0.05) | -15.43 (±0.57) | +0.32 (±0.02) | +0.36 (±0.03) |
| basic_income | 250.0 | -2.36 (±0.05) | +6.70 (±0.09) | +2.52 (±0.05) | -29.82 (±0.90) | +0.81 (±0.02) | +0.93 (±0.03) |
| basic_income | 500.0 | -4.47 (±0.17) | +12.96 (±0.38) | +5.16 (±0.06) | -50.09 (±0.84) | +1.56 (±0.02) | +1.75 (±0.04) |
| jobless_pay | 2000.0 | -0.34 (±0.05) | +1.02 (±0.10) | +0.39 (±0.05) | -6.10 (±0.80) | +0.17 (±0.02) | +0.22 (±0.02) |
| jobless_pay | 4000.0 | -0.69 (±0.05) | +2.00 (±0.14) | +0.77 (±0.06) | -11.36 (±0.74) | +0.31 (±0.02) | +0.40 (±0.03) |
| public_jobs | 0.01 | -1.52 (±0.04) | +1.42 (±0.07) | +0.52 (±0.05) | -7.43 (±0.63) | +0.03 (±0.01) | -0.01 (±0.02) |
| public_jobs | 0.02 | -3.03 (±0.06) | +2.94 (±0.10) | +1.09 (±0.04) | -14.55 (±0.74) | +0.03 (±0.02) | -0.05 (±0.03) |
| deficit_limit | 0.015 | +0.00 (±0.00) | +0.00 (±0.00) | +0.00 (±0.00) | +0.00 (±0.00) | +0.00 (±0.00) | +0.00 (±0.00) |
| deficit_limit | 0.0 | +0.59 (±0.16) | -1.09 (±0.29) | -0.42 (±0.13) | +4.91 (±1.49) | -0.16 (±0.05) | -0.13 (±0.04) |
| debt_limit | 0.1 | +0.10 (±0.05) | -0.23 (±0.07) | -0.10 (±0.04) | +0.82 (±0.60) | -0.02 (±0.01) | -0.01 (±0.02) |
| debt_limit | 0.08 | +0.20 (±0.06) | -0.37 (±0.10) | -0.14 (±0.04) | +1.65 (±0.92) | -0.06 (±0.02) | -0.05 (±0.02) |
| fiscal_by_tax | True | -0.21 (±0.06) | +0.03 (±0.09) | +0.16 (±0.07) | +0.00 (±0.65) | -0.04 (±0.02) | -0.06 (±0.02) |
| bond_years | 4.0 | +0.11 (±0.05) | -0.42 (±0.09) | -0.14 (±0.05) | +1.73 (±0.63) | -0.12 (±0.02) | -0.17 (±0.03) |
| bond_years | 8.0 | +0.15 (±0.06) | -0.50 (±0.08) | -0.15 (±0.05) | +2.48 (±0.62) | -0.14 (±0.02) | -0.19 (±0.03) |
| bond_margin | 0.0 | +0.10 (±0.06) | -0.28 (±0.08) | -0.08 (±0.04) | +1.12 (±0.67) | -0.04 (±0.02) | -0.06 (±0.02) |
| bond_margin | 0.02 | -0.12 (±0.06) | +0.32 (±0.08) | +0.13 (±0.05) | -1.60 (±0.59) | +0.10 (±0.02) | +0.13 (±0.03) |
| repo_shift | -0.02 | -1.02 (±0.05) | +2.08 (±0.11) | +1.39 (±0.05) | -9.89 (±0.53) | -0.76 (±0.02) | -1.21 (±0.04) |
| repo_shift | -0.01 | -0.44 (±0.04) | +0.88 (±0.07) | +0.65 (±0.05) | -4.85 (±0.57) | -0.36 (±0.02) | -0.58 (±0.03) |
| repo_shift | 0.01 | +0.44 (±0.07) | -0.88 (±0.09) | -0.62 (±0.05) | +4.74 (±0.87) | +0.37 (±0.02) | +0.58 (±0.03) |
| repo_shift | 0.02 | +0.90 (±0.06) | -1.80 (±0.11) | -1.18 (±0.06) | +9.12 (±0.90) | +0.73 (±0.02) | +1.16 (±0.04) |
| rbi_rule | True | -0.04 (±0.18) | +0.08 (±0.37) | +0.05 (±0.22) | -0.56 (±1.92) | -0.03 (±0.14) | -0.04 (±0.20) |
| rbi_target | 0.02 | +0.90 (±0.06) | -1.76 (±0.09) | -0.89 (±0.05) | +9.30 (±0.72) | +0.63 (±0.02) | +0.91 (±0.03) |
| rbi_target | 0.06 | -0.98 (±0.06) | +1.97 (±0.10) | +1.02 (±0.06) | -9.24 (±0.62) | -0.64 (±0.02) | -0.94 (±0.03) |
| rbi_inflation_weight | 1.0 | +0.01 (±0.06) | -0.01 (±0.10) | +0.00 (±0.07) | +0.04 (±0.63) | -0.00 (±0.04) | -0.00 (±0.06) |
| rbi_inflation_weight | 2.5 | -0.01 (±0.11) | +0.04 (±0.19) | +0.02 (±0.12) | +0.22 (±1.25) | -0.01 (±0.07) | -0.01 (±0.10) |
| rbi_jobs_weight | 0.0 | +0.06 (±0.08) | -0.07 (±0.13) | -0.05 (±0.05) | +0.86 (±0.80) | +0.03 (±0.03) | +0.05 (±0.04) |
| rbi_jobs_weight | 1.5 | -0.08 (±0.13) | +0.15 (±0.23) | +0.11 (±0.11) | -0.46 (±1.33) | -0.05 (±0.06) | -0.09 (±0.09) |
| crr | 0.02 | -0.24 (±0.07) | +0.59 (±0.09) | +0.36 (±0.05) | -2.28 (±0.78) | -0.13 (±0.02) | -0.23 (±0.03) |
| crr | 0.045 | +0.40 (±0.08) | -0.99 (±0.10) | -0.53 (±0.06) | +3.59 (±0.87) | +0.20 (±0.02) | +0.35 (±0.03) |
| crr | 0.08 | +1.03 (±0.06) | -2.64 (±0.10) | -1.38 (±0.06) | +10.49 (±0.84) | +0.44 (±0.02) | +0.81 (±0.04) |
| slr | 0.1 | -1.27 (±0.06) | +3.40 (±0.12) | +1.80 (±0.04) | -11.97 (±0.87) | -0.73 (±0.01) | -1.27 (±0.02) |
| slr | 0.25 | +1.08 (±0.08) | -2.85 (±0.13) | -1.57 (±0.06) | +11.05 (±1.03) | +0.66 (±0.02) | +1.16 (±0.03) |
| bond_buying | -0.01 | +0.14 (±0.05) | -0.23 (±0.07) | -0.10 (±0.05) | +0.86 (±0.63) | +0.09 (±0.02) | +0.12 (±0.03) |
| bond_buying | 0.01 | -0.06 (±0.06) | +0.12 (±0.09) | +0.08 (±0.05) | -0.52 (±0.59) | -0.07 (±0.02) | -0.09 (±0.03) |
| bond_buying | 0.02 | -0.08 (±0.05) | +0.15 (±0.08) | +0.15 (±0.05) | -0.95 (±0.64) | -0.11 (±0.02) | -0.15 (±0.03) |

`rbi_target`, `rbi_inflation_weight` and `rbi_jobs_weight` are compared with a twin whose rate rule is on. `bond_years` is compared with a twin that also has a repo rate 2 points higher. `fiscal_by_tax` is compared with a twin that has a 0% deficit limit.

Things worth knowing:

- **A GST rise and an income tax rise of similar size cost about the same number of jobs, but only the income tax lowers prices.** Firms pass part of the GST on, which offsets the fall from weaker demand.
- **India's real tax slabs collect almost nothing in Eco**, about 0.2% of pay. Very few simulated workers earn over ₹12 lakh, so switching them on acts as a large tax cut.
- **A strict deficit limit makes slumps worse.** In a test slump, unemployment rose 2.2 points with a 1.5% limit and 1.9 points without one (8 runs, no margin worked out). With no extra public spending in slumps it rose 3.1 points.
- **The RBI rule steadied inflation but not jobs.** Over ten years its ups and downs fell from 0.95 to 0.78 points, while unemployment's stayed at 0.9 (8 runs). A stronger reaction to jobs did not help, because the rate acts with a delay.
- **RBI bond buying does very little here**, because it can only move the overnight rate by 0.25 points.

## Is it correct?

| Check | Result |
| --- | --- |
| Defaults give the same numbers as `main` | Pass: 132 months, every series identical, with and without fintech lenders |
| Money adds up at 8 extreme mixes of settings, for 5 years | Pass |
| Taxes, spending, welfare and interest add up to what the government borrowed | Pass, every month without a bank rescue |
| Slab tax matches the published slabs | Pass |
| Spending and welfare raise jobs; taxes, CRR, SLR and a higher repo rate lower them | Pass |
| Change in output per rupee matches a published estimate | **Partly, see below** |

Change in first-year output for each rupee of tax or spending, against [NIPFP working paper 125](https://nipfp.org.in/media/documents/WP_2013_125.pdf):

| Change | Eco | Published |
| --- | --- | --- |
| Day-to-day spending | +1.68 (±0.05) | +0.99 |
| Public works | +1.70 (±0.04) | +2.45 |
| Cash to poor households | +2.12 (±0.15) | +0.98 |
| Income tax | -1.62 (±0.02) | -1.01 |
| GST | -1.45 (±0.03) | -1.08 |
| Profit tax | -1.04 (±0.09) | -1.02 |

An [RBI study](https://www.rbi.org.in/Scripts/PublicationsView.aspx?id=21036) puts total spending at 0.72 and capital spending at 1.32, so Eco is above that too. Eco's effect also keeps growing: a permanent 1% of GDP in extra spending adds about 1.7% to output in year 1 and 3% in year 2. One likely reason is that nothing is imported, so every rupee stays inside the country. This comes from the core model, not from these levers.

## Hooks in `world.py`

Every line is marked `# hook: policy`. In the order they run:

| Where | Call | Order |
| --- | --- | --- |
| start of file | `from . import policy` |  |
| end of `__init__` | `policy.setup(self)` | After `gdp_smooth` is set, before `audit()` |
| `calibrate()` | `self.pol.calm = True` and `False` | Around the whole loop. The rate rule, repo shift, bond buying and limits wait until it ends |
| top of `step()` | `policy.set_repo` | Before `if repo is None` picks last month's rate |
| after `money_repo` is set | `policy.call_gap`, `policy.credit_scale` | Adds the overnight gap to the three rates. Any new lending rate should include `call` |
| before workers quit | `policy.end_public_jobs` | Before anything reads `job` |
| after firms hire | `policy.public_jobs` | Before `unemployed` is counted |
| after `self.stock += made` | `policy.infrastructure` | Adds the extra output to stock |
| after `self.slack` is set | `policy.still_looking` |  |
| after `tax = p.income_tax * pay` | `policy.income_tax` | Before pay reaches households |
| after `gift = ...` | `policy.welfare` | Before the gift is paid. Other cash support can be added to `gift` in the same place |
| before new loans are booked | `new_home, new_pers` times `scale` | Before loans are added to balances |
| after `public = ...` | `policy.public_spending` | Before `block` is summed |
| after firms' `borrow = ...` | `borrow` times `scale` | Before `invest` is summed |
| after `self._last_other = earned.copy()` | `policy.gst_by_item` | After households have paid for shopping |
| after prices are set | `policy.price_factor` | Must be the last change to `self.price[change]` |
| after `bond_rate = ...` | `policy.bond_rate` | Before the coupon is paid |
| after dividends are paid | `policy.month_end` | Before the government borrows for the month |
| before `short = ...` | `policy.trade_bonds` | Before banks top up reserves |
| after `row` is built | `policy.close` | After every payment that touches `gov_cash`, `bond` or `rb_bond` |

## New monthly outputs

| Name | Meaning | Unit |
| --- | --- | --- |
| `gov_deficit` | Government deficit, last 12 months | % of GDP |
| `gov_debt` | Government debt | % of GDP |
| `gov_taxes` | Tax collected | % of GDP |
| `gov_income_tax` | Income and dividend tax collected | % of GDP |
| `gov_gst` | GST collected | % of GDP |
| `gov_profit_tax` | Profit tax collected | % of GDP |
| `gov_welfare` | Cash support paid | % of GDP |
| `gov_interest` | Interest paid by the government | % of GDP |
| `gov_primary_deficit` | Deficit before interest | % of GDP |
| `gov_tighten` | Cuts or tax rises forced by a limit | % of GDP |
| `inflation` | Inflation, last 12 months | % |
| `bond_rate` | Average rate on government debt | % |
| `call_gap` | Overnight rate above repo | points |
| `rbi_bonds` | Government bonds held by the RBI | % of GDP |
| `infrastructure` | Extra public works in place | % of GDP |
| `public_workers` | Workers in public jobs | % of workers |
| `gov_other` | Deficit not explained by the lines above. Zero unless a bank is rescued or another feature moves government money | % of GDP |

## Notes for merging

- **Pass no rate to use the RBI rule.** `step(0.055)` fixes the rate and beats the rule. `repo_shift` works either way.
- **Change levers after `calibrate()`.** A lever set when the world is built becomes part of the normal world, and calibration adjusts public spending to offset it.
- **Do not make `inflation_trend` a lever.** Public spending and cash support use it as `(1 + trend) ** years`, so changing it in a running world makes them jump at once. Use `rbi_target` instead.
- **GST is charged once,** on what households finally buy, so sales between firms are not taxed.
- **Public workers have `job == -4`** for the month and return to -1 before the next round of hiring. They are not counted as unemployed. Their work is not counted in output.
- **Payments that other features make to or from `gov_cash`** show up in `gov_other` and in the deficit.
- **After trade is merged, run `python -m eco.policy_experiment` again.** Imports should bring the change per rupee closer to the published figures.
- **Speed:** a month at 100,000 citizens takes the same time as before, about 0.011 seconds.

## Still wrong or guessed

- The change per rupee is too large, as shown above.
- Government debt starts near 11% of GDP, tax near 8% and the deficit near 0.5%. The IMF put India's [combined deficit at 7.9% for 2024-25](https://www.imf.org/-/media/files/publications/cr/2025/english/1indea2025003-source-pdf.pdf.md), and the RBI study projected debt at 83.6% for 2026-27. Read debt and deficit results as changes, not levels.
- All goods share one price, so a GST cut on essentials reaches households as money back, not as a lower price.
- Jobless pay and basic income do not make anyone work less.
- The rate rule's weights are textbook values, not fitted to the RBI. A higher SLR limits lending but does not make banks buy more bonds.
- Tax evasion, separate central and state budgets, and bond price losses are missing.
