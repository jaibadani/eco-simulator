"""Banks, homes, shares and payments. Everything here is off unless `Params(finance=True)`.

`world.py` calls these functions at marked points (`# hook: finance`). Levers are read from
`w.p` every month, so they can be changed in a running world:

    w = World(Params(finance=True)).calibrate(240)
    w.p.ltv_max = 0.6
    w.step()

The order inside a month: `begin`, `foreclose`, `buy_homes`, `extra_spending`, `payment_costs`,
`funding`, `bail_in` (only if a bank fails), `close_month`.
"""
import numpy as np

LTV_NORMAL = 0.80            # buyers' target home price was set at this loan-to-value


# ------------------------------------------------------------------ setup
def start(w):
    """Give households homes and payment habits, and firms a share price. No money moves here."""
    p, H = w.p, w.H
    g = np.random.default_rng([p.seed, 999, 4])
    w.house_price = 1.0                                             # index: rupees per unit of housing
    w.house_growth = (p.inflation_trend + p.growth) / 12
    worth = p.house_months * w.income * g.lognormal(0, 0.4, H)
    owns = (w.home > 0) | (g.random(H) < (p.owner_share - (w.home > 0).mean()) / (w.home == 0).mean())
    w.house = np.where(owns, np.maximum(worth, 1.5 * w.home), 0)    # units of housing
    w.house_supply = w.home_cash = None                             # set by the first month's demand
    w.home_pace = 5.0                                               # few can afford to buy; tuned by calibrate()
    w.forced = 0.0                                                  # recent forced sales, share of normal listings
    w.house_slow = w.house_real = 1.0                               # the price people are used to, usual real price

    w.stock_cap, w.stock_scale = p.market_to_gdp * w.gdp0, None
    w.stock_growth = (p.inflation_trend + p.growth) / 12
    w.stock_slow = w.stock_cap
    w.fee_costs = np.zeros(w.B)
    w.postponed = np.zeros(H)                                       # purchases put off by a UPI outage
    w.bank_worth = w.equity.copy()
    w.payout = None                                                 # smoothed monthly dividends

    w.ib_line = w.interbank > 0                                     # who has a lending relationship with whom
    w.fear = 0.0
    w.consent_rank = g.random(H)                                    # who shares bank data first
    w.upi_taste = g.normal(0, 1, H)
    w.upi = g.random(H) < p.upi_share
    w.fx = dict.fromkeys(OUTPUTS, 0.0)                              # this month's figures for the monthly row


OUTPUTS = ("house_price", "home_sales", "homes_lost", "stock_index", "market_cap", "interbank", "loan_supply",
           "deposits_moved", "depositor_loss", "upi_users", "payment_fees", "home_debt", "bank_failures_loss")


def tune(w, pull):
    """Part of calibrate(): home loans' share of debt, home prices and share prices settle at their targets."""
    p = w.p
    target = (1 - p.personal_share) * (w.home + w.pers).sum()
    w.home_pace *= 1 + 0.05 * pull * np.clip(target / max(w.home.sum(), 1) - 1, -0.5, 0.5)
    w.home_pace = min(w.home_pace, 20.0)
    w.house_supply *= np.exp(0.2 * pull * w.house_gap)
    w.home_cash += 0.1 * pull * (w.home_wish * (1 / p.home_loan_buyers - 1) / w.gdp_smooth - w.home_cash)
    w.house_real += 0.05 * pull * (w.house_price / _level(w) - w.house_real)
    w.stock_scale *= np.exp(0.1 * pull * np.log(p.market_to_gdp * 12 * w.gdp_smooth / w.stock_cap))


