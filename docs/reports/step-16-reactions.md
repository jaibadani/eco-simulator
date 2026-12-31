# Step 16: how Eco reacts

**Finding: 14 of 21 real checks are now in range. Step 15 had 10 of 22. The list is one shorter because I tuned to one check, the quarter of lowest inflation, so it no longer counts. It is in range too, so the old list of 22 reads 15.**

**Eco still fails most figures it has not seen before.** I locked away 11 figures before starting and scored them once: 1 of 11 was in range. I then fixed what they showed, locked away 4 more, and scored those once at the end: 1 of 4. So 14 of 21 says how well Eco fits a list I worked with. It does not say how well it would guess a new figure.

## What is better

48 worlds of 100,000 citizens that were not used while building (seeds 4000 to 4047). The step 15 column is that version in the same worlds, measured the same way.

These are the checks that moved into or out of range. Bold is outside.

| Check | Published range | Step 15 | Now |
| --- | --- | --- | --- |
| Repo cut passed to existing loans in 14 months, % | 64.1 to 78.3 | **62.3** | 77.0 |
| Quarter of lowest growth | 2.0 to 4.0 | **5.0** | 4.0 |
| Oil 10% dearer: growth in the first year, points | -0.20 to -0.10 | -0.16 | **-0.26** |
| Oil 10% dearer: inflation in the first year, points | 0.20 to 0.40 | **0.12** | 0.29 |
| Rupee 5% weaker: growth in the first year, points | 0.17 to 0.33 | **0.07** | 0.27 |
| Output per rupee paid to households, first year, rupees | 0.65 to 1.31 | **1.39** | 1.23 |
| Quarter of lowest inflation (tuned) | 5.0 to 6.0 | **8.0** | 6.0 |

Two comparisons changed as well, because they did not compare like with like. **By the old comparisons, 12 of 21 are in range.**

- **Oil.** The RBI's scenario lets petrol prices follow crude in full. Eco normally passes on 70%, slowly. The check now passes on everything, as the RBI does. At Eco's normal setting, 10% dearer oil adds 0.07 points to prices.
- **Loans.** Eco has one kind of big lender, so its loans are now compared with banks and non-bank lenders together (74% of GDP), not banks alone (64%).

## What changed in the model

