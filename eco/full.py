"""The full economy: every feature on, with the values chosen in the final calibration.

    from eco import full_world
    w = full_world(citizens=100_000, seed=1)      # already calibrated
    b = w.branch(); b.p.oil_price = 0.5
    b.step()

`Params()` alone still gives the small first version, so the older reports can be run again.
Sources for the values are in docs/features/validation.md.
"""
from .params import Params
from .world import World

MONTHS = 480                    # calm months before a world is used; 240 leaves unemployment too high
AGEING = 72                     # people age in the last 72 of them, so the calm world fits a growing workforce
FULL = dict(people=True, open_economy=True, sectors=True, finance=True,
            pass_through=0.65, personal_margin=0.05, floating_share=0.8,
            personal_holders=0.22, home_holders=0.10, wage_slope=1.0,
            spare_capacity=0.35,    # PUBLISHED: factories used about 74% of capacity on average, RBI OBICUS survey
            # growth and who spends (eco/growth.py)
            growth=0.055,           # GUESS: real GDP grew 6.5% to 7.7% a year lately, the workforce about 1%
            inflation_trend=0.04,
            public_invest=0.042,    # PUBLISHED: general government, 2024-25 (MoSPI)
            home_build=0.107, home_total=0.137,   # PUBLISHED: 13.7% of GDP for all household building and tools, with and without loans
            wear=0.049,             # derived: 13.4% of GDP wears out a year (PUBLISHED), over the capital that 31% investment and growth imply
            capital_months=24.5,    # TUNED to 13.2% of GDP invested by companies, private and public (PUBLISHED)
            markup=1.0,             # TUNED to employees' 33.2% of GDP (PUBLISHED); covers machines, taxes and interest too
            product_tax=0.09,       # TUNED: taxes on goods come to 9.1% of GDP (PUBLISHED), GST on households' shopping is part of it
            self_share=0.56,        # PUBLISHED: PLFS 2025
            self_pay=0.8,           # derived from PUBLISHED earnings: PLFS 2025
            outside_debt=0.5,       # PUBLISHED: insurance, provident and pension funds, small savings, part of mutual funds, March 2025
            transfer=6200.0, transfer_reach=0.4,   # TUNED to a deficit of 7.4% to 8.1% of GDP (PUBLISHED); comes to 4.7% of GDP
            large_exposure=0.20,    # PUBLISHED: RBI Large Exposures Framework, 20% of a bank's core capital
            bank_payout=0.30,       # GUESS: banks keep about 70% of profit to grow
            # loans
            debt_to_gdp=0.435,      # TUNED so that it comes out at 45.5% (PUBLISHED) after the last months of the calm run
            indebted=0.42,          # GUESS: 22% to 35% in 2018, when household debt was a third smaller against GDP
            emi_limit=0.60, personal_term=84,      # GUESS: vehicle, gold, study and farm loans count as personal
            late_home=0.78, late_personal=0.30, late_fintech=2.0,    # TUNED to loans late 31 to 90 days (CRIF) and app loans late 90 to 180 days (FACE)
            # how fast and how far people and firms react (docs/reports/step-16-reactions.md)
            order_speed=0.6, order_restock=3.0,    # GUESS: builders and services work off new orders in about a quarter
            net_debt_rule=True,     # firms count their cash against their loans before they stop investing
            export_elasticity=0.9,  # PUBLISHED: IMF Working Paper 15/161, 45 Indian industries
            personal_floating=0.57, # derived from PUBLISHED: 65.1% of retail loans float (RBI, June 2025), and floating_share of home loans
            mpc_poor=0.90,          # PUBLISHED: spent from each rupee of a monthly cash transfer, EAC-PM July 2026
            price_reaction=0.15,    # TUNED with wage_slope to inflation after a rate rise (Kapur and Behera)
            invest_reaction=0.05,   # TUNED to growth after a rate rise (Kapur and Behera)
            # banks, taxes and first jobs, round two of step 16
            deposit_extra=0.0215,   # derived: with half of a 5.5% repo rate, savers get 4.9%, banks' cost of funds in 2025-26 (PUBLISHED)
            firm_interest=True,     # the published cost of funds covers all deposits
            bank_cost=0.008,        # derived from PUBLISHED: running costs 2.0% of assets, less 1.3% of fees and other income
            bank_tax=0.25,          # PUBLISHED: company tax rate
            tax_wear=True,          # as in the tax law
            bond_margin=0.014,      # PUBLISHED: governments pay 6.6% (centre) to 7.4% (states) on their debt
            income_tax=0.085, tax_progressive=1.0, dividend_tax=0.13,  # TUNED to 3.4% of GDP (PUBLISHED); only the better paid pay
            rain_harvest=0.34,      # PUBLISHED: ICRIER Working Paper 269
            farm_supply=0.13,       # PUBLISHED: 0.06 to 0.2, Binswanger and others 1993, Pandey and others 2011 (ageconsearch.umn.edu/record/199100)
            graduate_own=0.5,       # GUESS: graduates wait for salaried work
            first_job=0.01,         # TUNED to joblessness at ages 15 to 29 (PLFS 2025)
            late_cure=0.43,         # TUNED: personal loans late 31 to 90 days against 91 to 180 days, CRIF
            # step 17 (docs/reports/step-17-mechanisms.md)
            past=True,              # PUBLISHED: the extra deficits of 2020-21 to 2023-24 (eco/past.py)
            loan_tools=0.40,        # derived from PUBLISHED: 76% of non-housing retail loans, 58% of household debt, are for
                                    # consumption, so about 60% of all debt other than home loans; the rest is farm, business and study
            save_tilt=0.5,          # TUNED to saving by income: the richest fifth saves 36.6% (2023) to 47% (2016), PRICE surveys
            firm_loan_months=72.0,  # GUESS: between short working capital and the 10 to 12 years of project loans (RBI 2014)
            foreign_share=0.238, foreign_control=0.091,    # PUBLISHED: NSE ownership report, September 2026; the second is foreign promoters alone
            world_prices=1.0,       # derived: copper falls 3.2% when world industry makes 1% less (IMF WEO April 2012); raw materials are about a third of these imports
            gulf_pay=0.28,          # PUBLISHED: PMC8409263 (2021), money sent to India against the oil price, 1996 to 2019 (RBI 2016 found 0.7 without other causes)
            gulf_pay_months=2.8,    # PUBLISHED: same study, 73% of the gap closes in a quarter
            slow_loans=0.291, slow_pass=0.31,      # PUBLISHED: RBI, share of MCLR loans in September 2026; the one-year MCLR fell 0.39 of 1.25 points
            gulf_goods=0.043,       # derived: oil countries spent 52% of extra oil income on imports (IMF 2006), and take about 7.5% of exports
            state_partners=0.8,     # derived from PUBLISHED: public investment is 1.8 times general government's own, 2024-25
            crowd_in=2.7)           # TUNED to 0.30 rupees of private investment per public rupee after a year (IMF Working Paper 15/264)


def full_params(**changes): return Params(**{**FULL, **changes})


def full_world(months=MONTHS, ageing=AGEING, **changes):
    return World(full_params(**changes)).calibrate(months, ageing)
