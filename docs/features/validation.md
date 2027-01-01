# Validation: does Eco look and react like India?

**Mostly, on the figures I worked with. Hardly, on figures it had never seen.** Of 20 checks I neither tuned to nor typed in, 19 are in range. Step 16 had 14 of 21. But Eco got only 2 of 7 locked figures right, after 1 of 11 and 1 of 4 before. The story, and why one check still misses, is in [step 17](../reports/step-17-mechanisms.md).

INPUT = typed into the model. TUNED = a dial was turned to match it. Only TEST rows are evidence. Ranges are the spread between published figures, 10% either side of a single figure, or a third either side for effects of shocks and public money.

Bold is outside the range by more than the margin of error. Both columns: 48 worlds from seed 5000, measured the same way. Files: `results/full_validation.csv` and `results/validation_step16.csv`. Older versions are in `results/validation_step15.csv` and `results/validation_v2.csv`.

| Check | Published | Step 16 | Now | Kind |
| --- | --- | --- | --- | --- |
| [Unemployment](https://www.mospi.gov.in/uploads/publications_reports/publications_reports1797330065513_2b33cfec-5b9e-4518-8091-9a50c8b04506_Monthly_Bulletin_Nov_2026.pdf), % | 4.7 to 5.5 | 4.9 | 4.7 | TUNED |
| [Household debt, share of GDP](https://indiamacroindicators.co.in/resources/blogs/india-household-debt-rbi-fsr-2026), % | 41.0 to 50.0 | 45.7 | 46.4 | TUNED |
| [Bad loans, share of loans](https://sahyadristartups.com/news/rbi-banking-report-2025-26/), % | 1.50 to 2.20 | 1.89 | 1.78 | TUNED |
| [Bank capital ratio](https://sahyadristartups.com/news/rbi-banking-report-2025-26/), % | 15.9 to 19.5 | 16.3 | 16.6 | INPUT |
| [Self-employed, share of workers](https://www.mospi.gov.in/uploads/latestReleases/latest_release_1774607827733_3e8964a9-268b-4cc9-ad65-cfc8a9e32f08_Press_note_AR_PLFS_2025_23032025_V2.1_26032026_final.pdf), % | 50.6 to 61.8 | 57.4 | 57.2 | INPUT |
| [Average rate on existing bank loans](https://www.rbi.org.in/scripts/FS_PressRelease.aspx?fn=2759&prid=64080), % | 8.2 to 10.0 | 9.2 | 9.1 | TUNED |
| [Loans by banks and non-bank lenders, share of GDP](https://thehindubusinessline.com/money-and-banking/rbi-flags-cyber-risks-as-banks-and-nbfcs-grow-more-interconnected/article71867362.ece), % | 66.8 to 81.6 | 72.1 | 76.3 | TEST |
| [Bank deposits, share of GDP](https://sahyadristartups.com/news/rbi-banking-report-2025-26/), % | 69.8 to 85.4 | 74.6 | 84.7 | TEST |
| [Household spending, share of GDP](https://www.mospi.gov.in/uploads/latestReleases/latest_release_1780655857536_5ac01869-ca4a-422d-b7a7-57b81da60932_Press_Note_on_GDP_Estimates_for_Q4_2025-26_and_PE_FY_2025-26_F.pdf), % | 51.0 to 62.4 | 58.4 | 58.5 | TUNED |
| [Government spending, share of GDP](https://www.mospi.gov.in/uploads/latestReleases/latest_release_1780655857536_5ac01869-ca4a-422d-b7a7-57b81da60932_Press_Note_on_GDP_Estimates_for_Q4_2025-26_and_PE_FY_2025-26_F.pdf), % | 9.6 to 11.8 | 11.0 | 10.1 | INPUT |
| [Investment and new homes, share of GDP](https://www.mospi.gov.in/uploads/latestReleases/latest_release_1780655857536_5ac01869-ca4a-422d-b7a7-57b81da60932_Press_Note_on_GDP_Estimates_for_Q4_2025-26_and_PE_FY_2025-26_F.pdf), % | 28.7 to 35.1 | 33.2 | 34.1 | INPUT |
| [Household net financial saving, share of GDP](https://www.business-standard.com/economy/news/net-household-financial-savings-rise-to-7-of-gndi-in-fy25-rbi-report-126052901658_1.html), % | 5.8 to 7.0 | 6.2 | 6.2 | TEST |
| [Income inequality (Gini, 0 to 100)](https://price360.in/uploads/publications/pdf/sa_lx_46_151125_rajesh%20shukla_7780.pdf) | 39.5 to 52.8 | 40.2 | 40.1 | TEST |
| [Income share of the poorest fifth](https://price360.in/uploads/publications/pdf/sa_lx_46_151125_rajesh%20shukla_7780.pdf), % | 3.3 to 6.7 | 6.1 | 6.2 | TEST |
| [Income share of the richest fifth](https://price360.in/uploads/publications/pdf/sa_lx_46_151125_rajesh%20shukla_7780.pdf), % | 45.7 to 56.3 | 46.9 | 47.0 | TEST |
| [Households with a loan](https://www.mospi.gov.in/sites/default/files/press_release/press_note-AIDIS-240821.pdf), % | 22.4 to 35.0 | **40.7** | **41.3** | TUNED |
| [Home loans 31 to 90 days late](https://www.crifscore.com/media/6802/how-india-lends-report-may-2026.pdf), % | 1.71 to 2.09 | 2.12 | 1.95 | TUNED |
| [Personal loans 31 to 90 days late](https://www.crifscore.com/media/6802/how-india-lends-report-may-2026.pdf), % | 1.44 to 1.76 | 1.72 | 1.71 | TUNED |
| [Fintech loans 90 to 180 days late](https://faceofindia.org/wp-content/uploads/2026/09/Digital-Personal-Loans_-Q1FY26-27.pdf), % | 1.40 to 2.50 | 2.42 | 1.96 | TUNED |
| [Repo cut passed to existing loans in 14 months](https://www.business-standard.com/finance/news/deposit-lending-rates-harden-despite-rbi-s-monetary-policy-rate-pause-126060501291_1.html), % | 64.1 to 78.3 | 76.9 | 71.4 | TEST |
| [Repo cut passed to new loans](https://english.punjabkesari.com/business/banks-pass-on-93-bps-rate-cut-to-borrowers-against-rbis-125-bps-repo-reduction-rbi-bulletin), % | 64.0 to 74.4 | 65.0 | 65.0 | TUNED |
| [Lowest yearly growth after a 1-point rise](https://mpra.ub.uni-muenchen.de/70631/1/WP09250612FL.pdf), points | -0.40 to -0.35 | -0.48 | -0.43 | TUNED |
| [Quarter of lowest growth](https://mpra.ub.uni-muenchen.de/70631/1/WP09250612FL.pdf) | 2.0 to 4.0 | **5.0** | 4.0 | TEST |
| [Lowest yearly inflation after the same rise](https://mpra.ub.uni-muenchen.de/70631/1/WP09250612FL.pdf), points | -0.25 to -0.15 | -0.13 | -0.18 | TUNED |
| [Oil 10% dearer: growth in the first year](https://www.fidcindia.org.in/wp-content/uploads/2025/04/RBI-MONETARY-POLICY-REPORT-APRIL-2025.pdf), points | -0.20 to -0.10 | **-0.27** | -0.19 | TEST |
| [Oil 10% dearer: inflation in the first year](https://www.fidcindia.org.in/wp-content/uploads/2025/04/RBI-MONETARY-POLICY-REPORT-APRIL-2025.pdf), points | 0.20 to 0.40 | 0.29 | 0.32 | TEST |
| [Rupee 5% weaker: growth in the first year](https://www.fidcindia.org.in/wp-content/uploads/2025/04/RBI-MONETARY-POLICY-REPORT-APRIL-2025.pdf), points | 0.17 to 0.33 | 0.26 | 0.28 | TEST |
| [Rupee 5% weaker: inflation in the first year](https://www.fidcindia.org.in/wp-content/uploads/2025/04/RBI-MONETARY-POLICY-REPORT-APRIL-2025.pdf), points | 0.23 to 0.47 | 0.31 | 0.32 | TEST |
| [World growth 1 point lower: growth in the first year](https://www.fidcindia.org.in/wp-content/uploads/2025/04/RBI-MONETARY-POLICY-REPORT-APRIL-2025.pdf), points | -0.40 to -0.20 | -0.24 | -0.26 | TEST |
| [World growth 1 point lower: inflation in the first year](https://www.fidcindia.org.in/wp-content/uploads/2025/04/RBI-MONETARY-POLICY-REPORT-APRIL-2025.pdf), points | -0.20 to -0.10 | **-0.10** | -0.14 | TEST |
| [Output per rupee of public building, first year](https://nipfp.org.in/media/documents/WP_2013_125.pdf), rupees | 1.63 to 3.27 | **0.90** | 1.64 | TEST |
| [Output per rupee of other public spending, first year](https://nipfp.org.in/media/documents/WP_2013_125.pdf), rupees | 0.66 to 1.32 | 1.09 | 1.11 | TEST |
| [Output per rupee paid to households, first year](https://nipfp.org.in/media/documents/WP_2013_125.pdf), rupees | 0.65 to 1.31 | 1.21 | 1.19 | TEST |
| [Employees' pay, share of GDP](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/feb/doc2026227806401.pdf), % | 29.9 to 36.5 | 35.3 | 35.1 | TUNED |
| [Government debt, share of GDP](https://www.rbi.org.in/Scripts/PublicationsView.aspx?id=24065), % | 73.7 to 90.0 | **68.1** | 77.6 | INPUT |
| [Saving by companies, share of GDP](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/feb/doc2026227806401.pdf), % | 9.1 to 11.1 | **13.1** | 10.8 | TEST |
| [All saving by households, share of GDP](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/feb/doc2026227806401.pdf), % | 19.5 to 23.9 | **19.2** | 20.5 | TEST |
| [Inequality of household spending per person (Gini, 0 to 100)](https://www.mospi.gov.in/sites/default/files/press_release/HCES_Press_Note_2023-24_27122024_rev.pdf) | 23.7 to 31.4 | **41.4** | **36.1** | TEST |
| [Quarter of lowest inflation](https://mpra.ub.uni-muenchen.de/70631/1/WP09250612FL.pdf) | 5.0 to 6.0 | **7.0** | 5.0 | TUNED |

The effects of public money are measured in current rupees since step 17, as the study does. Measured the old way, public building gives 1.40 and misses, so 18 of 20 are in range. The quarter of lowest inflation was a TEST row in step 15 and is TUNED now. Government debt was a TEST row until step 16 and is INPUT now: it fits only because the pandemic's published extra deficits are typed in.

The 22 figures that were locked away are in `eco/locked.py`, `eco/locked2.py` and `eco/locked3.py`, with their sources.

**Doubts.** The effects of public money come from one [NIPFP paper](https://nipfp.org.in/media/documents/WP_2013_125.pdf). The oil, rupee and world growth effects are the RBI's own scenarios, from its April 2025 report. Household surveys miss the richest homes, so the published spending inequality is probably too low. A second national survey, by PRICE, finds 32.5 to 46.2 and 35.7 in 2022-23 (docs/reports/step-18-families.md).

---

# The first round of checks, before version 2

**Finding 1: Eco's inflation response was never half the published size. The old test put the interest rate back after three months, while in the published study it fades over about two years. With the study's rate path, today's `main` reacts about twice as strongly as published, in both growth and inflation.**

**Finding 2: the calm world matches India on income inequality and total bank lending, but not on what the economy spends its money on. Households spend 87% of GDP (India: 57%) and investment is 5% (India: 32%).**

**Final build:** the values recommended below are now in `eco/full.py`, together with a longer calibration in which the workforce grows, and 35% spare capacity from the RBI survey. Over 48 worlds, 4 of the 17 TEST rows are in range and one is close. The final numbers for all 25 rows are in [results/full_validation.csv](../../results/full_validation.csv). The rest of this report was written before the final build.

Run it again at any time:

```bash
python -m eco.validation                                    # about a minute on 4 cores
python -m eco.validation --calm-months 480 --first-seed 100 --set people=true open_economy=true sectors=true finance=true
python -m eco.validation --path snap                        # the old test: rate back to normal after 3 months
```

## Why inflation looked too weak

The study is [Kapur and Behera (2012)](https://mpra.ub.uni-muenchen.de/70631/1/WP09250612FL.pdf). It raises the rate by one point for one quarter, and then lets its policy rule bring the rate down. For its main model it says the rate "returns to the baseline after about 2 years". `eco.benchmark` instead sets the rate back to normal at once. That is a much smaller shock.

One-point rise on `main`, 100,000 citizens, 12 seeds, lowest point against the twin world:

| | Yearly growth, points | Yearly inflation, points |
| --- | --- | --- |
| Published, whole economy (model A) | -0.35 in quarter 4 | -0.15 in quarter 6 |
| Published, non-farm growth and manufactured goods (model B) | -0.40 in quarter 2 | -0.25 in quarter 5 |
| Published, [the RBI's 2023 model](https://www.rbi.org.in/scripts/BS_ViewBulletin.aspx/Record/BS_ViewBulletin.aspx?Id=21600) | demand about -0.20 | -0.20 consumer prices, -0.25 without food and fuel |
| Eco, rate back after one quarter (old test) | -0.36 (±0.06) in quarter 3 | -0.13 (±0.02) in quarter 5 |
| **Eco, rate fades by the study's rule** | **-0.82 (±0.11) in quarter 4** | **-0.41 (±0.04) in quarter 6** |
| Eco, rate falls in a straight line over 8 quarters | -0.84 (±0.07) in quarter 4 | -0.43 (±0.05) in quarter 7 |

The timing fits. The size does not. Three more points:

- `wage_slope` was raised from 0.5 to 1.5 to fix a gap that came from the test. With the study's path, 1.0 gives -0.22 for inflation and 0.5 gives -0.13 (8 seeds).
- The old target (-0.25) was the highest published figure, and it is for manufactured goods. The figures for overall inflation are -0.15 and -0.20.
- The study's rule is not printed with one clear speed. I worked it out from two published numbers: the rate reacts by 0.17 to 0.18 at once and 1.5 to 1.6 in the long run, so 89% of the gap carries over each quarter. The straight-line path does not use this step and gives the same answer. The two-year return is stated for model A only.

Which route is too strong? With the straight-line path and only one route open, output falls by 0.67% at worst through smaller household loans, 0.31% through firms and 0.05% through EMIs. Savers' extra interest adds up to 0.17%. In Eco a repo change reaches new household loans in full and at once. In 2025 and 2026, 64% to 74% of it did.

Eco also overshoots: about two years after the rise, growth is above normal. The study has output staying below normal for three to four years. I have not fixed this.

## All checks

INPUT = typed into the model. TUNED = a dial was turned to match it. Only TEST rows are evidence. Ranges are the spread between published figures, or 10% either side of a single figure. I set them before the first run of these checks, but I already knew Eco's calm unemployment, debt, bad loans and old inflation test from earlier reports.

- **A**: `main`, 12 seeds.
- **B**: the combined build (`integration` at 9bfc6e1) with people, open economy, sectors and finance on, 8 fresh seeds, calibrated for 480 months.
- **C**: B with the values recommended below, including `wage_slope` 1.0, 12 fresh seeds.

Bold is outside the range by more than the margin of error.

| Check | Published | A | B | C | Kind |
| --- | --- | --- | --- | --- | --- |
| [Unemployment](https://www.mospi.gov.in/uploads/publications_reports/publications_reports1797330065513_2b33cfec-5b9e-4518-8091-9a50c8b04506_Monthly_Bulletin_Nov_2026.pdf), % | 4.7 to 5.5 | 5.1 | 4.8 | 4.9 | TUNED |
| [Household debt, share of GDP](https://indiamacroindicators.co.in/resources/blogs/india-household-debt-rbi-fsr-2026), % | 40.95 to 50.05 | 44.5 | 41.4 | **40.3** | TUNED |
| [Bad loans, share of loans](https://sahyadristartups.com/news/rbi-banking-report-2025-26/), % | 1.5 to 2.2 | 1.77 | **1.26** | 1.60 | TUNED |
| [Bank capital ratio](https://sahyadristartups.com/news/rbi-banking-report-2025-26/), % | 15.93 to 19.47 | 17.4 | 17.2 | 16.9 | INPUT |
| [Self-employed, share of workers](https://www.mospi.gov.in/uploads/latestReleases/latest_release_1774607827733_3e8964a9-268b-4cc9-ad65-cfc8a9e32f08_Press_note_AR_PLFS_2025_23032025_V2.1_26032026_final.pdf), % | 50.58 to 61.82 | **50.2** | **41.4** | **41.4** | INPUT |
| [Average rate on existing bank loans](https://www.rbi.org.in/scripts/FS_PressRelease.aspx?fn=2759&prid=64080), % | 8.154 to 9.966 | **11.4** | **10.8** | 9.2 | TEST |
| [Bank loans, share of GDP](https://sahyadristartups.com/news/rbi-banking-report-2025-26/), % | 57.33 to 70.07 | 58.8 | 59.6 | 57.8 | TEST |
| [Bank deposits, share of GDP](https://sahyadristartups.com/news/rbi-banking-report-2025-26/), % | 69.84 to 85.36 | **59.8** | **56.5** | **63.5** | TEST |
| [Household spending, share of GDP](https://www.mospi.gov.in/uploads/latestReleases/latest_release_1780655857536_5ac01869-ca4a-422d-b7a7-57b81da60932_Press_Note_on_GDP_Estimates_for_Q4_2025-26_and_PE_FY_2025-26_F.pdf), % | 51.03 to 62.37 | **86.5** | **88.6** | **88.9** | TEST |
| [Government spending, share of GDP](https://www.mospi.gov.in/uploads/latestReleases/latest_release_1780655857536_5ac01869-ca4a-422d-b7a7-57b81da60932_Press_Note_on_GDP_Estimates_for_Q4_2025-26_and_PE_FY_2025-26_F.pdf), % | 9.63 to 11.77 | **7.7** | **6.3** | **6.4** | TEST |
| [Investment and new homes, share of GDP](https://www.mospi.gov.in/uploads/latestReleases/latest_release_1780655857536_5ac01869-ca4a-422d-b7a7-57b81da60932_Press_Note_on_GDP_Estimates_for_Q4_2025-26_and_PE_FY_2025-26_F.pdf), % | 28.71 to 35.09 | **5.0** | **6.4** | **6.3** | TEST |
| [Household net financial saving, share of GDP](https://www.business-standard.com/economy/news/net-household-financial-savings-rise-to-7-of-gndi-in-fy25-rbi-report-126052901658_1.html), % | 5.8 to 7 | **0.49** | **0.29** | **0.58** | TEST |
| [Income inequality (Gini, 0 to 100)](https://price360.in/uploads/publications/pdf/sa_lx_46_151125_rajesh%20shukla_7780.pdf) | 39.5 to 52.8 | 45.3 | 46.5 | 46.2 | TEST |
| [Income share of the poorest fifth](https://price360.in/uploads/publications/pdf/sa_lx_46_151125_rajesh%20shukla_7780.pdf), % | 3.3 to 6.7 | 4.4 | 4.0 | 4.1 | TEST |
| [Income share of the richest fifth](https://price360.in/uploads/publications/pdf/sa_lx_46_151125_rajesh%20shukla_7780.pdf), % | 45.7 to 56.3 | 50.3 | 51.2 | 50.9 | TEST |
| [Households with a loan](https://www.mospi.gov.in/sites/default/files/press_release/press_note-AIDIS-240821.pdf), % | 22.4 to 35 | **46.3** | **49.2** | **36.9** | TEST |
| [Home loans 31 to 90 days late](https://www.crifscore.com/media/6802/how-india-lends-report-may-2026.pdf), % | 1.71 to 2.09 | **0.88** | **0.05** | **0.04** | TEST |
| [Personal loans 31 to 90 days late](https://www.crifscore.com/media/6802/how-india-lends-report-may-2026.pdf), % | 1.44 to 1.76 | 1.43 | **1.37** | 1.78 | TEST |
| [Fintech loans 90 to 180 days late](https://faceofindia.org/wp-content/uploads/2026/09/Digital-Personal-Loans_-Q1FY26-27.pdf), % | 1.4 to 2.5 | **0.52** | **0.37** | **0.33** | TEST |
| [Repo cut passed to existing loans in 14 months](https://www.business-standard.com/finance/news/deposit-lending-rates-harden-despite-rbi-s-monetary-policy-rate-pause-126060501291_1.html), % | 64.08 to 78.32 | **56.1** | **62.0** | **62.7** | TEST |
| [Repo cut passed to new loans](https://english.punjabkesari.com/business/banks-pass-on-93-bps-rate-cut-to-borrowers-against-rbis-125-bps-repo-reduction-rbi-bulletin), % | 64 to 74.4 | **100.0** | **100.0** | **78.5** | TEST |
| [Lowest yearly growth after a 1-point rise](https://mpra.ub.uni-muenchen.de/70631/1/WP09250612FL.pdf), points | -0.40 to -0.35 | **-0.82** | -0.40 | -0.46 | TEST |
| [Quarter of lowest growth](https://mpra.ub.uni-muenchen.de/70631/1/WP09250612FL.pdf) | 2 to 4 | 4 | 4 | **5** | TEST |
| [Lowest yearly inflation after the same rise](https://mpra.ub.uni-muenchen.de/70631/1/WP09250612FL.pdf), points | -0.25 to -0.15 | **-0.41** | **-0.57** | -0.26 | TUNED |
| [Quarter of lowest inflation](https://mpra.ub.uni-muenchen.de/70631/1/WP09250612FL.pdf) | 5 to 6 | 6 | **8** | **8** | TEST |

What is most wrong:

1. **Spending mix.** Firms own machines worth one year of sales and replace 8% a year, so investment cannot get near 32% of GDP. There is also no real growth to invest for. More capital would raise `capital_months`, but that may also make output react more to interest rates, so it needs its own calibration.
2. **Saving.** Eco grows only with prices (4% a year), while India's GDP grew 8.9% in rupees in 2025-26. Savings and debts therefore build up much more slowly. This target cannot be met without growth.
3. **Late home loans.** Almost none in the combined build. My guess is that hardship reaches people with home loans too rarely; I did not trace it.
4. **Fintech loans.** Late payments are well under half of the published figure. For loans below Rs 50,000 the [RBI's figure](https://www.kotakneo.com/news/regulations/rbi-financial-stability-report-bank-npas-below-2-percent-fy28/) is higher still, 6.4%.

The README's doubt about "82 in 1,000 borrowers miss an EMI in a normal month" has no direct published match. About [25% of automatic loan debits bounce](https://sharatchandra.substack.com/p/1-in-4-emi-auto-debits-in-india-is), but many are paid days later, and 1.6% to 1.9% of loans are 31 to 90 days late. Eco's 8% lies between the two.

## Recommended changes for the final calibration

I changed no defaults.

| Parameter | Now | Use | Why | Kind |
| --- | --- | --- | --- | --- |
| `pass_through` (new) | 1.0 | 0.7 | [0.80 to 0.93 of a 1.25 point cut](https://english.punjabkesari.com/business/banks-pass-on-93-bps-rate-cut-to-borrowers-against-rbis-125-bps-repo-reduction-rbi-bulletin) reached new loans | PUBLISHED |
| `personal_margin` | 0.09 | 0.05 | brings the average loan rate from 10.8% to 9.2%, [published 9.06%](https://www.rbi.org.in/scripts/FS_PressRelease.aspx?fn=2759&prid=64080) | TUNED |
| `floating_share` | 0.6 | 0.8 | moves the share passed to old loans towards the [published 71%](https://www.business-standard.com/finance/news/deposit-lending-rates-harden-despite-rbi-s-monetary-policy-rate-pause-126060501291_1.html); still short at 63% | GUESS |
| `personal_holders`, `home_holders` | 0.35, 0.12 | 0.22, 0.10 | households with a loan fall from 49% to 37%, [published 22% to 35%](https://www.mospi.gov.in/sites/default/files/press_release/press_note-AIDIS-240821.pdf) | TUNED |
| `wage_slope` | 1.5 | 1.0 | see above | TUNED |
| calibration length | 240 months | 480 | calm unemployment goes from 6.7% to 4.8% in the combined build | method |

After these changes the average loan rate and the share of households with a loan are TUNED, no longer TEST. Please change `kind` in `TARGETS`.

Side effect: household debt falls to 40%, just under the range. Fewer borrowers need larger loans, and the 50% EMI limit stops some of them.

**Do not halve `invest_reaction`.** It made growth and inflation match on an earlier build with households, policy and trade only (-0.37 and -0.19), but in the full build growth became too weak (-0.26).

**The full build needs more seeds for the rate test.** Its two twin worlds drift apart more, so 12 seeds leave a margin of about 0.2 points on inflation, as large as the effect. Case C is consistent with the published figures but does not prove a match. I suggest 48 seeds or more for the final run, and dropping the README sentence that says inflation reacts half as much as published.

## Lever

| Parameter | Label | Unit | Default | Low | High | What it does |
| --- | --- | --- | --- | --- | --- | --- |
| `pass_through` | How much of a repo change reaches new loans | share | 1.0 | 0.3 | 1.0 | At 0.7, a 1 point repo rise makes new household loans 0.7 points dearer. Old floating loans and firm loans still move in full |

No new monthly outputs.

## Shared files

- `eco/params.py`: one block at the end, `pass_through`. Expect a merge conflict, because every branch adds a block there: keep all of them.
- `eco/world.py`: one line, `# hook: validation`, right after `lend_repo` is set. It must run after that line and before new loans are made. At 1.0 the line does nothing. It merges with `integration` without a conflict.
- `eco/benchmark.py` is unchanged and still runs the old test. Use `eco.validation` instead.

## Tested

- All 26 tests pass on this branch, 8 of them new: every target has a source, the inequality measures work on known cases, the checks do not change the world they measure, a check that crashes is reported and not hidden, and `pass_through` changes new loans only.
- `pass_through` 0.7 weakens the response, as it should: growth from -0.58 to -0.49 (6 seeds, households, policy and trade on).
- The books balance every month in every run.

## Doubts

- The checks use a 5.5% repo rate, the level when the October 2026 loan rates were measured. The RBI [raised it to 6.00%](https://infomericstorage.blob.core.windows.net/uploads/rbi_mpc_dec26_ac60d485eb.pdf) in December 2026.
- I read RBI figures on household debt, bad loans, bank lending and loan pass-through in press reports, because the RBI's own files were blocked by a bot check. The loan rate, inflation study and jobs figures come from the original documents.
- I read the documents through a text reader, not page by page.
- Bad loans are for all bank lending in India, but household loans only in Eco.
- The share of households with a loan is from 2018. A new survey is due.
- `self_employed` is a fixed 50% draw in `world.py` and lands at 41% when `people` is on, against 56% published.
