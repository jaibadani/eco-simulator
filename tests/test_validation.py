import numpy as np, pytest
from eco import Params, World
from eco import validation as v


def test_every_target_has_a_source_a_kind_and_a_range():
    assert len({t.key for t in v.TARGETS}) == len(v.TARGETS)
    for t in v.TARGETS:
        assert t.source.startswith("https://") and t.kind in ("INPUT", "TUNED", "TEST") and t.low < t.high


def test_inequality_measures_on_known_cases():
    one = np.ones(10)
    assert v.gini(one, one) == pytest.approx(0)
    assert v.gini(np.r_[np.zeros(9), 1.0], one) == pytest.approx(0.9)
    assert v.share(one, one, 0, .2) == pytest.approx(0.2)
    assert v.share(np.r_[np.ones(5), 3 * np.ones(5)], one, .5, 1) == pytest.approx(0.75)


def test_rate_paths_return_to_normal():
    gap, rule = 0.01, []
    for q in range(12): rule.append(gap); gap = v.next_gap("rule", gap, q, 0, 0)
    assert np.all(np.diff(rule) < 0) and rule[-1] < 0.003
    assert v.next_gap("snap", 0.01, 0, 0, 0) == 0
    assert v.next_gap("line", 0.01, 7, 0, 0) == 0 and v.next_gap("line", 0.01, 3, 0, 0) == pytest.approx(0.005)
    assert v.next_gap("rule", 0.01, 0, -0.01, -0.01) < v.next_gap("rule", 0.01, 0, 0, 0)   # a slump brings cuts


def test_verdicts():
    assert v.judge(5, 0, 4, 6) == "in range" and v.judge(3, 0.5, 4, 6) == "too low"
    assert v.judge(3.8, 0.5, 4, 6) == "close" and v.judge(np.nan, 0, 4, 6) == "not measured"
    assert v.judge(-0.8, 0.1, -0.4, -0.35) == "too strong" and v.judge(-0.1, 0.1, -0.4, -0.35) == "too weak"


def test_settings_keep_their_type():
    assert v.parse(["wage_slope=1", "banks=10", "fintech=true"]) == dict(wage_slope=1.0, banks=10, fintech=True)
    with pytest.raises(SystemExit): v.parse(["no_such_dial=1"])


def test_whole_check_runs_and_leaves_the_world_alone():
    out, curves, errors = v.one((0, 20_000, "rule", 240, 0, {}))
    assert not errors and len(curves) == 3
    rows, _, _ = v.summarise([(out, curves, errors)])
    assert [r["key"] for r in rows if r["verdict"] == "not measured"] == []
    base = World(Params(citizens=8_000, seed=2)).calibrate(120)
    twin = base.branch()
    v.calm_facts(base); v.cut_facts(base); v.shock(base, quarters=2)
    assert base.step() == twin.step()


def test_broken_check_is_reported(monkeypatch):
    monkeypatch.setattr(v, "cut_facts", lambda base: 1 / 0)
    out, _, errors = v.one((0, 8_000, "snap", 60, 0, {}))
    assert "ZeroDivisionError" in errors[0] and "cut_old_loans" not in out and "gini" in out


def test_partial_pass_through_softens_only_new_household_loans():
    base = World(Params(citizens=20_000, seed=1)).calibrate(120)
    full, part = base.branch(), base.branch()
    part.p.pass_through = 0.7
    assert full.branch().step(0.055) == part.branch().step(0.055)      # no rate change, no difference
    for w in (full, part): w.step(0.095)
    new = lambda w: w.pers_rate[(w.pers_n == w.p.personal_term) & (w.barred == 0)].max()
    assert new(full) == pytest.approx(0.095 + base.p.personal_margin)
    assert new(part) == pytest.approx(0.055 + 0.7 * 0.04 + base.p.personal_margin)
