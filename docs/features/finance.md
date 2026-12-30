# Banks, homes, shares and payments

**Eco now has lending between banks, capital rules, bank runs and failures, a housing market, a share market, UPI payments and two new rules for fintech lenders. Together they add 24 settings, including the on switch. In 12 paired runs the main levers push the economy in the expected direction, and money adds up at extreme settings. Eco reacts too strongly to bank capital rules, and its housing market leans heavily on the loan limit.**

The feature is off by default. With it off, Eco gives exactly the same numbers as `main`, with and without fintech lenders. Build the world with `Params(finance=True)`, and add `fintech=True` for the three fintech levers.

## What this adds

- **Banks:** a capital goal made of the minimum, two buffers and a voluntary cushion. Banks below it lend less and pay out less. Banks short of cash borrow from each other, then from the RBI, then sell bonds at a loss.
- **Failures:** weak banks lose deposits. A failed bank costs other banks money, and the rest is paid by the state or by depositors above the insurance limit.
- **Homes:** owners, prices, sales, new building, down payments, stamp duty and forced sales after a default.
- **Shares:** a market price that depends on profits, interest rates, foreign money and recent moves. Owners spend more when homes or shares gain value.
- **Payments:** households choose UPI or cash. Fees, outages and the cost of cash reach shops and buyers.
- **Fintech lenders:** a cap on their interest rate, and bank-data sharing that lets the trained credit model judge applicants.

## Levers

Values are shown in the unit named in the label. "Scenario" marks a what-if with no real-world default to look up.

