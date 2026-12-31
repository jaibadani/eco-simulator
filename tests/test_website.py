"""The website must show what the model produced."""
import csv, json, pathlib, re
import numpy as np, pytest
from eco import full_experiment, full_world, validation, web_data

ROOT = pathlib.Path(__file__).parent.parent
read = lambda path: json.loads(re.split(r"=", path.read_text(encoding="utf-8"), maxsplit=1)[1].rstrip().rstrip(";"))
DATA = read(ROOT / "web/data.js")
DETAIL = {p.stem: json.loads(p.read_text(encoding="utf-8").split("]=", 1)[1].rstrip().rstrip(";")) for p in (ROOT / "web/data").glob("*.js")}
LEVERS = {v["param"]: v for v in DATA["levers"]}
KEYS = [m["key"] for m in DATA["metrics"]]


def rows(name): return list(csv.DictReader(open(ROOT / "results" / name)))


def find(change): return [LEVERS[p]["runs"][LEVERS[p]["values"].index(x)] for p, x in change.items()]


def test_data_was_built_from_the_current_lever_lists():
    spec = web_data.load(ROOT)
    assert [(v["param"], v["values"], v["needs"]) for v in spec["levers"]] == [(v["param"], v["values"], v["needs"]) for v in DATA["levers"]]
    assert [s["name"] for s in spec["scenarios"]] == [s["name"] for s in DATA["scenarios"]]


@pytest.mark.parametrize("name, change", [("Repo rate 9.5%", {"repo": 0.095}), ("Oil 50% dearer", {"oil_price": 0.5}), ("One bank fails", {"bank_loss": 1.5}),
    ("Home prices fall 30%", {"home_crash": 0.3}), ("Share prices fall 40%", {"share_crash": 0.4}), ("Pension Rs 1,000 a month", {"pension": 1000.0})])
def test_scenarios_match_the_experiment(calm, name, change):
    """The table of big changes is separate code. Both must move the world in the same way."""
    a = calm.branch(); rate = full_experiment.change(a, full_experiment.PLAN[name])
    b, repo = web_data.branch_with(calm, change, {v["param"]: v["how"] for v in web_data.load(ROOT)["levers"]})
    for _ in range(4):
        x, y = a.step(rate), web_data.month(b, repo)
        assert all(x[k] == y[k] for k in ("output", "price", "missed_households", "failures"))


def test_every_setting_has_a_run_and_the_normal_one_does_not():
    for v in DATA["levers"]:
        assert v["default"] in v["values"] and v["explain"] and v["source"]
        for x, r, d in zip(v["values"], v["runs"], DETAIL[v["param"]]):
            assert (r is None) == (d is None) == (x == v["default"])


def test_yearly_figures_agree_with_the_monthly_detail():
    pairs = [(r, d) for v in DATA["levers"] for r, d in zip(v["runs"], DETAIL[v["param"]]) if r]
    pairs += list(zip([s["run"] for s in DATA["scenarios"]], DETAIL["_scenarios"]))
    for r, d in pairs:
        assert np.array(r["mean"])[:, :len(KEYS)] == pytest.approx(np.array(d["effect"]).reshape(len(KEYS), -1, 12).mean(2).T, abs=0.01)


def test_estimates_for_mixes_are_honest():
    """Shown estimates are plain sums, and the page's stated range holds for at least 85% of the test mixes."""
    n, inside, percent = len(KEYS), [], np.array(DATA["kinds"][:len(KEYS)]) == "percent"
    for t in DATA["mixes"]["tests"]:
        mean, error = (np.array([p[k] for p in find(t["set"])])[:, :, :n] for k in ("mean", "error"))
        total = np.where(percent, np.maximum(mean.sum(0), -100), mean.sum(0))
        assert np.array(t["guess"]) == pytest.approx(total, abs=0.01)
        width = np.hypot.reduce(error, 0) + np.array(DATA["mixes"]["share"]) * (np.abs(mean) + error).sum(0)
        inside.append(np.abs(total - np.array(t["model"])) <= width + 0.01)
    assert np.mean(inside) > 0.85