# ---------------------------------------------------------- start of the month
def begin(w):
    """The month's own random draws, and depositors who leave a bank they do not trust."""
    p, H = w.p, w.H
    g = np.random.default_rng([p.seed, w.t, 4])                     # never the shared stream
    w.fin_draw = dict(sale=g.random(H), move=g.random(H), to=g.random(H), upi=g.random(H), noise=g.normal())
    w.fx = dict.fromkeys(OUTPUTS, 0.0)
    line = p.capital_min + p.capital_buffer * min(w.fear, 1)        # after a failure people watch every bank
    doubt = np.clip(1 - w.capital_ratio() / max(line, 1e-9), 0, 1)
    w.fear *= 0.8
    if p.run_speed <= 0 or not doubt.any() or doubt.all(): return
    limit = p.insured_limit * _level(w)
    nervous = np.where(w.dep > limit, 1.0, p.run_insured)
    free = (w.home + w.pers) == 0                                   # borrowers are tied to their bank
    go = np.flatnonzero(free & (w.fin_draw["move"] < p.run_speed * doubt[w.h_bank] * nervous))
    if not len(go): return
    safe = np.where(doubt == 0, w.deposits(), 0)
    to = np.minimum(np.searchsorted(np.cumsum(safe) / safe.sum(), w.fin_draw["to"][go], side="right"), w.B - 1)
    cash = w.dep[go]
    w.reserve += np.bincount(to, cash, w.B) - np.bincount(w.h_bank[go], cash, w.B)
    w.h_bank[go] = to
    w.fx["deposits_moved"] = cash.sum()


def _level(w): return float(w.price @ w.weight) / (1 + w.p.markup)


# --------------------------------------------------------------- bank rules
def capital_goal(w):
    """The capital ratio banks aim for: legal minimum, buffers, and a cushion of their own."""
    p = w.p
    return p.capital_min + p.capital_buffer + p.ccyb + p.capital_cushion


def bank_payout(w):
    """Dividends: whatever is above the goal, half at a time. A bank below its goal but above the legal
    buffers still pays out part of its profit, so it rebuilds capital slowly."""
    p = w.p
    rwa = w.rwa()
    above = np.maximum(w.equity - capital_goal(w) * rwa, 0) / 2
    floor = (p.capital_min + p.capital_buffer + p.ccyb) * rwa
    profit = np.maximum(w.equity - w.bank_worth, 0)
    part = np.minimum(p.bank_payout * profit, np.maximum(w.equity - floor, 0))
    out = np.maximum(above, part)
    w.bank_worth = w.equity - out
    return out


def loan_supply(w, ratio):
    """Share of the normal amount each bank is willing to lend, from 0 to 1."""
    p = w.p
    gap = np.maximum(capital_goal(w) - ratio, 0)
    supply = np.clip(1 - p.capital_squeeze * gap, 0, 1)
    supply *= np.clip((ratio - p.capital_min) / max(p.capital_buffer + p.ccyb, 1e-9), 0, 1)
    dep = np.maximum(w.deposits(), 1)
    supply *= np.clip(1 - p.window_stigma * w.advance / dep, 0, 1)              # leaning on the reserve bank
    w.fx["loan_supply"] = float(supply @ dep / dep.sum())
    return supply


def home_lgd(w, booking=False):
    """Loss on a bad home loan. It grows when the home is worth less than the debt.
    When booking losses, homes about to be sold are skipped: `foreclose` books those exactly."""
    p = w.p
    worth = (1 - p.forced_discount) * w.house * w.house_price
    loss = np.clip(1 - worth / np.maximum(w.home, 1), p.lgd_home, 1)
    return np.where(w.fin_draw["sale"] < p.foreclosure, 0, loss) if booking else loss


# ------------------------------------------------------------------- homes
def foreclose(w):
    """The bank sells the homes of borrowers who reached the write-off point this month."""
    p = w.p
    done = (w.home > 0) & (w.home_n == p.home_term) & (w.home_miss == 0) & (w.barred == 36)
    h = np.flatnonzero(done & (w.fin_draw["sale"] < p.foreclosure))
    listings = p.home_turnover / 12 * w.house.sum()
    sold = 0.0
    if len(h):
        price = w.house[h] * w.house_price * (1 - p.forced_discount)
        purse = np.minimum(w.owner * price.sum(), 0.5 * w.dep)      # wealthy households buy them
        purse[h] = 0
        price *= purse.sum() / max(price.sum(), 1e-9)
        w.pay_h(-purse)
        debt = w.home[h].copy(); back = np.minimum(price, debt)
        bank = w.h_bank[h]
        w.reserve += np.bincount(bank, back, w.B)
        w.equity -= np.bincount(bank, debt - back, w.B)
        left = np.zeros(w.H); left[h] = price - back
        w.pay_h(left)                                               # what is left over goes to the old owner
        units = w.house[h].copy(); sold = units.sum()
        w.house[h] = 0; w.home[h] = 0; w.home_n[h] = 0
        w.house += sold * purse / max(purse.sum(), 1e-9)
    w.forced += (sold / max(listings, 1) - w.forced) / 6
    w.fx["homes_lost"] = len(h)


