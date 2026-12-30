import numpy as np, pytest
from eco import Params, World
from eco.credit import collect, load


@pytest.fixture(scope="module")
def base():
    return World(Params(citizens=40_000, seed=3, fintech=True)).calibrate(120)


def test_money_adds_up_with_lenders(base):
    assert max(r["audit_error"] for r in base.history) < 1e-9
    assert base.fin.sum() > 0


def test_lenders_books_balance(base):
    lent = np.bincount(base.h_lender, base.fin, base.N)
    assert np.allclose(lent + base.l_dep, base.l_loan + base.l_equity, atol=1)


def test_higher_cutoff_approves_fewer(base):
    def share(cut):
        w = base.branch(); w.p.score_cutoff = cut
        rows = [w.step() for _ in range(12)]
        return sum(r["fin_approved"] for r in rows) / sum(r["fin_applied"] for r in rows)
    assert share(0) > share(700) > share(800)


def test_missed_emi_lowers_the_score(base):
    w = base.branch(); w.score[:] = 750
    missed = np.zeros(w.H, bool); missed[:10] = True
    w._update_scores(missed, np.ones(w.H, bool))
    assert (w.score[:10] < 750).all() and (w.score[10:] > 750).all()


def test_broke_lender_costs_its_bank_and_books_balance(base):
    w = base.branch(); w.step()
    n = int(np.argmax(w.l_loan)); mine = (w.h_lender == n) & (w.fin > 0)
    loss = w.fin[mine].sum(); w.fin[mine] = 0; w.l_equity[n] -= loss
    before = w.equity[w.l_bank[n]]
    w.pay_h(w.owner * w._close_fintech_month(0.0))      # the month's payout goes to the owners
    assert w._l_failures == 1 and w.equity[w.l_bank[n]] < before
    w.audit()


def test_model_ranks_risk_in_a_world_it_never_saw():
    x, y, _ = collect(99, 40_000); m = load()
    risk = (x - m["mean"]) / m["scale"] @ m["weights"]
    auc = lambda s: (s[y == 1][:, None] > s[y == 0][None]).mean() + .5 * (s[y == 1][:, None] == s[y == 0][None]).mean()
    assert auc(risk) > 0.8 and auc(risk) > auc(-x[:, 0])
