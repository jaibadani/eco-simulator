"""People and households: ages, education, sectors, migration, saving, minimum wage and EMI options.

The world calls the functions here through lines marked `# hook: households`.
`people=True` turns on the population (ages, births, deaths, working life, training, migration).
The other levers work with or without it. At default settings nothing here changes the world.

Worker states in `world.job`: firm number, -1 looking for work, -2 self-employed, -3 not in the labour force.
"""
import numpy as np

SECTORS = ("farming", "manufacturing", "construction", "trade", "services")
# PUBLISHED: PLFS 2025 (mospi.gov.in), all workers. Mining and utilities are counted in manufacturing.
ALL_WORKERS = np.array([0.430, 0.131, 0.120, 0.129, 0.190])
SELF = np.array([0.60, 0.08, 0.03, 0.17, 0.12])                 # GUESS: self-employed workers
FIRMS = np.maximum(2 * ALL_WORKERS - SELF, 0) / np.maximum(2 * ALL_WORKERS - SELF, 0).sum()  # half work for firms
EDU = ("basic", "secondary", "graduate")
EDU_SHARE = (0.32, 0.48, 0.20)      # first PUBLISHED (PLFS 2025: 67.8% have secondary or more), split of the rest GUESS
GRADUATE_GAIN = 0.098 * 3           # PUBLISHED: 9.8% a year of college (docs.iza.org/dp15002.pdf), 3 years
CLASSES = ("poor", "lower", "middle", "rich")
CLASS_LINES = (1.5, 3.0, 9.0)       # GUESS: income per person, in multiples of basic needs
ROOM = 10                           # most people one home can hold
CHILD, ADULT, SENIOR = 15 * 12, 18 * 12, 60 * 12


def _tables():
    """Population by age, chance of being in the labour force by age, chance of dying by age (years 0 to 119)."""
    a = np.arange(120)
    pop = np.zeros(120)             # PUBLISHED totals: SRS 2023, 24.2% / 66.1% / 9.7%; shape inside each band GUESS
    pop[:15] = 0.242 / 15
    mid = np.linspace(2.0, 0.75, 45); pop[15:60] = 0.661 * mid / mid.sum()
    old = np.exp(-(a[60:95] - 60) / 10); pop[60:95] = 0.097 * old / old.sum()
    work = np.interp(a, [17, 18, 25, 50, 59, 60, 67, 68], [0, 0.35, 0.72, 0.72, 0.5, 0.25, 0.1, 0])     # GUESS
    die = 0.0003 * np.exp(0.08 * np.maximum(a - 20, 0)); die[0], die[1:5] = 0.025, 0.001  # PUBLISHED: infants 25 per 1,000
    young = (pop[:5] * die[:5]).sum()
    die[5:] *= (0.0064 - young) / (pop[5:] * die[5:]).sum()     # PUBLISHED: 6.4 deaths per 1,000, SRS 2023
    return pop, work, np.minimum(die, 0.6).astype(np.float32) / 12


POP, WORK, DIE = _tables()


def _draw_ages(g, weights, n):
    return (g.choice(120, n, p=weights / weights.sum()) * 12 + g.integers(0, 12, n)).astype(np.int16)


def _experience(age):
    """Pay rises with experience, then flattens. GUESS, a common shape in pay studies."""
    x = np.clip(age / 12 - 18, 0, 45)
    return np.exp(0.04 * x - 0.0007 * x * x)


def _share(n, salt):
    """A fixed number between 0 and 1 for each of n people, so a lever at 30% always picks the same 30%."""
    return ((np.arange(n) + 1) * salt) % 1


# ---------------------------------------------------------------- set-up
def spare_slots(w, workers):
    """Room for people who may join the labour force later."""
    g = np.random.default_rng([w.p.seed, 999, 1])
    w.hh_real = workers
    return workers + ((w.size > workers) & (g.random(w.H) < 0.45))