def _savings(w):
    """What a buyer can put down: bank savings, and in a growing world also provident fund and other long-term savings."""
    return w.dep + w.pol.outside if w.p.growth else w.dep


def home_loans(w, new, wish, cap, chance):
    """Fit home loans to the rules. `wish` is what each household would borrow if it bought now,
    `cap` the largest loan its income allows. A buyer needs savings for the rest of the price and the tax."""
    p = w.p
    ltv = min(p.ltv_max, 1.0)
    price = np.minimum(np.minimum(wish / LTV_NORMAL, np.maximum(cap, 0) / ltv),
                       0.6 * _savings(w) / max(1 - ltv + p.stamp_duty, 1e-3))
    dear = w.house_price / _level(w) / w.house_real                 # real home prices against normal
    least = p.smallest_home * w.home_usual * w.income / LTV_NORMAL * dear
    price = np.where((wish > 0) & (price >= least), price, 0)       # too poor for a home like theirs: no purchase
    w.home_wish = chance * price.sum()                              # expected, so prices do not jump on luck
    if w.home_cash is None: w.home_cash = w.home_wish * (1 / p.home_loan_buyers - 1) / w.gdp_smooth
    return np.where(new > 0, ltv * price, 0)


def buy_homes(w, loan):
    """Buyers pay the state, sellers of old homes, and builders. Returns the builders' part,
    which `world.py` then spends at firms."""
    p = w.p
    value = loan / min(p.ltv_max, 1.0)
    tax = p.stamp_duty * value
    q = w.house_price / _level(w) / w.house_real
    new_build = min(p.new_build * q ** p.build_reaction, 0.95)
    sellers = (w.home == 0) & (w.house > 0)
    units = w.house * sellers
    if units.sum() * w.house_price < 10 * value.sum(): new_build = 1.0
    old = (1 - new_build) * value
    if p.growth:                                                    # the rest of the deposit comes out of long-term savings
        draw = np.minimum(np.maximum(value + tax - loan - 0.6 * (w.dep - loan), 0), w.pol.outside)
        w.pol.outside -= draw; w.gov_cash -= draw.sum(); w.pay_h(draw)
    w.pay_h(-(old + tax)); w.gov_cash += tax.sum()
    if new_build < 1:                                               # every debt-free owner sells a sliver
        part = units / units.sum()
        w.pay_h(old.sum() * part)
        w.house -= old.sum() / w.house_price * part
    w.house *= 1 - (p.home_wear + p.growth) / 12
    w.house += value / w.house_price
    w.fx["home_sales"] = value.sum() / _level(w)
    return value - old


def _home_prices(w):
    p, level = w.p, _level(w)
    q = w.house_price / level / w.house_real
    demand = w.home_wish + w.home_cash * w.gdp_smooth
    if w.house_supply is None: w.house_supply = demand / w.house_price
    supply = w.house_supply * max(q, 1e-3) ** p.build_reaction * (1 + w.forced)
    w.house_gap = np.clip(np.log(demand / (w.house_price * supply)), -1, 1)
    pull = (p.inflation_trend + p.growth) / 12 + p.house_speed * w.house_gap
    w.house_growth = p.house_momentum * w.house_growth + (1 - p.house_momentum) * pull
    w.house_price *= np.exp(w.house_growth)


# ------------------------------------------------------- shares and spending
def extra_spending(w, spend):
    """Spending changes when homes or shares are worth more than people are used to. UPI outages stop some purchases."""
    p = w.p
    grow = 1 + (p.inflation_trend + p.growth) / 12
    w.house_slow = w.house_slow * grow + (w.house_price - w.house_slow) / 36
    w.stock_slow = w.stock_slow * grow + (w.stock_cap - w.stock_slow) / 36
    spend = spend + (p.house_wealth * w.house * (w.house_price - w.house_slow) + p.stock_wealth * w.owner * (w.stock_cap - w.stock_slow)) / 12
    spend = spend + w.postponed
    lost = spend * p.upi_outage * (1 - p.cash_fallback) * _digital(w)
    w.postponed = 0.7 * lost                                        # most of it is bought a month later
    return spend - lost


def invest_boost(w):
    """Firms invest more when their shares are dear."""
    return (w.stock_cap / w.stock_slow) ** w.p.stock_invest


