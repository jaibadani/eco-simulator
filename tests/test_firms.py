import numpy as np, pytest
from eco import Params, World
from eco.firms import BASKET, BUYERS, LABOUR, S, SECTORS, USE, fail


@pytest.fixture(scope="module")
def base():
    return World(Params(citizens=40_000, seed=1, sectors=True)).calibrate(240)


def run(base, months=24, repo=None, **change):
    w = base.branch()
    for k, v in change.items(): setattr(w.p, k, v)
    return w, [w.step(repo) for _ in range(months)]


def mean(rows, k, start=12): return np.mean([r[k] for r in rows[start:]])


def gap(base, k, months=24, **change):
    a, b = run(base, months, **change)[1], run(base, months)[1]
    return mean(a, k, months - 12) - mean(b, k, months - 12)


def test_switched_off_changes_nothing():
    """Numbers recorded from main before firms were added (seed 5, 10,000 citizens, month 24)."""
    w = World(Params(citizens=10_000, seed=5))
    for _ in range(24): r = w.step()
    for k, v in MAIN.items(): assert r[k] == v, k


def test_table_adds_up():
    assert (USE >= 0).all() and (LABOUR > 0).all()
    for x in (BASKET, *BUYERS.values()): assert x.sum() == pytest.approx(1)


def test_money_and_invoices_add_up_every_month(base):
    assert max(r["audit_error"] for r in base.history) < 1e-9


def test_audit_notices_a_lost_invoice(base):
    w = base.branch(); w.chain.owed[0, 0] += 1e6
    with pytest.raises(AssertionError): w.audit()


def test_calm_world_stays_calm(base):
    _, rows = run(base, 120)
    u = [r["unemployment"] for r in rows]
    assert 0.02 < np.mean(u) < 0.08 and max(u) < 0.13
    assert 0.01 < (rows[-1]["price"] / rows[0]["price"]) ** (12 / 119) - 1 < 0.07
    assert mean(rows, "shortage", 0) < 0.05
    assert 0.02 < sum(r["bankruptcies"] for r in rows) / 10 / base.F < 0.09


def test_no_change_means_no_difference(base):
    assert run(base, 6)[1] == run(base, 6)[1]


def test_goods_are_not_created(base):
    """Units made = units sold + rise in stock. Every input a firm receives was sold by another firm."""
    w = base.branch(); c = w.chain
    for _ in range(12):
        stock, store = w.stock.copy(), c.stock_in.sum(0)
        w.step()
        assert np.allclose(stock + c.units - c.sold_in - c.sold_out, w.stock, atol=1e-2)   # each firm's own goods
        assert np.allclose(c.by_s(c.sold_in), c.arrived, rtol=1e-9)                        # sold to firms = bought by firms
        used = store + c.arrived - c.stock_in.sum(0)
        assert (used <= (c.units[:, None] * c.use).sum(0) * (1 + 1e-9)).all() and (used > 0).all()


@pytest.mark.parametrize("sector,rise", [("energy", 1.3), ("farming", 1.2), ("materials", 1.2)])
def test_price_rise_spreads_like_the_leontief_price_model(base, sector, rise):
    """With wages and shortages taken out, each sector's price should match the textbook solution."""
    m = np.ones(S); i = SECTORS.index(sector); m[i] = rise
    use = USE.T.copy(); use[i, i] /= rise
    theory = np.linalg.solve(np.eye(S) - m[:, None] * use, m * LABOUR)
    change = dict(shortage_pricing=0, price_reaction=0, wage_slope=0)
    a, b = run(base, 36, **change, **{f"pricing_{sector}": rise})[1][-1], run(base, 36, **change)[1][-1]
    ratio = np.array([a[f"price_{s}"] / b[f"price_{s}"] for s in SECTORS])
    assert np.allclose(ratio, theory, atol=0.03), (ratio, theory)


def test_supply_cut_raises_that_price_and_lowers_output(base):
    for s in ("farming", "energy", "trade"):
        a, b = run(base, 24, **{f"supply_{s}": 0.8})[1], run(base, 24)[1]
        assert mean(a, f"price_{s}") > 1.02 * mean(b, f"price_{s}")
        assert mean(a, f"output_{s}") < 0.9 * mean(b, f"output_{s}")
        assert mean(a, "output") < mean(b, "output")


def test_dear_food_hits_the_poor_more(base):
    k = dict(pricing_farming=1.2)
    a, b = run(base, 24, **k)[1], run(base, 24)[1]
    assert mean(a, "poor_prices") / mean(b, "poor_prices") > mean(a, "price") / mean(b, "price") > 1


def test_markup_and_productivity_move_prices_the_right_way(base):
    assert gap(base, "price", markup_shift=0.05) > 0 > gap(base, "price", markup_shift=-0.05)
    assert gap(base, "price", productivity=0.95) > 0 > gap(base, "price", productivity=1.05)


