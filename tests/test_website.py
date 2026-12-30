"""The website must show what the model produced."""
import csv, json, math, pathlib, re
import numpy as np, pytest
from eco import Params, World, web_data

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


def test_effects_match_the_experiment():
    """The rate-rise experiment is separate code. Both must give the same answer."""
    d = rows("rate_rise.csv")
    if len({r["seed"] for r in d}) != DATA["seeds"]: pytest.skip("a rough build, not the final one")
    for to in (0.06, 0.075, 0.095):
        got = []
        for seed in {r["seed"] for r in d}:
            pick = lambda x: [float(r["missed_households"]) for r in d if r["seed"] == seed and abs(float(r["repo_to"]) - x) < 1e-9 and 12 < int(r["month"]) <= 24]
            got.append(sum(a / b - 1 for a, b in zip(pick(to), pick(0.055))) / 12 * 100)
        assert find({"repo": to})[0]["year2"][0] == pytest.approx(sum(got) / len(got), abs=0.01)


def test_every_setting_has_a_run_and_the_normal_one_does_not():
    for v in DATA["levers"]:
        assert v["default"] in v["values"] and v["explain"] and v["source"]
        for x, r, d in zip(v["values"], v["runs"], DETAIL[v["param"]]):
            assert (r is None) == (d is None) == (x == v["default"])


def test_yearly_figures_agree_with_the_monthly_detail():
    pairs = [(r, d) for v in DATA["levers"] for r, d in zip(v["runs"], DETAIL[v["param"]]) if r]
    pairs += list(zip([s["run"] for s in DATA["scenarios"]], DETAIL["_scenarios"]))
    for r, d in pairs:
        for j in range(len(KEYS)): assert r["year2"][j] == pytest.approx(np.mean(d["effect"][j][12:24]), abs=0.01)


def test_estimates_for_mixes_are_honest():
    """Shown estimates are plain sums, and the page's stated range holds for at least 85% of the test mixes."""
    share, inside, count = DATA["mixes"]["share"], 0, 0
    for t in DATA["mixes"]["tests"]:
        parts = find(t["set"])
        for j, kind in enumerate(DATA["kinds"][:len(KEYS)]):
            total = sum(p["year2"][j] for p in parts)
            if kind == "percent": total = max(total, -100)
            assert t["guess"][j] == pytest.approx(total, abs=0.01)
            size = sum(abs(p["year2"][j]) + p["year2_error"][j] for p in parts)
            inside += abs(t["guess"][j] - t["model"][j]) <= math.hypot(*(p["year2_error"][j] for p in parts)) + share[j] * size + 0.01; count += 1
    assert inside / count > 0.85


def test_figures_in_the_why_section_match_the_results():
    d = rows("by_channel.csv")
    calm = {(r["seed"], r["month"]): float(r["missed_households"]) for r in d if r["route"] == "calm"}
    for route in ("all", "credit", "firms", "emi", "money"):
        x = [float(r["missed_households"]) / calm[r["seed"], r["month"]] - 1 for r in d if r["route"] == route and 12 < int(r["month"]) <= 24]
        assert DATA["routes"][route] == pytest.approx(sum(x) / len(x) * 100, abs=0.01)


def test_credit_numbers_match():
    assert DATA["credit"] == json.loads((ROOT / "results/credit_model.json").read_text())


@pytest.fixture(scope="module")
def calm():
    return World(Params(citizens=40_000, seed=1, **web_data.load(ROOT)["world"])).calibrate(240)


def test_recording_does_not_disturb_the_world(calm):
    a, b = calm.branch(), calm.branch()
    for _ in range(3):
        x, y = a.step(), web_data.month(b, None)
        assert all(y[k] == x[k] for k in x)


def test_money_flows_are_what_moved(calm):
    """Check the recorded flows against the government's and households' own accounts."""
    w = calm.branch(); level = lambda: w.price @ w.weight / (1 + w.p.markup)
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