def _share_prices(w, payout, rate):
    """Part of the market follows dividends and interest rates, part follows the recent trend."""
    p = w.p
    if w.payout is None: w.payout = payout
    w.payout += (payout - w.payout) / 12
    believed = p.repo + p.rate_belief * (rate - p.repo)             # investors expect part of a rate change to reverse
    discount = max(believed + p.bond_margin + p.equity_premium - p.inflation_trend, 0.01)
    value = 12 * max(w.payout, 1e-6 * w.gdp0) / discount
    if w.stock_scale is None: w.stock_scale = w.stock_cap / value
    g0 = (p.inflation_trend + p.growth) / 12
    chase = p.trend_chasers * np.exp(-p.tax_calms * (p.stock_tax - 0.001))
    outflow = getattr(getattr(w, "x", None), "outflow", 0.0)         # yearly, share of GDP, from eco/external.py if present
    flow = p.foreign_flow - p.outflow_shares * outflow * w.gdp_smooth / w.stock_cap
    g = (g0 + 0.1 * np.log(w.stock_scale * value / w.stock_cap) + min(chase, 0.95) * (w.stock_growth - g0)
         + p.flow_impact * flow + p.market_noise * w.fin_draw["noise"])
    g = float(np.clip(g, -0.5, 0.5))
    w.stock_growth += (g - w.stock_growth) / 3
    w.stock_cap *= np.exp(g)
    trades = p.stock_turnover * np.exp(-p.tax_calms * (p.stock_tax - 0.001))
    tax = np.minimum(w.owner * p.stock_tax * trades / 12 * w.stock_cap, 0.1 * w.dep)
    w.pay_h(-tax); w.gov_cash += tax.sum()


# ---------------------------------------------------------------- payments
def _digital(w):
    """Share of each household's spending that goes through UPI."""
    return w.upi * np.exp(-w.p.shop_refusal * w.p.upi_mdr) * 0.9


def payment_costs(w, spent, revenue):
    """UPI fees, and the cost of handling cash, go to banks. Then people decide whether to keep using UPI."""
    p = w.p
    share = _digital(w)
    fee_h = np.minimum(p.upi_user_fee * share * spent, w.dep)
    w.dep -= fee_h; w.equity += w.by_h(fee_h)
    digital = float((share * spent).sum() / max(spent.sum(), 1))
    fee_f = np.minimum((p.upi_mdr * digital + p.cash_cost * (1 - digital)) * revenue, 0.5 * w.f_dep)
    w.f_dep -= fee_f; w.equity += w.by_f(fee_f)
    w.fee_costs = w.by_h(fee_h) + w.by_f(fee_f)                     # banks spend it next month on running the system
    w.fx["payment_fees"] = (fee_h.sum() + fee_f.sum()) / _level(w)
    friends = w.upi[w.friends].mean(1)
    keen = w.upi_taste + _z(p.upi_share) + p.upi_social * (friends - p.upi_share) - p.upi_fee_pain * p.upi_user_fee
    look = w.fin_draw["upi"] < 0.1                                  # one household in ten reconsiders each month
    w.upi = np.where(look, keen > 0, w.upi)


def _z(share):
    """Average taste at which `share` of people use UPI (inverse normal, logistic approximation)."""
    s = min(max(share, 1e-4), 1 - 1e-4)
    return np.log(s / (1 - s)) / 1.7


# ---------------------------------------------------------- banks' own money
def funding(w, rate):
    """Banks pay each other interest, call back loans to weak banks, and lend to banks that are short."""
    p = w.p
    ratio = w.capital_ratio()
    trust = np.clip((ratio - p.capital_min) / max(p.capital_buffer, 1e-9), 0, 1)
    bill = w.interbank * (rate + p.interbank_spread + 0.1 * np.maximum(capital_goal(w) - ratio, 0)) / 12
    net = bill.sum(1) - bill.sum(0)
    w.reserve += net; w.equity += net
    links = np.maximum(w.ib_line.sum(1), 1)
    line = w.ib_line * (p.interbank_size * np.maximum(w.equity, 0) / links)[:, None] * trust * (1 - min(p.interbank_freeze, 1))
    back = np.maximum(w.interbank - line, 0) / 3
    w.interbank -= back; w.reserve += back.sum(1) - back.sum(0)
    need = p.crr * w.deposits() - w.reserve
    short, spare = np.maximum(need, 0), np.maximum(-need, 0)
    offer = np.maximum(line - w.interbank, 0) * (short > 0)
    offer *= np.minimum(1, spare / np.maximum(offer.sum(1), 1e-9))[:, None]
    offer *= np.minimum(1, short / np.maximum(offer.sum(0), 1e-9))
    w.interbank += offer; w.reserve += offer.sum(0) - offer.sum(1)
    if p.last_resort < 1:                                           # the reserve bank covers only part: sell bonds in a hurry
        need = p.crr * w.deposits() - w.reserve
        spare = np.maximum(-need, 0)
        cash = np.minimum((1 - p.last_resort) * np.maximum(need, 0), w.bond * (1 - p.fire_discount))
        cash *= min(1, spare.sum() / max(cash.sum(), 1e-9))
        sold = cash / (1 - p.fire_discount)
        part = spare / max(spare.sum(), 1e-9)
        w.bond += sold.sum() * part - sold
        w.reserve += cash - cash.sum() * part
        w.equity += (sold - cash).sum() * part - (sold - cash)


