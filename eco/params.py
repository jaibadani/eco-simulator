"""Every dial in the model. PUBLISHED = taken from a source, GUESS = to be calibrated."""
from dataclasses import dataclass


@dataclass
class Params:
    # --- simulation ---
    citizens: int = 100_000
    seed: int = 0
    banks: int = 20

    # --- reserve bank ---
    repo: float = 0.055            # PUBLISHED: RBI repo rate before December 2026
    msf_gap: float = 0.0025        # PUBLISHED: emergency lending rate = repo + 0.25 points
    sdf_gap: float = 0.0025        # PUBLISHED: deposit facility rate = repo - 0.25 points
    crr: float = 0.03              # PUBLISHED: cash reserve ratio
    inflation_trend: float = 0.04  # wages and public spending drift at the inflation target

    # --- government ---
    income_tax: float = 0.05       # GUESS
    sales_tax: float = 0.10        # GUESS
    profit_tax: float = 0.25       # GUESS
    public_spending: float = 0.15  # GUESS: first value; calibration then sets it
    stabiliser: float = 4.0        # GUESS: rise in public spending per point of extra unemployment
    transfer: float = 1000.0       # GUESS: rupees a month to the poorest 20% of households
    bond_margin: float = 0.007     # GUESS: bond rate over repo

    # --- banks ---
    capital_start: float = 0.177   # PUBLISHED: capital ratio, March 2026
    capital_min: float = 0.09      # PUBLISHED: regulatory minimum
    home_margin: float = 0.025     # GUESS
    personal_margin: float = 0.09  # GUESS
    firm_margin: float = 0.03      # GUESS
    slow_loans: float = 0.0        # share of firm loans that follow banks' own cost of funds (MCLR), not the repo rate
    slow_pass: float = 0.31        # part of a repo change that reaches those loans
    deposit_share: float = 0.5     # GUESS: deposit rate as a share of repo
    floating_share: float = 0.6    # GUESS: home loans whose rate follows the repo rate
    rate_lag: int = 3              # GUESS: months before a repo change reaches floating loans
    lgd_home: float = 0.35         # GUESS: loss when a home loan defaults
    lgd_personal: float = 0.75     # GUESS
    lgd_firm: float = 0.65         # GUESS
    bank_cost: float = 0.015       # GUESS: yearly running cost, share of loans
    interbank_links: int = 5       # GUESS
    interbank_size: float = 0.20   # GUESS: total lent to other banks, share of capital

    # --- households ---
    debt_to_gdp: float = 0.455     # PUBLISHED: household debt, RBI June 2026 report
    personal_share: float = 0.584  # PUBLISHED: non-housing share of household debt
    unemployment: float = 0.047    # PUBLISHED: November 2026
    skill_spread: float = 0.75     # GUESS: spread of log earnings
    basic_needs: float = 1500.0    # GUESS: rupees per person per month
    mpc_poor: float = 0.95         # GUESS: spent from each extra rupee, poorest
    mpc_rich: float = 0.50         # GUESS: same, richest
    bad_loans: float = 0.018       # PUBLISHED: gross bad loans, all bank lending, March 2026
    self_risk: float = 0.35        # GUESS: ups and downs of self-employed income
    hardship_cost: float = 0.6     # GUESS: extra cost during a hard spell, share of income
    hardship_months: float = 8.0   # GUESS: average length of a hard spell
    borrower_buffer: float = 0.4   # GUESS: borrowers' savings target against everyone else's
    emi_limit: float = 0.50        # GUESS: largest total EMI, share of income
    miss_npa: int = 3              # missed EMIs before a loan counts as bad (90 days)
    miss_writeoff: int = 12        # GUESS: missed EMIs before the loss is booked
    home_term: int = 240           # months
    personal_term: int = 60        # months
    home_holders: float = 0.12     # GUESS: share of households with a home loan
    personal_holders: float = 0.35 # GUESS

    # --- firms ---
    markup: float = 0.25           # GUESS
    reprice: float = 0.20          # PUBLISHED: share of prices that change in a month, CPI without food and fuel (RBI, April 2024)
    price_reaction: float = 0.05   # GUESS: price cut when unsold stock is double the target
    separation: float = 0.02       # GUESS: jobs that end each month
    stock_months: float = 1.0      # GUESS: target stock, months of sales
    size_tail: float = 1.1         # GUESS: firm size inequality
    wage_slope: float = 1.5        # TUNED to published inflation response: extra yearly wage growth per point of tightness

    capital_months: float = 12.0   # GUESS: machines and buildings, months of sales
    wear: float = 0.08             # GUESS: capital worn out each year
    invest_reaction: float = 0.5   # GUESS: % less capital wanted when its yearly cost rises 1%
    invest_months: float = 48.0    # GUESS: months to close the gap to the capital they want
    invest_loan_share: float = 0.3 # GUESS: part of investment paid with new loans

    # --- fintech lenders and credit bureau (off unless fintech=True) ---
    fintech: bool = False
    lenders: int = 10
    score_cutoff: float = 700      # GUESS: lowest credit score that gets a loan
    credit_model: dict = None      # trained model from eco.credit; replaces the score cut-off
    risk_cutoff: float = 0.10      # highest predicted chance of default that gets a loan
    fintech_margin: float = 0.20   # GUESS: over repo
    fintech_cost: float = 0.06     # GUESS: yearly running cost, share of loans
    fintech_capital: float = 0.20  # GUESS: own money, share of assets
    fintech_term: int = 12         # months
    fintech_size: float = 1.5      # GUESS: loan size, months of income
    fintech_demand: float = 0.02   # GUESS: monthly chance that a household applies
    fintech_writeoff: int = 6      # GUESS: missed EMIs before write-off
    log_applications: bool = False # keep records for training the credit model

    # --- networks ---
    social_links: int = 12         # GUESS
    social_weight: float = 0.2     # GUESS: influence of neighbours on confidence
    caution: float = 0.5           # GUESS: extra savings wanted when confidence is lost
    shops: int = 3                 # GUESS: firms each household buys from

    # --- feature/households (eco/households.py) ---
    people: bool = False           # switch, set when the world is built: ages, births, deaths, working life, migration
    participation: float = 0.593   # PUBLISHED: people aged 15+ who work or look for work, PLFS 2025, usual status (mospi.gov.in)
    retire_age: float = 60         # GUESS: employees; the self-employed stop 7 years later
    birth_rate: float = 18.4       # PUBLISHED: births per 1,000 people a year, SRS 2023 (censusindia.gov.in)
    net_migration: float = 0.0     # people arriving, less people leaving, per 1,000 a year
    farm_exit: float = 0.01        # GUESS: farmers a year who leave to look for a job, at the starting pay gap
    gig_fallback: float = 0.0      # monthly share of the long-term jobless who turn to small self-employed work
    graduates: float = 0.20        # GUESS: share of new workers with a degree
    skill_loss: float = 0.005      # GUESS: skill lost in each month without work
    training: float = 0.0          # share of the jobless trained each month, paid by the government
    training_cost: float = 15000.0 # GUESS: rupees per person trained
    training_gain: float = 0.10    # GUESS: higher skill after training
    pension: float = 0.0           # rupees a month to each person aged 60 or more, at the world's first-month wages; rises with wages
    min_wage: float = 0.0          # rupees a month, at the world's first-month wages; rises with wages; 0 means none
    min_wage_reach: float = 0.6    # GUESS: share of workers whose employer obeys it
    min_wage_job_loss: float = 0.02 # GUESS: extra monthly chance of losing the job when the law doubles its cost
    save_target: float = 1.0       # 1.2 means households want 20% more in the bank
    rate_saving: float = 0.0       # rise in that target for each point on the repo rate, 0.05 = 5%
    emi_extend: float = 0.0        # share of home loans that get longer, instead of a higher EMI, when rates rise
    emi_holiday: float = 0.0       # share of up-to-date bank borrowers whose EMIs are paused this month
    # --- feature/policy: government and reserve bank (eco/policy.py). Defaults change nothing. ---
    # taxes. income_tax, sales_tax (GST) and profit_tax above are also levers
    tax_slabs: bool = False        # use India's income tax slabs instead of the flat income_tax
    tax_free_income: float = 1.2e6 # PUBLISHED: no tax up to 12 lakh a year, FY 2026-27 (only with tax_slabs)
    top_tax: float = 0.30          # PUBLISHED: rate above 24 lakh a year, FY 2026-27 (only with tax_slabs)
    tax_progressive: float = 0.0   # 0 = flat income_tax; 1 = the same total, taken only from pay above the middle worker's
    dividend_tax: float = 0.0      # tax on dividends paid to owners
    gst_pass_through: float = 0.7  # GUESS: part of a GST change that reaches prices
    gst_essentials_cut: float = 0.0  # points of GST taken off basic needs
    gst_luxury: float = 0.0        # extra GST on spending beyond five times basic needs
    # spending and welfare. transfer and stabiliser above are also levers
    extra_spending: float = 0.0    # day-to-day public spending added, share of GDP
    public_works: float = 0.0      # roads, power and other building added, share of GDP
    works_return: float = 0.15     # GUESS: extra yearly output per rupee of public works in place
    works_wear: float = 0.04       # GUESS: public works worn out each year
    transfer_reach: float = 0.2    # poorest share of households that gets `transfer`
    basic_income: float = 0.0      # rupees a month to every person
    jobless_pay: float = 0.0       # rupees a month to every worker without a job
    public_jobs: float = 0.0       # public jobs on offer to people without work, share of all workers
    public_job_pay: float = 7500.0 # GUESS: rupees a month for a public job
    # debt and fiscal limits
    bond_years: float = 0.0        # years over which government debt is repriced; 0 = at once
    debt_premium: float = 0.0      # rise in the bond rate per 1.00 of extra debt to GDP
    outside_debt: float = 0.0      # build-time switch: debt held outside banks at the start, share of GDP
    outside_payout: float = 0.3    # GUESS: part of the interest on it paid in cash, the rest is added to savings
    deficit_limit: float = 1.0     # highest yearly deficit, share of GDP; 1 = no limit
    debt_limit: float = 10.0       # debt the government steers back to, share of GDP; 10 = no limit
    fiscal_by_tax: bool = False    # meet a limit with a surcharge on pay instead of spending cuts
    fiscal_speed: float = 1.0      # GUESS: share of a deficit gap closed each year
    debt_speed: float = 0.05       # GUESS: share of excess debt the government aims to repay each year
    # reserve bank. crr, sdf_gap and msf_gap above are also levers
    repo_shift: float = 0.0        # added to the repo rate, whether it is fixed or set by the rule
    rbi_rule: bool = False         # the RBI sets the repo rate itself when no rate is given
    rbi_target: float = 0.04       # PUBLISHED: inflation target, kept until March 2031
    rbi_inflation_weight: float = 1.5  # GUESS: textbook Taylor rule
    rbi_jobs_weight: float = 0.5   # GUESS: cut in points per point of extra unemployment
    rbi_smoothing: float = 0.8     # GUESS: weight on the previous rate at each meeting
    rbi_meeting: int = 2           # PUBLISHED: months between rate decisions
    rbi_floor: float = 0.02        # GUESS
    rbi_ceiling: float = 0.12      # GUESS
    slr: float = 0.18              # PUBLISHED: share of deposits banks must keep in government bonds
    bond_buying: float = 0.0       # RBI bond purchases (+) or sales (-) a year, share of GDP
    buying_effect: float = 0.05    # GUESS: fall in the bond rate per 1.00 of GDP bought
    liquidity_scale: float = 0.01  # GUESS: spare cash, share of deposits, that moves the overnight rate most of the way
    # --- feature/external: trade, rupee, oil, monsoon, pandemic (sources in docs/features/external.md) ---
    # levers: every one is neutral at its default
    world_demand: float = 0.0      # change in foreign income against its normal path, -0.05 = 5% lower
    foreign_tariff: float = 0.0    # extra tariff other countries put on our exports
    import_tariff: float = 0.0     # extra tariff we put on imports other than oil
    oil_price: float = 0.0         # change in the world oil price, 0.5 = 50% dearer
    rupee_shock: float = 0.0       # push on the rupee, 0.05 = 5% weaker
    foreign_rate: float = 0.0      # change in interest rates abroad, 0.01 = 1 point
    capital_outflow: float = 0.0   # money foreign investors pull out, share of yearly GDP, at a yearly pace
    outflow_months: int = 12       # how long they keep pulling out
    remittances: float = 0.0       # change in money sent home by workers abroad
    rain_shortfall: float = 0.0    # monsoon rain below normal, 0.10 = 10% less; negative = good rains
    rain_months: int = 12          # one harvest year
    food_shock: float = 0.0        # food price change from any other cause
    pandemic: float = 0.0          # people one sick person infects when nobody is careful, 0 = no pandemic
    lockdown: float = 0.0          # 0 = open, 1 = as strict as India in April to June 2020
    lockdown_months: int = 3
    fx_intervention: float = 0.5   # GUESS: share of any dollar gap the reserve bank covers from its reserves
    oil_pass: float = 0.7          # GUESS: share of an oil price rise passed on to buyers
    open_economy: bool = False     # True: the rupee also reacts to the repo rate, and imports to demand at home
    # facts and behaviour behind the levers
    export_share: float = 0.222    # PUBLISHED: exports, share of GDP, 2025-26
    import_share: float = 0.244    # PUBLISHED: imports, share of GDP, 2025-26
    oil_share: float = 0.044       # PUBLISHED: oil imports, 174 of about 3,930 billion dollars of GDP, 2025-26
    oil_export_share: float = 0.010 # PUBLISHED, scaled up: refined oil exports, 23 billion dollars in April to October 2025
    current_account: float = -0.006  # PUBLISHED: share of GDP, 2025-26
    remittance_share: float = 0.040  # PUBLISHED: share of GDP, 2025-26
    fx_reserves: float = 0.175     # PUBLISHED: 689 billion dollars, March 2026, share of GDP
    farm_share: float = 0.18       # PUBLISHED: farming, share of the economy, 2025-26
    food_weight: float = 0.3675    # PUBLISHED: food in the consumer price index, 2024 series
    food_need_share: float = 0.5   # GUESS: food in the basic needs of a household
    rain_food_price: float = 0.27  # PUBLISHED: 10% less rain adds up to 1 point to inflation, through food
    farm_supply: float = 0.0       # PUBLISHED in eco/full.py: extra crops grown when prices rise 1%, 0 = as much as people want
    farm_months: float = 36.0      # GUESS: months until farming has grown into a new level of demand
    rain_harvest: float = 0.3      # GUESS: % of farm output lost per 1% less rain
    food_elasticity: float = 0.4   # GUESS: % less food bought when it costs 1% more
    world_elasticity: float = 1.5  # GUESS: % more exports when foreign income rises 1%
    export_elasticity: float = 0.6 # GUESS: % more exports when they get 1% cheaper abroad
    import_elasticity: float = 0.4 # GUESS: % fewer imports when they cost 1% more
    import_income: float = 1.2     # GUESS: % more imports when demand at home rises 1%
    oil_elasticity: float = 0.1    # GUESS
    trade_months: float = 6.0      # GUESS: months for trade volumes to follow prices
    import_pass: float = 0.2       # GUESS: share of dearer imports passed on to buyers
    export_dollar: float = 0.6     # GUESS: share of a weaker rupee that exporters keep as higher rupee prices
    fx_flow: float = 3.0           # GUESS: % weaker rupee when 1% of GDP a year leaves uncovered
    fx_rate: float = 1.0           # GUESS: % stronger rupee per point of extra interest at home
    outflow_risk: float = 1.0      # GUESS: points added to firm loan rates when 1% of GDP a year leaves
    remittance_homes: float = 0.2  # GUESS: share of households with someone working abroad
    lockdown_work: float = 0.28    # TUNED to output in April to June 2020: share of workers who cannot work in a full lockdown
    lockdown_spend: float = 0.4    # TUNED, same: share of optional spending that stops in a full lockdown
    lockdown_spread: float = 0.7   # GUESS: share of infections a full lockdown prevents
    fear: float = 0.5              # GUESS: optional spending avoided, per share of households infected
    immunity_months: float = 12.0  # GUESS
    # --- feature/firms: sectors and supply chains (needs sectors=True, except markup_shift) ---
    sectors: bool = False          # switch, fixed when the world is built
    markup_shift: float = 0.0      # added to every firm's markup, works without sectors too
    productivity: float = 1.0      # output per worker, all firms
    productivity_spread: float = 0.10 # GUESS: how much firms in a sector differ
    competition: float = 0.7       # GUESS: how far rivals' costs, not its own, set a firm's price
    price_sensitivity: float = 5.0 # GUESS: how strongly buyers prefer cheaper firms
    switching: float = 0.05        # GUESS: buyers who look at a rival each month
    invoice_months: float = 1.5    # PUBLISHED: 43 days on average, ggaindia.com debtor days benchmark, FY 2025-26
    input_months: float = 1.0      # GUESS: stores of inputs, months of use
    restock_months: float = 12.0   # GUESS: months to bring input stores back to target
    input_need: float = 0.7        # GUESS: output lost when an input runs out (1 = all of it)
    shortage_pricing: float = 0.4  # GUESS: monthly price rise if no order can be filled; it fades by a tenth a month
    spare_capacity: float = 0.25   # GUESS: output machines could add on top of normal
    credit_months: float = 9.0     # TUNED towards published exits: most a bank lends a firm, months of value added
    bankrupt_months: int = 3       # GUESS: months of unpaid bills before a firm closes
    entry_rate: float = 0.08       # GUESS: monthly chance that an empty plant reopens
    entry_size: float = 0.5        # GUESS: a new firm's size against the usual for its plant
    food_tilt: float = 0.25        # GUESS: extra food share of the poorest against the richest
    basket_rigidity: float = 0.5   # GUESS: 0 = fixed rupees per sector, 1 = fixed quantities
    # share of normal output a sector can make (below 1 = a supply cut)
    supply_farming: float = 1.0
    supply_goods: float = 1.0
    supply_energy: float = 1.0
    supply_materials: float = 1.0
    supply_construction: float = 1.0
    supply_trade: float = 1.0
    supply_business: float = 1.0
    supply_public: float = 1.0
    # price a sector charges against normal
    pricing_farming: float = 1.0
    pricing_goods: float = 1.0
    pricing_energy: float = 1.0
    pricing_materials: float = 1.0
    pricing_construction: float = 1.0
    pricing_trade: float = 1.0
    pricing_business: float = 1.0
    pricing_public: float = 1.0
    # how much households want of a sector's goods against normal
    demand_farming: float = 1.0
    demand_goods: float = 1.0
    demand_energy: float = 1.0
    demand_materials: float = 1.0
    demand_construction: float = 1.0
    demand_trade: float = 1.0
    demand_business: float = 1.0
    demand_public: float = 1.0
    # --- finance: feature/finance (needs finance=True; sources in docs/features/finance.md) ---
    finance: bool = False          # switch for interbank lending, capital rules, homes, shares and UPI
    # bank rules
    capital_buffer: float = 0.025  # PUBLISHED: capital conservation buffer
    ccyb: float = 0.0              # PUBLISHED: countercyclical buffer, not switched on in India
    capital_cushion: float = 0.062 # TUNED: extra capital banks choose to hold, so the total is capital_start
    bank_payout: float = 0.75      # GUESS: part of profit paid out while below the capital goal
    capital_squeeze: float = 3.4   # PUBLISHED: 1 point too little capital cuts lending 2.3% to 4.5%
    rw_home: float = 0.35          # PUBLISHED: risk weight, most home loans
    rw_personal: float = 1.25      # PUBLISHED: risk weight, consumer credit
    rw_firm: float = 1.0           # GUESS: risk weight, firm loans
    rw_fintech: float = 1.0        # GUESS: risk weight, bank loans to fintech lenders
    # interbank lending, failures and runs
    interbank_freeze: float = 0.0  # share of normal lending between banks that has dried up
    interbank_spread: float = 0.001 # GUESS: over repo
    interbank_lgd: float = 0.60    # GUESS: loss on money lent to a failed bank
    window_stigma: float = 0.5     # GUESS: new loans cut per unit of deposits borrowed from the reserve bank
    last_resort: float = 1.0       # share of a cash shortage the reserve bank covers
    fire_discount: float = 0.10    # GUESS: price cut on bonds sold in a hurry
    bailout: float = 1.0           # share of a failed bank's hole paid by the state
    insured_limit: float = 500_000 # PUBLISHED: deposit insurance per depositor, starting rupees
    run_speed: float = 0.3         # GUESS: monthly chance of leaving a fully distrusted bank
    run_insured: float = 0.1       # GUESS: same chance for insured depositors, relative to uninsured
    # homes
    ltv_max: float = 0.80          # PUBLISHED: largest loan, share of the home's price (90% small, 75% large loans)
    stamp_duty: float = 0.06       # GUESS: tax on home purchases, differs by state
    foreclosure: float = 0.3       # GUESS: defaulted homes that the bank sells
    forced_discount: float = 0.25  # GUESS: price cut in a forced sale
    smallest_home: float = 0.5     # GUESS: people do not buy a home below this share of the usual one
    owner_share: float = 0.80      # GUESS: households that own a home
    house_months: float = 48.0     # GUESS: home value, months of income
    home_loan_buyers: float = 0.25 # TUNED: part of housing demand that depends on loans
    home_turnover: float = 0.03    # GUESS: homes listed each year
    home_wear: float = 0.01        # GUESS: housing worn out each year
    new_build: float = 0.6         # GUESS: part of loan-financed purchases that are new homes
    build_reaction: float = 0.5    # GUESS: % more homes offered when real prices rise 1%
    house_speed: float = 0.05      # GUESS: part of the price gap closed each month
    house_momentum: float = 0.9    # GUESS: how much last month's price growth carries on
    house_wealth: float = 0.03     # GUESS: yearly spending per extra rupee of home value
    # shares
    market_to_gdp: float = 1.2     # PUBLISHED: listed shares against GDP, about
    equity_premium: float = 0.05   # GUESS: extra yearly return asked for holding shares
    rate_belief: float = 0.20      # TUNED: part of a rate change investors think will last
    trend_chasers: float = 0.5     # GUESS: how strongly recent price moves feed on themselves
    market_noise: float = 0.04     # GUESS: monthly news shocks
    foreign_flow: float = 0.0      # net foreign buying each month, share of market value
    outflow_shares: float = 0.5    # GUESS: part of `capital_outflow` (external) that is share sales
    flow_impact: float = 5.0       # PUBLISHED: % price rise when 1% of the market is bought
    stock_tax: float = 0.001       # PUBLISHED: securities transaction tax on delivery trades
    stock_turnover: float = 0.8    # GUESS: shares traded in a year, share of market value
    tax_calms: float = 60.0        # GUESS: how fast the tax drives out trend chasers
    stock_wealth: float = 0.03     # GUESS: yearly spending per extra rupee of shares
    stock_invest: float = 0.1      # GUESS: % more investment when shares are 1% dearer than usual
    # payments
    upi_share: float = 0.6         # GUESS: households that use UPI
    upi_mdr: float = 0.0           # PUBLISHED: fee on shops, share of the payment
    upi_user_fee: float = 0.0      # PUBLISHED: fee on customers
    upi_fee_pain: float = 250.0    # TUNED: at a 0.5% fee three users in four stop
    upi_social: float = 1.0        # GUESS: pull of friends who use it
    upi_outage: float = 0.0        # share of the month UPI is down
    cash_fallback: float = 0.5     # GUESS: purchases made in cash when UPI is down
    shop_refusal: float = 30.0     # GUESS: how fast a shop fee makes shops refuse UPI
    cash_cost: float = 0.005       # GUESS: shops' cost of handling cash, share of cash sales
    # fintech lenders (also need fintech=True)
    fintech_rate_cap: float = 1.0  # highest yearly rate lenders may charge
    data_sharing: float = 0.0      # applicants who share bank data, so the trained model judges them
    # --- growth: real growth and who builds and saves (eco/growth.py). Defaults change nothing. ---
    growth: float = 0.0            # real output per worker, growth a year; a growing world also fixes public spending at public_share
    self_share: float = 0.5        # share of workers who start self-employed
    public_share: float = 0.107    # PUBLISHED: government consumption, share of GDP, 2025-26, MoSPI
    public_invest: float = 0.0     # PUBLISHED in eco/full.py: public building, share of GDP
    home_build: float = 0.0        # PUBLISHED in eco/full.py: homes and tools households pay for without a loan, share of GDP
    build_informal: float = 0.5    # GUESS: part of it done by the self-employed
    self_pay: float = 0.0          # average self-employed earnings against an employee's pay; 0 = as first drawn
    indebted: float = 0.0          # share of households with a bank loan; calibration then sets how many borrow and how much; 0 = only how many
    late_cure: float = 0.0         # some borrowers miss EMIs although they have money (disputes, failed payments, moves); share of them who resume each month; 0 = nobody does
    late_home: float = 1.0         # how often this happens on home loans, against the average
    late_personal: float = 1.0     # same, personal loans
    late_fintech: float = 1.5      # same, small app loans
    late_jobless: float = 3.0      # GUESS: and in homes where someone is out of work
    large_exposure: float = 0.0    # most a bank may lend one firm, share of its capital; 0 = no limit
    # --- step 17 (docs/reports/step-17-mechanisms.md). Defaults change nothing. ---
    home_total: float = 0.0        # all building and tools households buy, with and without loans, share of GDP; then home_build is only the start
    loan_tools: float = 0.0        # share of new personal loan money that goes into a farm, a small business or tools, not into shopping
    save_tilt: float = 0.0         # how much faster saving and building rise than spare income, 0 = in step with it
    firm_loan_months: float = 48.0 # GUESS: time in which firms repay a loan
    state_partners: float = 0.0    # rupees that state companies build with borrowed money for each rupee of extra public works
    crowd_in: float = 0.0          # extra capital private firms want, in rupees, per rupee of extra public works in place
    foreign_share: float = 0.0     # share of companies' dividends that goes to owners abroad
    foreign_control: float = 0.0   # share of companies run from abroad: profit they keep here is saving by foreigners
    world_prices: float = 0.0      # % change in world prices of imports other than oil when world demand changes 1%
    gulf_pay: float = 0.0          # % more money sent home by workers abroad, in the long run, when oil costs 1% more
    gulf_goods: float = 0.0        # % more exports, in the long run, when oil costs 1% more, because oil countries buy more
    gulf_pay_months: float = 24.0  # months until the money sent home has followed the oil price
    gulf_months: float = 24.0      # GUESS: months until purchases by oil countries have followed the oil price
    # --- step 18 (docs/reports/step-18-families.md). Defaults change nothing. ---
    loan_count: int = 1            # loans a borrower takes one after another, each this many times smaller; 1 = one big loan
    loan_gap: float = 6.0          # average months between them
    kin_givers: float = 0.0        # share of households that give money to relatives in a year; 0 = nobody does
    kin_getters: float = 0.0       # share that get it
    kin_gift: float = 0.0          # share of income that givers give
    kin_size: int = 50             # GUESS: households in a family network
    past: bool = False             # the calm world lives through 2020 to 2024: lockdown and the published deficits (eco/past.py)
    product_tax: float = 0.0       # taxes on goods besides GST: fuel, alcohol, customs, share of final sales
    # --- feature/validation (sources in docs/features/validation.md) ---
    pass_through: float = 1.0      # share of a repo change that reaches the rate on new household loans; PUBLISHED: 0.64 to 0.74

    # --- accuracy, second round (sources in docs/reports/step-16-reactions.md) ---
    # builders, shops, offices and public services make what is ordered; they cannot sell from a store
    order_speed: float = 0.2       # share of a change in orders these firms plan for next month; 0.2 = like factories
    order_restock: float = 12.0    # months in which they work off a queue of orders
    fuel_reprice: float = 0.2      # share of energy firms changing price each month; 1 = pump prices follow crude at once
    net_debt_rule: bool = False    # count a firm's cash against its loans before calling it too deep in debt to invest
    personal_floating: float = 0.0 # other household loans whose rate follows the repo rate
    deposit_extra: float = 0.0     # part of the deposit rate that does not move with the repo rate
    bank_tax: float = 0.0          # tax on bank profit
    tax_wear: bool = False         # firms take worn-out machines off the profit they pay tax on
    first_job: float = 1.0         # chance of a graduate's first job, against an experienced worker's; without a degree, its square root
    graduate_own: float = 1.0      # graduates who start out self-employed, against people without a degree
    firm_interest: bool = False    # firms' deposits earn interest too
