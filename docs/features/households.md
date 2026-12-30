# People, jobs and households

**Finding: with people who age, retire, move and train, Eco still starts close to India, and the rate-rise result keeps its direction and rough size. Raising the repo rate from 5.5% to 9.5% adds 15.4% (±0.6) missed EMIs, against 18.2% (±1.6) without this feature. Unemployment rises 1.63 points in both.** (8 seeds, average over year 2.)

Turn it on with `Params(people=True)`. It is off by default so that Eco gives exactly the same numbers as before. The integrated build should turn it on: the population levers and the new outputs need it.

## What it adds

- **People.** Every home lists its members and their ages. People have birthdays, have children, die, start work, retire, and move in or out. When a home empties, a young adult from a larger home inherits it.
- **Skills.** Pay depends on talent, education and years of work. Skills fade without work and can be raised by training.
- **Sectors.** Every worker is in farming, manufacturing, construction, trade or services.
- **Farm to city moves.** Farmers leave for a job when city pay looks better. Those who find nothing for six months go back.
- **Income classes.** Poor, lower, middle and rich, by income per person against basic needs: below 1.5 times, 3 times, 9 times, and above.
- **EMI options.** Longer loans instead of higher EMIs, and an EMI holiday.
- **Minimum wage, old-age pension, job training, and a savings lever.**

Birthdays, births, deaths, retirement and moves start when calibration ends. Before that the population stands still, so the starting ages match India.

## Levers

All are read every month, so they can change in a running world. Effects are averages over months 13 to 36, against the same world with nothing changed (100,000 people, 8 seeds). "Points" are percentage points.

| Parameter | Label | Unit | Default | Low, high | What it does | Tested effect |
| --- | --- | --- | --- | --- | --- | --- |
| `participation` * | People who want work | share of 15+ | 0.593 | 0.56, 0.63 | More people look for jobs | 0.63: unemployment +0.39 points, output +4.9%, prices -2.5% |
| `retire_age` * | Retirement age | years | 60 | 55, 65 | Older people work for longer | 65: labour force +3.1%, unemployment +0.54 points, output +2.7% |
| `birth_rate` * | Births | per 1,000 a year | 18.4 | 10, 30 | More children to feed. New workers come 18 years later | 30: poor +0.45 points |
| `net_migration` * | People moving in | per 1,000 a year | 0 | -10, 20 | Adds young workers, or takes them away | 20: labour force +6.5%, unemployment +3.2 points, output +7.3% |
| `farm_exit` * | Farmers leaving for jobs | share a year | 0.01 | 0, 0.05 | Moves workers from farms to the job queue | 0.05: farm jobs -1.5 points, unemployment +1.0 points |
| `gig_fallback` * | Turning to small self-employed work | share of long-term jobless a month | 0 | 0, 0.2 | Hides unemployment in low-paid work | 0.2: unemployment -0.43 points, output -0.9% |
| `graduates` * | New workers with a degree | share | 0.20 | 0.2, 0.6 | Better paid entrants; slow | 0.6: skill +0.4% |
| `skill_loss` * | Skill lost out of work | share a month | 0.005 | 0, 0.03 | Makes long unemployment costly | 0.03: skill -1.2%, output -1.2% |
| `training` * | Jobless people trained | share a month | 0 | 0, 0.1 | Government pays firms to train them | 0.1: skill +1.0%, output +1.5%, investment +6.8% |
| `pension` * | Old-age pension | ₹ a month | 0 | 0, 2000 | Government pays everyone aged 60+ | 1000: poor -2.3 points, missed EMIs -1.7 points, prices +2.8% |
| `min_wage` | Minimum wage | ₹ a month | 0 | 0, 12500 | Firms top up low pay, raise prices, and drop some workers | 10000: Gini -1.0 points, prices +2.7%, unemployment +0.40 points |
| `save_target` | How much people want to save | multiple | 1.0 | 0.9, 1.2 | Higher means less spending | 1.1: output -4.8%, unemployment +1.6 points |
| `rate_saving` | Saving reacts to interest rates | rise in target per point | 0 | 0, 0.1 | Rate rises also cut spending | 0.1, repo at 7.5%: unemployment 3.0 points higher than without it |
| `emi_extend` | Longer loans instead of higher EMIs | share of home loans | 0 | 0, 1 | Keeps the EMI and adds months, up to 30 years | 1, repo to 7.5%: missed EMIs +0.35 points, against +0.53 without |
| `emi_holiday` | EMI holiday | share of up-to-date borrowers | 0 | 0, 0.5 | Pauses bank EMIs; interest joins the loan | 0.25: missed EMIs -3.6 points, household debt +6.6 points of GDP |

\* Needs `people=True`.

Rupee amounts are at the wages of the world's first month and then rise with wages. The switch and four fixed inputs sit beside the levers in `eco/params.py`: `people`, `training_cost`, `training_gain`, `min_wage_reach`, `min_wage_job_loss`. The older parameters `income_tax`, `emi_limit`, `basic_needs`, `caution`, `borrower_buffer` and `hardship_cost` are also read every month and can be used as levers.

`households.levers.json` lists the same levers for the website.

## New monthly outputs (only with `people=True`)

