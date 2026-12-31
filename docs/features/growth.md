# Growth, building, saving and late payments

Before this step Eco grew only through prices and a few more workers. Households spent 88% of GDP, because nobody had a reason to build or save. This part fixes that. It is on in the full economy and off in `Params()`. The code is in `eco/growth.py`.

## What it does

- **Growth.** Each worker makes 5.5% more every year. Wages, budgets and asset values rise with prices plus growth. Machines, homes and stores have to be added all the time just to keep up, so there is something to invest for.
- **Household building.** Households with money left after basic needs put part of it into homes and tools.
- **Savings outside banks.** Another part goes to provident funds, insurance and small savings, which the government borrows. A down payment for a home may use them.
- **Public building.** The state orders roads, power and offices from builders, 4.2% of GDP.
- **Taxes on goods** of 9% of GDP, on everything firms sell at home.
- **Late payments without hardship.** Some borrowers stop paying although they have money: a dispute, a failed payment, a move. A heavy EMI and a jobless worker at home make it more likely. 45% of them resume each month.
- **Large loans are shared between banks.** The RBI does not let a bank lend one group of companies more than 20% of its core capital. Eco kept each firm's loan at one bank, so one closing firm could sink a bank in a calm world. Now other banks carry the loss above the limit.

## How growth is counted

The model counts goods in units that one worker of the first month could make. Inside a month nothing changes. The monthly row turns units back into real goods and prices with `w.tech`. Every rupee still moves between accounts, and `audit()` still passes every month.

## Where the numbers come from

| Setting | Value | Source |
| --- | --- | --- |
| `growth` | 5.5% a year | Guess, from GDP growth of 6.5% to 7.7% less about 1% more workers |
| `public_invest`, `home_build`, `wear` | 4.2%, 10.7% of GDP, 4.9% a year | [MoSPI, 2024-25](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/feb/doc2026227806401.pdf); the last two are derived from it |
| `capital_months`, `markup`, `product_tax` | 24.5, 1.0, 9% | Tuned to investment by companies, employees' pay and product taxes in the same document |
| `self_share`, `self_pay` | 56%, 0.8 | Jobs survey (PLFS), 2025 |
| `outside_debt` | 50% of GDP | [RBI, household assets, March 2025](https://www.rbi.org.in/scripts/PublicationsView.aspx?id=23423) |
| `large_exposure` | 20% | [RBI Large Exposures Framework](https://rbi.org.in/Scripts/NotificationUser.aspx?Id=11573) |
| `late_home`, `late_personal`, `late_fintech`, `late_cure` | 1.5, 0.5, 4.0, 45% | Tuned to late loans, CRIF and FACE |
| `transfer`, `transfer_reach` | Rs 5,300 a month, poorest 40% | Tuned to a government deficit of 7.4% to 8.1% of GDP (step 16) |
| `indebted`, `emi_limit`, `personal_term`, `bank_payout` | 42%, 60%, 84 months, 35% | Guesses |

## Levers

`growth`, `public_invest` and `late_cure` are on the website. `docs/features/growth.levers.json` holds their text.

## Tested

`tests/test_growth.py`: output grows about 6% a year, spending is split as in India, nothing changes when growth is off, savings outside banks are owed by the state, faster resuming means fewer bad loans, and sharing a large loss makes no money. In 24 calm worlds followed for five years no bank failed.

## Doubts

- Growth never slows down or speeds up on its own. Investment does not make workers more productive.
- Households' tools and family workshops are counted as homes or used up at once.
- The interest on provident funds and small savings is paid by the government at one rate.
- Building by the state starts slowly, because builders have to hire first. See the [validation report](validation.md).