def build(w):
    p, H, W = w.p, w.H, w.W
    g = np.random.default_rng([p.seed, 998, 1])
    cap = np.bincount(w.w_house, minlength=H)
    col = np.arange(W) - np.repeat(np.cumsum(cap) - cap, cap)
    active = col < w.hh_real[w.w_house]
    # ages: one row per home, one column per person, in months; -1 is an empty place
    c = np.arange(ROOM)[None]
    is_worker = c < w.hh_real[:, None]
    other = (c < w.size[:, None]) & ~is_worker
    k = is_worker.sum() / (is_worker.sum() + other.sum())
    chance = np.minimum(WORK * k / (POP * WORK).sum(), 0.98)
    w.age = np.full((H, ROOM), -1, np.int16)
    w.age[is_worker] = _draw_ages(g, POP * chance, is_worker.sum())
    w.age[other] = _draw_ages(g, POP * (1 - chance), other.sum())
    w.w_col = np.where(active, col, -1).astype(np.int8)
    w.job[~active] = -3
    # skill = talent x experience x what was lost while out of work
    w.talent = w.skill / np.where(active, _experience(_worker_age(w)), 1)
    logs = np.log(w.talent)
    w.hh_mu, w.hh_sd = logs.mean(), logs.std()
    w.scar = np.ones(W, np.float32)
    w.trained = np.zeros(W, bool)
    mix = (logs - w.hh_mu) / w.hh_sd + g.normal(0, 0.8, W)
    w.hh_cuts = np.quantile(mix, np.cumsum(EDU_SHARE)[:2])
    w.edu = np.digitize(mix, w.hh_cuts).astype(np.int8)
    w.fresh = np.zeros(W, np.int8)                              # looking for a first job: 2 with a degree, 1 without
    w.idle = np.zeros(W, np.int16)                              # months out of work
    w.came = np.zeros(W, np.int8)                               # 1 left farming for a job, 2 self-employed for want of a job
    if not hasattr(w, "f_sector"):                              # sectors from the firms module win
        order = g.permutation(w.F)
        w.hh_fsector = np.zeros(w.F, np.int8)
        w.hh_fsector[order] = np.minimum(np.digitize(np.cumsum(w.weight[order]), np.cumsum(FIRMS)), 4)
    w.w_sector = g.choice(5, W, p=SELF / SELF.sum()).astype(np.int8)
    w.clock = False                                             # people start to age after calibration
    w.hh_part = active.sum() / _workforce_pool(w) / p.participation
    w.hh_pull = 0.0
    w.skill[~active] = 0                                        # they earn nothing in the first month's incomes
    w.informal_weight = w.skill * (w.job == -2)


FROM_EIGHT = np.array([0, 1, 1, 1, 2, 3, 4, 4], np.int8)     # the supply chain's 8 sectors, in the 5 used here


def firm_sector(w): return FROM_EIGHT[w.f_sector] if hasattr(w, "f_sector") else w.hh_fsector


def _worker_age(w): return w.age[w.w_house, np.maximum(w.w_col, 0)]


def _workforce_pool(w):
    """People of working age. Those past 60 count half, because fewer of them want to work."""
    top = w.p.retire_age * 12
    n = ((w.age >= CHILD) & (w.age < min(top, SENIOR))).sum()
    return n + 0.5 * ((w.age >= SENIOR) & (w.age < top)).sum()


# ---------------------------------------------------------------- each month
def start_month(w, old_rate):
    """Runs after floating loan rates move and before firms plan."""
    p = w.p
    if p.emi_extend > 0: _lengthen_loans(w, old_rate)
    if p.people:
        g = np.random.default_rng([p.seed, w.t, 1])
        w.births = w.deaths = w.arrivals = 0
        draws = _draws(g, w)
        if w.clock: _live(w, draws)
        _training_and_skill(w, draws)
        _pension(w)
        w.informal_weight = w.skill * (w.job == -2)
    if p.min_wage > 0:                                          # some firms let go of workers who now cost too much
        u = np.random.default_rng([p.seed, w.t, 1, 7]).random(w.W)
        extra = topup(w)
        lost = u < p.min_wage_job_loss * extra / np.maximum(w.skill * w.wage_index, 1)
        w.job[lost & (w.job >= 0)] = -1


