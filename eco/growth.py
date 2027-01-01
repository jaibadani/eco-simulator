"""Real growth, and who builds and saves. Off while `Params(growth=0)` and the shares below are zero.

How growth works here: every worker makes `growth` more each year. The model counts goods in units that one
worker of the first month could make, so inside a month nothing changes. Three things follow:
wages, public budgets and asset values rise with prices plus growth; machines, homes and stores wear out faster
against an economy that gets bigger; and the monthly row turns units back into real goods and real prices.

Households put part of what is left after basic needs into homes and tools, and part into savings outside banks
(provident funds, insurance, small savings), which the government borrows. The state builds roads and power.
"""
import numpy as np

UP = ("home_sales", "payment_fees", "stock_index")  # rows from other modules that count goods
DOWN = ("house_price", "poor_prices")                # rows that are prices


def on(w): return w.p.growth != 0


def setup(w):
    w.tech = 1.0                                            # output per worker against the first month
    w.thrift = 1.0                                          # households' savings target, tuned by calibrate()
    w.build_pace = w.put_pace = 0.1                         # share of spare income, tuned by calibrate()
    w.parts = {}
    w.late_chance = 0.015                                   # monthly chance to stop paying, tuned by calibrate()


def begin(w):
    """Start of the month. Returns how far wages and budgets have risen on trend."""
    p = w.p
    if not on(w): return (1 + p.inflation_trend) ** (w.t / 12)
    if w.t: w.tech *= 1 + p.growth / 12
    keep = 1 - p.growth / 12                                # stores hold the same goods, which now count for less
    w.stock *= keep
    if w.chain: w.chain.stock_in *= keep
    if not hasattr(w, "trend"): w.trend = 1.0
    else: w.trend *= 1 + (p.inflation_trend + p.growth) / 12
    return w.trend


def trend_now(w): return w.trend if on(w) else (1 + w.p.inflation_trend) ** (w.t / 12)


def spare(w, needs):
    """Income left after basic needs and a little comfort, for homes that are not in trouble."""
    return np.maximum(w.income - 1.5 * needs, 0) * ~w.hardship


def set_aside(w, needs, new_home):
    """Money for savings outside banks (moved now) and for building (spent this month)."""
    p = w.p
    if not (p.home_build or p.outside_debt): return 0.0, np.zeros(w.H)
    x = spare(w, needs)
    if p.save_tilt: each = w.income / w.size; x = x * (each / (each @ w.size / w.size.sum())) ** p.save_tilt
    # people short of savings build less, those with plenty build more
    calm = np.clip(w.dep / np.maximum(w.buffer * w.income * w.thrift, 1), 0, 1.5)
    room = np.maximum(w.dep - new_home - needs, 0)
    build = np.minimum(w.build_pace * x * calm, 0.3 * room) if p.home_build else np.zeros(w.H)
    put = np.zeros(w.H)
    if p.outside_debt and on(w):
        put = np.minimum(w.put_pace * x, 0.3 * room)
        w.pay_h(-put); w.gov_cash += put.sum(); w.pol.outside += put
    return put, build


def public_building(w, trend, public):
    """Roads, power and offices the state orders, in step with its normal budget. In a growing world the lever
    `public_works` is bought from builders too. Returns day-to-day spending and building."""
    p = w.p
    if not on(w): return public, 0.0
    works = min(w.pol.works, public)
    return public - works, w.public * trend * p.public_invest / p.public_share + works


def add_homes(w, spent):
    """Three quarters of what households build is housing (PUBLISHED: MoSPI, 2024-25), the rest is tools."""
    if w.p.finance and w.p.home_build: w.house += 0.75 * spent / w.house_price


