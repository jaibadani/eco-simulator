"""The mechanisms added in step 16. Each test compares a world with its twin."""
import numpy as np
import pytest
from eco import full_world
from eco import firms


@pytest.fixture(scope="module")
def base(): return full_world(citizens=20_000, seed=5)


def run(w, months=12, repo=None, **levers):
    w = w.branch()
    for k, v in levers.items(): setattr(w.p, k, v)
    return w, [w.step(repo) for _ in range(months)]


def mean(rows, k): return np.mean([r[k] for r in rows])


def test_books_balance(base):
    for levers in ({}, dict(public_works=0.02), dict(oil_price=0.5, oil_pass=1.0, fuel_reprice=1.0)):
        assert max(r["audit_error"] for r in run(base, 6, **levers)[1]) < 1e-6


def test_only_sectors_that_cannot_store_follow_orders_faster(base):
    speed = base.chain.follow(base)
    stored = np.isin(base.f_sector, [0, 1, 2, 3])
    assert np.allclose(speed[stored], 0.2) and np.allclose(speed[~stored], base.p.order_speed)


def test_public_building_reaches_output_sooner_with_quick_builders(base):
    def gain(**k):
        return mean(run(base, 6, public_works=0.03, **k)[1], "output_construction") / mean(run(base, 6, **k)[1], "output_construction")
    assert gain() > gain(order_speed=0.2, order_restock=12.0)


def test_firms_in_deep_debt_keep_their_machines_but_do_not_expand(base):
    w = base.branch()
    w.f_dep[:] = 0; w.f_loan[:] = 10 * w.chain.credit_limit(w) + 1
    ask = w.chain.wanted(w, 100 * w.capital + 1)
    assert np.allclose(ask, np.minimum((100 * w.capital + 1) * w.chain.need(), w.capital))


def test_cash_counts_against_loans(base):
    w = base.branch()
    limit = w.chain.credit_limit(w)
    w.f_loan = limit * 0.8; w.f_dep = limit * 0.5
    big = 100 * w.capital + 1
    assert np.allclose(w.chain.wanted(w, big), big * w.chain.need())
    w.p.net_debt_rule = False
    assert not np.any(w.chain.wanted(w, big))


def test_fuel_prices_follow_crude_at_once_when_asked(base):
    price = lambda **k: run(base, 2, oil_price=0.5, oil_pass=1.0, **k)[1][-1]["price_energy"]
    assert price(fuel_reprice=1.0) > price(fuel_reprice=0.2)


def test_floating_loans_move_with_the_repo_rate_and_keep_their_margin(base):
    lag = base.p.rate_lag
    r0 = base.p.repo
    w = base.branch(); home, pers = w.home_rate.copy(), w.pers_rate.copy()
    old = (w.pers > 0) & (w.pers_n < w.p.personal_term - lag - 3) & (w.pers_n > lag + 3)
    n = w.pers_n.copy()
    for _ in range(lag + 1): w.step(r0 - 0.01)
    same = old & (w.pers_n < n)                              # the same loan, still being repaid
    move = w.pers_rate - pers
    assert np.allclose(move[same & w.pers_floating], -0.01) and np.allclose(move[same & ~w.pers_floating], 0)


def test_new_loans_are_not_cut_twice(base):
    w, r0 = base.branch(), base.p.repo
    for _ in range(12): w.step(r0 - 0.01)
    new = (w.pers > 0) & (w.pers_n > w.p.personal_term - 6) & (w.barred == 0) & (w.pers_miss == 0)
    want = r0 - 0.01 * w.p.pass_through + w.p.personal_margin
    assert new.any() and np.allclose(w.pers_rate[new], want)


# ------------------------------------------------------------- round two
def test_savers_cost_banks_more_and_banks_pay_tax(base):
    assert run(base, 6)[0].equity.sum() < run(base, 6, deposit_extra=0.0)[0].equity.sum()
    assert mean(run(base, 6)[1], "gov_profit_tax") > mean(run(base, 6, bank_tax=0.0)[1], "gov_profit_tax")


def test_income_tax_falls_on_the_better_paid(base):
    from eco.policy import income_tax
    w = base.branch(); w.step()
    on = w.job >= 0
    pay = np.bincount(w.w_house[on], w.skill[on] * w.wage_index, w.H)
    rate = income_tax(w, w.p.income_tax * pay, pay, on) / np.maximum(pay, 1)
    order = np.argsort(pay); n = (pay > 0).sum()
    ranked = rate[order][-n:]
    assert ranked[: n // 5].mean() < 0.005 < 0.05 < ranked[-n // 10:].mean()


def test_worn_out_machines_lower_the_tax_bill(base):
    assert mean(run(base, 6)[1], "gov_profit_tax") < mean(run(base, 6, tax_wear=False)[1], "gov_profit_tax")


def test_graduates_wait_longer_for_a_first_job(base):
    assert base.fresh.max() == 2 and not base.fresh[base.job >= 0].any()
    slow, even = (mean(run(base, 24, first_job=f)[1], "jobless_youth") for f in (0.01, 1.0))
    assert slow > even


def test_extra_money_makes_crops_dearer_instead_of_growing_more(base):
    out = {}
    for supply in (0.0, 0.13):
        w, a = run(base, 6, farm_supply=supply); w2, b = run(base, 6, farm_supply=supply, transfer=base.p.transfer * 1.5)
        out[supply] = mean(b, "output") / mean(a, "output") - 1, mean(b, "cpi") / mean(a, "cpi") - 1
        assert (w.x.crop == 1) == (supply == 0)
    assert w2.x.crop > w.x.crop
    assert out[0.13][0] < out[0.0][0] and out[0.13][1] > out[0.0][1]


def test_crop_prices_do_not_move_any_money(base):
    a, b = (run(base, 1, farm_supply=s)[0] for s in (0.0, 0.13))
    assert np.allclose(a.dep, b.dep) and np.allclose(a.f_dep, b.f_dep) and a.gov_cash == pytest.approx(b.gov_cash)


def test_a_late_payer_or_a_longer_loan_still_follows_the_repo_rate_both_ways(base):
    w = base.branch()
    h = np.flatnonzero((w.home > 0) & w.floating & (w.home_made < w.t - 12))
    w.home_n[h[::2]] = w.p.home_term; w.home_n[h[1::2]] = 360              # months left say nothing about the age of a loan
    old = w.home_rate.copy(); same = np.zeros(w.H, bool); same[h] = True
    for repo in [0.12] * 6 + [w.p.repo] * 6:
        w.step(repo); same &= w.home_made < base.t
        if w.t == base.t + 6: assert np.allclose(w.home_rate[same], old[same] + 0.12 - w.p.repo)
    assert same.sum() > 20 and np.allclose(w.home_rate[same], old[same])


def test_no_loan_falls_below_the_repo_rate_after_a_wild_swing(base):
    w = base.branch()
    for repo in [0.12] * 9 + [0.02] * 9: w.step(repo)
    assert w.home_rate[w.home > 0].min() >= 0.02 and w.pers_rate[w.pers > 0].min() >= 0.02
