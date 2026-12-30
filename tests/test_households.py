import numpy as np, pytest
from eco import Params, World
from eco import households as hh


@pytest.fixture(scope="module")
def base():
    return World(Params(citizens=40_000, seed=1, people=True)).calibrate(180)


def run(base, months=24, repo=None, skip=12, **levers):
    w = base.branch()
    for k, v in levers.items(): setattr(w.p, k, v)
    rows = [w.step(repo) for _ in range(months)]
    return w, {k: np.mean([r[k] for r in rows[skip:]]) for k in rows[0]}


def test_start_looks_like_india(base):
    r = base.history[-1]
    assert r["children"] == pytest.approx(0.242, abs=0.01)
    assert r["seniors"] == pytest.approx(0.097, abs=0.01)
    assert r["participation"] == pytest.approx(0.593, abs=0.02)
    for k, share in zip(hh.SECTORS, hh.ALL_WORKERS):
        assert r[f"jobs_{k}"] == pytest.approx(share, abs=0.03)
    assert 0.40 < r["gini"] < 0.50
    assert np.mean([x["unemployment"] for x in base.history[-24:]]) == pytest.approx(0.047, abs=0.015)


def test_people_are_all_accounted_for(base):
    w = base.branch()
    for net in (15, 0, -15):
        w.p.net_migration = net
        for _ in range(18):
            before = (w.age >= 0).sum()
            r = w.step()
            assert r["population"] == before + r["births"] - r["deaths"] + r["arrivals"] == w.size.sum()
            on = w.w_col >= 0                                  # each worker is one living adult, in one place only
            assert (on == (w.job != -3)).all()
            assert (w.age[w.w_house[on], w.w_col[on]] >= hh.ADULT).all()
            seat = w.w_house[on] * hh.ROOM + w.w_col[on]
            assert len(np.unique(seat)) == len(seat)
            assert w.size.min() >= 1


def test_vital_rates_match_the_dials(base):
    w = base.branch()
    rows = [w.step() for _ in range(24)]
    people = np.mean([r["population"] for r in rows]) * 2
    assert 1000 * sum(r["births"] for r in rows) / people == pytest.approx(18.4, abs=2)
    assert 1000 * sum(r["deaths"] for r in rows) / people == pytest.approx(6.4, abs=1.5)


@pytest.mark.parametrize("levers", [
    dict(participation=0.2, retire_age=45, birth_rate=0), dict(participation=1.0, retire_age=80, birth_rate=80),
    dict(net_migration=100, farm_exit=1.0), dict(net_migration=-100, gig_fallback=1.0),
    dict(training=1.0, training_cost=200_000, graduates=1.0), dict(pension=20_000, skill_loss=0.3, graduates=0.0),
    dict(min_wage=40_000, min_wage_reach=1.0), dict(save_target=5.0, rate_saving=1.0), dict(save_target=0.0),
    dict(emi_holiday=1.0, emi_extend=1.0)], ids=lambda d: "+".join(d))
def test_money_adds_up_at_extreme_settings(base, levers):
    w = base.branch()
    for k, v in levers.items(): setattr(w.p, k, v)
    for m in range(24):                                        # step() raises if the books do not balance
        r = w.step(0.055 if m < 6 else 0.12)
        assert all(np.isfinite(v) for v in r.values())


def test_same_luck_same_world(base):
    a, b = base.branch(), base.branch()
    assert [a.step() for _ in range(6)] == [b.step() for _ in range(6)]


def test_levers_push_the_right_way(base):
    _, calm = run(base)
    up = lambda k, **lv: run(base, **lv)[1][k] - calm[k]
    assert up("labour_force", retire_age=65) > 0 > up("labour_force", retire_age=55)
    assert up("labour_force", participation=0.65) > 0 > up("labour_force", participation=0.54)
    assert up("population", net_migration=20) > 0 > up("population", net_migration=-20)
    assert up("jobs_farming", farm_exit=0.05) < 0
    assert up("skill", training=0.1) > 0 > up("skill", skill_loss=0.05)
    assert up("people_poor", pension=1000) < 0
    assert up("gini", min_wage=10_000) < 0 < up("price", min_wage=10_000)
    assert up("saving_rate", save_target=1.3) > 0 > up("output", save_target=1.3)


def test_min_wage_is_paid_by_firms_to_workers(base):
    w = base.branch(); w.p.min_wage = 12_000; w.p.min_wage_reach = 1.0
    home, firm = hh.firm_topup(w, np.ones(w.F))
    assert home.sum() == pytest.approx(firm.sum()) and firm.sum() > 0
    at = w.job >= 0
    assert ((w.skill * w.wage_index + hh.topup(w))[at] >= 12_000 * w.wage_index * (1 - 1e-9)).all()


def test_longer_loans_keep_the_emi_but_not_the_debt_down(base):
    plain, _ = run(base, 6, 0.085, 0)
    long, _ = run(base, 6, 0.085, 0, emi_extend=1.0)
    old = (plain.home > 0) & (long.home > 0) & plain.floating & (base.home > 0) & (base.home_miss == 0)
    assert long.home_n[old].mean() > plain.home_n[old].mean() + 5
    assert long.home_n.max() <= 360


def test_emi_holiday_pauses_payments_and_debt_grows(base):
    w, r = run(base, 6, skip=0, emi_holiday=1.0)
    c, calm = run(base, 6, skip=0)
    assert r["emi_share"] < 0.4 * calm["emi_share"] and r["missed"] < calm["missed"]
    assert (w.home + w.pers).sum() > (c.home + c.pers).sum()


def test_levers_that_need_no_population_work_without_it():
    w = World(Params(citizens=20_000, seed=2)).calibrate(60)
    for k, v in dict(min_wage=10_000, save_target=1.2, rate_saving=0.1, emi_extend=0.5, emi_holiday=0.3).items(): setattr(w.p, k, v)
    for _ in range(12): w.step(0.075)


def test_off_means_untouched(monkeypatch):
    """With the switch off and levers at default, no code here may draw luck or change the world."""
    def boom(*a, **k): raise AssertionError("ran while switched off")
    for name in ("build", "spare_slots", "_draws", "jobless", "topup", "firm_topup", "holiday", "savings_target",
                 "_lengthen_loans", "record"): monkeypatch.setattr(hh, name, boom)
    w = World(Params(citizens=20_000, seed=2)).calibrate(24)
    assert "gini" not in w.step()