def tune(w, r, pull):
    """Part of calibrate(). `public` already finds full employment; the saving habit then moves it to its published
    share of GDP. Building, outside savings and self-employed pay settle at their shares too."""
    p = w.p
    if not on(w): return
    x, m = w.parts, w.gdp_smooth
    k = 0.03 * max(pull, 0.3)
    w.thrift *= 1 + k * np.clip(np.log(p.public_share / max(r["public"], 1e-3)), -0.5, 0.5)
    w.thrift = float(np.clip(w.thrift, 0.05, 20))
    if p.indebted:                                          # how many borrow, then how much each borrows
        bank = w.home + w.pers
        w.credit_pace *= 1 + 2 * k * np.clip(p.indebted / (bank > 0).mean() - 1, -0.5, 0.5)
        size = 1 + 2 * k * np.clip(p.debt_to_gdp / r["household_debt"] - 1, -0.5, 0.5)
        if not hasattr(w, "size0"): w.size0, w.size_now = (w.home_mult, w.pers_mult), 1.0
        w.size_now = float(np.clip(w.size_now * size, 0.3, 3))
        w.home_mult, w.pers_mult = (m0 * w.size_now for m0 in w.size0)
    if p.home_build:
        goal, got = (p.home_total, x["built"] + x["homes"]) if p.home_total else (p.home_build, x["built"])
        w.build_pace *= 1 + 2 * k * np.clip(goal * m / max(got, 1) - 1, -0.5, 0.5)
    if p.outside_debt:
        gap = p.outside_debt * 12 * m / max(w.pol.outside.sum(), 1) - 1
        w.put_pace = float(np.clip(w.put_pace * (1 + 6 * k * np.clip(gap, -0.5, 0.5)), 0.001, 0.5))
    if p.self_pay:
        own, staff = (w.job == -2).sum(), (w.job >= 0).sum()
        ratio = (x["earned"] / own) / (x["bill"] / staff)
        w.informal_share *= 1 + 2 * k * np.clip(p.self_pay / ratio - 1, -0.5, 0.5)
        w.informal_share = min(w.informal_share, 0.9)


LATE = {"home": 0, "pers": 1, "fin": 2}


def late(w, kind, bal, due, miss):
    """Borrowers who stop paying for reasons other than an empty account. Most resume within a few months.
    A heavy EMI and a jobless worker at home make it more likely."""
    p = w.p
    u = np.random.default_rng([p.seed, w.t, 6, LATE[kind]]).random(w.H)
    heavy = np.clip(due / np.maximum(w.income, 1) / 0.25, 0.25, 3)
    out = 1 + (p.late_jobless - 1) * (np.bincount(w.w_house, w.job == -1, w.H) > 0)
    start = w.late_chance * heavy * out * dict(home=p.late_home, pers=p.late_personal, fin=p.late_fintech)[kind]
    return (bal > 0) & np.where(miss > 0, u > p.late_cure, u < start)


def tune_late(w, r, pull):
    w.late_chance *= 1 + 0.05 * max(pull, 0.4) * np.clip(1 - r["bad_loans"] / w.p.bad_loans, -1, 1)
    w.late_chance = min(w.late_chance, 0.2)


def share_large_losses(w, loss):
    """Banks may not lend one firm more than a fixed part of their capital, so big loans are shared between banks.
    Here one bank keeps the books, and the others carry what is above the limit, by size of capital."""
    limit = w.p.large_exposure
    if limit <= 0: return
    own = np.maximum(w.equity, 0)
    over = np.maximum(loss - limit * w.p.lgd_firm * own[w.f_bank], 0)
    if not over.any() or own.sum() <= 0: return
    move = w.by_f(over) - over.sum() * own / own.sum()
    w.equity += move; w.reserve += move


def record(w, row, parts):
    """Turn units into real goods, and keep the month's spending by kind."""
    w.parts = parts
    row["tech"] = w.tech
    if w.tech == 1.0: pass
    else:
        for k in row:
            if k in UP or k.startswith("output_"): row[k] *= w.tech
            elif k in DOWN or (k.startswith("price_")): row[k] /= w.tech
    g = parts["gdp"]
    row.update(share_consumption=parts["eat"] / g, share_public=row["public"],
               share_investment=(parts["built"] + parts["homes"] + parts["firms"] + parts["state"]) / g,
               share_firms=parts["firms"] / g, share_homes=(parts["built"] + parts["homes"]) / g, share_state=parts["state"] / g,
               share_wages=parts["bill"] / g, share_self=parts["earned"] / g, share_product_tax=parts["product_tax"] / g,
               share_dividends=parts["dividends"] / g, firm_saving=parts["kept"] / g, outside_savings=w.pol.outside.sum() / (12 * w.gdp_smooth))


STATE_SECTORS = (2, 5)                                      # energy; trade and transport: power, oil, railways, ports


def state_companies(w):
    """State companies build along with the government and borrow for it. Returns rupees per firm."""
    size = w.sales * w.price
    if w.chain: size = size * np.isin(w.f_sector, STATE_SECTORS) * w.chain.alive
    return w.p.state_partners * w.pol.works * size / max(size.sum(), 1)


def crowd_in(w, wanted, level):
    """New roads and power make private machines worth more, so firms want more of them. Returns a factor."""
    need = w.chain.need() if w.chain else 1.0
    worth = (wanted * need).sum() * level * (1 + w.p.markup)
    return 1 + w.p.crowd_in * w.pol.infra * 12 * w.gdp_smooth / max(worth, 1)


def firm_base(p, late):
    """The rate that firm loans are built on. Older loans follow banks' own cost of funds, which moves less than the repo rate."""
    return late - p.slow_loans * (1 - p.slow_pass) * (late - p.repo)
