"""Government and reserve bank: taxes, spending, welfare, debt, fiscal limits, the RBI's rate rule and liquidity.

`world.py` calls the functions below at fixed points in the month (marked `# hook: policy`).
Every lever is read from `w.p` each month, so it can be changed in a running world.
At the default settings every function returns what it was given and moves no money.

What the government and RBI remember between months lives in `w.pol`. While the calm world is being
calibrated (`pol.calm`), the rate rule, repo shift, bond buying and fiscal limits wait.
"""
from types import SimpleNamespace
import numpy as np

# Yearly income slabs under the new regime, FY 2026-27, in rupees of the first simulated month.
SLABS = np.array([0, 4, 8, 12, 16, 20, 24]) * 1e5
RATES = np.array([0, .05, .10, .15, .20, .25, .30])
PUBLIC_JOB = -4                 # value in w.job
NO_DEFICIT_LIMIT, NO_DEBT_LIMIT = 1.0, 10.0


def setup(w):
    p = w.p
    w.pol = SimpleNamespace(
        gst0=p.sales_tax, crr0=p.crr, slr0=p.slr,         # the rules the calm world was built with
        taxed=0.7, infra=0.0, bonus=0.0,
        rb_extra=0.0,                                     # bonds the RBI bought (+) or sold (-) since the start
        coupon_rate=None, shift=0.0, rule_rate=None, normal_jobless=None,
        calm=False, tighten=0.0, deficits=[], cut=0.0, flows={},
        outside=np.zeros(w.H))
    if p.outside_debt > 0:                                # savings schemes, provident funds and insurers
        wealth = w.income * w.buffer
        w.pol.outside = p.outside_debt * w.gdp0 * wealth / wealth.sum()
    w.pol.net_debt = net_debt(w)


def net_debt(w):
    return w.bond.sum() + w.rb_bond + w.pol.outside.sum() - w.gov_cash


def prices_now(w):
    """Price level against the first month. Slabs move with it, so inflation alone does not raise tax."""
    return w.price @ w.weight / (1 + w.p.markup)


# ------------------------------------------------------------------ reserve bank
def set_repo(w, repo):
    """An explicit repo rate wins. Otherwise the rate rule, if it is on. `repo_shift` is added to either."""
    p, s = w.p, w.pol
    if s.calm: return repo
    if not p.rbi_rule: s.rule_rate = None
    if repo is None and not p.rbi_rule and p.repo_shift == s.shift: return None    # keep last month's rate
    base = repo
    if base is None:
        base = w.repo_path[-1] - s.shift
        if p.rbi_rule: base = rate_rule(w, base)
    s.shift = p.repo_shift
    return max(base + p.repo_shift, 0.0)


def yearly_inflation(w):
    h = w.history
    return h[-1]["price"] / h[-13]["price"] - 1 if len(h) > 12 else w.p.inflation_trend


def rate_rule(w, now):
    """Taylor rule with smoothing, decided at meetings, moved in steps of 0.25 points."""
    p, s = w.p, w.pol
    if s.normal_jobless is None:
        past = [r["unemployment"] for r in w.history[-60:]]
        s.normal_jobless = float(np.mean(past)) if past else p.unemployment
    if s.rule_rate is None: s.rule_rate, s.rule_start = now, w.t
    if (w.t - s.rule_start) % max(int(p.rbi_meeting), 1): return now
    recent = [r["unemployment"] for r in w.history[-3:]] or [s.normal_jobless]
    goal = (p.repo + p.rbi_inflation_weight * (yearly_inflation(w) - p.rbi_target)
            - p.rbi_jobs_weight * (np.mean(recent) - s.normal_jobless))
    s.rule_rate = p.rbi_smoothing * s.rule_rate + (1 - p.rbi_smoothing) * goal
    s.rule_rate = min(max(s.rule_rate, p.rbi_floor), p.rbi_ceiling)
    return round(s.rule_rate / 0.0025) * 0.0025


def call_gap(w):
    """Overnight rate minus repo. Spare cash in banks pulls it towards the deposit facility rate,
    a cash squeeze pushes it towards the emergency lending rate. It cannot leave that corridor."""
    p, s = w.p, w.pol
    if s.rb_extra == 0 and p.crr == s.crr0: return 0.0
    spare = s.rb_extra / w.deposits().sum() - (p.crr - s.crr0)
    x = np.tanh(spare / p.liquidity_scale)
    return -x * (p.sdf_gap if x > 0 else p.msf_gap)


def credit_scale(w):
    """Deposits locked in reserves (CRR) or government bonds (SLR) cannot be lent."""
    p, s = w.p, w.pol
    if p.crr == s.crr0 and p.slr == s.slr0: return 1.0
    return max(1 - p.crr - p.slr, 0) / (1 - s.crr0 - s.slr0)


