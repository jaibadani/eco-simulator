"""The pandemic borrowing of April 2020 to March 2024, played into the calm world before it is used.

Without it the government of the calm world owes less than India's: it never borrowed for the pandemic. Only the extra
deficits are typed in, and they are published. The debt itself is not: it follows from them, from the deficits the model
runs by itself, and from growth, so it can still come out wrong.

Simplification: the lockdown's slump and the relief that fought it are taken to cancel out in the real economy, and
households put the relief into long-term savings. India's households did save far more in 2020-21 than in normal years.
Playing the slump and the relief separately was tried: the relief then set off a boom that India never had.

The world is used from January 2027, so April 2020 is 81 months before the calibration ends.
"""
START = 81
NORMAL = 0.072                                                   # PUBLISHED: deficit of centre and states in 2019-20, share of GDP
DEFICITS = [0.131, 0.095, 0.096, 0.086]                          # PUBLISHED: 2020-21 to 2023-24 (RBI, State Finances, id=22708)


def month(w, left):
    """`left` is how many months of calibration remain, this one included. Runs before the month starts."""
    t = START - left
    if not 0 <= t < 12 * len(DEFICITS): return
    extra = (DEFICITS[t // 12] - NORMAL) * w.gdp_smooth
    held = w.pol.outside
    w.pol.outside = held + extra * held / max(held.sum(), 1)     # relief paid out and saved: no cash moves, the debt grows
