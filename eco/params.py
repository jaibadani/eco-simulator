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
