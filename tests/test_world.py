import numpy as np, pytest
from eco import Params, World


@pytest.fixture(scope="module")
def calm():
    return World(Params(citizens=40_000, seed=1)).calibrate(240)


def test_money_adds_up_every_month(calm):
    assert len(calm.history) == 240
    assert max(r["audit_error"] for r in calm.history) < 1e-9


def test_audit_notices_created_money(calm):
    w = calm.branch()
    w.dep[0] += 1000
    with pytest.raises(AssertionError):
        w.audit(tol=1e-9)


def test_calm_world_stays_calm_for_ten_years(calm):
    w = calm.branch()
    rows = [w.step() for _ in range(120)]
    assert 0.02 < min(r["unemployment"] for r in rows) and max(r["unemployment"] for r in rows) < 0.10
    assert sum(r["failures"] for r in rows) == 0
    inflation = (rows[-1]["price"] / rows[0]["price"]) ** (12 / 119) - 1
    assert 0.01 < inflation < 0.07


def test_start_matches_published_figures(calm):
    last = calm.history[-24:]
    mean = lambda k: np.mean([r[k] for r in last])
    assert mean("unemployment") == pytest.approx(0.047, abs=0.015)
    assert mean("household_debt") == pytest.approx(0.455, abs=0.03)
    assert mean("bad_loans") == pytest.approx(0.018, abs=0.008)


def test_no_shock_means_no_difference(calm):
    a, b = calm.branch(), calm.branch()
    assert [a.step() for _ in range(6)] == [b.step(calm.repo_path[-1]) for _ in range(6)]


def test_failed_bank_hits_its_lenders_and_books_still_balance(calm):
    w = calm.branch()
    b = int(np.argmax(w.interbank.sum(0)))
    lenders = np.flatnonzero(w.interbank[:, b])
    hit = 1.5 * w.equity[b]
    w.equity[b] -= hit; w.bond[b] -= hit       # its bonds turn out to be worthless
    before = w.equity.copy()
    assert w._bank_failures() >= 1
    assert (w.equity[lenders] < before[lenders]).any()
    w.audit()