def trade_bonds(w):
    """RBI buys (+) or sells (-) government bonds. It pays banks in reserves, which it creates."""
    p, s = w.p, w.pol
    if p.bond_buying == 0 or s.calm: return
    x = p.bond_buying * w.gdp_smooth                      # a year's share of GDP, one twelfth a month
    if x > 0:
        move = np.minimum(x * w.bond / max(w.bond.sum(), 1), w.bond)
    else:
        move = -min(-x, w.rb_bond) * w.deposits() / w.deposits().sum()
    w.bond -= move; w.reserve += move; w.rb_bond += move.sum(); s.rb_extra += move.sum()


# -------------------------------------------------------------------- government
def slab_tax(yearly, free, top):
    """Tax on yearly incomes: slabs, nothing up to `free`, and relief so that earning
    a little more than `free` never costs more than the extra earned."""
    rates = RATES.copy(); rates[-1] = top
    steps = np.diff(np.r_[0, rates])
    tax = (np.maximum(yearly[:, None] - SLABS, 0) * steps).sum(1)
    return np.where(yearly <= free, 0, np.minimum(tax, yearly - free))


def income_tax(w, tax, pay, on):
    p, s = w.p, w.pol
    if p.tax_slabs:
        level = w.wage_index
        each = slab_tax(12 * w.skill[on], p.tax_free_income, p.top_tax) * level / 12
        tax = np.bincount(w.w_house[on], each, w.H)
    elif p.tax_progressive > 0:                           # same total, moved to pay above the middle worker's
        each = w.skill[on] * w.wage_index
        above = np.maximum(each - np.median(each), 0)
        moved = np.bincount(w.w_house[on], above, w.H) * tax.sum() / max(above.sum(), 1)
        tax = (1 - p.tax_progressive) * tax + p.tax_progressive * np.minimum(moved, 0.95 * pay)
    if s.tighten > 0 and p.fiscal_by_tax:                 # fiscal limit met with a surcharge on pay
        extra = min(s.tighten * w.gdp_smooth / max(pay.sum(), 1), 0.5)
        tax = np.minimum(tax + extra * pay, 0.95 * pay)
    return tax


def end_public_jobs(w):
    """Public jobs last a month, so their workers look for other work every month."""
    w.job[w.job == PUBLIC_JOB] = -1


def public_jobs(w):
    """After firms have hired, the government offers work to people still without a job."""
    p = w.p
    if p.public_jobs <= 0: return
    idle = np.flatnonzero(w.job == -1)
    places = min(int(round(p.public_jobs * w.W)), len(idle))
    pick = np.random.default_rng([p.seed, w.t, 3]).permutation(len(idle))[:places]
    w.job[idle[pick]] = PUBLIC_JOB


def still_looking(w):
    """People in public jobs do not count as unemployed, but firms can still hire them, so they add
    to slack: they do not push wages up or trigger the stabiliser's spending cuts."""
    return float((w.job == PUBLIC_JOB).mean()) if w.p.public_jobs > 0 else 0.0


def welfare(w, gift, trend, poor):
    p = w.p
    if p.transfer_reach != 0.2:
        reach = min(max(p.transfer_reach, 0), 1)
        gift = p.transfer * trend * ((w.income <= np.quantile(w.income, reach)) & (reach > 0))
    if p.basic_income:
        gift = gift + p.basic_income * trend * w.size
    if p.jobless_pay:
        gift = gift + p.jobless_pay * trend * np.bincount(w.w_house, w.job == -1, w.H)
    if p.public_jobs > 0:                                 # wages, paid like the other cash support
        gift = gift + p.public_job_pay * trend * np.bincount(w.w_house, w.job == PUBLIC_JOB, w.H)
    return gift


def public_spending(w, public):
    """Extra spending and public works on top of the calibrated budget, less any cut a fiscal limit forces."""
    p, s = w.p, w.pol
    s.cut = s.works = 0.0
    if p.extra_spending or p.public_works:
        s.works = p.public_works * w.gdp_smooth
        public = max(public + p.extra_spending * w.gdp_smooth + s.works, 0.0)
    if s.tighten > 0 and not p.fiscal_by_tax:
        s.cut = min(s.tighten * w.gdp_smooth, 0.8 * public)
        public = public - s.cut
    return public


def infrastructure(w, made):
    """Roads and power let the same workers make more. `infra` is extra public capital as a share of yearly GDP."""
    p, s = w.p, w.pol
    s.bonus = 0.0
    if s.infra == 0: return
    s.bonus = p.works_return * s.infra
    w.stock += s.bonus * made


def price_factor(w):
    """Firms pass a GST change on to prices, and lower prices as infrastructure cuts their costs."""
    p, s = w.p, w.pol
    if p.sales_tax == s.gst0 and s.bonus == 0: return 1.0
    full = (1 - s.taxed * s.gst0) / (1 - s.taxed * p.sales_tax)
    return (1 + p.gst_pass_through * (full - 1)) / (1 + s.bonus)


