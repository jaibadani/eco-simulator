import json
import numpy as np, pytest
from eco import FULL
from eco import Params, World, policy
from eco.policy_experiment import LIST, cases, play


@pytest.fixture(scope="module")
def calm():
    return World(Params(citizens=20_000, seed=1)).calibrate(240)


def year(rows, k, n=2): return np.mean([r[k] for r in rows[12 * (n - 1):12 * n]])


def test_defaults_change_nothing(monkeypatch):
    """The same world with every policy hook replaced by "do nothing"."""
    def world():
        w = World(Params(citizens=8_000, seed=2)).calibrate(60)
        [w.step(0.075) for _ in range(6)]
        return w.history
    normal = world()
    for name, fake in dict(set_repo=lambda w, r: r, call_gap=lambda w: 0.0, credit_scale=lambda w: 1.0,
                           end_public_jobs=lambda w: None, public_jobs=lambda w: None, still_looking=lambda w: 0.0,
                           infrastructure=lambda w, m: None, income_tax=lambda w, t, *a: t, welfare=lambda w, g, *a: g,
                           public_spending=lambda w, x: x, gst_by_item=lambda *a: None, price_factor=lambda w: 1.0,
                           bond_rate=lambda w, r: r, month_end=lambda *a: None, trade_bonds=lambda w: None,
                           close=lambda *a: None).items():
        monkeypatch.setattr(policy, name, fake)
    for a, b in zip(normal, world()):
        assert all(a[k] == b[k] for k in b)


def test_lever_list_matches_the_code():
    d, p = json.loads(LIST.read_text()), Params()
    for x in d["levers"]:
        assert x["default"] in (getattr(p, x["param"]), FULL.get(x["param"])) and x["default"] in x["values"]
    w = World(Params(citizens=4_000)); row = w.step()
    assert all(o["key"] in row for o in d["outputs"])


def test_every_listed_value_runs_and_the_budget_adds_up(calm):
    for _, _, changes in cases():
        for r in play(calm, 6, changes):
            assert r["audit_error"] < 1e-9
            if r["failures"] == 0: assert abs(r["gov_other"]) < 1e-9


EXTREME = [
    dict(income_tax=.6, sales_tax=.4, profit_tax=.8, dividend_tax=.9, gst_luxury=.5),
    dict(income_tax=0, sales_tax=0, profit_tax=0, basic_income=3000, extra_spending=.1, public_works=.1),
    dict(crr=.3, slr=.6, bond_buying=-.2, repo_shift=.1), dict(crr=0, slr=0, bond_buying=.3, repo_shift=-.2),
    dict(extra_spending=-.3, deficit_limit=-.1, debt_limit=0),
    dict(rbi_rule=True, rbi_target=0, rbi_inflation_weight=5, rbi_smoothing=0, rbi_meeting=1),
    dict(public_jobs=1, public_job_pay=30000, jobless_pay=20000, transfer_reach=1, transfer=10000, tax_slabs=True,
         tax_free_income=0, top_tax=.7),
    dict(gst_essentials_cut=.1, tax_progressive=1, bond_years=.1, debt_premium=.2, extra_spending=.05,
         fiscal_by_tax=True, deficit_limit=.01, transfer_reach=0)]


@pytest.mark.parametrize("outside", [0.0, 0.7])
def test_money_adds_up_at_extreme_settings(outside):
    base = World(Params(citizens=8_000, seed=1, fintech=outside > 0, outside_debt=outside)).calibrate(60)
    for changes in EXTREME:
        for r in play(base, 60, changes):
            if r["failures"] == 0: assert abs(r["gov_other"]) < 1e-9, changes


def test_slab_tax_matches_the_published_slabs():
    tax = lambda x, **k: policy.slab_tax(np.array([x * 1e5]), k.get("free", 12e5), .30)[0]
    assert tax(12) == 0
    assert tax(16) == pytest.approx(1.2e5) and tax(24) == pytest.approx(3.0e5) and tax(34) == pytest.approx(6.0e5)
    assert tax(12.1) == pytest.approx(0.1e5)              # relief just above the limit
    assert tax(8, free=0) == pytest.approx(0.2e5)


