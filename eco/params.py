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
    slr: float = 0.18              # PUBLISHED: safe assets banks must hold, share of deposits
    safe_assets: float = 0.26      # GUESS: safe assets banks hold in calm times, share of deposits
    moratorium: float = 0.0        # share of borrowers short of cash who may skip EMIs (interest still runs)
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
