"""Money that families give each other, and borrowers who take many small loans. Off by default.

Family money: every household belongs to a network of relatives. Each year some of the better-off half of a network
give part of their income, and some of the poorer half receive it in equal parts.
Small loans: a borrower takes `loan_count` loans one after another instead of one large one. They are kept as one
balance, with the average rate and the average time left.
"""
import numpy as np


def setup(w):
    rng = np.random.default_rng([w.p.seed, 18])
    w.kin = rng.permutation(w.H) // max(w.p.kin_size, 2)   # castes and families mix rich and poor
    w.gives = w.gets = np.zeros(w.H, bool)
    w.more_loans, w.last_gift = np.zeros(w.H, int), 0.0


def share(w):
    """Gifts this month. Returns what each household gave and got."""
    p = w.p
    if not p.kin_givers: return 0.0, 0.0
    if w.t % 12 == 0 or not w.gives.any():
        each, n = w.income / w.size, w.kin.max() + 1
        order = np.lexsort((each, w.kin)); start = np.searchsorted(w.kin[order], w.kin[order])
        rank = np.empty(w.H); rank[order] = (np.arange(w.H) - start + 0.5) / np.bincount(w.kin, minlength=n)[w.kin[order]]
        u = np.random.default_rng([p.seed, w.t, 19]).random(w.H)
        w.gives, w.gets = (rank > 0.5) & (u < 2 * p.kin_givers), (rank <= 0.5) & (u < 2 * p.kin_getters)
    n = w.kin.max() + 1
    heads = np.bincount(w.kin, w.gets, n)
    gave = np.minimum(p.kin_gift * w.income * w.gives * (heads[w.kin] > 0), np.maximum(w.dep, 0))
    got = np.bincount(w.kin, gave, n)[w.kin] / np.maximum(heads[w.kin], 1) * w.gets
    w.last_gift = got - gave
    w.pay_h(w.last_gift)
    return gave, got


def next_loans(w, fit, room, size_of, rate):
    """Further small loans for people who are still paying the earlier ones. `size_of` gives the size of a first loan."""
    p = w.p
    if p.loan_count <= 1: return 0.0
    u = np.random.default_rng([p.seed, w.t, 20]).random((2, w.H))
    w.more_loans[w.pers <= 0] = 0
    take = fit & (w.more_loans > 0) & (u[0] < 1 / p.loan_gap) & (room > 0)
    new = np.where(take, size_of, 0.0)
    take = new > 0
    total = w.pers + new
    w.pers_rate = np.where(take, (w.pers * w.pers_rate + new * rate) / np.maximum(total, 1e-9), w.pers_rate)
    w.pers_n = np.where(take, np.ceil((w.pers * w.pers_n + new * p.personal_term) / np.maximum(total, 1e-9)), w.pers_n).astype(w.pers_n.dtype)
    w.pers = total
    w.more_loans[take] -= 1
    return new
