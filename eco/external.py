"""The outside world: trade, the rupee, oil, capital flows, remittances, monsoon and pandemic.

The calm world already contains normal trade, paid for by normal flows. This module moves only the
departures from normal, so with every lever at its default nothing changes, not even by a rounding error.

Money that crosses the border: the reserve bank takes or supplies a share of the dollars (`rb_fx`).
The rest changes what our banks owe or are owed abroad (`nfa`, negative = we owe foreigners).
"""
from types import SimpleNamespace
import numpy as np

STREAM = 5
ROUNDS = 4          # infection rounds in a month, about a week each


def setup(w):
    """State. Called once, when the world is built."""
    p, H, W = w.p, w.H, w.W
    g = np.random.default_rng([p.seed, 999, STREAM])
    w.nfa = np.zeros(w.B)                                   # banks' net claims on foreigners, change from normal
    w.rb_fx = 0.0                                           # reserve bank's dollars in rupees, change from normal
    informal = (w.skill * (w.job == -2)).sum()
    farm = min(p.farm_share * w.gdp0 / 12 / informal, 0.9)  # farming is part of self-employment
    abroad = g.random(H) < p.remittance_homes
    w.x = SimpleNamespace(
        rupee=0.0, volume_rupee=0.0, slow=None, demand=1.0, count={}, cost=1.0, risk=0.0, need=1.0,
        food=1.0, harvest=1.0, farm=farm, farmer=g.random(W) < farm, exposure=g.uniform(0, 2, W),
        abroad=abroad * w.income / (abroad @ w.income),
        # who can work from home: skilled people more often, with luck
        stuck=np.argsort(np.argsort(np.argsort(np.argsort(w.skill)) / W + g.random(W))) / W,
        ill=np.zeros(H, np.int8), immune=np.zeros(H, bool), started=False, away=np.zeros(H), infected=0.0,
        lock=0.0, lost=None, keep=1.0, flow=0.0, account=0.0, firm_cost=0.0, food_extra=0.0, food_import=0.0,
        real_fix=0.0, exports=0.0, imports=0.0, orders=0.0, outflow=0.0, pressure=0.0, gdp_fix=0.0,
        eaten=None, crop=1.0, crop_part=0.0, gulf=0.0, gulf_wages=0.0, world_price=1.0, paid_abroad=0.0)


def _timed(w, name, months):
    """The lever's value while its time runs, then zero. Setting it to zero for a month resets the clock."""
    x, v = w.x, getattr(w.p, name)
    x.count[name] = x.count.get(name, 0) + 1 if v else 0
    return v if v and x.count[name] <= months else 0.0


def begin(w, repo):
    """Start of the month: rupee, costs, harvest, infections."""
    p, x = w.p, w.x
    x.flow = x.account = x.firm_cost = x.food_import = x.real_fix = x.gdp_fix = 0.0; x.keep = x.crop = 1.0

    # the rupee (log, up = weaker) moves half way each month to where the pressures push it
    x.outflow = _timed(w, "capital_outflow", p.outflow_months)
    gap = np.log1p(p.rupee_shock) + p.fx_rate * (p.foreign_rate - (repo - p.repo) * p.open_economy)
    gap += p.fx_flow * x.pressure
    x.rupee += 0.5 * (np.clip(gap, -0.7, 0.7) - x.rupee)
    x.volume_rupee += (x.rupee - x.volume_rupee) / p.trade_months
    x.risk = np.clip(p.outflow_risk * x.outflow, -0.02, 0.10)

    # demand at home against its own three-year average
    if p.open_economy and w.history:
        now = w.history[-1]["output"] / w.history[-1]["tech"]
        x.slow = now if x.slow is None else x.slow + (now - x.slow) / 36
        x.demand = np.clip(now / x.slow, 0.5, 1.5) ** p.import_income
    else: x.slow, x.demand = None, 1.0

    # what dearer oil and imports add to firms' prices
    e = np.exp(x.rupee)
    x.oil = max(1 + p.oil_price, 0.05) * e
    x.world_price = 1 + p.world_prices * p.world_demand     # raw materials are cheaper when the world buys less
    x.buy = e * (1 + p.import_tariff) * x.world_price       # rupee price of other imports
    x.cost = 1 + p.oil_pass * p.oil_share * (x.oil - 1) + p.import_pass * (p.import_share - p.oil_share) * (x.buy - 1)

    # food
    rain = _timed(w, "rain_shortfall", p.rain_months)
    x.harvest = max(1 - p.rain_harvest * rain, 0.1)
    x.food = max((1 + p.rain_food_price * rain) * (1 + p.food_shock), 0.1)
    x.need = 1 + p.food_need_share * (x.food - 1)

    x.lock = _timed(w, "lockdown", p.lockdown_months)
    _infect(w)


