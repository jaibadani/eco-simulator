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
            pass_through=0.7, personal_margin=0.05, floating_share=0.8,
            personal_holders=0.22, home_holders=0.10, wage_slope=1.0,
            spare_capacity=0.35,    # PUBLISHED: factories used about 74% of capacity on average, RBI OBICUS survey
            debt_to_gdp=0.52)       # an aim, not a figure: the EMI limit holds the calm world near 0.42


def full_params(**changes): return Params(**{**FULL, **changes})


def full_world(months=MONTHS, ageing=AGEING, **changes):
    return World(full_params(**changes)).calibrate(months, ageing)
