import json, pathlib
import numpy as np, pytest
from eco import Params, World



@pytest.fixture(scope="module")
def base():
    return World(Params(citizens=40_000, seed=1)).calibrate(240)


def go(base, months=24, repo=None, **levers):
    w = base.branch()
    for k, v in levers.items(): setattr(w.p, k, v)
    return w, [w.step(repo) for _ in range(months)]


def mean(rows, key, a=0, b=24): return np.mean([r[key] for r in rows[a:b]])


@pytest.fixture(scope="module")
def calm(base): return go(base)[1]


def test_defaults_leave_everything_in_place(base, calm):
    """Behaviour settings must not matter while every lever is at its default, in calm months or a rate rise."""
    odd = dict(fx_flow=9.0, export_elasticity=3.0, import_pass=1.0, oil_pass=1.0, export_share=0.5, fear=0.1, rain_harvest=1.0)
    keys = ("output", "price", "gdp", "unemployment", "missed_households", "capital", "gov_debt")
    for repo in (0.055, 0.095):
        a, b = go(base, 12, repo)[1], go(base, 12, repo, **odd)[1]
        assert [[r[k] for k in keys] for r in a] == [[r[k] for k in keys] for r in b]
    w = go(base, 3)[0]
    assert not w.nfa.any() and w.rb_fx == 0 and w.x.cost == 1 and w.x.rupee == 0


EXTREME = [dict(oil_price=2.0), dict(oil_price=-0.9), dict(rupee_shock=0.6), dict(rupee_shock=-0.4), dict(world_demand=-0.6),
           dict(world_demand=0.5), dict(foreign_tariff=2.0), dict(import_tariff=1.0), dict(remittances=-1.0), dict(remittances=2.0),
           dict(capital_outflow=0.3, outflow_months=24, fx_intervention=1.0), dict(capital_outflow=-0.2), dict(foreign_rate=0.1),
           dict(rain_shortfall=0.6), dict(rain_shortfall=-0.4), dict(food_shock=2.0), dict(food_shock=-0.5),
           dict(pandemic=12.0), dict(lockdown=1.0, lockdown_months=24),
           dict(oil_price=1.0, world_demand=-0.2, capital_outflow=0.1, rain_shortfall=0.3, pandemic=4.0, lockdown=1.0, remittances=-0.5)]


@pytest.mark.parametrize("levers", EXTREME, ids=str)
@pytest.mark.parametrize("open_economy", (False, True))
def test_money_adds_up_at_extremes(base, levers, open_economy):
    w, rows = go(base, open_economy=open_economy, **levers)       # step() raises if a book does not balance
    assert max(r["audit_error"] for r in rows) < 1e-9
    assert all(np.isfinite(v) for r in rows for v in r.values())


def test_border_money_has_two_sides(base):
    """What banks and the reserve bank gain abroad equals the current account, plus interest."""
    w = base.branch(); w.p.oil_price = 0.5; w.p.remittances = -0.2; w.p.fx_intervention = 0.3
    for _ in range(12):
        before = w.nfa.sum() + w.rb_fx; w.step()
        interest = w.nfa.sum() * (1 - 1 / (1 + 0.055 / 12))
        assert w.nfa.sum() + w.rb_fx - before == pytest.approx(w.x.flow + interest, abs=w.gdp0 * 1e-10)


