"""Firms in eight sectors that buy from each other.   Switch on with Params(sectors=True).

Each firm needs labour, machines and goods from other sectors. It has one supplier per sector, buys on
invoice and pays later. Firms compete for customers, close when they cannot pay, and new ones open.

All state sits in `world.chain` (firm order as in `world.price`) plus `world.f_sector`.
Money: firms pay each other only through `pay_f`. An unpaid invoice is a debt between two firms, so it adds
nothing to any bank's books. `Chain.audit()` checks that what buyers owe equals what suppliers are owed.
"""
import numpy as np
from . import growth  # hook: growth

SECTORS = ("farming", "goods", "energy", "materials", "construction", "trade", "business", "public")
LABELS = ("Farming", "Food and consumer goods", "Energy and mining", "Materials and machinery", "Construction",
          "Trade, transport and hotels", "Business services", "Public services")
S = len(SECTORS)

# PUBLISHED: India 2019, EXIOBASE 3.8.2 (doi.org/10.5281/zenodo.5589597, CC BY-SA 4.0), 163 industries added up
# to 8, imports counted as if made at home. The 2019 table is projected forward from official 2011 tables.
# USE[r, s] = rupees of sector r's output needed for one rupee of sector s's output.
USE = np.array([
    [0.134, 0.233, 0.000, 0.004, 0.025, 0.031, 0.000, 0.002],
    [0.009, 0.185, 0.005, 0.028, 0.011, 0.046, 0.006, 0.006],
    [0.037, 0.026, 0.419, 0.072, 0.029, 0.082, 0.011, 0.003],
    [0.032, 0.091, 0.044, 0.457, 0.247, 0.032, 0.018, 0.026],
    [0.013, 0.015, 0.007, 0.015, 0.152, 0.011, 0.012, 0.008],
    [0.067, 0.142, 0.034, 0.079, 0.098, 0.110, 0.036, 0.028],
    [0.015, 0.051, 0.034, 0.052, 0.029, 0.054, 0.097, 0.029],
    [0.002, 0.018, 0.003, 0.008, 0.000, 0.002, 0.008, 0.016]])
LABOUR = 1 - USE.sum(0)                 # with every price equal, the rest of each rupee is wages and profit
# Who buys what, as shares of each buyer's spending. PUBLISHED (same table) unless marked.
BUYERS = {
    "home": np.array([0, 0, 0, 0, 1.0, 0, 0, 0]),                                      # new homes: GUESS
    "public": np.array([0.024, 0.074, 0.082, 0.047, 0.004, 0.104, 0.087, 0.578]),
    "bank": np.array([0, 0, 0.05, 0.10, 0, 0.15, 0.70, 0]),                            # lenders' costs: GUESS
    "invest": np.array([0, 0.018, 0, 0.337, 0.616, 0.010, 0.019, 0])}
BASKET = np.array([0.212, 0.168, 0.043, 0.051, 0.006, 0.169, 0.161, 0.190])            # households
FOOD = np.array([0.5, 0.5, 0, 0, 0, 0, 0, 0])
OTHER = BASKET * (FOOD == 0); OTHER = OTHER / OTHER.sum()
TO_ORDER = np.array([0, 0, 0, 0, 1, 1, 1, 1], bool)      # sectors whose output cannot be stored
CRITICAL = USE >= 0.02                  # GUESS: inputs too small to matter never stop production


def lever(p, name):
    """One number per sector, from parameters such as supply_energy."""
    return np.array([getattr(p, f"{name}_{s}") for s in SECTORS])


def add_to(n, who, what):
    return np.bincount(who.ravel(), what.ravel(), n)