def _draws(g, w):
    """All of the month's luck, drawn in a fixed order so that twin worlds stay comparable."""
    H, W = w.H, w.W
    d = dict(train=g.random(W, np.float32))
    if w.clock:
        d.update(die=g.random((H, ROOM), np.float32), birth=g.random(H, np.float32), move=g.random(H, np.float32),
                 enter=g.random(H, np.float32), leave=g.random(W, np.float32), retire=g.random(W, np.float32),
                 farm=g.random(W, np.float32), talent=g.normal(0, 1, W), edu=g.normal(0, 0.8, W),
                 degree=g.random(W, np.float32), start=g.random(W, np.float32), sector=g.random(W, np.float32),
                 years=g.integers(20 * 12, 35 * 12, H))
    return d


def _vacate(w, who):
    w.job[who] = -3; w.w_col[who] = -1; w.idle[who] = 0; w.came[who] = 0; w.trained[who] = False; w.scar[who] = 1; w.fresh[who] = 0


def _start_chance(w):
    """Share of new workers who set up on their own. In a growing world it holds the self-employed near `self_share`."""
    p = w.p
    if not p.growth: return p.self_share
    return min(max(p.self_share + 8 * (p.self_share - (w.job == -2).sum() / max((w.job >= -2).sum(), 1)), 0), 1)


def _start_work(w, slot, col, d, seek=None):
    """People in `slot` begin working life: some set up on their own, the rest look for a job."""
    w.w_col[slot] = col
    n = np.bincount(w.w_house, minlength=w.H)[w.w_house[slot]]
    home = (np.bincount(w.w_house, np.log(w.talent), w.H)[w.w_house[slot]] / n - w.hh_mu) / w.hh_sd
    pull = 0.36 / (0.36 + 0.64 / n)                             # talent partly runs in families, as at the start
    z = pull * home + np.sqrt(1 - 0.36 * pull) * d["talent"][slot]
    edu = np.digitize(z + d["edu"][slot], w.hh_cuts)
    want, base, u = w.p.graduates, EDU_SHARE[2], d["degree"][slot]
    up = (edu < 2) & (u < (want - base) / (1 - base)); down = (edu == 2) & (u < (base - want) / base)
    w.talent[slot] = np.exp(w.hh_mu + w.hh_sd * z + GRADUATE_GAIN * up - GRADUATE_GAIN * down)
    w.edu[slot] = np.where(up, 2, np.where(down, 1, edu))
    own = np.zeros(len(slot), bool) if seek else d["start"][slot] < _start_chance(w) * np.where(w.edu[slot] == 2, w.p.graduate_own, 1)
    w.job[slot] = np.where(own, -2, -1)
    w.fresh[slot] = np.where(own | bool(seek), 0, 1 + (w.edu[slot] == 2))
    w.w_sector[slot] = np.minimum(np.digitize(d["sector"][slot], np.cumsum(SELF / SELF.sum())), 4)
    w.idle[slot] = 0; w.came[slot] = 0; w.trained[slot] = False; w.scar[slot] = 1