def gst_by_item(w, spend, needs_plain, formal):
    """Lower GST on essentials and a surcharge on luxuries. Essentials are the first rupees a
    household spends, up to basic needs. Luxuries are what it spends beyond five times that."""
    p, s = w.p, w.pol
    s.gst_items = 0.0
    if p.gst_essentials_cut == 0 and p.gst_luxury == 0: return
    share = formal / np.maximum(spend, 1e-9)              # what was bought from GST-paying firms
    back = min(p.gst_essentials_cut, p.sales_tax) * np.minimum(spend, needs_plain) * share
    extra = p.gst_luxury * np.maximum(spend - 5 * needs_plain, 0) * share
    net = np.minimum(extra - back, np.maximum(w.dep, 0))
    w.pay_h(-net); w.gov_cash += net.sum()
    w._last_other = w._last_other - net
    s.gst_items = net.sum()


def bond_rate(w, usual):
    """Average rate the government pays. With `bond_years` at 0 all debt follows the repo rate at once.
    Otherwise only the bonds that mature this month take the new rate."""
    p, s = w.p, w.pol
    now = usual
    if p.debt_premium or s.rb_extra:
        debt = net_debt(w) / (12 * w.gdp_smooth)
        if s.__dict__.get("debt0") is None: s.debt0 = debt
        now = (usual + p.debt_premium * (debt - s.debt0)
               - p.buying_effect * s.rb_extra / (12 * w.gdp_smooth))
        now = max(now, 0.0)
    if p.bond_years <= 0:
        s.coupon_rate = now
        return now
    if s.coupon_rate is None: s.coupon_rate = usual
    s.coupon_rate += (now - s.coupon_rate) / (12 * p.bond_years)
    return s.coupon_rate


def month_end(w, div, rate):
    """Dividend tax, and interest on government savings held outside the banks."""
    p, s = w.p, w.pol
    s.div_tax = s.outside_interest = 0.0
    if p.dividend_tax:
        t = p.dividend_tax * div
        w.pay_h(-t); w.gov_cash += t.sum(); w._last_other = w._last_other - t
        s.div_tax = t.sum()
    if p.outside_debt > 0:
        interest = s.outside * rate / 12
        cash = p.outside_payout * interest
        s.outside += interest - cash
        w.pay_h(cash); w.gov_cash -= cash.sum(); w._last_other = w._last_other + cash
        s.outside_interest = interest.sum()


def close(w, row, tax, gst, profit_tax, gifts, public, coupons, rb_cost, base, revenue):
    """The government's budget for the month, and what a fiscal limit asks for next month."""
    p, s = w.p, w.pol
    now = net_debt(w)
    deficit = now - s.net_debt                            # what it really had to borrow
    s.net_debt = now
    taxes = tax + gst + profit_tax + s.div_tax + s.gst_items
    interest = coupons + s.outside_interest
    s.flows = dict(taxes=taxes, public=public, gifts=gifts, interest=interest, rb_cost=rb_cost, deficit=deficit)
    s.taxed += (base / max(revenue, 1) - s.taxed) / 12
    s.infra = max(s.infra * (1 - (p.works_wear + p.growth) / 12) + s.works / (12 * w.gdp_smooth), 0.0)
    if s.infra < 1e-12: s.infra = 0.0
    s.deficits = (s.deficits + [deficit / w.gdp_smooth])[-12:]
    year = float(np.mean(s.deficits))
    g = row["gdp"]
    row["gov_debt"] += s.outside.sum() / (12 * w.gdp_smooth)
    if s.bonus: row["output"] *= 1 + s.bonus * w._made_share
    row.update(gov_taxes=taxes / g, gov_income_tax=(tax + s.div_tax) / g, gov_gst=(gst + s.gst_items) / g,
               gov_profit_tax=profit_tax / g, gov_welfare=gifts / g, gov_interest=interest / g,
               gov_deficit=year, gov_primary_deficit=(deficit - interest) / g,
               gov_other=(deficit - (public + gifts + interest + rb_cost - taxes)) / g,
               gov_tighten=s.tighten, inflation=yearly_inflation_now(w, row), bond_rate=s.coupon_rate,
               call_gap=call_gap(w), rbi_bonds=w.rb_bond / (12 * w.gdp_smooth),
               infrastructure=s.infra, public_workers=float((w.job == PUBLIC_JOB).mean()))
    want = 0.0
    if p.deficit_limit < NO_DEFICIT_LIMIT:                # close a third of the gap a year, both ways
        want = s.tighten + (year - p.deficit_limit) / 12 * p.fiscal_speed
    if p.debt_limit < NO_DEBT_LIMIT:                      # a twentieth of the excess debt every year
        goal = p.debt_speed * (row["gov_debt"] - p.debt_limit)
        want = max(want, s.tighten + (goal - s.tighten) / 12)
    s.tighten = 0.0 if s.calm else min(max(want, 0.0), 0.10)


def yearly_inflation_now(w, row):
    h = w.history
    return row["price"] / h[-12]["price"] - 1 if len(h) >= 12 else w.p.inflation_trend
