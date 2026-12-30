import numpy as np, pytest
from eco import Params, World, finance


@pytest.fixture(scope="module")
def base():
    return World(Params(citizens=40_000, seed=3, finance=True, fintech=True)).calibrate(240)


def run(base, months=24, event=None, repo=None, **levers):
    w = base.branch()
    for k, v in levers.items():
        assert hasattr(w.p, k); setattr(w.p, k, v)
    if event: event(w)
    return w, [w.step(repo) for _ in range(months)]


def mean(rows, key, last=12): return np.mean([r[key] for r in rows[-last:]])


def test_switched_off_nothing_changes():
    """Finance levers must not matter while the switch is off."""
    a = World(Params(citizens=20_000, seed=2)); b = World(Params(citizens=20_000, seed=2, ltv_max=0.5, upi_mdr=0.02, bailout=0))
    assert [a.step(0.07) for _ in range(24)] == [b.step(0.07) for _ in range(24)]


def test_calm_world(base):
    assert max(r["audit_error"] for r in base.history) < 1e-9
    last = lambda k: mean(base.history, k, 24)
    assert last("unemployment") == pytest.approx(0.047, abs=0.015)
    assert last("household_debt") == pytest.approx(0.455, abs=0.03)
    assert last("bad_loans") == pytest.approx(0.018, abs=0.008)
    assert last("market_cap") == pytest.approx(1.2, abs=0.35)
    assert last("home_debt") == pytest.approx(0.455 * 0.416, abs=0.03)
    assert sum(r["failures"] for r in base.history) == 0
    w, rows = run(base, 60)
    real = [r["house_price"] / r["price"] for r in rows]
    assert 0.7 < real[-1] / real[0] < 1.4


def test_same_month_same_luck(base):
    a, b = run(base, 6)[1], run(base, 6, repo=base.repo_path[-1])[1]
    assert a == b


EXTREMES = [dict(ltv_max=0.3), dict(ltv_max=1.0, stamp_duty=0.0), dict(stamp_duty=0.3), dict(crr=0.2), dict(capital_min=0.2),
            dict(rw_personal=4.0, rw_firm=3.0), dict(interbank_freeze=1.0, last_resort=0.0, crr=0.15), 
            dict(foreclosure=1.0, forced_discount=0.8), dict(foreign_flow=-0.1), dict(foreign_flow=0.05), dict(stock_tax=0.05, trend_chasers=1.5),
            dict(upi_mdr=0.1), dict(upi_user_fee=0.05), dict(upi_outage=1.0, cash_fallback=0.0), dict(fintech_rate_cap=0.0),
            dict(data_sharing=1.0, fintech_rate_cap=0.16), dict(bailout=0.0, insured_limit=0.0), dict(repo_rate=0.25)]


@pytest.mark.parametrize("levers", EXTREMES, ids=lambda d: "-".join(d))
def test_money_adds_up_at_extremes(base, levers):
    levers = dict(levers); repo = levers.pop("repo_rate", None)
    w, rows = run(base, 24, lambda w: finance.hit_bank(w, 3.0), repo, **levers)   # and the biggest borrower among banks fails too
    assert max(r["audit_error"] for r in rows) < 1e-9
    assert all(np.isfinite(list(r.values())).all() for r in rows)
    assert (w.house >= -1e-9).all() and (w.interbank >= -1e-6).all() and (w.bond >= -1e-3).all()


def test_homes_change_hands_but_do_not_appear(base):
    """Units of housing: last month's, less wear, plus new building. A forced sale only moves them."""
    w = base.branch(); w.home_miss[w.home > 0] = w.p.miss_writeoff - 1
    w.dep[:] = np.minimum(w.dep, 1.0); w.p.foreclosure = 1.0
    w.fin_draw = dict(sale=np.zeros(w.H)); w.barred[:] = 36; w.home_n[:] = np.where(w.home > 0, w.p.home_term, 0); w.home_miss[:] = 0
    w.dep = base.dep.copy()
    units, owed, dep, equity, res = w.house.sum(), w.home.sum(), w.dep.sum(), w.equity.sum(), w.reserve.sum()
    finance.foreclose(w)
    assert w.fx["homes_lost"] > 0 and w.home.sum() == 0
    assert w.house.sum() == pytest.approx(units)
    paid = dep - w.dep.sum()                                        # what buyers paid the banks
    assert owed - paid == pytest.approx(equity - w.equity.sum())    # the rest is the banks' loss
    assert w.reserve.sum() == pytest.approx(res)
    w.audit()