def _infect(w):
    """Infection travels between friends, week by week. Ill for two weeks, then immune for about a year."""
    p, x = w.p, w.x
    x.away = np.zeros(w.H); x.infected = 0.0
    if p.pandemic <= 0 and not x.ill.any(): x.started = x.started and p.pandemic > 0; return
    g = np.random.default_rng([p.seed, w.t, STREAM])
    if p.pandemic > 0 and not x.started:
        x.ill[g.random(w.H) < 0.002] = 2; x.started = True
    chance = min(p.pandemic * (1 - p.lockdown_spread * x.lock) / (2 * w.friends.shape[1]), 1)
    x.immune &= g.random(w.H) > 1 / p.immunity_months
    ever = np.zeros(w.H, bool)
    for _ in range(ROUNDS):
        ill = x.ill > 0; ever |= ill; x.away += ill / ROUNDS
        met = ill[w.friends].sum(1)
        new = ~ill & ~x.immune & (g.random(w.H) > (1 - chance) ** met)
        x.immune |= x.ill == 1
        x.ill = np.where(ill, x.ill - 1, new * 2).astype(np.int8)
    x.infected = ever.mean()


def lost_work(w, on, made):
    """Ill or locked-down staff make nothing and are not paid. After hiring, before wages."""
    x = w.x
    x.lost = None
    if not x.lock and not x.infected: return made
    home = x.stuck < w.p.lockdown_work * x.lock
    x.lost = (w.skill * np.where(home, 1.0, 0.5 * x.away[w.w_house]))[on]   # half of an ill household's workers
    gone = np.minimum(np.bincount(w.job[on], x.lost, w.F), made)
    w.stock -= gone
    return made - gone


def lost_pay(w, on, pay):
    return pay if w.x.lost is None else np.maximum(pay - np.bincount(w.w_house[on], w.x.lost * w.wage_index, w.H), 0)


def contact(w, spend, needs):
    """Lockdown and fear stop optional spending. The money stays in the bank."""
    p, x = w.p, w.x
    if not x.lock and not x.infected: return spend
    cut = min(p.lockdown_spend * x.lock + p.fear * x.infected * (1 - 0.5 * x.lock), 0.9)
    return spend - cut * np.maximum(spend - needs, 0)


def food_bill(w, spend, informal, level):
    """Dearer food takes a bigger part of spending. Farmers get their share, the missing food is imported."""
    p, x = w.p, w.x
    if p.farm_supply: crop_price(w, informal.sum() / level, informal.sum() / max(spend.sum(), 1))
    if x.food == 1 and x.harvest == 1: return informal
    extra = np.minimum(p.food_weight * spend * (x.food ** (1 - p.food_elasticity) - 1), 0.5 * (spend - informal))
    grown = x.farm * informal.sum()
    total = informal.sum() + extra.sum()
    x.food_import = extra.sum() - grown * (x.food * x.harvest - 1)
    x.keep = 1 - x.food_import / total
    x.real_fix += (grown * (x.harvest - 1) - extra.sum()) / level   # output counts crops, not their price
    return informal + extra


def crop_price(w, bought, part):
    """Crops cannot grow overnight. When people want more than usual, most of it shows up as dearer crops.

    Households spend a fixed part of their money on crops, so the rupees stay the same: only amounts and prices move.
    """
    p, x = w.p, w.x
    x.eaten = bought if x.eaten is None else x.eaten + (bought - x.eaten) / p.farm_months
    x.crop = (bought / x.eaten) ** (1 / (1 + p.farm_supply))
    x.crop_part = x.farm * part
    x.real_fix += x.farm * bought * (1 / x.crop - 1)