| Mechanism | Where the number comes from |
| --- | --- |
| Builders and service firms work off new orders in about a quarter | Guess |
| Firms count their cash against their loans before they stop investing | Accounting |
| Exports react to the rupee | IMF Working Paper 15/161, 45 Indian industries |
| Existing floating loans follow the repo rate | RBI, 65% of retail loans float |
| The poor spend 90% of extra cash | EAC-PM, July 2026 |
| **Crops cannot grow overnight.** Extra demand makes food dearer instead | Farm output rises 0.06% to 0.2% when prices rise 1% ([study with earlier estimates](https://ageconsearch.umn.edu/record/199100/files/AJAD_2011_9_2_3Pandey.pdf)) |
| Savers get 4.9%, banks pay their real running costs and company tax | [Cost of funds](https://bharatfast.com/english/business/rbi-report-bank-bad-loans-profit-slowdown/39398), [running costs](https://bfsi.economictimes.indiatimes.com/articles/banks-profit-growth-slows-to-7-8-in-fy26-nim-falls-to-2-9-rbi/137110941) |
| Government pays 1.4 points above the repo rate on its debt | [6.6% for the centre, 7.4% for states](https://newindianexpress.com/business/2026/Dec/22/debt-servicing-gets-costlier-for-centre-states) |
| Only the better paid pay income tax | Tuned to [3.4% of GDP](https://capitalvia.com/explained/india-tax-to-gdp-ratio-explained) |
| First jobs take longer to find | Tuned to joblessness at ages 15 to 29 |
| A failed monsoon costs 0.34% of farm output per 1% less rain | [ICRIER Working Paper 269](https://icrier.org/pdf/working_paper_269.pdf) |

How strongly prices, wages and investment react was tuned again to the published effects of a rate rise.

### A bug found on the way

Building the website crashed in 1 of 10,824 runs. Some people had home loans below 0% interest. Eco judged a loan's age by the months left on it, so late payers and people with lengthened loans missed the rate rises but still got the cuts. The age is now stored, and two tests cover it. The final scores above were run after the fix. The locked figures were scored before it, but the repo rate never moves in those, and I checked that such runs come out identical.

The website uses another 24 worlds and gets 13 of 21: growth is lowest in quarter 5 there, not 4.

## The seven checks that still miss

| Check | Eco | Published range | Can it be fixed honestly? |
| --- | --- | --- | --- |
| Public building, output per rupee | 0.77 | 1.63 to 3.27 | Only by typing in the answer. Studies disagree: 2.45 ([NIPFP](https://nipfp.org.in/media/documents/WP_2013_125.pdf)), 1.29 (RBI), and [about 0.8 in the first two years](https://www.rbi.org.in/Scripts/BS_ViewBulletin.aspx?Id=23648) (S&P, quoted in an RBI article). The high figures need companies to invest more when the state builds. [One study](https://www.nipfp.org.in/media/documents/WP_428_2025.pdf) finds the two move together, but does not show that one causes the other. |
| Government debt, share of GDP | 67.8% | 73.7% to 90.0% | Not without living through the pandemic. India's debt was [68.5% to 70.5% from 2015-16 to 2018-19 and 89.4% in 2020-21](https://www.rbi.org.in/Scripts/PublicationsView.aspx?id=21329). Eco's calm world is just below the level from before it. |
| Inequality of household spending (Gini) | 41.4 | 23.7 to 31.4 | Partly. Surveys miss the richest homes, and Eco counts big purchases paid with loans. Without those it is about 37. |
| Saving by companies, share of GDP | 13.1% | 9.1% to 11.1% | Not yet. The published dividend share did not fix it. Letting firms borrow half of what they invest brought it to 12.2%. |
| Oil 10% dearer, growth | -0.26 | -0.20 to -0.10 | Perhaps. Households in Eco cut spending quickly when fuel gets dearer. |
| World growth 1 point lower, inflation | -0.10 | -0.20 to -0.10 | Very close. My guess is that the RBI also lets world prices fall, which Eco does not. |
| All saving by households, share of GDP | 19.3% | 19.5% to 23.9% | Very close. I did not nudge it over the line. |

## The locked figures

| Set | When scored | In range |
| --- | --- | --- |
| 11 figures (`eco/locked.py`) | Once, after round one | 1 of 11 |
| The same 11, after they had guided round two | At the end | 1 of 8 real, 2 of 3 tuned |
| 4 new figures (`eco/locked2.py`) | Once, at the end | 1 of 4 (step 15 gets 0 of 4) |

What they show is wrong:

- **Dearer food does not spread.** When food rises 1%, other prices rise 0.14% to 0.30% in [India](https://rbi.org.in/Scripts/BS_ViewBulletin.aspx?Id=22525). In Eco they do not move.
- **A GST cut lowers prices too little:** -0.17%, published -0.35% to -1.2%.
- **Far too many household loans turn bad:** 8.8% a year, published about 1.2%. The amount that is bad at any time does fit (1.9%), so bad loans must leave too quickly.
- **Banks earn too much.** Their margin is 5.4% of assets, published 2.9% to 3.1%. Eco's bank also stands for non-bank lenders, which charge more.
- **Tax receipts are 16.3% of GDP**, published 17.5% to 21.3%. Part of this is counting: Eco's taxes on goods are after subsidies.
- **The richest tenth own 60%**, published 51% to 56%, from a 2019 survey that misses the richest.
- **A severe drought costs 1.6% of output**, published 2% to 5%, measured from 1951 to 2003, when farming was a larger part of the economy.

The US tariff figure was in range, but an earlier experiment had already shown me how strongly Eco reacts to tariffs, so it was not fully blind.

## Tried and left out

- **Firms plan and invest faster.** Public building rose to 0.98 at best, and cash support went out of range.
- **Firms borrow half of what they invest.** Company saving improved, but not into range, and government debt moved further away.
- **Typing in how much private investment follows public building.** That would pass the check without explaining anything.

## How honest is this?

- I could see the 22 checks while working, and they decided what I looked at. That is why the locked figures matter more.
- No setting was tuned to a row marked TEST. Three of the 11 locked figures were tuned to later and are marked TUNED.
- Ranges were not changed.

Run it again: `python -m eco.validation --full --seeds 48 --first-seed 4000`, `python -m eco.locked --seeds 48 --first-seed 4000`, `python -m eco.locked2 --seeds 48 --first-seed 4000`. Results: [main list](../../results/full_validation.csv), [11 figures, first score](../../results/locked.csv), [11 figures, end](../../results/locked_after.csv), [4 figures](../../results/locked2.csv).