@pytest.mark.parametrize("lever,value,up,down", [
    ("oil_price", 0.5, ("cpi", "unemployment", "missed_households", "rupee", "foreign_debt"), ("output", "current_account", "fx_reserves")),
    ("oil_price", -0.3, ("output", "current_account", "fx_reserves"), ("cpi", "unemployment", "missed_households", "rupee")),
    ("rupee_shock", 0.1, ("cpi", "output", "exports", "rupee"), ("unemployment",)),
    ("world_demand", -0.05, ("unemployment", "missed_households", "rupee"), ("output", "exports", "current_account", "cpi")),
    ("foreign_tariff", 0.25, ("unemployment", "missed_households", "rupee"), ("output", "exports", "current_account")),
    ("import_tariff", 0.10, ("cpi", "current_account"), ("imports", "output", "rupee")),
    ("capital_outflow", 0.03, ("rupee", "unemployment"), ("fx_reserves", "investment", "output")),
    ("foreign_rate", 0.02, ("rupee", "cpi", "exports"), ()),
    ("remittances", -0.3, ("missed_households", "rupee", "unemployment"), ("output", "current_account", "fx_reserves")),
    ("rain_shortfall", 0.2, ("cpi", "food_price", "missed_households", "imports"), ("output",)),
    ("rain_shortfall", -0.1, ("output",), ("cpi", "food_price", "missed_households")),
    ("food_shock", 0.2, ("cpi", "missed_households"), ("output",)),
    ("lockdown", 1.0, ("unemployment", "missed_households"), ("output", "spending")),
    ("pandemic", 3.0, ("infected", "missed_households"), ("output", "spending")),
])
def test_direction_in_the_first_year(base, calm, lever, value, up, down):
    rows = go(base, 12, **{lever: value})[1]
    for k in up: assert mean(rows, k, 0, 12) > mean(calm, k, 0, 12), k
    for k in down: assert mean(rows, k, 0, 12) < mean(calm, k, 0, 12), k


def test_bigger_shock_bigger_effect(base):
    out = [mean(go(base, 12, oil_price=v)[1], "output", 0, 12) for v in (0, 0.2, 0.5, 1.0)]
    assert out == sorted(out, reverse=True)


def test_timed_shocks_end(base, calm):
    w, rows = go(base, lockdown=1.0, rain_shortfall=0.2)
    assert rows[2]["output"] < 0.85 * calm[2]["output"] and w.x.lock == 0 and rows[12]["food_price"] == 1
    assert rows[-1]["output"] > 0.93 * calm[-1]["output"]


def test_lockdown_slows_infection(base):
    free, shut = go(base, 3, pandemic=3.0)[1], go(base, 3, pandemic=3.0, lockdown=1.0)[1]
    assert max(r["infected"] for r in shut) < 0.5 * max(r["infected"] for r in free)


def test_reserves_do_not_go_far_below_zero(base):
    w, rows = go(base, capital_outflow=0.5, outflow_months=24, fx_intervention=1.0)
    low = [r["fx_reserves"] for r in rows]
    assert min(low) > -0.06 and rows[-1]["rupee"] > rows[0]["rupee"]


def test_open_economy_rate_rise_strengthens_the_rupee(base):
    assert go(base, 6, 0.095, open_economy=True)[1][-1]["rupee"] < 1 == go(base, 6, 0.095)[1][-1]["rupee"]


def test_sectors_are_used_when_firms_have_them(base):
    """feature/firms adds `f_sector`. Exporters must take the larger loss, and books must balance."""
    w = base.branch(); w.f_sector = np.random.default_rng(0).integers(0, 8, w.F)
    v = w.branch(); v.p.foreign_tariff = 0.5; v.p.oil_price = 0.5; w.p.oil_price = 0.0
    for _ in range(12): w.step(); v.step()
    fall = lambda s: v.sales[w.f_sector == s].sum() / w.sales[w.f_sector == s].sum()
    assert fall(6) < fall(7)


def test_lever_file_matches_the_model(base):
    d = json.loads((pathlib.Path(__file__).parent.parent / "docs/features/external.levers.json").read_text())
    row = go(base, 1)[1][0]
    assert all(o["key"] in row for o in d["outputs"])
    for lever in d["levers"]:
        assert getattr(Params(), lever["param"]) == lever["default"] and lever["default"] in lever["values"]
        for v in lever["values"]: go(base, 12, open_economy=True, **{lever["param"]: v})