def bail_in(w, rescue):
    """Who pays for a failed bank: the state, or deposits above the insured limit. Returns the state's part."""
    p = w.p
    w.fear += float((rescue > 0).sum() > 0)
    w.fx["bank_failures_loss"] = rescue.sum()
    if p.bailout >= 1 or not rescue.any(): return rescue
    limit = p.insured_limit * _level(w)
    top_h, top_f = np.maximum(w.dep - limit, 0), np.maximum(w.f_dep - limit, 0)
    pot = w.by_h(top_h) + w.by_f(top_f)
    cut = np.minimum((1 - p.bailout) * rescue, pot)
    share = cut / np.maximum(pot, 1e-9)
    w.dep -= top_h * share[w.h_bank]; w.f_dep -= top_f * share[w.f_bank]
    w.equity += cut
    w.fx["depositor_loss"] = cut.sum()
    return rescue - cut


# --------------------------------------------------------- fintech lenders
def fintech_rate(w, rate): return min(rate, w.p.fintech_rate_cap)


def fintech_rule(w, x, idx, yes, repo, bank_rate):
    """Shared bank data lets lenders use the trained model. A rate cap makes them stricter."""
    p = w.p
    cost = bank_rate + p.fintech_cost
    room = max(fintech_rate(w, repo + p.fintech_margin) - cost, 0) / max(repo + p.fintech_margin - cost, 1e-9)
    if p.data_sharing <= 0 and room >= 1: return yes
    if not hasattr(w, "_model"):
        from .credit import load
        w._model = load()
    def risk(m): return 1 / (1 + np.exp(-(m["bias"] + (x - m["mean"]) / m["scale"] @ np.array(m["weights"]))))
    if p.credit_model is None: by_score = x[:, 0] >= 900 - (900 - p.score_cutoff) * room
    else: by_score = risk(p.credit_model) <= p.risk_cutoff * room
    shares = w.consent_rank[idx] < p.data_sharing
    return (room > 0) & np.where(shares, risk(w._model) <= p.risk_cutoff * room, by_score)


# ------------------------------------------------------------ end of month
def close_month(w, payout, rate):
    _home_prices(w)
    _share_prices(w, payout, rate)


def row(w):
    level, gdp = _level(w), 12 * w.gdp_smooth
    f = w.fx
    f.update(house_price=w.house_price, stock_index=w.stock_cap / level / w.gdp0, market_cap=w.stock_cap / gdp,
             interbank=w.interbank.sum() / gdp, upi_users=float(w.upi.mean()), home_debt=w.home.sum() / gdp)
    for k in ("deposits_moved", "depositor_loss", "bank_failures_loss"): f[k] = f[k] / gdp
    return dict(f)


# --------------------------------------------------------- one-off shocks
def hit_bank(w, size=1.5, bank=None):
    """A bank loses `size` times its own capital. By default the bank that owes other banks the most."""
    b = int(np.argmax(w.interbank.sum(0))) if bank is None else bank
    loss = size * w.equity[b]
    cut = min(loss, w.bond[b])
    w.bond[b] -= cut; w.advance[b] += loss - cut; w.rb_bond -= loss - cut
    w.equity[b] -= loss
    return b


def crash_homes(w, fall=0.3): w.house_price *= 1 - fall
def crash_shares(w, fall=0.4): w.stock_cap *= 1 - fall