def farm_luck(w, share):
    """Splits self-employed income: dearer crops help farmers, a failed harvest hits some much harder."""
    x = w.x
    if x.food == 1 and x.harvest == 1: return share
    return np.where(x.farmer, share * x.food * np.maximum(1 - (1 - x.harvest) * x.exposure, 0), share)


def orders(w, block):
    """Extra orders for firms: exports, and goods bought at home in place of imports."""
    p, x = w.p, w.x
    m = w.gdp_smooth
    cheaper = x.volume_rupee - np.log(x.cost) - np.log1p(p.foreign_tariff)
    x.gulf += (np.log(max(1 + p.oil_price, 0.05)) - x.gulf) / p.gulf_months     # oil countries hire and buy more, with a delay
    x.gulf_wages += (np.log(max(1 + p.oil_price, 0.05)) - x.gulf_wages) / p.gulf_pay_months
    x.export_volume = (max(1 + p.world_demand, 0.05) ** p.world_elasticity) * np.exp(p.export_elasticity * cheaper + p.gulf_goods * x.gulf)
    x.import_volume = x.demand * np.exp(-p.import_elasticity * (x.volume_rupee + np.log1p(p.import_tariff) + np.log(x.world_price)))
    other = (p.import_share - p.oil_share) * m
    x.sold = p.export_share * m * (x.export_volume - 1)
    x.swap = other * (1 - x.import_volume)
    total = x.sold + x.swap
    if total < -0.9 * block:                                # firms cannot lose more orders than they have
        x.sold *= -0.9 * block / total; x.swap *= -0.9 * block / total; total = -0.9 * block
    return total


# Relative weight of each sector, when firms have one (`f_sector`, feature/firms). GUESS.
# farming, food and consumer goods, energy, materials and machinery, building, trade and transport, business, public
SELLS_ABROAD = np.array([0.5, 1.2, 1.0, 1.5, 0.1, 0.4, 2.0, 0.0])
BURNS_OIL = np.array([0.8, 0.7, 3.0, 1.2, 1.0, 2.0, 0.3, 0.3])


OIL_IN_CHAIN = np.array([0, 0, 1.0, 0, 0, 0, 0, 0])  # with the supply chain on, energy firms buy the oil and pass it on


def by_sector(w, table, added=False):
    """Each firm's weight, 1 on average over sales (or over value added). None when firms have no sector."""
    sector = getattr(w, "f_sector", None)
    if sector is None: return None
    v, sold = table[sector], w.sales * w.price
    if added and w.chain: sold = sold * w.chain.need()
    return v * sold.sum() / max(v @ sold, 1e-9)


def aim(w, orders):
    """With sectors on, moves the change in exports to the firms that export. Without, does nothing."""
    x = w.x
    x.tilt = 0.0
    v = by_sector(w, SELLS_ABROAD)
    if v is None or not x.sold: return orders
    t = v * w.weight; t = x.sold * (t / t.sum() - w.weight) / w.price
    low = t < 0
    if low.any(): t = t * min(1, 0.9 * (orders[low] / -t[low]).min())   # nobody loses more than 90% of orders
    x.tilt = t
    return orders + t


def cost(w, change):
    """Cost factor for the firms that change their price this month."""
    v = by_sector(w, OIL_IN_CHAIN if w.chain else BURNS_OIL, added=True) if w.p.oil_price else None
    if v is None: return w.x.cost
    return np.maximum(w.x.cost + w.p.oil_pass * w.p.oil_share * (w.x.oil - 1) * (v - 1), 0.1)[change]