def _live(w, d):
    p, H, W, age = w.p, w.H, w.W, w.age
    before = (age >= 0).sum()
    # birthdays and deaths
    here = age >= 0
    age[here] += 1
    dead = here & (d["die"] < DIE[np.clip(age // 12, 0, 119)])
    age[dead] = -1; w.deaths = int(dead.sum())
    linked = w.w_col >= 0
    years = _worker_age(w)
    _vacate(w, linked & (years < 0))
    # retirement: over a year, not all at once; the self-employed stay on 7 years longer (GUESS)
    linked = w.w_col >= 0
    limit = 12 * (p.retire_age + 7 * (w.job == -2))
    _vacate(w, linked & (years >= limit) & (d["retire"] < 1 / 12))
    # births, in homes with young adults
    pop = (age >= 0).sum()
    young = ((age >= 20 * 12) & (age < 40 * 12)).sum(1) * (age < 0).any(1)
    born = np.flatnonzero(d["birth"] < p.birth_rate / 12000 * pop * young / max(young.sum(), 1))
    age[born, (age[born] < 0).argmax(1)] = 0; w.births = len(born)
    # people move in from outside the economy, or leave it
    first = np.full(H, -1); empty = np.flatnonzero(w.w_col < 0)[::-1]; first[w.w_house[empty]] = empty
    flow = p.net_migration / 12000 * pop
    if flow > 0:
        able = (first >= 0) & (age < 0).any(1)
        h = np.flatnonzero(able & (d["move"] < flow / max(able.sum(), 1)))
        col = (age[h] < 0).argmax(1)
        age[h, col] = d["years"][h]
        _start_work(w, first[h], col, d, seek=True); first[h] = -1; w.arrivals = len(h)
    elif flow < 0:
        years = _worker_age(w)
        can = (w.w_col >= 0) & (years >= 20 * 12) & (years < 35 * 12)
        go = np.flatnonzero(can & (d["leave"] < -flow / max(can.sum(), 1)))
        age[w.w_house[go], w.w_col[go]] = -1
        _vacate(w, go); w.arrivals = -len(go)
    _refill_empty_homes(w, d)
    # joining or leaving the labour force, towards the share of people who want to work
    working = np.zeros((H, ROOM), bool)
    on = w.w_col >= 0
    working[w.w_house[on], w.w_col[on]] = True
    gap = p.participation * w.hh_part * _workforce_pool(w) - on.sum()
    if gap > 0:
        ready = ~working & (age >= ADULT) & (age < 12 * p.retire_age)
        first = np.full(H, -1); empty = np.flatnonzero(~on)[::-1]; first[w.w_house[empty]] = empty
        able = ready.any(1) & (first >= 0)
        h = np.flatnonzero(able & (d["enter"] < gap / 3 / max(able.sum(), 1)))
        col = np.where(ready[h], age[h], 32000).argmin(1)       # the youngest adult at home goes first
        _start_work(w, first[h], col, d)
    else:
        _vacate(w, on & (d["leave"] < -gap / 3 / max(on.sum(), 1)))
    w.size = (age >= 0).sum(1)
    # public services grow with the population
    w.public *= w.size.sum() / before
    _change_work(w, d)


def _refill_empty_homes(w, d):
    """When the last person in a home dies, a young adult from a big household moves in and inherits it."""
    empty = np.flatnonzero((w.age >= 0).sum(1) == 0)
    if not len(empty): return
    working = np.zeros((w.H, ROOM), bool)
    on = w.w_col >= 0
    working[w.w_house[on], w.w_col[on]] = True
    free = ~working & (w.age >= ADULT) & (w.age < 40 * 12) & ((w.age >= 0).sum(1) >= 3)[:, None]
    from_ = np.flatnonzero(free.any(1))
    from_ = from_[np.argsort(d["move"][from_])][:len(empty)]
    col = free[from_].argmax(1)
    w.age[empty[:len(from_)], 0] = w.age[from_, col]
    w.age[from_, col] = -1
    rest = empty[len(from_):]                                   # nobody free to move: someone comes from outside
    w.age[rest, 0] = d["years"][rest]; w.arrivals += len(rest)


def _change_work(w, d):
    """Farm to city moves follow the pay gap. Movers who find nothing for half a year go back."""
    p = w.p
    seeking = w.job == -1
    farmer = (w.job == -2) & (w.w_sector == 0) & (w.w_col >= 0)
    go = farmer & (d["farm"] < p.farm_exit / 12 * np.clip(w.hh_pull, 0, 4))
    back = seeking & (w.came == 1) & (w.idle > 6) & (d["farm"] < 0.1)
    # out of work for 3 months: some turn to small self-employed work, and keep looking for a job from there
    gig = seeking & ~back & (w.idle > 3) & (d["leave"] < p.gig_fallback)
    look = (w.job == -2) & (w.came == 2) & (d["leave"] < 0.05)
    w.job[go] = -1; w.came[go] = 1; w.idle[go] = 0
    w.job[back] = -2; w.came[back] = 0; w.w_sector[back] = 0
    w.job[gig] = -2; w.came[gig] = 2; w.w_sector[gig] = np.where(d["farm"][gig] < 0.6, 3, 4)
    w.job[look] = -1; w.came[look] = 0; w.idle[look] = 0


def _training_and_skill(w, d):
    p = w.p
    on, seeking = w.w_col >= 0, w.job == -1
    w.idle = np.where(seeking, np.minimum(w.idle + 1, 600), 0).astype(np.int16)
    if p.training > 0:                                          # the government pays firms that train the jobless
        pick = seeking & ~w.trained & (d["train"] < p.training)
        cost = pick.sum() * p.training_cost * w.wage_index
        w.pay_f(w.weight * cost); w.gov_cash -= cost
        w.trained[pick] = True; w.scar[pick] = 1
    w.scar = np.where(seeking, np.maximum(w.scar * (1 - p.skill_loss), 0.7),
                      np.where(w.scar < 1, np.minimum(w.scar * 1.01, 1), w.scar)).astype(np.float32)
    skill = w.talent * _experience(_worker_age(w)) * w.scar * (1 + p.training_gain * w.trained)
    w.skill = np.where(on, skill, skill[on].mean())             # places nobody holds must not move averages
    at = w.job >= 0
    w.w_sector[at] = firm_sector(w)[w.job[at]]
    w.came[at & (w.came == 2)] = 0


def _pension(w):
    if w.p.pension <= 0: return
    x = (w.age >= SENIOR).sum(1) * w.p.pension * w.wage_index    # keeps up with wages
    w.pay_h(x); w.gov_cash -= x.sum()
    w._last_other = w._last_other + x                           # counts as this month's income


def jobless(w, goal, have):
    """Unemployment and job market slack among people in the labour force."""
    on = w.job != -3
    u = (w.job == -1).sum() / on.sum()
    return u, u - np.maximum(goal - have, 0).sum() / w.skill[on].sum()


# ---------------------------------------------------------------- minimum wage
def topup(w):
    """Rupees a month firms must add for each worker paid below the minimum wage, which rises with wages."""
    p = w.p
    covered = (w.job >= 0) & (_share(w.W, 0.6180339887) < p.min_wage_reach)
    return np.maximum(p.min_wage - w.skill, 0) * w.wage_index * covered


def firm_topup(w, made):
    """Returns the extra pay by household and by firm. Remembers how much dearer labour became."""
    x = topup(w)
    on = w.job >= 0
    by_firm = np.bincount(w.job[on], x[on], w.F)
    w.hh_dearer = 1 + by_firm / np.maximum(made * w.wage_index, 1) * (made > 0)
    return np.bincount(w.w_house, x, w.H), by_firm


# ---------------------------------------------------------------- loans and saving
def _lengthen_loans(w, old_rate):
    """Banks may keep the EMI and change the number of months instead, up to 30 years."""
    new = w.home_rate
    pick = (w.home > 0) & (w.home_n > 0) & (new != old_rate) & (w.home_miss == 0) & (_share(w.H, 0.7548776662) < w.p.emi_extend)
    i = np.flatnonzero(pick)
    if not len(i): return
    bal, r0, r1, n = w.home[i], old_rate[i] / 12, new[i] / 12, w.home_n[i]
    due = bal * r0 / (1 - (1 + r0) ** -n)
    left = 1 - bal * r1 / due
    months = np.where(left > 0, -np.log(np.maximum(left, 1e-9)) / np.log(1 + r1), 360)
    w.home_n[i] = np.clip(np.ceil(months - 1e-6), 1, 360).astype(w.home_n.dtype)


def holiday(w, due, ok, bal, left, miss):
    """EMI holiday: up-to-date borrowers skip the EMI. Unpaid interest joins the loan, which runs a month longer."""
    on = (bal > 0) & (miss == 0) & (_share(w.H, 0.5698402910) < w.p.emi_holiday)
    left += on
    return np.where(on, 0, due), ok | on


def savings_target(w, target, repo):
    """How much households want in the bank. Can rise with interest rates."""
    return target * w.p.save_target * max(1 + w.p.rate_saving * 100 * (repo - w.p.repo), 0)


# ---------------------------------------------------------------- outputs
def record(w, row, income, spent, missed, has, informal, level):
    p, H = w.p, w.H
    on, seek = w.job != -3, w.job == -1
    size = w.size
    row["unemployment"] = float(seek.sum() / on.sum())
    head = w.income / size
    # income classes, by income per person against the cost of basic needs
    c = np.digitize(head / (p.basic_needs * level * w.tech), CLASS_LINES)      # basic needs rise with average living standards
    people = np.bincount(c, size, 4)
    n_has, n_miss = np.bincount(c, has, 4), np.bincount(c, missed, 4)
    inc, out = np.bincount(c, income, 4), np.bincount(c, spent, 4)
    for i, k in enumerate(CLASSES):
        row[f"people_{k}"] = people[i] / people.sum()
        row[f"missed_{k}"] = n_miss[i] / max(n_has[i], 1)
        row[f"saving_{k}"] = 1 - out[i] / max(inc[i], 1)
    row["saving_rate"] = 1 - out.sum() / inc.sum()
    order = np.argsort(head)
    s, y = np.cumsum(size[order]) / size.sum(), np.cumsum((head * size)[order]) / (head * size).sum()
    row["gini"] = float(1 - ((y + np.r_[0, y[:-1]]) * np.diff(np.r_[0, s])).sum())
    past = getattr(w, "hh_classes", [])
    old = past[0] if past else c
    row["moved_up"], row["moved_down"] = float((c > old).mean()), float((c < old).mean())
    w.hh_classes = (past + [c.astype(np.int8)])[-12:]
    # people
    a = w.age; here = a >= 0; n = here.sum()
    row.update(population=int(n), births=w.births, deaths=w.deaths, arrivals=w.arrivals,
               children=float((here & (a < CHILD)).sum() / n), seniors=float((a >= SENIOR).sum() / n),
               participation=float(on.sum() / (a >= CHILD).sum()), labour_force=int(on.sum()))
    # jobs, pay and joblessness by sector, education and age
    sec, act = w.w_sector, on & ~seek
    pay = w.skill * w.wage_index * (w.job >= 0)
    if p.min_wage > 0: pay = pay + topup(w)
    pot = w.informal_weight.sum()
    own = w.informal_weight * informal / max(pot, 1)
    earn = pay + own
    jobs, force = np.bincount(sec, act, 5), np.bincount(sec, on, 5)
    total = np.bincount(sec, earn, 5)
    for i, k in enumerate(SECTORS):
        row[f"jobs_{k}"] = jobs[i] / jobs.sum()
        row[f"pay_{k}"] = total[i] / max(jobs[i], 1) / level
        row[f"jobless_{k}"] = 1 - jobs[i] / max(force[i], 1)
    row["pay"] = float(pay.sum() / max((w.job >= 0).sum(), 1) / level)
    for i, k in enumerate(EDU):
        row[f"jobless_{k}"] = float(seek[w.edu == i].sum() / max(on[w.edu == i].sum(), 1))
    young = on & (_worker_age(w) < 30 * 12)
    row["jobless_youth"] = float(seek[young].sum() / max(young.sum(), 1))
    row["long_jobless"] = float((w.idle >= 6).sum() / on.sum())
    row["skill"] = float(w.skill[on].mean())
    row["self_employed"] = float((w.job == -2).sum() / act.sum())
    # how attractive a city job looks to a farmer: 1 at the start
    farm = (w.job == -2) & (sec == 0)
    gap = row["pay"] * level * (1 - row["unemployment"]) / max(own[farm].mean() if farm.any() else 1, 1)
    if not w.clock: w.hh_gap0 = gap if not hasattr(w, "hh_gap0") else w.hh_gap0 + (gap - w.hh_gap0) / 12
    w.hh_pull = gap / w.hh_gap0