def test_markup_works_without_sectors():
    w = World(Params(citizens=20_000, seed=2)).calibrate(120)
    assert gap(w, "price", markup_shift=0.05) > 0


def test_firm_failures_cost_jobs_and_suppliers(base):
    w = base.branch(); c = w.chain
    big = np.argsort(-w.sales * w.price)[:5]
    equity, jobs = w.equity.sum(), (w.job >= 0).sum()
    assert fail(w, big) == 5
    assert c.lost > 0 and w.equity.sum() < equity and (w.job >= 0).sum() < jobs
    assert not np.isin(w.job, big).any() and not np.isin(w.shop, big).any()
    w.audit()
    rows = [w.step() for _ in range(12)]
    assert mean(rows, "unemployment", 0) > mean(run(base, 12)[1], "unemployment", 0)


def test_new_firms_are_paid_for_by_their_owners(base):
    w = base.branch(); c = w.chain
    fail(w, np.argsort(-w.sales)[:20]); w.p.entry_rate = 1.0
    before = w.dep.sum() + w.f_dep.sum()
    c.open(w, np.zeros(w.F), np.random.default_rng(0))
    assert c.opened >= 20 and c.alive.all()
    assert w.dep.sum() + w.f_dep.sum() == pytest.approx(before)
    w.audit()


EXTREME = [dict(supply_energy=0.0), dict(supply_farming=0.3, pricing_farming=3.0), dict(pricing_energy=5.0),
           dict(invoice_months=12.0), dict(input_months=0.0), dict(bankrupt_months=1, credit_months=1.0),
           dict(entry_rate=0.0, bankrupt_months=1), dict(entry_rate=1.0), dict(markup_shift=-0.25), dict(markup_shift=1.0),
           dict(competition=0.0, price_sensitivity=50.0, switching=1.0), dict(productivity=0.5),
           dict(input_need=1.0, supply_trade=0.5), dict(shortage_pricing=5.0, supply_goods=0.2),
           dict(basket_rigidity=1.0, food_tilt=1.0, demand_farming=0.0), dict(spare_capacity=0.0)]


@pytest.mark.parametrize("change", EXTREME, ids=str)
def test_books_balance_at_extreme_settings(base, change):
    w, rows = run(base, 36, **change)                            # step() raises if money goes missing
    assert all(np.isfinite(v) for r in rows for v in r.values())


def test_works_with_fintech_lenders():
    w = World(Params(citizens=20_000, seed=3, sectors=True, fintech=True)).calibrate(60)
    assert max(r["audit_error"] for r in w.history) < 1e-9


MAIN = {'price': 1.6192546399036367, 'gdp': 119040166.1564095, 'output': 85481673.25611576, 'unemployment': 0.0, 'household_debt': 0.4152670350106304, 'investment': 2662941.62601597, 'firm_debt': 0.12016646661152172, 'missed': 0.012808783165599268, 'capital': 0.18066818515341587, 'confidence': 0.9938096085795008, 'gov_debt': 0.16107265721780878}


# ---------------------------------------------- together with the other features
TOGETHER = [dict(oil_price=1.0), dict(oil_price=-0.5), dict(world_demand=-0.3), dict(rupee_shock=0.3), dict(rain_shortfall=0.5),
            dict(pandemic=3.0, lockdown=0.8), dict(min_wage=15000.0), dict(sales_tax=0.2), dict(sales_tax=0.0),
            dict(public_jobs=0.05), dict(import_tariff=0.5), dict(capital_outflow=0.05)]


@pytest.fixture(scope="module")
def everything():
    return World(Params(citizens=20_000, seed=4, sectors=True, people=True, fintech=True)).calibrate(120)


@pytest.mark.parametrize("change", TOGETHER, ids=str)
def test_books_balance_with_other_features(everything, change):
    rows = run(everything, 18, **change)[1]
    assert all(np.isfinite(v) for r in rows for v in r.values() if v is not None)


@pytest.mark.parametrize("change", [dict(oil_price=0.5), dict(sales_tax=0.18), dict(rupee_shock=0.2)], ids=str)
def test_cost_shocks_are_counted_once(base, change):
    """With wages and shortages held still, a cost shock should add as much to prices with the supply chain as without."""
    plain = World(Params(citizens=40_000, seed=1)).calibrate(240)
    still = dict(wage_slope=0, price_reaction=0, shortage_pricing=0)
    def rise(w): return run(w, 30, **still, **change)[1][-1]["price"] / run(w, 30, **still)[1][-1]["price"] - 1
    a, b = rise(base), rise(plain)
    print(change, a, b)
    assert b > 0 and a == pytest.approx(b, rel=0.35)