def payments(w, served, fill):
    """Firms pay for imports and are paid for exports. After firms have received their revenue."""
    p, x = w.p, w.x
    m = w.gdp_smooth
    e = np.exp(x.rupee)
    other = p.import_share - p.oil_share
    oil_bill = p.oil_share * m * (x.oil ** (1 - p.oil_elasticity) * x.demand - 1)
    swapped = x.swap * served
    volume = 1 - swapped / (other * m)                      # what was not found at home is still imported
    abroad = other * m * (volume * e * x.world_price - 1)
    tariff = other * m * volume * e * x.world_price * p.import_tariff
    windfall = p.export_share * m * x.export_volume * (np.exp(p.export_dollar * x.rupee) - 1)
    refined = p.oil_export_share * m * (x.oil / e - 1)      # refineries sell some of the oil on, at the new price
    windfall += refined
    bill = oil_bill + abroad + tariff + swapped - windfall
    if bill:
        part = w.sales * w.price; part = part / part.sum()
        v = by_sector(w, OIL_IN_CHAIN if w.chain else BURNS_OIL)
        in_chain = v is not None and w.chain                # then the same firms sell the refined oil abroad
        cost = bill * part if v is None else (bill - oil_bill + refined * bool(in_chain)) * part + (oil_bill - refined * bool(in_chain)) * part * v
        if in_chain and p.oil_price:                        # fuel tax cuts and state oil companies carry what buyers do not
            relief = (1 - p.oil_pass) * (p.oil_share - p.oil_export_share) * m * (x.oil - 1)
            cost = cost - relief * part * v; w.gov_cash -= relief
        loan = np.maximum(cost - w.f_dep, 0)
        w.f_loan += loan; w.f_dep += loan
        w.pay_f(-cost); w.gov_cash += tariff
        x.firm_cost = cost
    sold = x.sold * served + (x.tilt * fill * w.price).sum() if np.ndim(x.tilt) else x.sold * served
    x.exports = p.export_share * m + sold + windfall
    x.imports = p.import_share * m + oil_bill + abroad + x.food_import
    x.flow = sold + windfall - oil_bill - abroad - x.food_import
    x.gdp_fix = -(oil_bill + abroad + swapped + x.food_import)


def settle(w, rate):
    """Remittances, then every rupee that crossed the border finds its other side. Before banks' own interest."""
    p, x = w.p, w.x
    m = w.gdp_smooth
    more = p.remittances + p.gulf_pay * x.gulf_wages
    if more:
        sent = p.remittance_share * m * more * x.abroad
        sent = np.maximum(sent, -np.minimum(w.dep, 0.5 * w.income))
        w.pay_h(sent); w._last_other = w._last_other + sent; x.flow += sent.sum()
    x.account = x.flow / m
    out = x.outflow * m
    left = p.fx_reserves * 12 * m + w.rb_fx                 # an empty chest cannot support the rupee
    s = p.fx_intervention
    if left <= 0 and x.flow - out < 0: s = 0.0
    x.pressure = (x.outflow - x.account) * (1 - s)
    if x.flow or out or w.nfa.any():
        part = w.deposits(); part = part / part.sum()
        move = ((1 - s) * x.flow + s * out) * part          # foreigners lend less or are repaid
        w.reserve -= move; w.nfa += move
        w.rb_fx += s * (x.flow - out)
        gain = w.nfa * rate / 12                            # interest on what we owe or are owed
        w.nfa += gain; w.equity += gain


def row(w, made):
    """New monthly outputs."""
    p, x = w.p, w.x
    price = made["price"]; gdp = made["gdp"]
    return dict(
        output=made["output"] + w.tech * x.real_fix, spending=made["spending"] + w.tech * x.real_fix,
        cpi=price * (1 + p.food_weight * (x.food - 1)) * (1 + x.crop_part * (x.crop - 1)),
        exports=x.exports / gdp, imports=x.imports / gdp, current_account=p.current_account + x.account,
        rupee=float(np.exp(x.rupee)), fx_reserves=p.fx_reserves + w.rb_fx / (12 * w.gdp_smooth),
        foreign_debt=-w.nfa.sum() / (12 * w.gdp_smooth), food_price=x.food, infected=x.infected)


def foreign_dividends(w, dividends):
    """Owners abroad get their part of company dividends. In the calm world the same amount comes back as new
    foreign investment in companies, so money crosses the border both ways and only the ownership changes.
    Returns what each firm gets back."""
    back = w.p.foreign_share * dividends
    w.x.paid_abroad = back.sum()
    return back