| Name | Unit | Meaning |
| --- | --- | --- |
| `population`, `births`, `deaths`, `arrivals` | people | `population` always equals last month plus births, less deaths, plus arrivals |
| `children`, `seniors` | share | Under 15, and 60 or older |
| `participation`, `labour_force` | share of 15+, people | Working or looking for work |
| `people_poor`, `_lower`, `_middle`, `_rich` | share of people | Income classes |
| `missed_poor` and the other three | share of borrowers | Missed an EMI, by class |
| `saving_poor` and the other three, `saving_rate` | share of income | Saved this month, by class and overall |
| `gini` | 0 to 1 | Inequality of income per person |
| `moved_up`, `moved_down` | share of homes | Changed class over a year |
| `jobs_farming`, `_manufacturing`, `_construction`, `_trade`, `_services` | share of workers | Employment by sector |
| `pay_farming` and the other four, `pay` | ₹ at first-month prices | Average earnings; `pay` covers employees only |
| `jobless_farming` and the other four | share | Out of work, by last sector |
| `jobless_basic`, `_secondary`, `_graduate`, `jobless_youth`, `long_jobless` | share | By education, under 30, and out of work for 6 months or more |
| `skill`, `self_employed` | units a month, share | Average skill, self-employed workers |

## Hooks in `eco/world.py`

Each line ends with `# hook: households`.

| Where | Call | Must run after | Must run before |
| --- | --- | --- | --- |
| `__init__`, after `workers` is drawn | `spare_slots` | Household sizes | Anything of length `W` |
| `__init__`, after `informal_weight` | `build` | Jobs and skills | Starting incomes |
| `calibrate`, before and after the loop | `self.clock` off, then on | | |
| `step`, stage 2 | `old_rate = self.home_rate` | | Floating rates move |
| `step`, end of stage 2 | `start_month` | Floating rates moved | Firms plan and hire |
| `step`, after `self.slack` | `jobless` | Hiring | Wages, public spending |
| `step`, stage 4, after `bill` and after `pay` | `firm_topup`, then add the extra pay | Hiring | The firm's wage loan; income tax |
| `step`, stage 5a, inside the loan loop, after `ok` and `cost` | `holiday` | `due` and `ok` | Money moves |
| `step`, stage 5c, after `target` | `savings_target` | | `spend` |
| `step`, after prices change | `self.price[change] *= self.hh_dearer[change]` | New prices are set | |
| `step`, before the row is saved | `record` | Everything | `history.append` |

### For the integrator

- `job == -3` means not in the labour force. Count unemployment as `(job == -1).sum() / (job != -3).sum()`. The row already does.
- `W` is larger with `people=True`, because homes keep spare places for future workers. Use `job != -3` to count real workers.
- If the firms module sets `self.f_sector` before `households.build` runs, workers use it (0 farming, 1 manufacturing, 2 construction, 3 trade, 4 services). If it is set later in `__init__`, it is still used from the first month. If it is never set, this module makes its own. Sector lists of another length need a change to `SECTORS`, `SELF` and `ALL_WORKERS`.
- The firms module may replace the price line. Keep the minimum wage line straight after it, or prices will not pass on the cost.
- The policy module resets `job == -4` to -1 at the start of a month. That must happen before `start_month`.
- `start_month` changes `self.public` in line with population. A policy module that sets `self.public` afresh each month would undo that.
- `np.random.default_rng([seed, month, 1])` is this module's own stream. The minimum wage uses `[seed, month, 1, 7]`.

## Is it correct?

| Check | Result |
| --- | --- |
| Off by default: every monthly number equals `main`, with and without fintech lenders | Pass |
| Money adds up every month at extreme settings, with a rate jump to 12% | Pass, 10 combinations |
| Every person is counted once, and each worker is one living adult | Pass |
| Births and deaths match the dials | Pass |
| Levers push the way they should | Pass for those in the tests |
| Ages match India: 24.2% children, 9.7% aged 60+ | Pass: 24.2% and 9.8% |
| Share of people 15+ in the labour force: 59.3% | Pass: 60.1% |
| Farming's share of workers: 43.0% | Pass: 42.9%, but set from the published figure, not predicted |
| Income Gini near the plan's 0.45 | Pass: 0.45 |
| Youth unemployment: published 9.9% | **Fail: about 5%.** Young people find work as easily as anyone else here |

Ten calm years: unemployment moves from 4.6% to 5.1%, people aged 60+ from 9.8% to 12.4%, and missed EMIs from 7.7% to 10.4%. Without this feature missed EMIs stay near 8%. The rise comes mostly from poor households, probably because homes that lose an earner keep their loans. Compare twin worlds, not one world over time.

Speed: a 100,000 person month takes about 0.026 seconds, against about 0.02. At 2 million it takes 0.77 against 0.34, and memory rises from 0.47 to 0.55 GB.

## Still wrong or guessed

- **Big government payments look too good.** Pensions are paid with new government debt, and Eco's debt has no cost to growth. The self-employed can also always sell more. So ₹1,000 a month lifts output 4.8%, which is too much to believe. Trust the direction, not the size. The same goes for `emi_holiday` and `save_target`.
- The number of homes is fixed, so a growing population means bigger homes.
- Jobs are found quickly, so few people stay out of work for long and `skill_loss` does little.
- Farm to city moves change a worker's sector, not where the household lives.
- Sectors differ only in who works there. Different prices and demand need the firms module.
- Education shares above secondary, experience pay, the farm exit rate, training gains, class lines and the minimum wage's reach and job losses are guesses.
- Men and women are not told apart, although published participation is 79% and 40%.

## Sources

- Jobs, sectors, participation, youth unemployment: [PLFS annual report 2025](https://www.mospi.gov.in/uploads/latestReleases/latest_release_1774607827733_3e8964a9-268b-4cc9-ad65-cfc8a9e32f08_Press_note_AR_PLFS_2025_23032025_V2.1_26032026_final.pdf)
- Births, deaths, infant deaths: [summary of SRS 2023](https://visionias.in/current-affairs/news-today/2025-09-05/social-issues/sample-registration-system-srs-statistical-report-2023-released); ages: [PTI report on SRS 2023](https://www.theweek.in/wire-updates/national/2025/09/04/del114-census-ageing.html)
- Pay gain from college: [IZA discussion paper 15002](https://docs.iza.org/dp15002.pdf)
