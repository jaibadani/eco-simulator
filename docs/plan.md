# Eco: economy simulator project plan

Dec 29, 2026 · @jai

## What we are building

Eco is a simulated economy of 10 million citizens, linked to firms, banks, a government and a reserve bank through graphs. You change one parameter, and it shows who gains, who loses, and how the effect travels from one group to the next.

The headline question is: **when the reserve bank raises interest rates, which households stop repaying, and does that reach the banks?** It is a real question today. The RBI raised the repo rate by 0.50 points to 6.00% in [December 2026](https://taxguru.in/rbi/rbi-raises-repo-rate-6-percent-december-2026-mpc-meeting.html). It is also close to what lenders ask their risk teams.

Two choices shape the rest of this plan:

- **India’s ratios, a smaller country.** The world has 10 million people, but its rates, debt levels and bank rules start from Indian figures.
- **Credit first.** Simulating millions of people is not new by itself: [BeforeIT.jl](https://web3.arxiv.org/pdf/2502.13267) already runs about 8 million agents for Austria. What sets Eco apart is following a rate change through household loans, defaults and bank losses, on Indian numbers, with a screen anyone can use.

Build it in versions. Version 1 answers the headline question with six kinds of entity. Version 2 adds the fintech parts. Everything else is a stretch goal.

## The world at a glance

*Diagram: A rate change reaches households through the banks (Main entities and what flows between them)*

Government · taxes, transfers, debt\
Reserve bank · sets the repo rate\
Rest of the world · version 2\
Households · 2.5 million\
Banks · 20, lend to each other\
Firms · 100,000\
Citizens · 10 million\
Fintech lenders · 10, version 2\
bonds\
taxes, transfers\
interest rate\
trade\
loans, EMIs\
loans, cash\
live in\
small loans\
funding\
work and wages\
household spending

The highlighted path is the first one to build: the repo rate changes bank lending rates, which change household EMIs. Missed EMIs then travel back up as bank losses.

## Entities

The full world has 16 kinds of entity. Counts are design choices, sized so that averages look sensible for 10 million people.

### Version 1: the core economy

| Entity | How many | What it holds | What it decides |
| --- | --- | --- | --- |
| Citizen | 10,000,000 | Age, skill, job, wage | Whether to look for work, which job to take |
| Household | 2,500,000 | Deposits, loans, income, confidence | How much to spend, save and borrow; which bills to miss |
| Firm | 100,000 | Workers, stock, cash, loans, price | Hiring, wages, prices, output, borrowing |
| Bank | 20 | Loans, deposits, bonds, reserves, capital | Who gets a loan, at what rate; lending to other banks |
| Reserve bank | 1 | Reserves, bonds, currency | Repo rate, reserve rules, emergency lending |
| Government | 1 | Tax income, debt | Taxes, transfers, public jobs, bond sales |

About 4 million citizens are in the labour force. Firms employ roughly half, and the rest are self-employed, which matters for India because their income is less steady.

### Version 2: the fintech layer

| Entity | How many | What it holds | What it decides |
| --- | --- | --- | --- |
| Fintech lender (NBFC) | 10 | Small unsecured loans, bank funding | Approve or reject using a credit model |
| Credit bureau | 1 | Repayment history, scores | How each missed payment changes a score |
| Payment network | 1 | Transfers between accounts | Routing, limits, outages |
| Deposit insurer | 1 | Insurance fund | Payouts when a bank fails |
| Housing market | 1 | Homes, prices | Price from demand and mortgage supply |
| Rest of the world | 1 | Trade, foreign money | Demand for exports, oil price, exchange rate |

### Stretch: only after version 2 works

| Entity | How many | What it adds |
| --- | --- | --- |
| Stock market | 1 | Household wealth moves with firm profits |
| Mutual fund | 10 | Fire sales when savers withdraw |
| Insurer | 5 | Payouts after a health or crop shock |
| Fraud ring | 50 | Mule accounts for testing fraud detection on the payment graph |

## Connections

Entities are nodes and every relationship is an edge. Eco uses eight separate graphs, because a job and a loan pass on trouble in different ways.

| Graph | Links | Edge carries | Shape to generate | Version |
| --- | --- | --- | --- | --- |
| Family | Citizen to household | Shared income | 1 to 8 people, average 4 | 1 |
| Jobs | Citizen to firm | Monthly wage | Many small firms, a few very large | 1 |
| Shopping | Household to firm | Monthly spending | Mostly nearby firms, some large chains | 1 |
| Banking | Household or firm to bank | Deposit and loan balances | A few banks hold most accounts | 1 |
| Interbank | Bank to bank | Short-term loans | A tightly linked core, a loose edge | 1 |
| Social | Household to household | Confidence, news, panic | Small-world, about 12 links each | 1 |
| Supply chain | Firm to firm | Orders and unpaid invoices | A few suppliers serve many buyers | 2 |
| Payments | Account to account | Amount, time | Created by the other graphs as money moves | 2 |

## Parameters

There are 46 dials in seven groups. A linked start value comes from a published figure. Every other start value is a first guess to tune during calibration, and should be labelled that way in the project.

### Reserve bank

| Parameter | Start | Test range |
| --- | --- | --- |
| Repo rate | [6.00%](https://taxguru.in/rbi/rbi-raises-repo-rate-6-percent-december-2026-mpc-meeting.html) | 3 to 10% |
| Deposit facility rate (SDF) | [5.75%](https://taxguru.in/rbi/rbi-raises-repo-rate-6-percent-december-2026-mpc-meeting.html) | Repo minus 0.25 points |
| Emergency lending rate (MSF) | [6.25%](https://taxguru.in/rbi/rbi-raises-repo-rate-6-percent-december-2026-mpc-meeting.html) | Repo plus 0.25 points |
| Cash reserve ratio (CRR) | [3% of deposits](https://www.rbi.org.in/scripts/BS_ViewMasDirections.aspx?id=13160) | 2 to 8% |
| Statutory liquidity ratio (SLR) | [18% of deposits](https://www.rbi.org.in/scripts/BS_ViewMasDirections.aspx?id=13160) | 10 to 25% |
| Inflation target | 4% | 2 to 6% |
| Reaction to inflation | 1.5 | 1 to 2.5 |
| Reaction to unemployment | 0.5 | 0 to 1 |

### Government

| Parameter | Start | Test range |
| --- | --- | --- |
| Income tax, average rate paid | 5% | 0 to 20% |
| Sales tax, average rate paid | 10% | 0 to 20% |
| Company profit tax | 25% | 15 to 35% |
| Public spending, share of GDP | 15% | 10 to 30% |
| Monthly transfer to poorest 20% | ₹1,000 | ₹0 to ₹5,000 |
| Deficit limit, share of GDP | 5% | 0 to 10% |

### Banks and fintech lenders

| Parameter | Start | Test range |
| --- | --- | --- |
| Bank capital ratio at start | [17.7%](https://insightfulx.in/rbi-financial-stability-report-june-2026/) | 9 to 20% |
| Minimum capital ratio | [9%](https://insightfulx.in/rbi-financial-stability-report-june-2026/) | 8 to 13% |
| Bad loans at start, share of all loans | [1.8%](https://insightfulx.in/rbi-financial-stability-report-june-2026/) | 1 to 12% |
| Home loan margin over repo | 2.5 points | 1.5 to 4 |
| Unsecured loan margin over repo | 9 points | 6 to 20 |
| Share of loans with a floating rate | 60% | 0 to 100% |
| Months before a rate change reaches EMIs | 3 | 0 to 12 |
| Loss when a secured loan defaults | 35% | 10 to 60% |
| Loss when an unsecured loan defaults | 75% | 50 to 95% |
| Credit score cut-off | 700 | 600 to 800 |
| Largest loan to one bank, share of capital | 25% | 5 to 50% |

### Households

| Parameter | Start | Test range |
| --- | --- | --- |
| Total debt, share of GDP | [45.5%](https://rmaindia.org/reserve-bank-of-india-rbi-releases-financial-stability-report-june-2026/) | 30 to 80% |
| Unemployment at start | [4.7%](https://www.peoplematters.in/news/recruiting-and-onboarding/indias-unemployment-rate-eases-to-47-pc-in-nov-govt-data-53972) | 3 to 15% |
| Adults working or seeking work | [56.3%](https://www.peoplematters.in/news/recruiting-and-onboarding/indias-unemployment-rate-eases-to-47-pc-in-nov-govt-data-53972) | 45 to 70% |
| Income inequality (Gini) | 0.45 | 0.30 to 0.60 |
| Spending from each extra ₹100, poorest to richest | ₹95 to ₹50 | ₹99 to ₹30 |
| Emergency savings, median | 2 months of spending | 0 to 6 |
| EMI limit, share of income | 50% | 30 to 70% |
| Missed EMIs before default | 3 | 2 to 6 |

### Firms

| Parameter | Start | Test range |
| --- | --- | --- |
| Firm size inequality (power-law exponent) | 1.1 | 1.0 to 1.5 |
| Price markup over cost | 15% | 5 to 40% |
| Share of firms changing price each month | 20% | 5 to 100% |
| Share of jobs lost or left each month | 2% | 0.5 to 8% |
| Target stock | 1 month of sales | 0.5 to 3 |

### Networks

| Parameter | Start | Test range |
| --- | --- | --- |
| Social links per household | 12 | 4 to 50 |
| Influence of neighbours on confidence | 0.2 | 0 to 0.8 |
| Lending links per bank | 5 | 1 to 19 |
| Suppliers per firm (version 2) | 5 | 1 to 30 |

### Outside world and simulation controls

| Parameter | Start | Test range |
| --- | --- | --- |
| Export demand growth, yearly (version 2) | 6% | -20 to 15% |
| Oil price change (version 2) | 0% | -50 to 100% |
| Population | 100,000 while building | 10,000 to 10,000,000 |
| Random seeds per experiment | 20 | 10 to 100 |

## One simulated month

Each step of the simulation is one month, and everything happens in this fixed order:

1. The reserve bank sets the repo rate, by rule or by your shock.
2. Banks reprice floating loans, so EMIs change after the delay you set.
3. Firms plan output, then hire or fire. Job seekers are matched to openings.
4. Firms pay wages. The government collects taxes and pays transfers.
5. Households pay EMIs first, then spend. Those who cannot pay miss an EMI.
6. Firms sell, adjust prices, and repay or default on their own loans.
7. Banks record losses, check capital and settle loans with each other. If one fails, losses pass to its lenders until no more banks fail.
8. Confidence spreads through the social graph.
9. The program checks that every rupee is accounted for, then saves the month.

Four rules do most of the work. The monthly EMI on a loan of size L, at monthly rate r, with n months left:

```latex
EMI = \frac{L \, r \, (1+r)^n}{(1+r)^n - 1}
```

A household misses its EMI when income plus savings, after basic needs, falls short:

```latex
income + savings - needs < EMI
```

A bank fails when its capital drops below the minimum share of its risk-weighted loans:

```latex
\frac{capital}{risk\ weighted\ assets} < minimum\ ratio
```

The repo rate, when no shock is set, follows a Taylor rule, where u is unemployment:

```latex
repo = neutral\ real\ rate + target + 1.5\,(inflation - target) - 0.5\,(u - u_{normal})
```

## Experiments and measurements

Every experiment runs the same world twice, with and without the shock, using the same random seed. The difference between the two runs is the effect. Repeat over 20 seeds and report the range, not one number.

| Experiment | What you change | What you look for | Version |
| --- | --- | --- | --- |
| Rate rise | Repo from 5.50% to 6.00%, then larger steps | Which income groups miss EMIs, and after how many months | 1 |
| Job shock | 10% of jobs lost in one month | Whether defaults keep rising after jobs return | 1 |
| Bank failure | Remove one bank, small then large | How many other banks fall, and the role of links | 1 |
| Loose fintech credit | Score cut-off from 700 to 620 | Early growth against later losses | 2 |
| Oil price jump | Oil up 50% | Inflation, then the rate response, then defaults | 2 |
| Cash support | Double the transfer during a job shock | Defaults avoided per ₹100 spent | 2 |

Measure four things each month:

- **Economy:** output, inflation, unemployment, wages.
- **Households:** EMI as a share of income, missed payments, savings and spending, split into ten income groups.
- **Lenders:** bad loan share, capital ratio, new lending, number of failures.
- **Spread:** how many people were affected directly, how many through a neighbour in a graph, and which single node causes the most damage. The last one uses DebtRank, a standard [contagion measure](https://arxiv.org/pdf/1608.07831.pdf).

## Proving it works

An interviewer’s first question will be “why should I believe this?” These six checks are the answer.

- [ ] **Money adds up.** Every loan is someone’s asset and someone’s debt, and totals match to the rupee each month.
- [ ] **Calm stays calm.** With no shock, the world runs for 10 years without exploding or dying.
- [ ] **The start looks like India.** Bad loans, debt, unemployment and capital match the linked figures above.
- [ ] **Known patterns appear on their own.** Firm sizes stay unequal, and poorer households spend more of each extra rupee.
- [ ] **Size does not change the answer.** Results at 100,000 and 10 million people agree within the seed range.
- [ ] **Sensitivity is known.** Vary each guessed parameter and rank which ones change the headline result.

State the limit openly: Eco explains how a shock can spread. It does not forecast the Indian economy.

## Technology and scale

Ten million people should fit on one ordinary machine. A quick test of a simplified household step (wages, EMIs, spending, defaults, 12 social links each) gave this on 4 cores with 15 GB of memory:

| People | Time per simulated month | Peak memory |
| --- | --- | --- |
| 100,000 | 0.001 seconds | 0.25 GB |
| 1,000,000 | 0.026 seconds | 0.32 GB |
| 10,000,000 | 0.21 seconds | 1.06 GB |

The test left out hiring, prices and bank contagion, so expect the full model to be many times slower. Build at 100,000 people and save 10 million for final runs.

| Part | Use | Why |
| --- | --- | --- |
| Simulation | Python with NumPy and Numba | Fast loops in the language fintech teams use |
| Graphs | SciPy sparse arrays; NetworkX for the 20 banks | NetworkX is too heavy for millions of nodes |
| Results | Parquet files queried with DuckDB | Real SQL practice on large data |
| Credit model | scikit-learn | Scores borrowers for the fintech lenders |
| Screen | Streamlit | A working dashboard in days |
| Quality | pytest and GitHub Actions | Runs the money check on every change |

Never draw all 10 million nodes. Show about 150 grouped nodes, such as “low-income borrowers of Bank 7”, and let the user click into one real neighbourhood.

## Build plan

*Chart: Version 1 is ready to show by mid-February (Build phases and the application date)*

Twelve weeks from 4 January 2027, two weeks per phase\
1\. Core economy\
2\. Loans and defaults\
3\. Rate shock, screen\
Send applications\
4\. Scale to 10 million\
5\. Fintech layer\
6\. Report and demo

The dates assume a start on 4 January and about 10 to 12 hours a week. Do not start a phase until the one before it passes its test:

1. **Core economy.** Six entities at 10,000 people. Passes when money adds up every month.
2. **Loans and defaults.** EMIs, missed payments, bank capital, 100,000 people. Passes when 10 calm years stay stable.
3. **Rate shock, screen.** The rate rise and bank failure experiments, on a dashboard. Passes when a stranger can run a shock without help.
4. **Scale to 10 million.** Passes when results match the 100,000 run.
5. **Fintech layer.** Lenders, credit bureau, payments and a trained credit model. Passes when the loose credit experiment runs. The housing market, deposit insurer and rest of the world come after this if time allows.
6. **Report and demo.** Passes when the report, a 2-minute video and a live link are public.

If time runs short, drop phase 5 before phase 4’s checks or the report.

## Turning it into a fintech internship

Apply with version 1 in mid-February instead of waiting for the finished project. One listings site says summer 2027 applications usually open between [December 2026 and February 2027](https://myinternships.in/internships/fintech-banking/bangalore). If a role you want is already open, apply now and add the link later.

Credit risk and data roles are the closest fit. A recent [credit risk analytics intern listing](https://freehire.me/jobs/credit-risk-analytics-intern-times-internet-5wf3v3pv) asks for strong SQL, Python with Pandas and NumPy, basic statistics, and risk monitoring reports. Eco can show each one:

| They ask for | Show them |
| --- | --- |
| SQL | Five saved DuckDB queries, such as missed EMIs by income group and loan age |
| Python | The simulation, with tests |
| Credit underwriting | The credit model, with its approval rate against its loss rate |
| Risk monitoring | The lender page of the dashboard |
| Clear thinking | A two-page summary of the rate rise result, including what could be wrong |

Backend roles at firms such as Razorpay and PhonePe list Java, Node.js and PostgreSQL instead. Eco helps less there unless you add an API.

A résumé line to complete once you have real results:

> Built an agent-based credit simulator of 10 million people and 20 banks in Python. Found that a 0.50-point rate rise lifted missed EMIs by \_\_% among \_\_ households, across 20 seeds.

Train the credit model on simulated borrowers, and say so. Its accuracy there does not show how it would do on real ones.

## Sources

The bank and household debt figures come from summaries of the RBI’s June 2026 Financial Stability Report. Check them against the report itself before publishing.

- [RBI policy decision, December 2026](https://taxguru.in/rbi/rbi-raises-repo-rate-6-percent-december-2026-mpc-meeting.html): repo, SDF and MSF rates
- [RBI directions on CRR and SLR](https://www.rbi.org.in/scripts/BS_ViewMasDirections.aspx?id=13160): reserve rules
- [Financial Stability Report summary, InsightfulX](https://insightfulx.in/rbi-financial-stability-report-june-2026/): capital and bad loans, March 2026
- [Financial Stability Report summary, RMA India](https://rmaindia.org/reserve-bank-of-india-rbi-releases-financial-stability-report-june-2026/): household debt
- [Labour survey, November 2026](https://www.peoplematters.in/news/recruiting-and-onboarding/indias-unemployment-rate-eases-to-47-pc-in-nov-govt-data-53972): unemployment and participation
- [Economic forecasting with an agent-based model](https://irihs.ihs.ac.at/id/eprint/6453/), 2023: the Austrian model, read this first
- [BeforeIT.jl paper](https://web3.arxiv.org/pdf/2502.13267) and [code](https://github.com/bancaditalia/BeforeIT.jl): a fast open version of it
- [Rethinking Financial Contagion](https://arxiv.org/pdf/1608.07831.pdf), 2016: how losses spread between banks
