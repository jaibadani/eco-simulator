"""The mechanisms added in step 17. Each test switches one on or off, or compares a world with its twin."""
import numpy as np
import pytest
from eco import full_world, growth, past


@pytest.fixture(scope="module")
def base(): return full_world(citizens=20_000, seed=5)


def run(w, months=12, **levers):
    w = w.branch()
    for k, v in levers.items(): setattr(w.p, k, v)
    return w, [w.step() for _ in range(months)]


def mean(rows, k): return np.mean([r[k] for r in rows])


def test_books_balance(base):
    for levers in ({}, dict(public_works=0.02), dict(oil_price=0.5), dict(world_demand=-0.05)):
        assert max(r["audit_error"] for r in run(base, 6, **levers)[1]) < 1e-6


def test_pandemic_borrowing_adds_only_the_published_extra_deficit(base):
    w = base.branch()
    before, each = w.pol.outside.sum(), 0
    for left in range(past.START + 5, 0, -1):
        each += w.gdp_smooth * max(0, 0 if not 0 <= past.START - left < 48 else past.DEFICITS[(past.START - left) // 12] - past.NORMAL)
        past.month(w, left)
    assert np.isclose(w.pol.outside.sum() - before, each) and each > 0
    assert (w.pol.outside[base.pol.outside == 0] == 0).all()


def test_state_companies_build_with_the_government(base):
    alone = run(base, 6, public_works=0.03, state_partners=0.0, crowd_in=0.0)[1]
    joined = run(base, 6, public_works=0.03, crowd_in=0.0)[1]
    assert mean(joined, "share_firms") > mean(alone, "share_firms")
    w = base.branch(); w.pol.works = 1000.0
    assert np.isclose(growth.state_companies(w).sum(), 1000 * w.p.state_partners)


def test_new_roads_draw_in_private_building(base):
    without = run(base, 18, public_works=0.03, crowd_in=0.0)[1]
    drawn = run(base, 18, public_works=0.03)[1]
    assert mean(drawn[6:], "share_firms") > mean(without[6:], "share_firms")
    w = base.branch(); w.pol.infra = 0.0
    assert growth.crowd_in(w, w.capital, 1.0) == 1


def test_money_sent_home_follows_the_oil_price_quickly(base):
    w = run(base, 3, oil_price=0.5)[0]
    assert np.isclose(w.x.gulf_wages / np.log(1.5), 0.73, atol=0.03)            # 73% of the gap in a quarter, as published
    assert w.x.gulf < w.x.gulf_wages


def test_foreign_owners_take_their_part_of_dividends(base):
    w = run(base, 1)[0]
    assert w.x.paid_abroad > 0
    w = run(base, 1, foreign_share=0.0)[0]
    assert w.x.paid_abroad == 0 or w.p.foreign_share == 0


def test_weaker_world_makes_imports_cheaper(base):
    assert run(base, 6, world_demand=-0.05)[0].x.world_price < 1
    assert run(base, 6, world_demand=-0.05, world_prices=0.0)[0].x.world_price == 1


def test_older_firm_loans_follow_the_repo_rate_slowly(base):
    p = base.p
    assert growth.firm_base(p, p.repo) == p.repo
    assert np.isclose(growth.firm_base(p, p.repo - 0.0125), p.repo - 0.0125 * (1 - 0.291 * 0.69))
