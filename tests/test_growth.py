"""Real growth, building, long-term savings and late payments."""
import numpy as np, pytest
from eco import FULL, Params, World, full_world
from eco.growth import share_large_losses


@pytest.fixture(scope="module")
def base(): return full_world(citizens=30_000, seed=2)


def test_real_output_grows_and_prices_do_not_run_away(base):
    w = base.branch(); rows = [w.step() for _ in range(60)]
    year = lambda k, i: np.mean([r[k] for r in rows[12 * i:12 * i + 12]])
    assert 0.045 < (year("output", 4) / year("output", 0)) ** 0.25 - 1 < 0.085
    assert 0.02 < (year("price", 4) / year("price", 0)) ** 0.25 - 1 < 0.06


def test_spending_is_split_as_in_india(base):
    w = base.branch(); rows = [w.step() for _ in range(24)]
    mean = lambda k: np.mean([r[k] for r in rows])
    assert 0.51 < mean("share_consumption") < 0.63 and 0.28 < mean("share_investment") < 0.36 and 0.09 < mean("share_public") < 0.13
    assert abs(mean("outside_savings") - 0.5) < 0.08


def test_growth_off_means_nothing_new_happens():
    w = World(Params(citizens=8_000, seed=1, sectors=True, finance=True, people=True)).calibrate(24)
    r = w.step()
    assert w.tech == 1 and r["share_state"] == 0 and w.pol.outside.sum() == 0 and w.thrift == 1


def test_savings_outside_banks_are_owed_by_the_state(base):
    w = base.branch(); before, debt = w.pol.outside.sum(), w.gov_cash
    r = w.step()
    assert r["audit_error"] < 1e-9 and w.pol.outside.min() >= 0 and w.pol.outside.sum() > before


def test_more_late_payers_resuming_means_fewer_bad_loans(base):
    a, b = base.branch(), base.branch(); b.p.late_cure = 0.7
    A, B = ([w.step()["bad_loans"] for _ in range(12)] for w in (a, b))
    assert np.mean(B[6:]) < np.mean(A[6:])


def test_a_large_loss_is_shared_and_no_money_is_made(base):
    w = base.branch(); loss = np.zeros(w.F); loss[0] = w.equity.sum() * 0.3
    b, before, total = w.f_bank[0], w.equity.copy(), w.equity.sum()
    w.equity[b] -= loss[0]; w.f_loan[0] += loss[0]; w.f_loan[0] -= loss[0]
    share_large_losses(w, loss)
    assert w.equity.sum() == pytest.approx(total - loss[0]) and w.equity[b] > before[b] - loss[0] and (w.equity[np.arange(w.B) != b] < before[np.arange(w.B) != b]).all()
