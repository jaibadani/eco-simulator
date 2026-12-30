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
    reprice: float = 0.20          # GUESS: share of firms changing price each month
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