| Parameter | Label | Default | Values to try | What it does | Source |
| --- | --- | --- | --- | --- | --- |
| `finance` | Homes, shares, UPI and bank rules | off | off, on | Turns this whole feature on. Build the world with it on, because it cannot be switched on later. | switch |
| `capital_min` | Minimum bank capital (%) | 9 | 7, 9, 11, 13 | Capital banks must hold against their loans. A higher minimum makes banks lend less until they have saved enough profit. | [published](https://www.iibf.org.in/documents/BASEL-III.pdf) |
| `ccyb` | Extra capital buffer in good times (%) | 0 | 0, 1, 2.5 | An extra buffer the RBI can switch on. It works like a higher minimum. India has not switched it on. | [published](https://newsonair.gov.in/rbi-says-not-activating-countercyclical-capital-buffer/) |
| `rw_home` | Risk weight on home loans (%) | 35 | 20, 35, 50, 75 | How much capital a home loan uses up. A higher weight leaves banks room for fewer loans of every kind. | [published](https://www.bis.org/publ/cgfs69_in.pdf) |
| `rw_personal` | Risk weight on personal loans (%) | 125 | 100, 125, 150, 200 | How much capital a personal loan uses up. A higher weight leaves banks room for fewer loans of every kind. | [published](https://www.khaitanco.com/thought-leadership/relief-for-NBFCs-and-Microfinance-Institutions) |
| `rw_firm` | Risk weight on business loans (%) | 100 | 80, 100, 120, 150 | How much capital a business loan uses up. | guess |
| `rw_fintech` | Risk weight on bank loans to fintech lenders (%) | 100 | 75, 100, 125, 150 | How much capital banks need when they fund fintech lenders. Effects are small because these loans are a small part of banking. | guess |
| `interbank_freeze` | Lending between banks dries up (% of normal) | 0 | 0, 50, 100 | Banks that run short can borrow less from other banks and go to the RBI instead. Alone it changes very little. | scenario |
| `last_resort` | Cash shortages the RBI covers (%) | 100 | 0, 50, 100 | Below 100%, a bank that is short of cash has to sell bonds in a hurry, at a loss. | scenario |
| `bailout` | Failed bank's losses paid by the state (%) | 100 | 0, 50, 100 | Below 100%, depositors above the insurance limit lose money when a bank fails. It only matters when a bank fails. | scenario |
| `insured_limit` | Deposit insurance limit (Rs) | 500,000 | 100,000, 500,000, 1,000,000 | Savings up to this limit are safe when a bank fails. It only matters when a bank is weak or fails. | [published](https://dicgc.org.in/sites/default/files/2026-05/safety-net-dicgc-newsletter-issue-5.pdf) |
| `ltv_max` | Largest home loan (% of home price) | 80 | 60, 70, 80, 90 | A lower limit means buyers need more savings first, so fewer homes are sold and prices fall. | [published](https://www.bis.org/publ/cgfs69_in.pdf) |
| `stamp_duty` | Stamp duty on home purchases (%) | 6 | 0, 3, 6, 10 | Tax buyers pay up front. A higher rate means more savings are needed and fewer homes are sold. | guess |
| `foreclosure` | Defaulted homes the bank sells (%) | 30 | 0, 30, 60, 100 | Banks sell the home at a discount to get their money back. Few homes are lost in normal times, so it matters little. | guess |
| `foreign_flow` | Foreign buying of shares (% of market a month) | 0 | -1, -0.5, 0, 0.5, 1 | Foreign buying lifts share prices, and selling cuts them. Owners then spend more or less. | scenario |
| `equity_premium` | Extra return investors want from shares (% a year) | 5 | 4, 5, 7 | When investors are more nervous they want a higher return, so shares get cheaper. | guess |
| `stock_tax` | Tax on share trades (%) | 0.1 | 0, 0.1, 0.5, 1 | A higher tax raises money from traders and cuts how often shares change hands. | [published](https://groww.in/blog/what-is-stt) |
| `trend_chasers` | Investors who follow recent price moves | 0.5 | 0, 0.5, 0.8 | More of them makes share prices swing more. It does not change the average. | guess |
| `upi_mdr` | UPI fee paid by shops (%) | 0 | 0, 0.3, 1, 2 | Shops pay it out of profit, so they invest less, and some stop taking UPI. | [published](https://yourstory.com/2026/11/upi-was-never-free-but-is-its-new-merchant-fee-fair) |
| `upi_user_fee` | UPI fee paid by customers (%) | 0 | 0, 0.2, 0.5, 1 | People leave UPI for cash when it costs money. | [published](https://www.businesstoday.in/india/story/upi-fee-backlash-3-in-4-users-say-they-will-stop-using-platform-if-transaction-charges-are-imposed-525210-2026-04-11) |
| `upi_outage` | Time UPI is down (% of the month) | 0 | 0, 5, 20, 50 | Some purchases are made in cash, some are put off and some are lost. | scenario |
| `cash_cost` | Shops' cost of handling cash (% of cash sales) | 0.5 | 0, 0.5, 1 | What shops spend on counting, moving and guarding cash. | guess |
| `fintech_rate_cap` | Highest rate fintech lenders may charge (% a year) | 100 | 15, 18, 21, 100 | A low cap means lenders turn down risky borrowers. 100% means no cap. | scenario |
| `data_sharing` | Loan applicants who share bank data (%) | 0 | 0, 50, 100 | Lenders use the trained credit model on people who share their data, and approve safer borrowers. | scenario |

The same list, for the website, is in `finance.levers.json`. Another 36 dials shape these levers. They are in the finance block at the end of `eco/params.py`, each marked PUBLISHED, TUNED or GUESS. Most are guesses.

## What each lever does

Average of the second year against a twin world without the change, 12 paired runs of 100,000 citizens with `finance` and `fintech` on. Brackets show the 95% margin. "Missed EMI" is the number of households that miss one. In this table levers are in the simulator's own units, so 0.11 means 11%.

| Change | Set to | output % | unemployment pts | missed EMI % | new loans % | home price % | share price % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `repo` | 0.035 | +2.1 (±0.1) | -0.9 (±0.1) | -8.2 (±0.5) | +5.7 (±0.3) | +0.9 (±0.0) | +2.1 (±0.1) |
| `repo` | 0.075 | -1.9 (±0.1) | +0.9 (±0.0) | +9.1 (±0.7) | -5.8 (±0.3) | -0.9 (±0.0) | -2.2 (±0.2) |
| `repo` | 0.095 | -4.0 (±0.1) | +1.8 (±0.1) | +18.2 (±0.9) | -11.1 (±0.3) | -2.0 (±0.0) | -4.3 (±0.2) |
| `capital_min` | 0.07 | +2.1 (±0.1) | -0.8 (±0.1) | -7.6 (±0.7) | +2.4 (±0.2) | +0.8 (±0.0) | +9.2 (±0.2) |
| `capital_min` | 0.11 | -2.6 (±0.1) | +0.9 (±0.1) | +9.9 (±0.7) | -3.9 (±0.2) | -0.8 (±0.0) | -9.1 (±0.3) |
| `capital_min` | 0.13 | -5.0 (±0.1) | +1.7 (±0.1) | +18.5 (±0.8) | -9.8 (±0.2) | -1.5 (±0.0) | -11.0 (±0.7) |
| `ccyb` | 0.01 | -1.3 (±0.0) | +0.4 (±0.0) | +5.0 (±0.5) | -1.7 (±0.2) | -0.4 (±0.0) | -5.3 (±0.1) |
| `ccyb` | 0.025 | -3.3 (±0.1) | +1.2 (±0.0) | +12.2 (±0.6) | -5.2 (±0.2) | -0.9 (±0.0) | -10.0 (±0.5) |
| `rw_home` | 0.2 | +1.0 (±0.1) | -0.4 (±0.1) | -3.2 (±0.6) | +1.1 (±0.3) | +0.4 (±0.0) | +4.2 (±0.1) |
| `rw_home` | 0.5 | -1.2 (±0.1) | +0.4 (±0.0) | +4.4 (±0.4) | -1.5 (±0.3) | -0.4 (±0.0) | -5.0 (±0.1) |
| `rw_home` | 0.75 | -3.2 (±0.1) | +1.1 (±0.0) | +11.6 (±0.6) | -4.6 (±0.3) | -0.8 (±0.0) | -10.1 (±0.5) |
| `rw_personal` | 1 | +2.3 (±0.1) | -0.8 (±0.0) | -7.8 (±0.5) | +2.5 (±0.2) | +0.9 (±0.0) | +10.1 (±0.2) |
| `rw_personal` | 1.5 | -2.8 (±0.1) | +1.0 (±0.0) | +10.5 (±0.5) | -4.0 (±0.2) | -0.8 (±0.0) | -9.5 (±0.4) |
| `rw_personal` | 2 | -6.1 (±0.1) | +2.2 (±0.0) | +22.8 (±0.8) | -13.7 (±0.2) | -1.8 (±0.0) | -11.1 (±0.7) |
| `rw_firm` | 0.8 | +1.0 (±0.1) | -0.3 (±0.0) | -3.5 (±0.5) | +1.2 (±0.2) | +0.4 (±0.0) | +4.3 (±0.1) |
| `rw_firm` | 1.2 | -1.1 (±0.1) | +0.4 (±0.0) | +4.2 (±0.4) | -1.4 (±0.3) | -0.4 (±0.0) | -4.9 (±0.2) |
| `rw_firm` | 1.5 | -2.9 (±0.1) | +1.0 (±0.0) | +10.7 (±0.7) | -4.3 (±0.2) | -0.8 (±0.0) | -9.6 (±0.4) |
| `rw_fintech` | 0.75 | +0.1 (±0.1) | -0.0 (±0.1) | +0.2 (±0.6) | +0.0 (±0.2) | +0.0 (±0.0) | +0.2 (±0.1) |
| `rw_fintech` | 1.25 | -0.0 (±0.1) | -0.0 (±0.1) | +0.2 (±0.6) | -0.0 (±0.2) | -0.0 (±0.0) | -0.2 (±0.1) |
| `rw_fintech` | 1.5 | -0.1 (±0.1) | +0.0 (±0.0) | +0.6 (±0.5) | -0.2 (±0.2) | -0.0 (±0.0) | -0.5 (±0.1) |
| `interbank_freeze` | 0.5 | -0.0 (±0.1) | -0.0 (±0.0) | +0.0 (±0.5) | -0.1 (±0.2) | -0.0 (±0.0) | -0.0 (±0.1) |
| `interbank_freeze` | 1 | +0.0 (±0.1) | -0.0 (±0.0) | +0.3 (±0.5) | -0.0 (±0.2) | -0.0 (±0.0) | -0.0 (±0.1) |
| `last_resort` | 0.5 | +0.1 (±0.1) | -0.1 (±0.0) | -0.1 (±0.5) | +0.3 (±0.2) | +0.0 (±0.0) | -0.2 (±0.1) |
| `last_resort` | 0 | +0.2 (±0.1) | -0.1 (±0.1) | -0.5 (±0.5) | +0.5 (±0.2) | +0.0 (±0.0) | -0.2 (±0.1) |
| `ltv_max` | 0.6 | -3.4 (±0.2) | +1.5 (±0.1) | +19.8 (±1.5) | -13.6 (±0.6) | -8.0 (±0.1) | +3.0 (±0.3) |
| `ltv_max` | 0.7 | -2.2 (±0.1) | +1.0 (±0.1) | +12.9 (±1.0) | -9.1 (±0.3) | -5.2 (±0.1) | +1.9 (±0.2) |
| `ltv_max` | 0.9 | +4.4 (±0.2) | -2.0 (±0.1) | -21.4 (±1.4) | +19.0 (±1.0) | +9.1 (±0.3) | -3.8 (±0.2) |
| `stamp_duty` | 0 | +2.5 (±0.2) | -1.1 (±0.1) | -12.4 (±1.1) | +8.6 (±0.6) | +5.0 (±0.1) | -1.9 (±0.1) |
| `stamp_duty` | 0.03 | +1.1 (±0.1) | -0.5 (±0.1) | -5.8 (±0.9) | +3.8 (±0.4) | +2.3 (±0.1) | -0.9 (±0.1) |
| `stamp_duty` | 0.1 | -1.1 (±0.1) | +0.5 (±0.0) | +6.1 (±0.5) | -4.0 (±0.3) | -2.5 (±0.0) | +0.9 (±0.1) |
| `foreclosure` | 0 | +0.0 (±0.0) | -0.0 (±0.0) | +0.1 (±0.4) | -0.1 (±0.1) | +0.0 (±0.0) | -0.0 (±0.0) |
| `foreclosure` | 0.6 | -0.0 (±0.0) | +0.0 (±0.0) | +0.1 (±0.2) | -0.0 (±0.2) | -0.0 (±0.0) | -0.0 (±0.0) |
| `foreclosure` | 1 | +0.0 (±0.0) | -0.0 (±0.0) | +0.0 (±0.3) | +0.1 (±0.2) | -0.0 (±0.0) | -0.1 (±0.0) |
| `emi_limit` | 0.4 | -3.4 (±0.1) | +1.2 (±0.1) | +10.9 (±0.6) | -15.4 (±0.4) | -1.7 (±0.0) | +6.0 (±0.3) |
| `emi_limit` | 0.6 | +2.2 (±0.1) | -0.8 (±0.1) | -6.2 (±0.4) | +8.7 (±0.3) | +1.4 (±0.0) | -3.2 (±0.2) |
| `house_momentum` | 0.8 | +0.0 (±0.0) | -0.0 (±0.0) | +0.2 (±0.3) | -0.0 (±0.2) | +0.1 (±0.0) | -0.0 (±0.1) |
| `house_momentum` | 0.95 | +0.0 (±0.1) | -0.0 (±0.0) | +0.0 (±0.4) | +0.0 (±0.2) | -0.1 (±0.1) | +0.0 (±0.1) |
| `foreign_flow` | -0.01 | -2.2 (±0.2) | +0.8 (±0.1) | +8.3 (±0.8) | -1.3 (±0.3) | -0.2 (±0.0) | -40.1 (±0.1) |
| `foreign_flow` | -0.005 | -1.2 (±0.1) | +0.5 (±0.1) | +4.8 (±0.8) | -0.8 (±0.3) | -0.1 (±0.0) | -22.5 (±0.1) |
| `foreign_flow` | 0.005 | +1.6 (±0.1) | -0.6 (±0.1) | -5.6 (±0.6) | +0.9 (±0.2) | +0.1 (±0.0) | +28.9 (±0.1) |
| `foreign_flow` | 0.01 | +3.6 (±0.3) | -1.3 (±0.1) | -12.2 (±1.1) | +2.2 (±0.3) | +0.3 (±0.0) | +65.8 (±0.2) |
| `stock_tax` | 0 | +0.1 (±0.1) | -0.1 (±0.0) | -0.5 (±0.4) | +0.1 (±0.2) | +0.0 (±0.0) | -0.1 (±0.1) |
| `stock_tax` | 0.005 | -0.3 (±0.1) | +0.1 (±0.0) | +1.2 (±0.5) | -0.4 (±0.1) | -0.1 (±0.0) | -0.1 (±0.5) |
| `stock_tax` | 0.01 | -0.6 (±0.1) | +0.2 (±0.1) | +2.3 (±0.7) | -0.6 (±0.2) | -0.1 (±0.0) | -0.2 (±0.9) |
| `equity_premium` | 0.04 | +0.9 (±0.1) | -0.3 (±0.0) | -3.3 (±0.4) | +0.5 (±0.3) | +0.1 (±0.0) | +16.3 (±0.1) |
| `equity_premium` | 0.07 | -1.2 (±0.1) | +0.4 (±0.0) | +4.5 (±0.5) | -0.8 (±0.3) | -0.1 (±0.0) | -22.1 (±0.1) |
| `trend_chasers` | 0 | +0.1 (±0.1) | -0.1 (±0.1) | -0.3 (±0.9) | -0.0 (±0.2) | +0.0 (±0.0) | -0.1 (±1.9) |
| `trend_chasers` | 0.8 | +0.0 (±0.1) | -0.0 (±0.1) | +0.2 (±0.5) | -0.1 (±0.2) | -0.0 (±0.0) | +0.4 (±1.7) |
| `upi_mdr` | 0.003 | +0.1 (±0.0) | -0.1 (±0.0) | -0.2 (±0.3) | +0.0 (±0.2) | +0.0 (±0.0) | -0.1 (±0.1) |
| `upi_mdr` | 0.01 | +0.2 (±0.1) | -0.1 (±0.0) | -0.7 (±0.6) | +0.0 (±0.2) | +0.1 (±0.0) | -0.3 (±0.1) |
| `upi_mdr` | 0.02 | +0.3 (±0.0) | -0.2 (±0.0) | -1.6 (±0.5) | +0.1 (±0.2) | +0.1 (±0.0) | -0.4 (±0.1) |
| `upi_user_fee` | 0.002 | +0.1 (±0.1) | -0.1 (±0.0) | +0.1 (±0.5) | +0.1 (±0.2) | +0.0 (±0.0) | -0.1 (±0.1) |
| `upi_user_fee` | 0.005 | +0.2 (±0.1) | -0.2 (±0.0) | -0.2 (±0.4) | +0.1 (±0.2) | +0.1 (±0.0) | -0.3 (±0.1) |
| `upi_user_fee` | 0.01 | +0.2 (±0.1) | -0.1 (±0.1) | +0.3 (±0.5) | +0.1 (±0.2) | +0.1 (±0.0) | -0.6 (±0.1) |
| `upi_outage` | 0.05 | -0.6 (±0.1) | +0.2 (±0.0) | -0.5 (±0.6) | -0.5 (±0.3) | -0.1 (±0.0) | +0.7 (±0.1) |
| `upi_outage` | 0.2 | -2.7 (±0.1) | +0.9 (±0.0) | -0.8 (±0.7) | -1.7 (±0.2) | -0.6 (±0.0) | +3.1 (±0.2) |
| `upi_outage` | 0.5 | -7.2 (±0.1) | +2.4 (±0.1) | +4.2 (±1.0) | -4.6 (±0.4) | -1.5 (±0.0) | +7.6 (±0.2) |
| `cash_cost` | 0 | -0.1 (±0.1) | +0.0 (±0.0) | +0.3 (±0.5) | -0.3 (±0.2) | -0.0 (±0.0) | +0.0 (±0.1) |
| `cash_cost` | 0.01 | +0.1 (±0.1) | -0.1 (±0.0) | -0.2 (±0.6) | -0.0 (±0.2) | +0.0 (±0.0) | -0.1 (±0.1) |
| `fintech_rate_cap` | 0.15 | +0.2 (±0.1) | -0.1 (±0.0) | -5.2 (±0.5) | +0.3 (±0.2) | -0.0 (±0.0) | -0.1 (±0.1) |
| `fintech_rate_cap` | 0.18 | +0.2 (±0.0) | -0.1 (±0.0) | -3.8 (±0.5) | +0.4 (±0.2) | +0.0 (±0.0) | -0.2 (±0.1) |
| `fintech_rate_cap` | 0.21 | +0.1 (±0.0) | -0.0 (±0.0) | -1.3 (±0.5) | +0.1 (±0.2) | +0.0 (±0.0) | -0.1 (±0.1) |
| `data_sharing` | 0.5 | +0.0 (±0.0) | -0.0 (±0.0) | -3.0 (±0.5) | -0.1 (±0.2) | +0.0 (±0.0) | -0.0 (±0.1) |
| `data_sharing` | 1 | +0.1 (±0.1) | -0.0 (±0.0) | -5.5 (±0.6) | -0.0 (±0.3) | -0.0 (±0.0) | +0.0 (±0.1) |
| `home_margin` | 0.015 | -0.0 (±0.1) | -0.0 (±0.0) | -0.0 (±0.5) | +0.2 (±0.2) | +0.1 (±0.0) | -2.2 (±0.1) |
| `home_margin` | 0.04 | +0.1 (±0.1) | -0.0 (±0.0) | +0.2 (±0.5) | -0.2 (±0.2) | -0.2 (±0.0) | +3.2 (±0.1) |
| `personal_margin` | 0.06 | +0.5 (±0.1) | -0.2 (±0.0) | -2.8 (±0.6) | +2.3 (±0.3) | +0.1 (±0.0) | -3.8 (±0.1) |
| `personal_margin` | 0.13 | -0.7 (±0.1) | +0.2 (±0.0) | +4.1 (±0.5) | -3.8 (±0.3) | -0.2 (±0.0) | +5.0 (±0.2) |
| bank hit, state pays |  | -2.3 (±0.4) | +0.8 (±0.1) | +8.2 (±2.0) | -4.9 (±1.1) | -1.3 (±0.3) | -3.7 (±0.5) |
| bank hit, depositors pay |  | -3.4 (±0.7) | +1.2 (±0.2) | +13.3 (±3.0) | -6.3 (±1.4) | -1.6 (±0.3) | -3.4 (±0.4) |
| bank hit, depositors pay, insurance 1 lakh |  | -3.5 (±0.7) | +1.2 (±0.3) | +13.3 (±3.2) | -6.0 (±1.4) | -1.6 (±0.3) | -3.9 (±0.5) |
| bank loses half its capital |  | -2.6 (±0.6) | +0.8 (±0.2) | +9.6 (±2.5) | -4.6 (±1.0) | -1.5 (±0.3) | -3.3 (±0.6) |
| home prices fall 30% |  | +0.1 (±0.1) | -0.1 (±0.0) | -6.5 (±0.8) | +1.6 (±0.3) | -9.4 (±0.1) | +1.3 (±0.1) |
| share prices fall 40% |  | +0.5 (±0.1) | -0.3 (±0.1) | -1.9 (±0.7) | -0.0 (±0.2) | -0.2 (±0.0) | +3.5 (±0.1) |

What stands out:

- **A repo rate of 9.5% instead of 5.5%** cuts output 4.0% and share prices 4.3% in the second year, and adds 1.8 points to unemployment.
- **Capital rules are costly.** Raising the minimum from 9% to 11% cuts new loans by 3.9% and output by 2.6%.
- **The loan limit moves the housing market most.** Allowing 90% loans instead of 80% raises home prices 9%.
- **One bank failing does not spread** with only finance on: every bank-hit run had exactly one failure. With every feature on it sometimes does (see below). If depositors pay instead of the state, output falls 3.4% instead of 2.3%, but the error margins touch.
- **Data sharing cuts fintech losses by about 62%** with no visible effect on the wider economy. A 15% rate cap cuts them by 57%, but lenders also make 7% fewer loans.
- **Some levers do almost nothing alone:** `interbank_freeze`, `last_resort`, `foreclosure`, `rw_fintech`, `trend_chasers` and `house_momentum`. They matter only when banks are already short of cash or prices are already moving.

## Checked against published numbers

| Check | Eco | Published | Verdict |
| --- | --- | --- | --- |
| Lending when required capital rises 1 point | about -2% to -2.5% | [-2.3% to -4.5%](https://dspace.mit.edu/handle/1721.1/136646) | Near the low end. Partly built in: `capital_squeeze` uses this study |
| Home prices when the loan limit loosens 10 points | +5% to +9% | [+4% to +7%](https://www.imf.org/-/media/files/publications/wp/2020/english/wpiea2020291-print-pdf.pdf.md) | At or above the range |
| Market value per 1 of foreign money | 5 | [about 5](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3686935) | Built in, so not evidence |
| UPI users lost at a 0.5% customer fee | about 70% of them | [75% say they would stop](https://www.businesstoday.in/india/story/upi-fee-backlash-3-in-4-users-say-they-will-stop-using-platform-if-transaction-charges-are-imposed-525210-2026-04-11) | Tuned to match, so not evidence |
| Share prices when the repo rate rises 1 point | about -1.8% in the first year | about -2% on the day, my reading of [an RBI study](https://rbi.org.in/Scripts/PublicationsView.aspx?id=22443) | Tuned to match through `rate_belief`, so not evidence |

## Where it is weak

- **Capital rules hit output too hard**, about 1.3% for each point. Everyone in Eco depends on bank loans, with no bond market to turn to.
- **Home prices follow the repo rate only a little**, about -1% for a 2-point rise. I found no Indian figure to check this against.
- **Investment rises in some slumps.** `main` does this too with finance off: firms with weaker sales need less cash for wages.
- **Crashes bounce back.** A 40% share crash cuts output 1.2% in year one and lifts it 0.5% in year two, because owners get used to the new level.
- **Fees on UPI slightly raise output**, by 0.3% at most, although shops invest up to 7% less. The fees pay for services that count as output. Shops do not raise prices to cover them.
- **Simplifications.** Resold homes are taken in small slices from all owners without loans. Homes bought with cash affect prices only. Foreign share trades move prices but no money crosses the border. Borrowers and firms stay with their bank during a run.
- **One extreme mix is unrealistic.** With a full EMI holiday, longer EMIs and 90% home loans together, unemployment falls to zero and household debt reaches 64% of GDP.

## With every feature on

8 paired runs of 40,000 citizens with `people`, `open_economy`, `sectors`, `finance` and `fintech` on. Second year, with 95% margins.

| Change | Set to | output % | unemployment pts | missed EMI % | home price % | share price % |
| --- | --- | --- | --- | --- | --- | --- |
| `repo` | 0.035 | +1.6 (±0.5) | -1.0 (±0.3) | -7.6 (±1.9) | +0.9 (±0.0) | +1.5 (±0.5) |
| `repo` | 0.095 | -3.6 (±0.7) | +2.0 (±0.2) | +14.1 (±1.4) | -1.8 (±0.1) | -3.6 (±1.2) |
| `capital_min` | 0.11 | -1.7 (±0.3) | +0.5 (±0.1) | +4.5 (±1.0) | -0.7 (±0.1) | -7.2 (±0.7) |
| `rw_personal` | 1.5 | -1.6 (±0.3) | +0.4 (±0.1) | +4.1 (±1.4) | -0.6 (±0.1) | -7.2 (±0.8) |
| `ccyb` | 0.025 | -2.2 (±0.3) | +0.6 (±0.2) | +6.5 (±1.5) | -0.8 (±0.1) | -8.3 (±0.7) |
| `ltv_max` | 0.7 | -0.9 (±0.3) | +0.4 (±0.2) | +6.2 (±1.2) | -4.1 (±0.2) | +0.9 (±0.2) |
| `ltv_max` | 0.9 | +1.2 (±0.4) | -0.5 (±0.3) | -9.2 (±2.4) | +6.5 (±0.4) | -0.3 (±0.7) |
| `stamp_duty` | 0.0 | +0.7 (±0.2) | -0.3 (±0.1) | -6.1 (±1.1) | +3.6 (±0.2) | -0.2 (±0.7) |
| `stamp_duty` | 0.1 | -0.5 (±0.3) | +0.2 (±0.1) | +3.1 (±1.4) | -1.9 (±0.1) | +0.5 (±0.5) |
| `foreign_flow` | -0.01 | -1.9 (±0.3) | +0.6 (±0.1) | +5.4 (±0.9) | -0.2 (±0.0) | -40.1 (±0.3) |
| `foreign_flow` | 0.01 | +2.8 (±0.2) | -0.8 (±0.1) | -8.5 (±1.1) | +0.2 (±0.0) | +66.6 (±0.6) |
| `equity_premium` | 0.07 | -1.1 (±0.2) | +0.3 (±0.1) | +2.9 (±0.6) | -0.1 (±0.0) | -22.2 (±0.3) |
| `stock_tax` | 0.01 | -0.4 (±0.2) | +0.1 (±0.2) | +1.2 (±1.3) | -0.1 (±0.0) | -0.0 (±1.4) |
| `upi_mdr` | 0.02 | +0.1 (±0.2) | -0.1 (±0.1) | -1.5 (±0.9) | +0.1 (±0.0) | -0.9 (±0.5) |
| `upi_user_fee` | 0.005 | +0.2 (±0.1) | -0.2 (±0.1) | -0.8 (±0.9) | +0.0 (±0.0) | -0.3 (±0.4) |
| `upi_outage` | 0.2 | -1.9 (±0.2) | +0.6 (±0.1) | -4.0 (±1.4) | -0.3 (±0.0) | +2.2 (±0.3) |
| `fintech_rate_cap` | 0.15 | +0.1 (±0.2) | +0.1 (±0.1) | -4.2 (±1.0) | -0.0 (±0.0) | -0.3 (±0.3) |
| `data_sharing` | 1.0 | -0.1 (±0.2) | +0.1 (±0.1) | -3.9 (±1.0) | -0.0 (±0.0) | +0.0 (±0.5) |
| `interbank_freeze` | 1.0 | +0.1 (±0.1) | -0.1 (±0.1) | -0.3 (±0.6) | +0.0 (±0.0) | +0.2 (±0.3) |
| `last_resort` | 0.0 | +0.1 (±0.3) | +0.0 (±0.1) | -0.1 (±0.9) | +0.0 (±0.0) | +0.1 (±0.3) |
| `crr` | 0.045 | -0.5 (±0.2) | +0.2 (±0.2) | +1.5 (±1.0) | -0.4 (±0.0) | -0.1 (±0.5) |
| `slr` | 0.25 | -1.4 (±0.3) | +0.4 (±0.1) | +3.0 (±1.2) | -1.1 (±0.1) | +2.3 (±0.6) |
| bank hit, state pays |  | -5.4 (±2.9) | +1.2 (±0.7) | +8.9 (±4.4) | -1.3 (±0.4) | +0.2 (±3.3) |
| bank hit, depositors pay |  | -6.9 (±3.5) | +1.5 (±0.8) | +13.3 (±5.2) | -1.6 (±0.5) | -0.3 (±3.5) |
| bank hit, depositors pay, insurance 1 lakh |  | -6.7 (±3.4) | +1.4 (±0.7) | +13.0 (±6.0) | -1.5 (±0.5) | -0.1 (±3.7) |
| bank loses half its capital |  | -5.5 (±2.4) | +1.1 (±0.6) | +8.6 (±2.9) | -1.4 (±0.4) | +3.3 (±3.3) |
| home prices fall 30% |  | -0.0 (±0.2) | +0.2 (±0.2) | -4.9 (±1.6) | -10.1 (±0.1) | +1.1 (±0.5) |
| share prices fall 40% |  | +0.1 (±0.3) | +0.1 (±0.1) | -0.5 (±1.0) | -0.2 (±0.0) | +3.5 (±0.5) |

- **Finance does not make a rate rise worse.** With everything on, a 9.5% repo rate adds 2.2 points (±0.5) to unemployment with finance and 2.1 (±0.3) without. Single runs range from 1.3 to 3.4 points, so one seed can mislead.
- **A failing bank can take others with it here.** A hit on one bank led to about 1.4 failures on average, counting that bank, and output fell about 5% to 7%, with wide margins.
- **The calm world is less calm.** Unemployment averaged 7.5%, with or without finance. That comes from combining the other features. Share prices also swing more, up to 2.4 times GDP for a while in one run of four.

## Tests

`tests/test_finance.py` checks that:

- the switch off gives exactly the old numbers, and the calm world stays calm
- two worlds in the same month get the same luck
- money adds up at extreme settings, each with a failing bank
- homes change hands but do not appear from nowhere
- depositors pay when the state does not, weak banks lose deposits, and a frozen market lends less
- levers push in the expected direction

This branch now includes the policy, households, external and firms branches from `integration`, and all 194 tests pass. Before firms joined, 6 extreme mixes, each with people on and off, kept the books balanced to about 1 part in 10^15.

At 100,000 citizens a month took 18.3 ms with finance on and 13.6 ms with it off.

To run the experiment again: `python -m eco.finance_experiment 12`. It writes `results/finance.csv` and `results/finance_summary.csv`.

## New monthly outputs

`house_price`, `home_sales`, `homes_lost`, `stock_index`, `market_cap`, `interbank`, `loan_supply`, `home_debt`, `deposits_moved`, `depositor_loss`, `bank_failures_loss`, `upi_users`, `payment_fees`. They appear only when `finance` is on.

## Shared-file hooks

`eco/params.py`: one block at the end. `eco/world.py`: short lines marked `# hook: finance`. In the order they run:

| Where | What |
| --- | --- |
| end of `__init__`, before the audit | `finance.start` |
| `rwa`, `capital_ratio` | risk weights read from levers; loss on a home loan depends on its price |
| `calibrate` loop | `finance.tune` |
| start of the month, after `trend` | `finance.begin` |
| after `can_lend` | `supply`, used for firm credit, investment loans, top-ups and household loans |
| EMI loop | home-loan loss from `finance.home_lgd`, then `finance.foreclose` |
| new household loans | `finance.home_loans`, then `finance.buy_homes`; `lent` keeps the total for `new_loans` |
| spending | `finance.extra_spending` |
| bank costs | `fee_costs` from last month's payment fees |
| investment | `finance.invest_boost` |
| after sales | `finance.payment_costs` |
| bank profits | `finance.bank_payout` |
| after bank failures | `finance.funding`, then `finance.close_month` and `finance.row` |
| `_bank_failures` | `interbank_lgd` and `finance.bail_in` |
| `_lend_fintech` | rate cap and `finance.fintech_rule` |
| `chance_home` | `home_pace` |

Finance has its own random stream (4) and never draws from `luck`.

## Working with the other features

This branch already contains `integration` at 9bfc6e1, so it should merge cleanly. Two points differ from that merge:

- `safe_assets`, `moratorium` and the finance copy of `slr` are gone. Policy owns SLR and households own the EMI holiday.
- `finance.home_loans` gets `self.chance_home * scale`, so CRR and SLR reach home prices.

CRR, SLR and bond buying belong to policy, and the EMI holiday to households, so finance has no copies of them. `capital_outflow` from external already moves share prices through `outflow_shares`.

## Other sources

- [Capital minimum and conservation buffer](https://www.iibf.org.in/documents/BASEL-III.pdf)
- [Home loan limits and risk weights](https://www.bis.org/publ/cgfs69_in.pdf)
- [Risk weight on consumer credit](https://www.khaitanco.com/thought-leadership/relief-for-NBFCs-and-Microfinance-Institutions)
- [Deposit insurance limit](https://dicgc.org.in/sites/default/files/2026-05/safety-net-dicgc-newsletter-issue-5.pdf)
- [RBI has not switched on the extra buffer](https://newsonair.gov.in/rbi-says-not-activating-countercyclical-capital-buffer/) and [listed shares are worth about $5 trillion](https://newsonair.gov.in/indias-equity-market-capitalization-stands-at-approximately-us5-trillion-sebi-chairman/). I saw only the headlines of these two.
- [Tax on share trades](https://groww.in/blog/what-is-stt)
- [Planned UPI fee for shops, now put off](https://yourstory.com/2026/11/upi-was-never-free-but-is-its-new-merchant-fee-fair)