def test_routes_of_a_rate_rise_end_at_the_same_total():
    """The section on routes uses its own runs. With every route open they must equal the lever's run."""
    assert DATA["routes"]["all"] == pytest.approx(find({"repo": DATA["route_rate"]})[0]["mean"][1][KEYS.index("missed_households")], abs=0.011)


def test_checks_against_published_figures_are_all_shown():
    assert [(c["label"], c["low"], c["high"]) for c in DATA["checks"]] == [(t.label, round(t.low, 3), round(t.high, 3)) for t in validation.TARGETS]
    assert all(np.isfinite(c["eco"]) for c in DATA["checks"])


def test_credit_numbers_match():
    assert DATA["credit"] == json.loads((ROOT / "results/credit_model.json").read_text())


@pytest.fixture(scope="module")
def calm():
    return full_world(citizens=30_000, seed=1, **web_data.load(ROOT)["world"])


def test_recording_does_not_disturb_the_world(calm):
    a, b = calm.branch(), calm.branch()
    for _ in range(3):
        x, y = a.step(), web_data.month(b, None)
        assert all(y[k] == x[k] for k in x)


def test_money_flows_are_what_moved(calm):
    """Check the recorded flows against the government's and households' own accounts."""
    w = calm.branch(); level = lambda: w.price @ w.weight / (1 + w.p.markup) / w.tech
    wages, late = w.wage_index, w.repo_path[-w.p.rate_lag]
    r = web_data.month(w, None)
    assert r["flow_wages"] * level() == pytest.approx(w.skill[w.job >= 0].sum() * wages)
    assert 0 < r["flow_income_tax"] < r["flow_wages"] and 0 < r["flow_emi"] * level() <= w.last_due.sum()
    assert r["flow_firm_interest"] * level() == pytest.approx(w.f_loan.sum() * (late + w.p.firm_margin) / 12)


def test_moving_a_lever_leaves_the_calm_world_alone(calm):
    how = {v["param"]: v["how"] for v in DATA["levers"]}
    before = (calm.public, calm.p.transfer)
    w, repo = web_data.branch_with(calm, {"public": 1.1, "transfer": 0, "repo": 0.07}, how)
    assert repo == 0.07 and w.p.transfer == 0 and w.public == pytest.approx(calm.public * 1.1)
    assert (calm.public, calm.p.transfer) == before


def make(tmp_path, feature):
    (tmp_path / "web").mkdir(); (tmp_path / "docs/features").mkdir(parents=True)
    (tmp_path / "web/levers.json").write_text((ROOT / "web/levers.json").read_text(encoding="utf-8"), encoding="utf-8")
    (tmp_path / "docs/features/x.levers.json").write_text(json.dumps(feature))
    return tmp_path


def test_a_new_lever_needs_only_a_list(tmp_path):
    new = dict(param="home_margin", label="Home loan mark-up", group="Banks", default=0.025, low=0.01, high=0.05, explain="Test.", needs={"repo": 0.075})
    spec = web_data.load(make(tmp_path, dict(levers=[new], outputs=[dict(key="advances", label="Advances", scale=100)])))
    v = next(v for v in spec["levers"] if v["param"] == "home_margin")
    assert v["values"] == [0.01, 0.0175, 0.025, 0.0375, 0.05] and v["needs"] == {"repo": 0.075}
    assert spec["metrics"][-1]["kind"] == "points"


@pytest.mark.parametrize("wrong", [dict(param="nonsense"), dict(default=0.5), dict(needs={"repo": 0.0123})])
def test_mistakes_in_a_list_are_reported(tmp_path, wrong):
    new = {**dict(param="home_margin", label="A", group="Banks", default=0.025, values=[0.01, 0.025], explain="Test."), **wrong}
    with pytest.raises(SystemExit): web_data.load(make(tmp_path, dict(levers=[new])))
