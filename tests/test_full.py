"""The full economy, with every feature on at once."""
import glob, json
import numpy as np, pytest
from eco import FULL, Params, full_world
from eco import full_experiment as fx

def read(f):
    d = json.load(open(f))
    return d["levers"] if isinstance(d, dict) else d


ALL = [x for f in sorted(glob.glob("docs/features/*.levers.json")) for x in read(f)]
LEVERS = [x for x in ALL if x["param"] not in FULL or x["param"] == "pass_through"]


@pytest.fixture(scope="module")
def base(): return full_world(citizens=15_000, seed=4, fintech=True)


def test_levers_are_real_and_listed_once():
    names = [x["param"] for x in LEVERS]
    assert len(set(names)) == len(names) and len(names) > 110
    for x in LEVERS: assert hasattr(Params(), x["param"]), x["param"]


def test_calm_world_is_near_india():
    u = []
    for s in range(3):
        w = full_world(citizens=30_000, seed=s); u.append(np.mean([w.step()["unemployment"] for _ in range(36)]))
    assert 0.035 < np.mean(u) < 0.07


@pytest.mark.parametrize("lever", LEVERS, ids=[x["param"] for x in LEVERS])
def test_money_adds_up_at_both_ends_of_every_lever(base, lever):
    for v in (lever["values"][0], lever["values"][-1]):
        w = base.branch(); setattr(w.p, lever["param"], v)
        for _ in range(8):
            r = w.step()
            assert r["audit_error"] < 1e-9 and np.isfinite([r["output"], r["price"], r["unemployment"]]).all()


@pytest.mark.parametrize("seed", range(12))
def test_random_mixes_of_levers(base, seed):
    g = np.random.default_rng(seed); w = base.branch()
    for i in g.choice(len(LEVERS), 12, replace=False):
        setattr(w.p, LEVERS[i]["param"], LEVERS[i]["values"][g.integers(len(LEVERS[i]["values"]))])
    for _ in range(24):
        r = w.step(None if w.p.rbi_rule else 0.02 + 0.1 * g.random())
        assert r["audit_error"] < 1e-9 and r["output"] > 0 and np.isfinite(r["price"])


def test_a_copy_without_a_change_stays_identical(base):
    a, b = base.branch(), base.branch()
    for _ in range(6): assert a.step() == pytest.approx(b.step(), nan_ok=True)


def test_every_planned_change_runs(base):
    for what in fx.PLAN.values():
        w = base.branch(); repo = fx.change(w, what)
        for _ in range(3): assert w.step(repo)["audit_error"] < 1e-9


def test_extra_public_spending_raises_output_and_dear_oil_does_not_sink_energy_firms():
    # small worlds are too noisy after the second year, see eco.full_experiment for the full measurement
    up, jobless, energy = [], [], []
    for s in range(4):
        w = full_world(citizens=30_000, seed=50 + s); a, b, c = w.branch(), w.branch(), w.branch()
        b.p.extra_spending, c.p.oil_price = 0.01, 0.5
        A, B, C = ([x.step() for _ in range(36)] for x in (a, b, c))
        mean = lambda rows, k: np.mean([r[k] for r in rows])
        up.append(mean(B[:12], "output") / mean(A[:12], "output") - 1)
        jobless.append(mean(B[:24], "unemployment") - mean(A[:24], "unemployment"))
        energy.append(mean(C[24:], "price_energy") / mean(A[24:], "price_energy"))
    assert np.mean(up) > 0 and np.mean(jobless) < 0 and np.mean(energy) < 1.5
