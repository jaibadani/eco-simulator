"""The world: who exists, what they own, and one simulated month.

Money rule: every payment leaves one account and enters another. Payments between
customers of different banks also move bank reserves. `audit()` checks all of it.
"""
import copy
import numpy as np
from .params import Params
from .firms import Chain, once  # hook: firms
from . import households  # hook: households
from . import policy
from . import external  # hook: external
from . import finance                                   # hook: finance
from . import growth, past  # hook: growth
from . import kin  # hook: kin


def emi(balance, yearly_rate, months):
    r = np.asarray(yearly_rate) / 12
    n = np.maximum(months, 1)
    return balance * r / (1 - (1 + r) ** -n)


# emi: floating home loans | credit: size of new loans | firms: loan cost and investment
# money: what savers, banks and government earn or pay
ALL = ("emi", "credit", "firms", "money")


class World:
    # ------------------------------------------------------------------ setup
    def __init__(self, p: Params):
        self.p, self.t = p, 0
        self.history = []
        self.repo_path = [p.repo]
        g = np.random.default_rng([p.seed, 999])
        self.H = H = p.citizens // 4
        self.F = F = max(p.citizens // 100, 20)
        self.B = B = p.banks

        # citizens -> households (family graph)
        self.size = np.clip(1 + g.binomial(7, 3 / 7, H), 1, 8)
        workers = np.clip(g.binomial(self.size, 0.42), 1, None)
        if p.people: workers = households.spare_slots(self, workers)  # hook: households
        self.w_house = np.repeat(np.arange(H), workers)
        self.W = W = len(self.w_house)
        family = g.normal(0, 1, H)[self.w_house]
        self.skill = 14000 * np.exp(p.skill_spread * (0.6 * family + 0.8 * g.normal(0, 1, W)))
        self.wage_index = 1.0

        # jobs graph: -1 looking for work, -2 self-employed, else firm number
        self.weight = (1 - g.random(F)) ** (-1 / p.size_tail)
        self.weight = np.minimum(self.weight, 60)
        self.weight /= self.weight.sum()
        self.chain = Chain(self) if p.sectors else None  # hook: firms
        self.job = g.choice(F, W, p=self.weight)
        self.job[g.random(W) < p.self_share] = -2
        self.job[g.random(W) < p.unemployment] = -1
        self.informal_weight = self.skill * (self.job == -2)
        if p.people: households.build(self)  # hook: households

        # shopping, banking and social graphs
        self.shop = g.choice(F, (H, p.shops), p=self.weight)
        if self.chain: self.chain.links(self)  # hook: firms
        bank_w = g.lognormal(0, 0.8, B); bank_w /= bank_w.sum()
        self.h_bank = g.choice(B, H, p=bank_w)
        self.f_bank = g.choice(B, F, p=bank_w)
        half = p.social_links // 2
        near = (np.arange(H)[:, None] + np.r_[-half:0, 1:half + 1]) % H
        far = g.integers(0, H, near.shape)
        self.friends = np.where(g.random(near.shape) < 0.1, far, near)  # small world

        # starting incomes, prices, sales
        wages = np.where(self.job >= 0, self.skill, 0)
        wagebill = np.bincount(self.job[self.job >= 0], wages[self.job >= 0], F)
        self.price = np.full(F, 1 + p.markup)
        self.sales = np.maximum(wagebill, 1000.0)           # units a month, smoothed
        self.stock = self.sales * p.stock_months
        own = self.skill * (self.job != -1)
        income = np.bincount(self.w_house, own, H)
        self.income = np.maximum(income, 1000.0)            # smoothed monthly income
        formal = (self.sales * self.price).sum()
        if self.chain: formal = self.chain.value_added(self)  # hook: firms
        gdp_m = formal + own[self.job == -2].sum()
        self.gdp0 = gdp_m * 12
        rank = np.argsort(np.argsort(self.income)) / H
        self.group = np.minimum((rank * 10).astype(int), 9)  # fixed starting income group
        self.mpc = p.mpc_poor + (p.mpc_rich - p.mpc_poor) * rank
        self.buffer = (1 + 18 * rank ** 3) * g.lognormal(0, 0.4, H)  # months of income
        owner = np.where(rank > 0.9, self.income, 0)
        self.owner = owner / owner.sum()
        self.confidence = np.ones(H)
        if self.chain: self.chain.open_books(self, wagebill)  # hook: firms

        # household loans, scaled to published debt
        def loans(holders, term, multiple, eligible):
            has = eligible & (g.random(H) < holders / eligible.mean())
            age = g.integers(0, term, H)
            bal = has * self.income * multiple * g.uniform(0.5, 1.5, H) * (1 - age / term)
            return bal, np.where(has, term - age, 0)
        able = self.income > 2 * p.basic_needs * self.size
        self.home, self.home_n = loans(p.home_holders, p.home_term, 40, able & (rank > 0.3))
        self.pers, self.pers_n = loans(p.personal_holders, p.personal_term, 12, able)
        debt = p.debt_to_gdp * self.gdp0
        self.home_mult = 40 * debt * (1 - p.personal_share) / self.home.sum()
        self.pers_mult = 12 * debt * p.personal_share / self.pers.sum()
        self.home *= self.home_mult / 40
        self.home_usual = self.home_mult                    # loan for a usual home, months of income; does not move  # hook: growth
        self.pers *= self.pers_mult / 12
        self.floating = g.random(H) < p.floating_share
        self.pers_floating = np.random.default_rng([p.seed, 999, 7]).random(H) < p.personal_floating
        self.home_rate = np.full(H, p.repo + p.home_margin)
        self.pers_rate = np.full(H, p.repo + p.personal_margin)
        self.home_made = np.full(H, -10_000); self.pers_made = np.full(H, -10_000)   # month of the newest loan
        self.home_miss = np.zeros(H, int); self.pers_miss = np.zeros(H, int)
        self.barred = np.zeros(H, int)

        # firm loans
        self.f_loan = wagebill * 4.0
        self.f_miss = np.zeros(F, int)
        self.sales_slow = self.sales.copy()
        self.capital = p.capital_months * self.sales        # machines, in units of goods
        if self.chain: self.capital *= self.chain.need()  # hook: firms

        # deposits, then bank balance sheets that add up
        borrower = (self.home + self.pers) > 0
        self.dep = np.where(borrower, p.borrower_buffer, 1) * self.buffer * self.income
        self.f_dep = wagebill * 2.0
        # fintech lenders: small unsecured loans, paid for with their own money and bank loans
        if p.fintech:
            self.N = p.lenders
            self.l_bank = g.choice(B, self.N, p=bank_w)
            self.h_lender = g.integers(0, self.N, H)
            self.l_equity = np.full(self.N, 0.002 * self.gdp0 / self.N)
            self.l_dep, self.l_loan = np.zeros(self.N), np.zeros(self.N)
            self.fin = np.zeros(H); self.fin_n = np.zeros(H, int); self.fin_miss = np.zeros(H, int)
            self.fin_rate = np.full(H, p.repo + p.fintech_margin)
            self.fin_record = np.full(H, -1)
            self.score = np.clip(g.normal(730, 50, H), 300, 900)   # credit bureau
            self.last_miss = np.full(H, 60.0)                      # months since a missed EMI
            self.applications = []; self.records = 0; self.bad_records = []
            start = self.l_equity.copy()                           # founders pay in from their deposits
            paid = self.owner * start.sum()
            paid = np.minimum(paid, self.dep); start *= paid.sum() / start.sum()
            self.l_equity = start; self.dep -= paid; self.l_dep += start
        self.advance = np.zeros(B)
        D, L = self.deposits(), self.loans()
        self.reserve = 0.05 * D
        self.equity = p.capital_start * self.rwa()
        self.interbank = np.zeros((B, B))                   # [lender, borrower]
        for i in range(B):
            k = min(p.interbank_links, B - 1)
            others = np.delete(np.arange(B), i)
            pick = g.choice(others, k, replace=False, p=bank_w[others] / bank_w[others].sum())
            self.interbank[i, pick] = p.interbank_size * self.equity[i] / k
        net_ib = self.interbank.sum(1) - self.interbank.sum(0)
        gap = D + self.equity - L - self.reserve - net_ib
        self.bond = np.maximum(gap, 0)
        self.advance = np.maximum(-gap, 0)

        # government and reserve bank
        self.gov_cash = 0.01 * self.gdp0
        self.rb_bond = self.reserve.sum() + self.gov_cash - self.advance.sum()
        # dials that calibrate() tunes to published figures, then leaves alone
        self.hardship_chance = 0.004
        self.hardship = np.zeros(H, bool)
        self.credit_pace = 1.0
        self.normal_slack = p.unemployment                  # job market slack at which wages follow the trend
        inf = own[self.job == -2].sum()
        self.informal_share = inf / (inf + 0.8 * formal)  # hook: firms
        self.self_luck = np.zeros(W)
        self.public = p.public_spending * gdp_m             # the main calibration dial
        self.gdp_smooth = gdp_m
        policy.setup(self)  # hook: policy
        external.setup(self)  # hook: external
        if p.finance: finance.start(self)                   # hook: finance
        growth.setup(self)  # hook: growth
        kin.setup(self)  # hook: kin
        self.audit()

    # ------------------------------------------------------------- accounting
    def by_h(self, x): return np.bincount(self.h_bank, x, self.B)
    def by_f(self, x): return np.bincount(self.f_bank, x, self.B)
    def by_l(self, x): return np.bincount(self.l_bank, x, self.B)

    def deposits(self):
        return self.by_h(self.dep) + self.by_f(self.f_dep) + (self.by_l(self.l_dep) if self.p.fintech else 0)

    def loans(self):
        return (self.by_h(self.home + self.pers) + self.by_f(self.f_loan)
                + (self.by_l(self.l_loan) if self.p.fintech else 0))

    def rwa(self):  # riskier loans need more capital behind them
        p = self.p                                          # hook: finance (risk weights are levers)
        return self.by_h(p.rw_home * self.home + p.rw_personal * self.pers) + self.by_f(p.rw_firm * self.f_loan) + (self.by_l(p.rw_fintech * self.l_loan) if p.fintech else 0)

    def pay_h(self, x):  # money arriving at (+) or leaving (-) households via another bank
        self.dep += x; self.reserve += self.by_h(x)

    def pay_f(self, x):
        self.f_dep += x; self.reserve += self.by_f(x)

    def bad_loans(self):
        n = self.p.miss_npa
        return self.home * (self.home_miss >= n), self.pers * (self.pers_miss >= n)

    def capital_ratio(self):
        h, q = self.bad_loans()
        lgd = finance.home_lgd(self) if self.p.finance else self.p.lgd_home      # hook: finance
        expected_loss = self.by_h(lgd * h + self.p.lgd_personal * q)
        return (self.equity - expected_loss) / self.rwa()

    def audit(self, tol=1e-9):
        """Raise if a single balance sheet does not balance. Returns the largest error."""
        ib = self.interbank.sum(1) - self.interbank.sum(0)
        banks = (self.reserve + self.loans() + self.bond + ib
                 - self.deposits() - self.advance - self.equity)
        rb = self.rb_bond + self.advance.sum() - self.reserve.sum() - self.gov_cash
        banks = banks + self.nfa; rb += self.rb_fx  # hook: external
        err = max(np.abs(banks).max(), abs(rb)) / self.gdp0
        if self.p.fintech:
            lent = np.bincount(self.h_lender, self.fin, self.N)
            err = max(err, np.abs(lent + self.l_dep - self.l_loan - self.l_equity).max() / self.gdp0)
        if self.chain: err = max(err, self.chain.audit(self))  # hook: firms
        if err > tol:
            raise AssertionError(f"month {self.t}: money does not add up, error {err:.2e} of GDP")
        if self.dep.min() < -1e-3 or self.f_dep.min() < -1e-3:
            raise AssertionError(f"month {self.t}: negative account")
        return err

    def branch(self): return copy.deepcopy(self)

    def calibrate(self, months=180, ageing=0):
        """Run a calm world, nudging four dials until it matches three published figures:
        unemployment, household debt and bad loans. After this the dials never move again.
        People start to age in the last `ageing` months, so the dials fit a workforce that grows."""
        p = self.p
        self.clock = False  # hook: households
        self.pol.calm = True  # hook: policy
        for m in range(months):
            self.clock = m >= months - ageing
            if p.past: past.month(self, months - m)
            r = self.step()
            if m >= months - 24: continue                   # last two years: hands off
            pull = 1 / (1 + m / 60)                         # big nudges first, then smaller ones
            gap = np.clip(self.slack - self.normal_slack, -0.05, 0.05)
            if m > 60: self.normal_slack += 0.03 * pull * np.clip(p.unemployment - r["unemployment"], -0.03, 0.03)
            self.public *= 1 + 0.12 * pull * gap
            if self.clock: self.public *= 1 + 0.4 * np.clip(r["unemployment"] - p.unemployment, -0.03, 0.03)  # a growing workforce needs growing demand
            if not p.indebted: self.credit_pace += 0.03 * pull * ((p.debt_to_gdp / r["household_debt"]) ** 2 - self.credit_pace)
            if p.late_cure: growth.tune_late(self, r, pull)  # hook: growth
            else: self.hardship_chance *= 1 + 0.05 * pull * np.clip(1 - r["bad_loans"] / p.bad_loans, -1, 1)
            self.hardship_chance = min(self.hardship_chance, 0.05)
            if p.finance: finance.tune(self, pull)          # hook: finance
            growth.tune(self, r, pull)  # hook: growth
        self.clock = True  # hook: households
        self.pol.calm = False  # hook: policy
        return self

    # -------------------------------------------------------------- one month
    def step(self, repo=None, channels=ALL):
        """`channels` lists the routes a rate change may take. Leave one out to see what it adds."""
        p, H, F, B, W = self.p, self.H, self.F, self.B, self.W
        # Same seed + same month = same luck, so two worlds differ only by the shock.
        luck = np.random.default_rng([p.seed, self.t])
        u_quit, u_order, u_slot = luck.random(W), luck.random(W), luck.random(F)
        u_price, u_home, u_pers = luck.random(F), luck.random(H), luck.random(H)
        z_home, z_pers = luck.uniform(0.5, 1.5, H), luck.uniform(0.5, 1.5, H)
        sd = p.self_risk * (1 - 0.9 ** 2) ** 0.5            # good and bad spells last for months
        self.self_luck = 0.9 * self.self_luck + luck.normal(0, sd, W)
        z_self = np.exp(self.self_luck - p.self_risk ** 2 / 2)
        u_in, u_out = luck.random(H), luck.random(H)        # illness, a failed crop, a bad debt
        self.hardship = np.where(self.hardship, u_out > 1 / p.hardship_months, u_in < self.hardship_chance)
        trend = growth.begin(self)  # hook: growth
        if p.finance: finance.begin(self)                   # hook: finance

        # 1-2. repo rate, then floating loans follow after the delay
        repo = policy.set_repo(self, repo)  # hook: policy
        repo = self.repo_path[-1] if repo is None else repo
        self.repo_path.append(repo)
        late = self.repo_path[max(len(self.repo_path) - 1 - p.rate_lag, 0)]
        old = p.repo
        old_rate = self.home_rate  # hook: households
        if "emi" in channels:
            if p.personal_floating:                         # a floating loan keeps the margin it was made with
                move = late - self.repo_path[max(len(self.repo_path) - 2 - p.rate_lag, 0)]
                self.home_rate = self.home_rate + move * (self.floating & (self.t - self.home_made > p.rate_lag))
                self.pers_rate = self.pers_rate + move * (self.pers_floating & (self.t - self.pers_made > p.rate_lag))
            else: self.home_rate = np.where(self.floating, late + p.home_margin, self.home_rate)
        firm_rate = (growth.firm_base(p, late) if "firms" in channels else old) + p.firm_margin
        lend_repo = repo if "credit" in channels else old
        if p.pass_through != 1: lend_repo = old + p.pass_through * (lend_repo - old)  # hook: validation
        money_repo = repo if "money" in channels else old
        call, scale = policy.call_gap(self), policy.credit_scale(self)  # hook: policy
        firm_rate += call; lend_repo += call; money_repo += call  # hook: policy

        policy.end_public_jobs(self)  # hook: policy, before households
        households.start_month(self, old_rate)  # hook: households
        external.begin(self, repo)  # hook: external
        firm_rate = firm_rate + self.x.risk  # hook: external

        # 3. firms plan output, fire, hire, produce
        self.job[(self.job >= 0) & (u_quit < p.separation)] = -1
        ratio = self.capital_ratio()
        can_lend = ratio > p.capital_min
        supply = finance.loan_supply(self, ratio) if p.finance else can_lend     # hook: finance
        want = np.maximum(self.sales + (p.stock_months * self.sales - self.stock) / 6, 0)
        limit = 6 * self.sales * self.price
        if self.chain: want, limit = self.chain.plan(self, want), self.chain.credit_limit(self)  # hook: firms
        credit = np.maximum(limit - self.f_loan, 0) * supply[self.f_bank]
        want = np.minimum(want, 0.98 * (self.f_dep + credit) / self.wage_index)
        have = np.bincount(self.job[self.job >= 0], self.skill[self.job >= 0], F)
        goal = np.where(want < have, have + (want - have) / 3, want)
        emp = np.flatnonzero(self.job >= 0)
        emp = emp[np.lexsort((u_order[emp], self.job[emp]))]
        run = np.cumsum(self.skill[emp])
        first = np.searchsorted(self.job[emp], np.arange(F))
        before = np.r_[0, run][first]
        self.job[emp[run - before[self.job[emp]] > goal[self.job[emp]] + 1e-6]] = -1
        have = np.bincount(self.job[self.job >= 0], self.skill[self.job >= 0], F)
        slots = np.floor(np.maximum(goal - have, 0) / self.skill.mean() + u_slot).astype(int)
        seekers = np.flatnonzero(self.job == -1)
        if p.people and p.first_job != 1:                   # a graduate's first job takes longer to find
            seekers = seekers[np.argsort(-np.log(np.maximum(u_order[seekers], 1e-12)) / p.first_job ** (self.fresh[seekers] / 2), kind="stable")]
        else: seekers = seekers[np.argsort(u_order[seekers])]
        opening = np.repeat(np.arange(F), slots)
        opening = opening[np.argsort((opening * 0.6180339 + np.arange(len(opening)) * 0.7548777) % 1)]
        n = min(len(seekers), len(opening))
        self.job[seekers[:n]] = opening[:n]
        if p.people: self.fresh[self.job >= 0] = 0
        policy.public_jobs(self)  # hook: policy
        on = self.job >= 0
        made = np.bincount(self.job[on], self.skill[on], F)
        self.stock += self.chain.produce(self, made) if self.chain else made  # hook: firms
        policy.infrastructure(self, self.chain.units if self.chain else made)  # hook: policy
        unemployed = (self.job == -1).mean()
        # job market slack: goes negative when firms cannot fill their openings
        have = made
        self.slack = unemployed - np.maximum(goal - have, 0).sum() / self.skill.sum()
        if p.people: unemployed, self.slack = households.jobless(self, goal, have)  # hook: households
        self.slack += policy.still_looking(self)  # hook: policy

        planned = made
        made = external.lost_work(self, on, made)  # hook: external
        if self.chain and made is not planned: self.chain.lose_work(self, planned - made)  # hook: firms
        # 4. wages (borrowing if short of cash), income tax, transfers
        bill = made * self.wage_index
        if p.min_wage > 0: extra_pay, extra_bill = households.firm_topup(self, made); bill = bill + extra_bill  # hook: households
        loan = np.maximum(bill * 1.01 - self.f_dep, 0) * (bill > 0)
        self.f_loan += loan; self.f_dep += loan
        self.pay_f(-bill)
        pay = np.bincount(self.w_house[on], self.skill[on] * self.wage_index, H)
        if p.min_wage > 0: pay = pay + extra_pay  # hook: households
        pay = external.lost_pay(self, on, pay)  # hook: external
        tax = p.income_tax * pay
        tax = policy.income_tax(self, tax, pay, on)  # hook: policy
        self.pay_h(pay - tax); self.gov_cash += tax.sum()
        poor = self.income <= np.quantile(self.income, 0.2)
        gift = p.transfer * trend * poor
        gift = policy.welfare(self, gift, trend, poor)  # hook: policy
        self.pay_h(gift); self.gov_cash -= gift.sum()
        interest = self.dep * (p.deposit_share * money_repo + p.deposit_extra) / 12
        self.dep += interest; self.equity -= self.by_h(interest)
        income = pay - tax + gift + interest + self._last_other
        self._last_other = 0

        # 5a. EMIs come first, after basic needs
        level = self.price @ self.weight / (1 + p.markup)
        plain = p.basic_needs * self.size * (self.chain.needs_level(self) if self.chain else level)  # hook: firms
        plain = plain * self.x.need  # hook: external
        needs = plain + self.hardship * p.hardship_cost * self.income
        paid_emi = np.zeros(H); missed = np.zeros(H, bool); owed = np.zeros(H)
        for kind, lgd, term in (("home", finance.home_lgd(self, True) if p.finance else p.lgd_home, p.home_term), ("pers", p.lgd_personal, p.personal_term)):
            bal, left = getattr(self, kind), getattr(self, kind + "_n")
            rate, miss = getattr(self, kind + "_rate"), getattr(self, kind + "_miss")
            due = np.where(bal > 0, emi(bal, rate, left), 0)
            ok = (bal > 0) & (self.dep - needs >= due)
            if p.late_cure: ok &= ~growth.late(self, kind, bal, due, miss)  # hook: growth
            cost = bal * rate / 12
            if p.emi_holiday > 0: due, ok = households.holiday(self, due, ok, bal, left, miss)  # hook: households
            late_now = (bal > 0) & ~ok
            grow = late_now & (miss < p.miss_npa)           # unpaid interest is added to the loan
            self.dep -= due * ok
            self.equity += self.by_h(cost * (ok | grow))
            bal = bal + np.where(ok, cost - due, 0) + cost * grow
            left = left - ok
            bal[(left <= 0) & ok] = 0
            miss = np.where(ok, 0, miss + late_now)
            gone = miss >= p.miss_writeoff                  # bank books the loss, rest is restructured
            loss = bal * lgd * gone
            bal = bal - loss
            self.equity -= self.by_h(loss)
            miss[gone] = 0; left[gone] = term; self.barred[gone] = 36
            setattr(self, kind, bal); setattr(self, kind + "_n", left); setattr(self, kind + "_miss", miss)
            paid_emi += due * ok; missed |= late_now; owed += due
        if p.finance: finance.foreclose(self)               # hook: finance
        self.last_missed, self.last_due = missed.copy(), owed      # bank loans, for the household view on the website
        fin = self._collect_fintech(needs) if p.fintech else None
        if p.fintech:
            paid_emi += fin["paid"]; missed |= fin["missed"]
            self._update_scores(missed, paid_emi > 0)
        self.barred = np.maximum(self.barred - 1, 0)

        # 5b. new loans, sized so the EMI fits the income at today's rate
        room = p.emi_limit * self.income - paid_emi
        fit = (self.barred == 0) & ~missed & can_lend[self.h_bank] & (self.income > 2 * plain)
        def lend(u, z, bal, chance, mult, rate, term, room):
            cap = room / emi(1.0, rate, term)
            size = np.minimum(mult * self.income * z * emi(1.0, self.p.repo + (rate - lend_repo), term)
                              / emi(1.0, rate, term), cap)
            if p.finance: size = size * supply[self.h_bank]   # hook: finance
            return np.where(fit & (bal == 0) & (u < chance) & (room > 0), size, 0)
        r_home, r_pers = lend_repo + p.home_margin, lend_repo + p.personal_margin
        new_home = lend(u_home, z_home, self.home, self.chance_home, self.home_mult, r_home, p.home_term, room)
        if p.finance:                                       # hook: finance
            wish = lend(0.0, 1.0, self.home, 1.0, self.home_mult, r_home, p.home_term, room)
            new_home = finance.home_loans(self, new_home, wish, room / emi(1.0, r_home, p.home_term), self.chance_home * scale)
        new_pers = lend(u_pers, z_pers, self.pers, self.chance_pers, self.pers_mult, r_pers, p.personal_term,
                        room - emi(new_home, r_home, p.home_term))
        step = 0.0
        if p.loan_count > 1:                                # hook: kin: many small loans, not one large one
            left = room - emi(new_home, r_home, p.home_term)
            one = np.minimum(self.pers_mult * self.income * z_pers * emi(1.0, p.repo + (r_pers - lend_repo), p.personal_term) / emi(1.0, r_pers, p.personal_term) / p.loan_count,
                             left / emi(1.0, r_pers, p.personal_term))
            if p.finance: one = one * supply[self.h_bank]
            step = kin.next_loans(self, fit, left, one * scale, r_pers)
            new_pers = new_pers / p.loan_count; self.more_loans[new_pers > 0] = p.loan_count - 1
        new_home, new_pers = new_home * scale, new_pers * scale  # hook: policy
        for new, kind, rate, term in ((new_home, "home", r_home, p.home_term), (new_pers, "pers", r_pers, p.personal_term)):
            getattr(self, kind)[:] += new
            getattr(self, kind + "_n")[new > 0] = term
            getattr(self, kind + "_rate")[new > 0] = rate
            getattr(self, kind + "_made")[new > 0] = self.t
        self.dep += new_home + new_pers
        if p.loan_count > 1: new_pers = new_pers + step; self.dep += step
        lent = new_home + new_pers
        if p.finance: new_home = finance.buy_homes(self, new_home)               # hook: finance
        new_fin = self._lend_fintech(luck, fit | (self.income > 1.2 * plain) & (self.barred == 0) & ~missed,
                                     room - emi(new_pers, r_pers, p.personal_term), lend_repo, income, paid_emi,
                                     firm_rate) if p.fintech else 0

        # 5c. spending: habit, part of any surprise income, and savings above the target
        target = np.where(paid_emi > 0, p.borrower_buffer, 1) * self.buffer * self.income * (1 + p.caution * (1 - self.confidence))
        target = target * self.thrift  # hook: growth
        gave, got = kin.share(self)  # hook: kin
        if p.save_target != 1 or p.rate_saving: target = households.savings_target(self, target, money_repo)  # hook: households
        put_away, build = growth.set_aside(self, needs, new_home)  # hook: growth
        tools = p.loan_tools * new_pers if p.loan_tools else 0.0  # hook: growth: loans for a farm or a small business
        usual = self.income + self.mpc * (income - self.income) - paid_emi - put_away - build
        if p.kin_givers: usual = usual + got - gave * (1 - np.clip((put_away + build) / np.maximum(self.income, 1), 0, 1))  # hook: kin: givers also save a little less
        spend = usual + (self.dep - new_home - new_pers - new_fin - target) / 24 + new_pers - tools + new_fin
        build = build + tools
        if p.finance: spend = finance.extra_spending(self, spend)    # hook: finance
        cash = self.dep - new_home - build
        spend = np.clip(spend, np.minimum(needs, cash), cash)
        spend = external.contact(self, spend, np.minimum(needs, cash))  # hook: external

        # 6. firms sell; self-employed take a share; homes, public and bank spending go to firms
        informal = spend * self.informal_share
        informal = external.food_bill(self, spend, informal, level)  # hook: external
        basket = (spend - informal) / p.shops
        cart = self.chain.cart(self, spend - informal) if self.chain else np.repeat(basket, p.shops).reshape(H, -1)  # hook: firms
        order = np.bincount(self.shop.ravel(), cart.ravel(), F)
        cost_b = p.bank_cost / 12 * self.loans()
        if p.finance: cost_b = cost_b + self.fee_costs      # hook: finance
        cost_l = p.fintech_cost / 12 * np.bincount(self.h_lender, self.fin, self.N) if p.fintech else np.zeros(1)
        if p.fintech: cost_l = np.minimum(cost_l, self.l_dep)
        lean = 1 + p.stabiliser * np.clip(self.slack - self.normal_slack, -0.1, 0.1)
        public = self.public * trend * lean                 # government leans against booms and slumps
        public = policy.public_spending(self, public)  # hook: policy
        if self.chain: self.chain.pay_invoices(self, can_lend)  # hook: firms
        # firms replace worn machines and move towards the capital they want; dearer loans mean less
        wear = p.wear / 12
        cost_now = firm_rate - p.inflation_trend + p.wear
        cost_ref = old + p.firm_margin - p.inflation_trend + p.wear
        wanted = p.capital_months * self.sales_slow * (cost_now / cost_ref) ** -p.invest_reaction
        if p.crowd_in and self.pol.infra: wanted = wanted * growth.crowd_in(self, wanted, level)  # hook: growth
        if self.chain: wanted = self.chain.wanted(self, wanted)  # hook: firms
        if p.finance: wanted = wanted * finance.invest_boost(self)               # hook: finance
        buy = np.maximum((wear + p.growth / 12) * self.capital + (wanted - self.capital) / p.invest_months, 0) * level * (1 + p.markup)
        borrow = p.invest_loan_share * buy * supply[self.f_bank]
        borrow = borrow * scale  # hook: policy
        own = np.minimum(buy * (1 - p.invest_loan_share), 0.5 * self.f_dep)
        if p.state_partners and self.pol.works: borrow = borrow + growth.state_companies(self)  # hook: growth
        invest = borrow + own
        self.f_loan += borrow; self.f_dep += borrow
        public, state = growth.public_building(self, trend, public)  # hook: growth
        own_work = p.build_informal * build  # hook: growth: part of home building is done by the self-employed
        bought = (build - own_work).sum() + state  # hook: growth
        block = new_home.sum() + public + cost_b.sum() + invest.sum() + cost_l.sum() + bought
        abroad = external.orders(self, block)  # hook: external
        others = (block + abroad) * self.weight
        if self.chain: others = abroad * self.weight + self.chain.other_orders(self, new_home.sum(), public, cost_b.sum() + cost_l.sum(), invest.sum() + bought)  # hook: firms
        orders = (order + others) / self.price
        orders = external.aim(self, orders)  # hook: external
        fill = np.minimum(1, self.stock / np.maximum(orders, 1e-9))
        units = orders * fill
        if self.chain: fill, units, orders = self.chain.clear(self, orders)  # hook: firms
        self.stock -= units
        got = (cart * fill[self.shop]).sum(1)
        served = self.weight @ fill                         # share of block orders delivered
        s_home = s_public = s_bank = s_invest = served
        if self.chain: s_home, s_public, s_bank, s_invest = self.chain.served(fill)  # hook: firms
        built = (build - own_work) * s_invest  # hook: growth
        self.pay_h(-(got + informal + new_home * s_home + own_work + built))
        self.gov_cash -= public * s_public + state * s_invest
        growth.add_homes(self, own_work + built)  # hook: growth
        self.equity -= cost_b * s_bank; self.reserve -= cost_b * s_bank
        if p.fintech: self._pay_l(-cost_l * s_bank); self.l_equity -= cost_l * s_bank
        self.pay_f(-invest * s_invest)
        self.capital += invest * s_invest / (level * (1 + p.markup)) - (wear + p.growth / 12) * self.capital
        revenue = units * self.price
        vat = p.sales_tax * order * fill
        if p.product_tax: vat = vat + p.product_tax * ((order + others - (self.chain.input_orders if self.chain else 0)) * fill)  # hook: growth
        if self.chain: vat = self.chain.spread_tax(self, vat.sum(), units)  # hook: firms
        on_credit = self.chain.deliver(self) if self.chain else 0  # hook: firms
        self.pay_f(revenue - vat - on_credit); self.gov_cash += vat.sum()
        external.payments(self, served, fill)  # hook: external
        share = self.informal_weight * z_self
        share = external.farm_luck(self, share)  # hook: external
        pot = informal.sum() * self.x.keep + own_work.sum()  # hook: external, growth
        earned = np.bincount(self.w_house, share / share.sum() * pot, H)
        self.pay_h(earned)
        self.spent = got + informal
        self._last_other = earned.copy()
        policy.gst_by_item(self, spend, plain, got)  # hook: policy
        if p.finance: finance.payment_costs(self, got + informal, revenue * (1 - self.chain.sold / max(revenue.sum(), 1)) if self.chain else revenue)       # hook: finance
        self.sales += (self.chain.follow(self) if self.chain else 0.2) * (orders - self.sales)  # hook: firms
        self.sales_slow += (orders - self.sales_slow) / 36  # firms invest for the long run

        # 6b. firms: interest, repayment, profit tax, dividends
        f_int = self.f_loan * firm_rate / 12
        if self.chain: f_int = f_int * self.chain.alive  # hook: firms
        ok = self.f_dep >= f_int
        self.f_dep -= f_int * ok; self.equity += self.by_f(f_int * ok)
        self.f_miss = np.where(ok, 0, self.f_miss + 1)
        gone = self.f_miss >= p.miss_npa
        if self.chain: gone[:] = False  # hook: firms: month_end closes firms instead
        loss = self.f_loan * p.lgd_firm * gone
        self.f_loan -= loss; self.equity -= self.by_f(loss); self.f_miss[gone] = 0
        profit = revenue - vat - bill - f_int
        if self.chain: profit = profit - self.chain.cost  # hook: firms
        profit = profit - self.x.firm_cost  # hook: external
        if p.firm_interest:                                 # firms' deposits earn interest too
            earn = self.f_dep * (p.deposit_share * money_repo + p.deposit_extra) / 12
            self.f_dep += earn; self.equity -= self.by_f(earn); profit = profit + earn
        taxed = profit - wear * self.capital * level * (1 + p.markup) if p.tax_wear else profit
        ptax = np.minimum(p.profit_tax * np.maximum(taxed, 0), self.f_dep)
        self.pay_f(-ptax); self.gov_cash += ptax.sum()
        repay = np.minimum(self.f_loan / p.firm_loan_months, 0.5 * self.f_dep)
        self.f_dep -= repay; self.f_loan -= repay
        dividend = np.maximum(self.f_dep - 2 * bill - (self.chain.debts() if self.chain else 0), 0) * 0.3  # hook: firms
        self.pay_f(-dividend)
        if p.foreign_share: self.pay_f(external.foreign_dividends(self, dividend))  # hook: external
        top_up = np.maximum(3 * bill - self.f_loan, 0) / p.firm_loan_months * supply[self.f_bank]
        self.f_loan += top_up; self.f_dep += top_up         # keeps working-capital debt in line
        change = u_price < (self.chain.reprice(self) if self.chain else p.reprice)  # hook: firms
        gap = np.clip(self.stock / np.maximum(p.stock_months * self.sales, 1), 0.5, 1.5) - 1
        ask = self.chain.asking(self, gap) if self.chain else self.wage_index * (1 + p.markup + p.markup_shift) * (1 - p.price_reaction * gap)  # hook: firms
        self.price[change] = ask[change]
        if p.min_wage > 0: self.price[change] *= once(self, self.hh_dearer[change], change)  # hook: households
        self.price[change] *= once(self, external.cost(self, change), change)  # hook: external
        self.price[change] *= once(self, policy.price_factor(self), change)  # hook: policy, last
        if self.chain: self.chain.month_end(self, ok)  # hook: firms, after every price change
        tight = np.clip(self.normal_slack - self.slack, -0.1, 0.1)
        self.wage_index *= 1 + (p.inflation_trend + p.growth + p.wage_slope * tight) / 12

        # 7. banks: other income, owners, reserves, failures
        external.settle(self, money_repo)  # hook: external
        bond_rate = money_repo + p.bond_margin
        bond_rate = policy.bond_rate(self, bond_rate)  # hook: policy
        coupon = self.bond * bond_rate / 12
        self.reserve += coupon; self.equity += coupon; self.gov_cash -= coupon.sum()
        need = p.crr * self.deposits()
        extra = np.maximum(self.reserve - need, 0) * (money_repo - p.sdf_gap) / 12
        charge = self.advance * (money_repo + p.msf_gap) / 12
        net = extra - charge                                # reserve bank passes its profit to government
        self.reserve += net; self.equity += net; self.gov_cash -= net.sum()
        if p.finance and p.bank_tax:
            btax = p.bank_tax * np.maximum(self.equity - self.bank_worth, 0)
            self.equity -= btax; self.reserve -= btax; self.gov_cash += btax.sum()
        else: btax = np.zeros(1)
        surplus = np.maximum(self.equity - p.capital_start * self.rwa(), 0) / 2
        if p.finance: surplus = finance.bank_payout(self)   # hook: finance
        self.equity -= surplus; self.reserve -= surplus
        out = dividend.sum() * (1 - p.foreign_share) + surplus.sum() + (self._close_fintech_month(firm_rate) if p.fintech else 0)
        div = self.owner * out
        self.pay_h(div); self._last_other = self._last_other + div
        policy.month_end(self, div, bond_rate)  # hook: policy
        # government borrows to refill its account
        issue = 0.01 * 12 * self.gdp_smooth - self.gov_cash
        part = self.deposits() / self.deposits().sum()
        if issue < 0: part = self.bond / max(self.bond.sum(), 1); issue = -min(-issue, self.bond.sum())
        self.bond += issue * part; self.reserve -= issue * part; self.gov_cash += issue
        fails = self._bank_failures()
        policy.trade_bonds(self)  # hook: policy
        if p.finance: finance.funding(self, money_repo)     # hook: finance
        short = p.crr * self.deposits() - self.reserve      # borrow from, or repay, the reserve bank
        move = np.where(short > 0, short, -np.minimum(-short, self.advance))
        self.advance += move; self.reserve += move

        # 8. confidence spreads through friends
        jobless = np.bincount(self.w_house, self.job == -1, H) > 0
        own = 1.0 - (missed | jobless)
        near = self.confidence[self.friends].mean(1)
        self.confidence = 0.7 * self.confidence + 0.3 * ((1 - p.social_weight) * own + p.social_weight * near)

        # 9. update averages, audit, record
        self.income += (income - self.income) / 6
        self.income = np.maximum(self.income, 1.0)
        gdp = revenue.sum() + informal.sum() + own_work.sum()
        if self.chain: gdp -= self.chain.sold  # hook: firms
        gdp = gdp + self.x.gdp_fix  # hook: external
        self.gdp_smooth += (gdp - self.gdp_smooth) / 12
        if p.growth: self.gdp_smooth *= 1 + (p.growth + p.inflation_trend) / 12  # hook: growth: keeps up with the trend
        if p.finance: finance.close_month(self, out, money_repo)                 # hook: finance
        err = self.audit()
        bad_h, bad_p = self.bad_loans()
        fin_debt = self.fin if p.fintech else 0
        has = (self.home + self.pers + fin_debt) > 0
        ratio = self.capital_ratio()
        level = level / self.tech  # hook: growth: rupees per real unit
        row = dict(
            month=self.t, repo=repo, unemployment=unemployed, price=float(self.price @ self.weight) / self.tech,
            gdp=gdp, output=self.tech * (self.chain.real() if self.chain else made.sum()) + (informal.sum() + own_work.sum()) / level, spending=(got + informal).sum() / level,
            household_debt=(self.home + self.pers + fin_debt).sum() / (12 * self.gdp_smooth),
            missed=missed.sum() / has.sum(), missed_households=int(missed.sum()), borrowers=int(has.sum()),
            bad_loans=(bad_h.sum() + bad_p.sum()) / (self.home + self.pers).sum(),
            emi_share=paid_emi.sum() / income.sum(), capital=(ratio * self.rwa()).sum() / self.rwa().sum(),
            weakest_bank=ratio.min(), failures=fails, gov_debt=(self.bond.sum() + self.rb_bond) / (12 * self.gdp_smooth),
            advances=self.advance.sum() / (12 * self.gdp_smooth), new_loans=lent.sum() / level,
            investment=(invest * s_invest).sum() / level, firm_debt=self.f_loan.sum() / (12 * self.gdp_smooth),
            firm_missed=float((self.f_miss > 0).mean()), public=public * s_public / gdp, confidence=self.confidence.mean(), audit_error=err)
        if self.chain: row.update(self.chain.row(self))  # hook: firms
        self._made_share = self.tech * made.sum() / row["output"]  # hook: policy
        policy.close(self, row, tax.sum(), vat.sum(), ptax.sum() + btax.sum(), gift.sum(), public * s_public + state * s_invest,
                     coupon.sum(), net.sum(), (order * fill).sum(), revenue.sum() - (self.chain.sold if self.chain else 0))  # hook: policy
        if p.fintech:
            row.update(fin_loans=self.fin.sum() / (12 * self.gdp_smooth), fin_new=new_fin.sum() / level,
                       fin_bad=(self.fin * (self.fin_miss >= p.miss_npa)).sum() / max(self.fin.sum(), 1),
                       fin_loss=fin["loss"] / level, fin_equity=self.l_equity.sum() / (12 * self.gdp_smooth),
                       fin_applied=self._applied, fin_approved=self._approved, score=self.score.mean(),
                       fin_failures=self._l_failures)
        row.update(external.row(self, row))  # hook: external
        if p.finance: row.update(finance.row(self))         # hook: finance
        n_missed = np.bincount(self.group, missed, 10); n_has = np.bincount(self.group, has, 10)
        for i in range(10):
            row[f"missed_g{i + 1}"] = n_missed[i]; row[f"borrowers_g{i + 1}"] = n_has[i]
        if p.people: households.record(self, row, income, got + informal, missed, has, informal.sum() + own_work.sum(), level)  # hook: households
        growth.record(self, row, dict(eat=(got + informal).sum(), built=(own_work + built).sum(), homes=(new_home * s_home).sum(), firms=(invest * s_invest).sum(), state=state * s_invest, gdp=gdp, bill=bill.sum(), earned=earned.sum(), product_tax=vat.sum(), dividends=out, profit_tax=ptax.sum(), kept=(profit - ptax - dividend).sum() * (1 - p.foreign_control)))  # hook: growth
        self.history.append(row)
        self.t += 1
        return row

    def _bank_failures(self):
        """A bank with no capital left fails; its lenders lose money, which may sink them too."""
        failed = np.zeros(self.B, bool)
        while True:
            new = (self.equity <= 0) & ~failed
            if not new.any(): break
            failed |= new
            for b in np.flatnonzero(new):
                lost = self.p.interbank_lgd * self.interbank[:, b]
                self.interbank[:, b] -= lost
                self.equity -= lost; self.equity[b] += lost.sum()
        # the government rescues failed banks with new bonds so depositors are safe
        rescue = np.where(failed, np.maximum(self.p.capital_min * self.rwa() - self.equity, 0), 0)
        if self.p.finance: rescue = finance.bail_in(self, rescue)                # hook: finance
        self.bond += rescue; self.equity += rescue
        return int(failed.sum())

    # ------------------------------------------------------- fintech lenders
    def _pay_l(self, x): self.l_dep += x; self.reserve += self.by_l(x)

    def _collect_fintech(self, needs):
        """Fintech EMIs come after bank EMIs. Six missed in a row and the loan is written off."""
        p = self.p
        due = np.where(self.fin > 0, emi(self.fin, self.fin_rate, self.fin_n), 0)
        ok = (self.fin > 0) & (self.dep - needs >= due)
        if p.late_cure: ok &= ~growth.late(self, "fin", self.fin, due, self.fin_miss)  # hook: growth
        late = (self.fin > 0) & ~ok
        interest = self.fin * self.fin_rate / 12
        self.pay_h(-due * ok)
        self._pay_l(np.bincount(self.h_lender, due * ok, self.N))
        self.l_equity += np.bincount(self.h_lender, interest * ok, self.N)
        self.fin += (interest - due) * ok
        self.fin_n -= ok
        self.fin[(self.fin_n <= 0) & ok] = 0
        # rounding dust from the last payment stays out of the lender's books
        self.fin_miss = np.where(ok, 0, self.fin_miss + late)
        if self.p.log_applications:
            hit = (self.fin_miss == p.miss_npa) & (self.fin_record >= 0)
            self.bad_records.extend(self.fin_record[hit].tolist())
        gone = self.fin_miss >= p.fintech_writeoff
        loss = self.fin * gone
        self.l_equity -= np.bincount(self.h_lender, loss, self.N)
        self.fin[gone] = 0; self.fin_miss[gone] = 0; self.fin_n[gone] = 0; self.barred[gone] = 36
        self.score[gone] -= 120
        return dict(paid=due * ok, missed=late, loss=loss.sum())

    def _update_scores(self, missed, paying):
        """Credit bureau: a missed EMI costs far more than an EMI paid on time earns."""
        self.score += np.where(missed, -35, np.where(paying, 3, 0.5))
        self.score = np.clip(self.score, 300, 900)
        self.last_miss = np.where(missed, 0, np.minimum(self.last_miss + 1, 60))

    FEATURES = ("score", "months since missed EMI", "EMI share of income", "months of savings", "log income per person",
                "household is short of work", "share of self-employed workers", "this month's income / usual income")

    def features(self, income, paid_emi):
        workers = np.bincount(self.w_house, minlength=self.H)
        return np.column_stack([
            self.score, self.last_miss, np.minimum(paid_emi / self.income, 2), np.minimum(self.dep / self.income, 24),
            np.log(self.income / self.wage_index / self.size),
            np.bincount(self.w_house, self.job == -1, self.H) / workers,
            np.bincount(self.w_house, self.job == -2, self.H) / workers, np.clip(income / self.income, 0, 3)])

    def _lend_fintech(self, luck, able, room, repo, income, paid_emi, bank_rate):
        p = self.p
        u, z = luck.random(self.H), luck.uniform(0.5, 1.5, self.H)
        short = self.dep < 0.5 * self.buffer * self.income          # low on savings: more likely to apply
        apply = able & (self.fin == 0) & (u < p.fintech_demand * np.where(short, 2, 0.5)) & (room > 0)
        idx = np.flatnonzero(apply)
        x = self.features(income, paid_emi)[idx]
        if p.credit_model is None: yes = x[:, 0] >= p.score_cutoff
        else:
            m = p.credit_model
            risk = 1 / (1 + np.exp(-(m["bias"] + (x - m["mean"]) / m["scale"] @ np.array(m["weights"]))))
            yes = risk <= p.risk_cutoff
        if p.finance: yes = finance.fintech_rule(self, x, idx, yes, repo, bank_rate)        # hook: finance
        open_ = self.l_equity > 0.02 * np.maximum(self.l_loan, 1)
        yes &= open_[self.h_lender[idx]]
        self._applied, self._approved = len(idx), int(yes.sum())
        win = idx[yes]
        rate = max(min(repo + p.fintech_margin, p.fintech_rate_cap), 0.001)       # hook: finance (rate cap)
        new = np.zeros(self.H)
        new[win] = np.minimum(p.fintech_size * self.income[win] * z[win], room[win] / emi(1.0, rate, p.fintech_term))
        need = np.bincount(self.h_lender, new, self.N)
        borrow = np.maximum(need - 0.8 * self.l_dep, 0)             # lenders draw on their bank line
        self.l_loan += borrow; self.l_dep += borrow
        self._pay_l(-need); self.pay_h(new)
        self.fin += new; self.fin_n[win] = p.fintech_term; self.fin_rate[win] = rate; self.fin_miss[win] = 0
        if p.log_applications:
            ids = np.arange(self.records, self.records + len(win)); self.records += len(win)
            self.fin_record[win] = ids
            self.applications.append((self.t, ids, x[yes]))
        return new

    def _close_fintech_month(self, bank_rate):
        """Interest to banks, repay the bank line, pay owners, and deal with lenders that fail."""
        cost = np.minimum(self.l_loan * bank_rate / 12, self.l_dep)
        self.l_dep -= cost; self.l_equity -= cost; self.equity += self.by_l(cost)
        back = np.minimum(self.l_loan, np.maximum(self.l_dep, 0) * 0.7)
        self.l_dep -= back; self.l_loan -= back
        book = self.l_dep + np.bincount(self.h_lender, self.fin, self.N)
        extra = np.minimum(np.maximum(self.l_equity - self.p.fintech_capital * book, 0) * 0.3, 0.8 * self.l_dep)
        self._pay_l(-extra); self.l_equity -= extra
        broke = self.l_equity < 0                                   # banks lose what the lender cannot cover
        hole = np.where(broke, np.minimum(-self.l_equity, self.l_loan), 0)
        self.l_loan -= hole; self.l_equity += hole; self.equity -= self.by_l(hole)
        self._l_failures = int(broke.sum())
        return extra.sum()

    _last_other = 0

    @property
    def chance_home(self): return self._chance("home") * getattr(self, "home_pace", 1.0)     # hook: finance
    @property
    def chance_pers(self): return self._chance("pers")

    def _chance(self, kind):
        """Monthly chance of a new loan that replaces the loans being repaid."""
        if not hasattr(self, "_ch"):
            p, able = self.p, self.income > 2 * self.p.basic_needs * self.size
            self._ch = {k: h / t / max(able.mean() - h, 0.05) for k, h, t in
                        (("home", p.home_holders, p.home_term), ("pers", p.personal_holders, p.personal_term))}
        return self._ch[kind] * self.credit_pace
