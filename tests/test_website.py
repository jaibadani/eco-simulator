"""The website must show what the model produced."""
import csv, json, pathlib
import pytest

ROOT = pathlib.Path(__file__).parent.parent
DATA = json.loads((ROOT / "web/data.js").read_text()[len("window.ECO="):].rstrip().rstrip(";"))


def rows(name): return list(csv.DictReader(open(ROOT / "results" / name)))


def test_effects_match_the_experiment():
    d = rows("rate_rise.csv")
    for to in (0.06, 0.075, 0.095):
        got = []
        for seed in {r["seed"] for r in d}:
            pick = lambda x: [float(r["missed_households"]) for r in d if r["seed"] == seed and abs(float(r["repo_to"]) - x) < 1e-9 and 12 < int(r["month"]) <= 24]
            got.append(sum(a / b - 1 for a, b in zip(pick(to), pick(0.055))) / 12 * 100)
        assert DATA["year2"][DATA["rates"].index(round(to * 100, 2))][0] == pytest.approx(sum(got) / len(got), abs=0.01)


def test_no_change_means_no_effect():
    calm = DATA["rates"].index(5.5)
    assert not any(any(m) for m in DATA["effect"][calm]) and not any(DATA["groups"][calm])


def test_routes_on_the_page_match_the_results():
    page = (ROOT / "web/app.js").read_text()
    d = rows("by_channel.csv")
    calm = {(r["seed"], r["month"]): float(r["missed_households"]) for r in d if r["route"] == "calm"}
    for route, label in (("all", "All together"), ("credit", "Smaller new loans"), ("firms", "Firms invest less"), ("emi", "Higher EMIs on old loans"), ("money", "Savers earn more")):
        x = [float(r["missed_households"]) / calm[r["seed"], r["month"]] - 1 for r in d if r["route"] == route and 12 < int(r["month"]) <= 24]
        shown = float(page.split(f"['{label}', ")[1].split("]")[0])
        assert shown == pytest.approx(sum(x) / len(x) * 100, abs=0.15)


def test_credit_numbers_match():
    assert DATA["credit"] == json.loads((ROOT / "results/credit_model.json").read_text())