def test_depositors_pay_when_the_state_does_not(base):
    def lost(**levers):
        w, rows = run(base, 1, lambda w: finance.hit_bank(w, 3.0), **levers)
        return sum(r["depositor_loss"] for r in rows)
    assert lost(bailout=1.0) == 0
    assert lost(bailout=0.0) > lost(bailout=0.5) > 0
    w = base.branch(); w.p.bailout = 0.0; w.p.insured_limit = 1e12  # everyone insured: the state pays after all
    b = finance.hit_bank(w, 3.0); before = w.dep.copy(); w._bank_failures()
    assert (w.dep == before).all(); w.audit()


def test_weak_bank_loses_deposits(base):
    w = base.branch(); b = int(np.argmax(w.deposits()))
    loss = 0.8 * w.equity[b]; w.equity[b] -= loss; w.bond[b] -= loss
    before = w.by_h(w.dep)[b]
    calm = base.branch(); calm.step(); r = w.step()
    assert r["deposits_moved"] > 0 and w.by_h(w.dep)[b] < calm.by_h(calm.dep)[b] < 1.5 * before


def test_frozen_interbank_market_runs_down(base):
    w, rows = run(base, 24, interbank_freeze=1.0)
    assert rows[-1]["interbank"] < 0.01 * base.history[-1]["interbank"]
    def borrowed(freeze):                                           # one bank runs short of cash
        w = base.branch(); w.p.interbank_freeze = freeze
        b = int(np.argmax(w.ib_line.sum(0))); w.interbank[:] = 0
        short = 0.02 * w.deposits()[b] + max(w.reserve[b] - w.p.crr * w.deposits()[b], 0)
        w.reserve[b] -= short
        rich = np.arange(w.B) != b; w.reserve[rich] += short        # the others have plenty
        finance.funding(w, 0.055)
        return w.interbank[:, b].sum()
    assert borrowed(0.0) > borrowed(0.5) > borrowed(1.0) == 0


def test_directions(base):
    calm = run(base)[1]
    up = lambda key, **levers: mean(run(base, **levers)[1], key) / mean(calm, key) - 1
    assert up("house_price", ltv_max=0.6) < -0.03 < 0.03 < up("house_price", ltv_max=0.9)
    assert up("house_price", stamp_duty=0.12) < 0 < up("house_price", stamp_duty=0.0)
    assert up("capital", capital_min=0.11) > 0.03 and up("new_loans", capital_min=0.13) < 0
    assert up("stock_index", foreign_flow=-0.01) < -0.1 < 0.1 < up("stock_index", foreign_flow=0.01)
    assert up("stock_index", repo=0.075) < 0
    assert up("upi_users", upi_user_fee=0.005) < -0.5
    assert up("output", upi_outage=0.5) < -0.02
    assert up("fin_new", fintech_rate_cap=0.18) < 0
    assert up("fin_loss", data_sharing=1.0) < -0.1


def test_share_price_jump_from_foreign_buying(base):
    """Buying 1% of the market lifts prices 5% in the same month (Gabaix and Koijen)."""
    a, b = run(base, 1)[0], run(base, 1, foreign_flow=0.01)[0]
    assert b.stock_cap / a.stock_cap == pytest.approx(np.exp(0.05), rel=1e-6)


def test_closed_routes_still_mean_no_effect(base):
    a, b = base.branch(), base.branch()
    for _ in range(6):
        x, y = a.step(0.055), b.step(0.095, channels=())
        assert {k: v for k, v in x.items() if k != "repo"} == {k: v for k, v in y.items() if k != "repo"}