def test_progressive_tax_collects_the_same_from_better_paid_people(calm):
    w = calm.branch(); w.p.tax_progressive = 1.0
    on = w.job >= 0
    pay = np.bincount(w.w_house[on], w.skill[on] * w.wage_index, w.H)
    flat = w.p.income_tax * pay
    new = policy.income_tax(w, flat, pay, on)
    assert new.sum() == pytest.approx(flat.sum(), rel=1e-6)
    low = pay < np.median(pay[pay > 0])
    assert new[low].sum() < 0.2 * flat[low].sum()


def test_spending_helps_jobs_and_taxes_hurt_them(calm):
    same = play(calm, 24, {})
    for changes, sign in ((dict(extra_spending=.02), -1), (dict(public_works=.02), -1), (dict(basic_income=500.), -1),
                          (dict(public_jobs=.02), -1), (dict(income_tax=.10), 1), (dict(sales_tax=.15), 1),
                          (dict(crr=.08), 1), (dict(slr=.25), 1), (dict(repo_shift=.02), 1)):
        rows = play(calm, 24, changes)
        assert sign * (year(rows, "unemployment") - year(same, "unemployment")) > 0, changes


def test_gst_rise_lifts_prices_more_than_income_tax_does(calm):
    gst, tax = play(calm, 12, dict(sales_tax=.15)), play(calm, 12, dict(income_tax=.10))
    assert year(gst, "price", 1) > year(tax, "price", 1)


def test_works_leave_extra_output_after_building_stops(calm):
    w = calm.branch(); w.p.public_works = .02
    [w.step() for _ in range(36)]
    w.p.public_works = 0.0
    assert 0.04 < w.pol.infra < 0.06                      # three years of 2%, less wear
    assert policy.price_factor(w) < 1


def test_public_workers_can_be_hired_by_firms(calm):
    w = calm.branch(); w.p.public_jobs = .02; w.step()
    then = w.job == policy.PUBLIC_JOB
    assert 0 < then.mean() <= .0201
    w.p.public_jobs = 0.0; w.step()
    assert not (w.job == policy.PUBLIC_JOB).any() and (w.job[then] >= 0).any()


def test_deficit_limit_cuts_the_deficit(calm):
    big = dict(extra_spending=.05)
    free, tied = play(calm, 60, big), play(calm, 60, dict(big, deficit_limit=.0))
    assert year(tied, "gov_deficit", 5) < year(free, "gov_deficit", 5)
    assert max(r["gov_tighten"] for r in tied) > 0


def test_longer_debt_slows_the_interest_bill(calm):
    fast, slow = play(calm, 12, dict(repo_shift=.02)), play(calm, 12, dict(repo_shift=.02, bond_years=8.))
    assert slow[-1]["bond_rate"] < fast[-1]["bond_rate"]


def test_rate_rule_leans_the_right_way(calm):
    def goal(inflation, jobless):
        w = calm.branch(); w.p.rbi_rule, w.p.rbi_smoothing = True, 0.0
        w.pol.normal_jobless = .05
        now = w.history[-1] | {"unemployment": jobless}
        w.history = [now | {"price": 1.0}] * 12 + [now | {"price": 1 + inflation}]
        return w.pol, policy.set_repo(w, None)
    assert goal(.04, .05)[1] == pytest.approx(.055)
    assert goal(.06, .05)[1] == pytest.approx(.085)       # 2 points of inflation, 3 points of repo
    assert goal(.04, .09)[1] == pytest.approx(.035)


def test_given_rate_beats_the_rule_and_shift_does_not_pile_up(calm):
    w = calm.branch(); w.p.rbi_rule = True
    assert w.step(.07)["repo"] == .07
    w = calm.branch(); w.p.repo_shift = .01
    assert [round(w.step()["repo"], 6) for _ in range(3)] == [.065] * 3
    w.p.repo_shift = 0.0
    assert w.step()["repo"] == pytest.approx(.055)


def test_overnight_rate_stays_inside_the_corridor(calm):
    w = calm.branch()
    w.p.crr = .30; assert 0 < policy.call_gap(w) <= w.p.msf_gap
    w.p.crr = 0.0; assert -w.p.sdf_gap <= policy.call_gap(w) < 0


def test_bond_buying_moves_bonds_from_banks_to_the_rbi(calm):
    w = calm.branch(); w.p.bond_buying = .02
    a, b = w.bond.sum(), w.rb_bond
    policy.trade_bonds(w)
    assert a - w.bond.sum() == pytest.approx(w.rb_bond - b) and w.rb_bond > b
    w.audit()
