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