class Chain:
    # ------------------------------------------------------------------ setup
    def __init__(self, w):
        p, F = w.p, w.F
        g = np.random.default_rng([p.seed, 999, 2])
        mix = (0.43, 0.16, 0.02, 0.34, 0.05) if p.growth else (0.62, 0.18, 0.03, 0.14, 0.03)     # who buys from firms
        need = np.linalg.solve(np.eye(S) - USE, mix[0] * BASKET + mix[1] * BUYERS["public"] + mix[2] * BUYERS["bank"]
                               + mix[3] * BUYERS["invest"] + mix[4] * BUYERS["home"])
        jobs = need * LABOUR; jobs /= jobs.sum()                 # share of company jobs in each sector
        count = np.maximum(np.round(jobs * F).astype(int), min(5, F // S))
        count[np.argmax(count)] += F - count.sum()
        self.sector = w.f_sector = g.permutation(np.repeat(np.arange(S), count))
        self.size = w.weight / self.by_s(w.weight)[self.sector]  # natural size within its sector, adds to 1
        w.weight = self.size * jobs[self.sector]                 # used once, to hand out the first jobs
        self.order = np.argsort(self.sector, kind="stable")
        self.alive = np.ones(F, bool)
        self.luck = g.normal(0, p.productivity_spread, F)        # log productivity against the sector
        self.use = USE.T[self.sector]                            # [firm, input]
        self.critical = CRITICAL.T[self.sector]
        self.fill = np.ones(F)                                   # share of orders delivered, smoothed
        self.scarce = np.zeros(F)                                # price premium built up while orders go unfilled
        self.strain = np.zeros(F, int)                           # months in a row with unpaid bills
        self.paid = np.ones(F)                                   # share of last bills paid
        self.closed = self.opened = 0
        self.lost = self.sold = 0.0

    def links(self, w):
        g = np.random.default_rng([w.p.seed, 998, 2])
        self.pull()
        sec = lambda n: np.broadcast_to(np.arange(S), (n, S))
        w.shop = self.pick(sec(w.H), g.random((w.H, S))).astype(np.int32)     # one shop per sector
        self.supplier = self.pick(sec(w.F), g.random((w.F, S)))               # one supplier per sector

    def open_books(self, w, wagebill):
        p, F = w.p, w.F
        w.sales = np.maximum(wagebill, 1000.0) / LABOUR[self.sector]
        w.stock = w.sales * p.stock_months
        self.normal = w.sales.copy()                             # usual output, the yardstick for supply cuts
        self.plan_units = w.sales.copy()
        self.units = w.sales.copy()
        self.stock_in = (1 + p.input_months) * self.use * w.sales[:, None]
        self.owed = np.zeros((F, S))                             # invoices owed to today's supplier
        self.old_owed = np.zeros((F, S)); self.old_supplier = self.supplier.copy()   # and to the one before
        self.spot_owed = np.zeros((F, S))                        # and to other firms of the sector, bought at short notice
        self.claims = np.zeros(F)                                # the same invoices, counted by suppliers
        self.spot_claims = np.zeros(F)
        self.cost = np.zeros(F)
        rank = (p.mpc_poor - w.mpc) / (p.mpc_poor - p.mpc_rich) if p.mpc_poor != p.mpc_rich else np.full(w.H, .5)
        poor = 0.5 - rank
        self.poor = poor - (poor @ w.income) / w.income.sum()    # keeps the average basket at the published one
        self.price0 = self.sector_price(w)
        self.weigh(w)

    def value_added(self, w):                                    # rupees a month, before the first step
        return (w.sales * LABOUR[self.sector] * (1 + w.p.markup)).sum()

    # ---------------------------------------------------------------- helpers
    def by_s(self, x): return np.bincount(self.sector, x, S)

    def pull(self):
        """Table for drawing firms of a given sector, larger ones more often."""
        x = self.size * self.alive
        self.share = x / self.by_s(x)[self.sector]
        o = self.order; c = np.cumsum(self.share[o])
        self.ladder = c / c[-1] * S                              # sector s covers s to s + 1

    def pick(self, sector, u):
        i = np.searchsorted(self.ladder, sector + u * (1 - 1e-9), side="right")
        f = self.order[np.minimum(i, len(self.order) - 1)]
        return f

    def sector_price(self, w):
        x = self.units * self.alive + 1e-9
        return self.by_s(w.price * x) / self.by_s(x)

    def weigh(self, w):
        """Price index weights: the average basket, split by where households shop."""
        n = np.bincount(w.shop.ravel(), minlength=w.F).astype(float)
        w.weight = BASKET[self.sector] * n / np.maximum(self.by_s(n), 1)[self.sector]
        w.weight /= w.weight.sum()

    def wanted(self, w, capital):
        """Capital goes with value added, not gross sales. Firms deep in debt stop investing."""
        debt = w.f_loan - (w.f_dep if w.p.net_debt_rule else 0)
        free = debt < 0.6 * self.credit_limit(w)
        want = capital * self.need()
        if not w.p.net_debt_rule: return want * free
        return np.where(free, want, np.minimum(want, w.capital))    # in deep debt: replace what wears out, no more

    def reprice(self, w):
        return np.where(self.sector == 2, max(w.p.fuel_reprice, w.p.reprice), w.p.reprice)

    def follow(self, w):
        """How fast each firm's plans follow its orders."""
        return np.where(TO_ORDER[self.sector], w.p.order_speed, 0.2)

    def need(self): return LABOUR[self.sector] * self.alive

    def labour(self, w):                                         # labour per unit of output
        return LABOUR[self.sector] / (np.exp(self.luck) * w.p.productivity)

    # ------------------------------------------------------------- production
    def limits(self, w, wish):
        """Most units a firm can make: machines, any cut in its sector's output, and inputs in store."""
        p, s = w.p, self.sector
        cut = lever(p, "supply")[s]
        top = w.capital / (p.capital_months * LABOUR[s]) * (1 + p.spare_capacity)
        top = np.where(cut < 1, np.minimum(top, cut * self.normal), top)
        wish = np.minimum(wish, top)
        gap = np.maximum(wish[:, None] * self.use - self.stock_in, 0) / np.maximum(self.use, 1e-9) * self.critical
        return np.maximum(wish - p.input_need * gap.max(1), 0) * self.alive

    def plan(self, w, want):
        """Turn wanted units into wanted labour. Finished stock is rebuilt slowly, or small swings in demand
        would grow at every step back along the chain."""
        months = np.where(TO_ORDER[self.sector], min(w.p.order_restock, w.p.restock_months), w.p.restock_months)
        want = np.maximum(w.sales + (w.p.stock_months * w.sales - w.stock) / months, 0)
        self.plan_units = want * self.alive
        return self.limits(w, want) * self.labour(w)

    def credit_limit(self, w):
        va = w.sales * w.price * LABOUR[self.sector]
        return (w.p.credit_months * va + 2 * (w.sales * w.price - va)) * self.alive

    def produce(self, w, labour):
        self.units = self.limits(w, labour / self.labour(w))
        used = np.minimum(self.units[:, None] * self.use, self.stock_in)
        self.stock_in -= used
        self.cost = (used * w.price[self.supplier]).sum(1)
        calm = lever(w.p, "supply")[self.sector] >= 1
        self.normal += np.where(calm, (self.units - self.normal) / 24, 0)
        return self.units

    def lose_work(self, w, labour):
        """Staff who fell ill or were sent home made nothing. `labour` was already taken off the stock as if one unit
        of labour made one unit of goods, so correct that and put the unused inputs back."""
        share = np.minimum(labour / np.maximum(self.units * self.labour(w), 1e-9), 1)
        gone = self.units * share
        w.stock += labour - gone
        self.units = self.units - gone
        self.stock_in += (gone[:, None] * self.use)
        self.cost = self.cost * (1 - share)

    def real(self): return (self.units * LABOUR[self.sector]).sum()

    # ----------------------------------------------------------------- demand
    def relative(self, w): return self.sector_price(w) / self.price0

    def needs_level(self, w):
        """Price of a poor household's basics, which are mostly food."""
        b = BASKET + 0.3 * (FOOD - OTHER)
        return b @ self.relative(w)

    def cart(self, w, money):
        """[household, sector]: what each household tries to buy. Poorer ones spend more on food."""
        p = w.p
        tilt = lever(p, "demand") * self.relative(w) ** p.basket_rigidity
        a, b = BASKET * tilt, (FOOD - OTHER) * tilt * p.food_tilt
        share = np.maximum(a + self.poor[:, None] * b, 0)
        return money[:, None] * share / share.sum(1)[:, None]

    def pay_invoices(self, w, can_lend):
        """Old suppliers are paid in full, today's supplier 1/invoice_months of the balance. Short of cash: borrow."""
        F = w.F
        due = self.owed / max(w.p.invoice_months, 1.0)
        spot_due = self.spot_owed / max(w.p.invoice_months, 1.0)
        total = due.sum(1) + self.old_owed.sum(1) + spot_due.sum(1)
        room = np.maximum(self.credit_limit(w) - w.f_loan, 0) * can_lend[w.f_bank]
        loan = np.clip(total * 1.0001 - w.f_dep, 0, room)
        w.f_loan += loan; w.f_dep += loan
        self.paid = np.where(total > 1e-6, np.minimum(1, w.f_dep / np.maximum(total, 1e-6)), 1.0)
        now, old, spot = (x * self.paid[:, None] for x in (due, self.old_owed, spot_due))
        got = add_to(F, self.supplier, now) + add_to(F, self.old_supplier, old)
        self.claims -= got
        w.pay_f(got + self.settle_spot(spot.sum(0)) - now.sum(1) - old.sum(1) - spot.sum(1))
        self.owed -= now; self.old_owed -= old; self.spot_owed -= spot

    def settle_spot(self, amount):
        """Take rupees per sector off what short-notice sellers are owed, each by its share."""
        s = self.sector
        part = np.minimum(amount / np.maximum(self.by_s(self.spot_claims), 1e-9), 1)[s] * self.spot_claims
        self.spot_claims -= part
        return part

    def other_orders(self, w, home, public, bank, invest):
        """Rupees ordered from each firm by everyone except households."""
        p = w.p
        pull = self.share * w.price ** -p.price_sensitivity
        pull /= self.by_s(pull)[self.sector]
        self.block = {k: BUYERS[k][self.sector] * pull for k in BUYERS}
        out = home * self.block["home"] + public * self.block["public"] + bank * self.block["bank"] + invest * self.block["invest"]
        # inputs: replace what this month's plan uses and move towards the target store; late payers get less
        target = p.input_months * self.use * w.sales[:, None]
        units = np.maximum(self.use * self.plan_units[:, None] + (target - self.stock_in) / p.restock_months, 0)
        self.asked = units * (self.paid * self.alive)[:, None]
        self.asked_value = self.asked * w.price[self.supplier]
        self.input_orders = add_to(w.F, self.supplier, self.asked_value)
        return out + self.input_orders

    def serve(self, want, stock, price):
        """One group of buyers (rupees wanted per firm). When their usual firm runs out they buy from others in
        the sector that still have goods. Returns: share served directly, share of the rest served elsewhere
        (per sector), rupees sold that way by each seller, their average price, units sold."""
        s = self.sector
        direct = np.minimum(1, stock * price / np.maximum(want, 1e-9))
        left = np.maximum(stock * price - want * direct, 0)
        unmet, spare = self.by_s(want * (1 - direct)), self.by_s(left)
        sold = np.minimum(unmet, spare)
        spill = np.where(unmet > 0, sold / np.maximum(unmet, 1e-9), 1)
        spot = left * (sold / np.maximum(spare, 1e-9))[s]
        average = np.where(sold > 0, sold / np.maximum(self.by_s(spot / price), 1e-9), 1)
        return direct, spill, spot, average, (want * direct + spot) / price

    def clear(self, w, orders):
        """Firms supply other firms first, then everyone else. Returns the share of each firm's final customers
        served, units sold by each firm, and total demand per firm."""
        s, price = self.sector, w.price
        stock = np.maximum(w.stock, 0) * self.alive
        self.in_direct, self.in_spill, self.in_spot, self.in_price, u1 = self.serve(self.input_orders, stock, price)
        final = np.maximum(orders * price - self.input_orders, 0)
        self.direct, self.spill, self.spot, _, u2 = self.serve(final, np.maximum(stock - u1, 0), price)
        miss = 1 - self.direct
        fill = self.direct + miss * self.spill[s]
        lost = (1 - fill) * final + (1 - self.in_direct) * (1 - self.in_spill[s]) * self.input_orders
        demand = u1 + u2 + lost / price
        self.fill += (np.where(demand > 0, (u1 + u2) / np.maximum(demand, 1e-9), 1) - self.fill) / 3
        self.now_fill, self.sold_in, self.sold_out = fill, u1, u2
        self.scarce = np.minimum(0.9 * self.scarce + w.p.shortage_pricing * (1 - self.fill), 1)
        return fill, u1 + u2, demand

    def spread_tax(self, w, total, units):
        """Sales tax works like GST: each firm along the chain pays on the value it adds, not on its whole price."""
        added = units * w.price * LABOUR[self.sector]
        return total * added / max(added.sum(), 1e-9)

    def served(self, fill): return tuple(self.block[k] @ fill for k in ("home", "public", "bank", "invest"))

    def deliver(self, w):
        """Inputs arrive with an invoice. Returns sales on credit, which are not cash yet."""
        rate = self.in_direct[self.supplier]
        value = self.asked_value * rate
        spot = self.asked_value * (1 - rate) * self.in_spill
        arrived = self.asked * rate + spot / self.in_price
        self.stock_in += arrived; self.arrived = arrived.sum(0)
        self.owed += value; self.spot_owed += spot
        direct, short = add_to(w.F, self.supplier, value), self.in_spot
        self.claims += direct; self.spot_claims += short
        credit = direct + short; self.sold = credit.sum()
        return credit

    def debts(self): return (self.owed + self.old_owed + self.spot_owed).sum(1)

    # ---------------------------------------------------------------- pricing
    def asking(self, w, gap):
        """Cost of inputs passed on, plus labour cost with a markup. Rivals' costs limit what a firm can charge."""
        p, s = w.p, self.sector
        dear = lever(p, "pricing")[s]                              # not charged again on what the sector sells itself
        cost = self.use * w.price[self.supplier]
        inputs = cost.sum(1) - cost[np.arange(w.F), s] * (1 - 1 / dear)
        own = self.labour(w); usual = LABOUR[s] / p.productivity
        labour = w.wage_index * (p.competition * usual + (1 - p.competition) * own)
        markup = 1 + p.markup + p.markup_shift
        return (inputs + labour * markup * (1 - p.price_reaction * gap)) * (1 + self.scarce) * dear

    # ---------------------------------------------------------- end of month
    def month_end(self, w, interest_paid):
        """Close firms that cannot pay, open new ones, and let customers move."""
        p, F = w.p, w.F
        g = np.random.default_rng([p.seed, w.t, 2])
        shock, u_open = g.normal(0, 1, F), g.random(F)
        self.luck = 0.985 * self.luck + p.productivity_spread * (1 - 0.985 ** 2) ** 0.5 * shock
        stuck = self.alive & (~interest_paid | (self.paid < 0.999))
        self.strain = np.where(stuck, self.strain + 1, 0)
        self.closed = self.opened = 0; self.lost = 0.0
        self.open(w, u_open, g)                                  # before closing: a plant stays shut for a month at least
        self.close(w, self.strain >= p.bankrupt_months)
        self.move(w, g)
        self.weigh(w)

    def close(self, w, gone):
        """Bankruptcy: cash goes to the bank, then suppliers. Staff lose their jobs. The bank and suppliers
        take losses. The reduced loan stays with the plant until someone reopens it."""
        gone = gone & self.alive
        left = self.by_s(self.alive & ~gone)
        for s in np.flatnonzero(left == 0):                      # a sector never loses its last firm
            gone &= self.sector != s
        if not gone.any(): return
        cash = np.minimum(w.f_dep, w.f_loan) * gone
        w.f_dep -= cash; w.f_loan -= cash
        loss = w.f_loan * w.p.lgd_firm * gone
        w.f_loan -= loss; w.equity -= w.by_f(loss); w.f_miss[gone] = 0
        growth.share_large_losses(w, loss)  # hook: growth
        debt = self.debts() * gone
        part = np.minimum(1, w.f_dep / np.maximum(debt, 1e-9)) * gone
        who = np.flatnonzero(gone)
        owed, old = self.owed[who], self.old_owed[who]
        due = add_to(w.F, self.supplier[who], owed) + add_to(w.F, self.old_supplier[who], old)
        got = (add_to(w.F, self.supplier[who], owed * part[who, None])
               + add_to(w.F, self.old_supplier[who], old * part[who, None]))
        spot = self.spot_owed[who]
        lost = (spot * (1 - part[who, None])).sum(0)
        got_spot = self.settle_spot((spot * part[who, None]).sum(0))
        w.pay_f(got + got_spot - debt * part)
        self.settle_spot(lost); self.spot_owed[who] = 0
        self.claims -= due; self.owed[who] = 0; self.old_owed[who] = 0
        self.lost = due.sum() - got.sum() + lost.sum(); self.closed = len(who)
        self.alive[who] = False; self.strain[who] = 0
        w.sales[who] = 0; w.sales_slow[who] = 0
        held = w.job >= 0
        held[held] = gone[w.job[held]]
        w.job[held] = -1
        self.pull()

    def open(self, w, u, g):
        """New owners take over an empty plant, its machines and its reduced loan, with money of their own."""
        p, s = w.p, self.sector
        short = 1 - self.by_s(self.fill * self.alive * self.share)                # shortages attract entrants
        new = np.flatnonzero(~self.alive & (u < p.entry_rate * (1 + 5 * short[s])))
        if not len(new): return
        big = self.by_s(w.sales * self.alive) / np.maximum(self.by_s(self.size * self.alive), 1e-9)
        price = self.sector_price(w)
        sales = np.maximum(p.entry_size * self.size[new] * big[s[new]], 100.0)
        want = 3 * sales * price[s[new]]                                          # three months of sales
        have = np.minimum(w.owner * want.sum(), 0.5 * w.dep)
        want *= have.sum() / want.sum()
        paid = np.zeros(w.F); paid[new] = want
        w.pay_h(-have); w.pay_f(paid)
        self.alive[new] = True; self.opened = len(new)
        self.luck[new] = g.normal(0, p.productivity_spread, len(new))
        self.fill[new] = 1; self.scarce[new] = 0; self.paid[new] = 1; self.normal[new] = sales
        w.sales[new] = w.sales_slow[new] = sales; w.price[new] = price[s[new]]
        self.pull()
        # customers: each entrant wins its share of its sector's buyers
        part = p.entry_size * self.share[new]
        for links in (w.shop, self.supplier):
            for f, q in zip(new, part):
                n = g.binomial(len(links), min(q, 1))
                who = g.integers(0, len(links), n)
                if links is self.supplier: self.change_supplier(who, np.full(n, s[f]), np.full(n, f))
                else: links[who, s[f]] = f

    def change_supplier(self, buyer, sector, new):
        """The old balance is settled next month. A buyer still settling an older one waits."""
        _, i = np.unique(buyer * S + sector, return_index=True)
        buyer, sector, new = buyer[i], sector[i], new[i]
        ok = (self.old_owed[buyer, sector] <= 1e-6 * (1 + self.owed[buyer, sector])) & (self.supplier[buyer, sector] != new)
        buyer, sector, new = buyer[ok], sector[ok], new[ok]
        dust = self.old_owed[buyer, sector]                      # rounding dust: forgiven on both sides
        np.subtract.at(self.claims, self.old_supplier[buyer, sector], dust)
        self.old_owed[buyer, sector] = self.owed[buyer, sector]
        self.old_supplier[buyer, sector] = self.supplier[buyer, sector]
        self.owed[buyer, sector] = 0; self.supplier[buyer, sector] = new

    def move(self, w, g):
        """Some buyers look at one rival. Cheaper firms with goods in stock win more often."""
        p = w.p
        appeal = np.log(w.price) - 0.5 * np.log(np.maximum(self.fill, 0.05))
        for links in (w.shop, self.supplier):
            n = g.binomial(links.size, p.switching)
            who, sec = g.integers(0, len(links), n), g.integers(0, S, n)
            if self.closed:                                      # customers of a closed firm must move
                a, b = np.nonzero(~self.alive[links])
                who, sec = np.r_[a, who], np.r_[b, sec]
            elif links is self.supplier:
                a, b = np.nonzero(~self.alive[links])            # buyers still waiting from an earlier closure
                who, sec = np.r_[a, who], np.r_[b, sec]
            new = self.pick(sec, g.random(len(who))); old = links[who, sec]
            chance = 1 / (1 + np.exp(np.clip(p.price_sensitivity * (appeal[new] - appeal[old]), -50, 50)))
            yes = (g.random(len(who)) < chance) | ~self.alive[old]
            if links is self.supplier: self.change_supplier(who[yes], sec[yes], new[yes])
            else: links[who[yes], sec[yes]] = new[yes]

    # ------------------------------------------------------ checks and output
    def audit(self, w):
        owed = add_to(w.F, self.supplier, self.owed) + add_to(w.F, self.old_supplier, self.old_owed)
        if min(self.owed.min(), self.old_owed.min(), self.spot_owed.min(), self.stock_in.min()) < -1e-3:
            raise AssertionError(f"month {w.t}: negative invoice or store")
        spot = np.abs(self.spot_owed.sum(0) - self.by_s(self.spot_claims)).max()
        return max(np.abs(owed - self.claims).max(), spot) / w.gdp0

    def row(self, w):
        rel = self.relative(w)
        on = w.job >= 0
        jobs = self.by_s(np.bincount(w.job[on], minlength=w.F)) / max(on.sum(), 1)
        out = self.by_s(self.units) * LABOUR
        gdp = 12 * w.gdp_smooth
        r = dict(firms=int(self.alive.sum()), bankruptcies=self.closed, new_firms=self.opened,
                 invoices=(self.claims.sum() + self.spot_claims.sum()) / gdp, late_payers=float((self.paid < 0.999).sum() / self.alive.sum()),
                 supplier_losses=self.lost / gdp, shortage=1 - float(self.share @ (self.now_fill * BASKET[self.sector])),
                 poor_prices=float(self.needs_level(w)))
        for i, s in enumerate(SECTORS):
            r[f"output_{s}"], r[f"price_{s}"], r[f"firm_jobs_{s}"] = float(out[i]), float(rel[i]), float(jobs[i])
        return r


def fail(w, firms):
    """Force these firms into bankruptcy now, to see how far the damage spreads."""
    gone = np.zeros(w.F, bool); gone[firms] = True
    w.chain.close(w, gone)
    g = np.random.default_rng([w.p.seed, w.t, 22])
    w.chain.move(w, g); w.chain.weigh(w)
    return w.chain.closed


def once(w, factor, change=slice(None)):
    """For cost or tax changes that other features multiply into prices. With sectors on, a rise charged on the
    whole price at every step of the chain would be counted about twice, so it applies to the value a firm adds."""
    if not w.chain: return factor
    inputs = (w.chain.use * w.price[w.chain.supplier]).sum(1)
    added = np.clip(1 - inputs / w.price, 0.05, 1)[change]
    return 1 + (factor - 1) * added
