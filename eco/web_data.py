"""Everything the website shows, computed by the model.   python -m eco.web_data

The controls come from one list: `web/levers.json`, plus any `docs/features/*.levers.json` added
by other features. The page and this script both use it, so a new lever needs no new code.
See docs/features/web.md for the format.

Every setting of every lever is run on its own, every ready-made scenario is run whole, and random
mixes are run to measure how far off the page is when it adds separate effects together.
    --seeds 4     a quick rough build, for checking levers
    --keep DIR    save finished worlds, so a stopped build can carry on
    --words       put new labels and explanations into data.js without running the model
    --check       only read the lever files and report mistakes
"""
import argparse, base64, csv, glob, hashlib, json, os, pickle, time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")       # worlds already run side by side; more threads only get in each other's way
from concurrent.futures import ProcessPoolExecutor
from dataclasses import fields
import numpy as np
from . import validation
from .finance import crash_homes, crash_shares, hit_bank
from .full import AGEING, FULL, MONTHS as CALM, full_params, full_world
from .growth import firm_base, trend_now
from .params import Params
from .world import ALL

MONTHS, SEEDS, SAMPLE, MIXES = 36, 24, 900, 40
SWITCHES = ("people", "open_economy", "sectors", "finance", "fintech")      # always on here, so not levers
SHOCKS = {"home_crash": crash_homes, "share_crash": crash_shares, "bank_loss": hit_bank}   # happen once, at the start
ROUTE_RATE = 0.095


# ------------------------------------------------------------------ the list of levers
def five(low, default, high):
    return sorted({low, round((low + default) / 2, 9), default, round((default + high) / 2, 9), high})


def join(old, new):
    """A feature that improves an existing lever replaces its text and default, and adds to its values."""
    values = old["values"] + [x for x in new["values"] if x not in old["values"]]
    return {**old, **new, "values": sorted(values)}


def load(root="."):
    """One specification from the website's own list and every feature's list."""
    spec = json.load(open(os.path.join(root, "web/levers.json"), encoding="utf-8"))
    rename = lambda x: spec.get("rename", {}).get(x, x)
    same, over, levers, metrics = spec.get("same_as", {}), spec.get("overrides", {}), {}, {}
    lists = [spec] + [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(os.path.join(root, "docs/features/*.levers.json")))]
    for one in lists:
        if one is not spec:
            switch = one.get("switch", {})                  # a feature that is off by default names what turns it on
            spec["world"].update({**one.get("world", {}), **(switch if isinstance(switch, dict) else {switch: True})})
            for k in ("links", "nodes", "scenarios"): spec[k] += one.get(k, [])
        for v in one["levers"]:
            if v["param"] in same or v["param"] in SWITCHES: continue
            v = dict(v, group=rename(v["group"]))
            if "values" not in v: v["values"] = five(v["low"], v["default"], v["high"])
            levers[v["param"]] = join(levers[v["param"]], v) if v["param"] in levers else v
        for m in one.get("outputs", one.get("metrics", []) if one is spec else []):
            metrics[m["key"]] = {**metrics.get(m["key"], {}), **m}
    spec["levers"], spec["metrics"] = list(levers.values()), list(metrics.values())
    names, errors = {f.name for f in fields(Params)}, []
    spec["world"].update({k: True for k in SWITCHES})
    for v in spec["levers"]:
        if v["param"] in FULL:                               # the final calibration chose another normal value
            v["default"] = FULL[v["param"]]; v["values"] = sorted({*v["values"], v["default"]})
        for k, x in {"how": "param", "scale": 1, "unit": "", "source": "Guess", "needs": {}, **over.get(v["param"], {})}.items():
            if k in over.get(v["param"], {}): v[k] = x
            else: v.setdefault(k, x)
        # what a lever needs is either part of the world (then every world has it) or another lever
        for k in list(v["needs"]):
            if k in same: v["needs"][same[k]["param"]] = round(v["needs"].pop(k) + same[k]["add"], 6)
            elif k not in levers: spec["world"][k] = v["needs"].pop(k)
        v.setdefault("digits", next((d for d in range(4) if all(abs(round(x * v["scale"], d) - x * v["scale"]) < 1e-9 for x in v["values"])), 3))
        if v["group"] not in spec["groups"]: spec["groups"].append(v["group"])
        if v["default"] not in v["values"]: errors.append(f"{v['param']}: the default is not among its values")
        if len(v["values"]) < 2: errors.append(f"{v['param']}: give at least two values")
    if not set(spec["world"]) <= names: raise SystemExit(f"No such parameters in eco/params.py: {sorted(set(spec['world']) - names)}")
    defaults = full_params(**spec["world"])
    for v in spec["levers"]:
        if v["how"] == "param" and v["param"] not in names: errors.append(f"{v['param']}: no such parameter in eco/params.py")
        elif v["how"] == "shock" and v["param"] not in SHOCKS: errors.append(f"{v['param']}: no such shock in eco/web_data.py")
        elif v["how"] in ("param", "repo") and getattr(defaults, v["param"]) != v["default"]:
            errors.append(f"{v['param']}: default {v['default']} differs from the model's {getattr(defaults, v['param'])}")
    for m in spec["metrics"]:
        m.update(spec["metric_text"].get(m["key"], {}))
        if m["key"] in spec["main"]: m["main"] = spec["main"].index(m["key"]) + 1       # the first ten on the page, in this order
        m.setdefault("long", m["label"]); m.setdefault("good", "none")
        m.setdefault("kind", "points" if m.get("scale") == 100 else "percent")
    spec["scenarios"] = [s for s in spec["scenarios"] if set(s["set"]) <= set(levers)]   # some wait for a feature
    known = {v["param"]: v["values"] for v in spec["levers"]}
    for name, change in [("scenario " + s["name"], s["set"]) for s in spec["scenarios"]] + [(v["param"] + " needs", v["needs"]) for v in spec["levers"]]:
        errors += [f"{name}: {p}={x} is not a tested value" for p, x in change.items() if x not in known.get(p, [])]
    spec["links"] = [dict(l, **{"from": rename(l["from"]), "to": rename(l["to"])}) for l in spec["links"]]
    spec["links"] = [l for l in spec["links"] if l["from"] and l["to"] and l["from"] != l["to"]]
    ends = {l[e] for l in spec["links"] for e in ("from", "to")}
    placed = {n["id"] for n in spec["nodes"]}
    errors += [f"network: add a position for {e} under \"nodes\"" for e in sorted(ends - placed)]
    spec["nodes"] = [n for n in spec["nodes"] if n["id"] in ends]
    if errors: raise SystemExit("Lever files have mistakes:\n  " + "\n  ".join(errors))
    return spec


def columns(spec):
    """Every series to record: the measures, then the flows between sectors that are not measures too."""
    cols = [(m["key"], m["kind"]) for m in spec["metrics"]]
    have = {k for k, _ in cols}
    return cols + [(l["key"], l.get("kind", "percent")) for l in spec["links"] if l.get("key") and l["key"] not in have]


# ------------------------------------------------------------------ running the model
def branch_with(base, change, how):
    """A copy of the calm world with some levers moved. Returns it with the repo rate to hold."""
    w, repo = base.branch(), None
    for k, x in change.items():
        if how[k] == "repo": repo = x
        elif how[k] == "shock": SHOCKS[k](w, x)
        elif how[k] == "multiply": setattr(w, k, getattr(w, k) * x)
        else: setattr(w.p, k, type(getattr(w.p, k))(x) if isinstance(getattr(w.p, k), (bool, int)) else x)
    return w, repo


def month(w, repo, channels=ALL):
    """One month, with the money moving between sectors read from the world before and after."""
    p, wage = w.p, w.wage_index
    support = p.transfer * trend_now(w) * (w.income <= np.quantile(w.income, 0.2)).sum()
    row = dict(w.step(repo, channels))
    level = w.price @ w.weight / (1 + p.markup) / w.tech     # rupees per real unit
    wages = w.skill[w.job >= 0].sum() * wage
    informal = w._last_other.sum()
    late = w.repo_path[max(len(w.repo_path) - 1 - p.rate_lag, 0)]
    row.update(flow_wages=wages / level, flow_income_tax=p.income_tax * wages / level, flow_support=support / level,
               flow_public=row["public"] * row["gdp"] / level, flow_shopping=row["spending"],
               flow_sales_tax=p.sales_tax * max(row["spending"] - informal / level, 0),
               flow_loans=row["new_loans"], flow_emi=(w.last_due * ~w.last_missed).sum() / level,
               flow_firm_interest=w.f_loan.sum() * (firm_base(p, late) + p.firm_margin) / 12 / level)
    # if the government feature is present it reports what was really collected and paid, as shares of the month's GDP
    for flow, key in (("flow_income_tax", "gov_income_tax"), ("flow_sales_tax", "gov_gst"), ("flow_support", "gov_welfare")):
        if key in row: row[flow] = row[key] * row["gdp"] / level
    for flow, key in (("flow_build", "share_homes"), ("flow_state_build", "share_state"), ("flow_invest", "share_firms")):
        row[flow] = row[key] * row["gdp"] / level
    return row


def one_world(job):
    """Run every plan in one seed's world."""
    seed, world, how, cols, plans = job
    base = full_world(seed=seed, **world)
    out, groups, fails = np.zeros((len(plans), MONTHS, len(cols))), np.zeros((len(plans), MONTHS // 12, 10)), np.zeros(len(plans), int)
    for i, change in enumerate(plans):
        w, repo = branch_with(base, change, how)
        for m in range(MONTHS):
            row = month(w, repo); out[i, m] = [row[k] for k, _ in cols]; fails[i] += row["failures"]
            groups[i, m // 12] += [row[f"missed_g{g}"] / row[f"borrowers_g{g}"] * 1000 / 12 for g in range(1, 11)]
    routes = {}                                             # the same rate rise, let through one route at a time
    for name in ("other", *ALL, "all", "calm"):
        w = base.branch(); use = {"other": (), "all": ALL, "calm": ALL}.get(name, (name,))
        routes[name] = np.array([w.step(None if name == "calm" else ROUTE_RATE, use)["missed_households"] for _ in range(24)][12:])
    routes = {k: float(np.mean(x / routes["calm"] - 1) * 100) for k, x in routes.items()}
    routes.update({k: routes[k] - routes["other"] for k in ALL})      # what each route adds to those that cannot be closed
    return out, groups, fails, routes


def households(job):
    """The same 900 borrowers under every plan: bit 1 is behind on an EMI, bit 2 is someone out of work."""
    world, how, plans, seed = job
    base = full_world(seed=seed, **world)
    who = np.sort(np.random.default_rng(1).choice(np.flatnonzero(base.home + base.pers > 0), SAMPLE, replace=False))
    packed = []
    for change in plans:
        w, repo = branch_with(base, change, how); late, jobless = [], []
        for _ in range(MONTHS):
            w.step(repo)
            late.append(w.last_missed[who]); jobless.append(np.bincount(w.w_house, w.job == -1, w.H)[who] > 0)
        packed.append(base64.b64encode(np.packbits(np.array([late, jobless]).ravel()).tobytes()).decode())
    info = [dict(people=int(base.size[h]), group=int(base.group[h]) + 1, income=int(base.income[h] / base.wage_index),
                 home=int(base.home[h] / base.wage_index), personal=int(base.pers[h] / base.wage_index),
                 savings=round(float(base.dep[h] / base.income[h]), 1), bank=int(base.h_bank[h])) for h in who]
    return info, packed


def yearly(x):
    """Average over each year. Months are on the second axis."""
    return x.reshape(x.shape[0], -1, 12, x.shape[2]).mean(2)


def mixes(spec, n=MIXES):
    """Random combinations of 2 to 4 levers, to test adding effects together."""
    g, out = np.random.default_rng(7), []
    while len(out) < n:
        mix = {}
        for i in g.choice(len(spec["levers"]), g.integers(2, 5), replace=False):
            v = spec["levers"][i]
            mix.update({v["param"]: v["values"][g.choice([j for j, x in enumerate(v["values"]) if x != v["default"]])], **v["needs"]})
        if not any(c in mix for v in spec["levers"] if v["param"] in mix for c in v.get("clears", [])): out.append(mix)
    return out


# ------------------------------------------------------------------ building the files
def kept(job):
    """Do a job (one_world or households), but save the answer in `folder`, so a stopped build carries on where it was."""
    folder, work, *job = job
    if not folder: return work(job)
    code = b"".join(open(f, "rb").read() for f in sorted(glob.glob(os.path.join(os.path.dirname(__file__), "*.py"))))
    path = os.path.join(folder, hashlib.sha256(code + repr((work.__name__, job)).encode()).hexdigest()[:20] + ".pickle")
    if not os.path.exists(path):
        os.makedirs(folder, exist_ok=True); out = work(job)
        with open(path + ".part", "wb") as f: pickle.dump(out, f)
        os.replace(path + ".part", path)
    with open(path, "rb") as f: return pickle.load(f)


def build(spec, seeds, workers=None, keep=None):
    """Returns the main file's contents and, for each lever and the scenarios, the monthly detail."""
    cols = columns(spec); keys, kinds = [k for k, _ in cols], np.array([k for _, k in cols], dtype="U8")
    how = {v["param"]: v["how"] for v in spec["levers"]}
    plans, number = [], {}
    def add(change):                                        # each distinct combination runs once
        key = tuple(sorted(change.items()))
        if key not in number: number[key] = len(plans); plans.append(change)
        return number[key]
    calm_run = add({})
    single = {(v["param"], j): (add({v["param"]: x, **v["needs"]}), add(v["needs"])) for v in spec["levers"] for j, x in enumerate(v["values"]) if x != v["default"]}
    scenes = [add(s["set"]) for s in spec["scenarios"]]
    drawn = len(plans)                                      # mixes below are for checking only, not for the map
    trial = mixes(spec); tried = [add(c) for c in trial]
    with ProcessPoolExecutor(workers or os.cpu_count()) as pool:
        house = pool.submit(kept, (keep, households, spec["world"], how, plans[:drawn], 100))
        got, began = [], time.time()
        for g in pool.map(kept, [(keep, one_world, s, spec["world"], how, cols, plans) for s in range(seeds)]):
            got.append(g); print(f"  {len(got)} of {seeds} worlds done, {(time.time() - began) / 60:.0f} minutes, {len(plans)} scenarios each", flush=True)
        info, packed = house.result()
    level, groups = np.array([g[0] for g in got]), np.array([g[1] for g in got]); fails = sum(g[2] for g in got)
    base = level[:, calm_run]
    routes = {k: round(float(np.mean([g[3][k] for g in got])), 2) for k in (*ALL, "other", "all")}
    kinds[(kinds == "percent") & (np.abs(base).min((0, 1)) == 0)] = "units"    # often zero, so a percent change means nothing
    n, root = len(spec["metrics"]), 1.96 / seeds ** 0.5
    def pack(run, against=calm_run):
        """The change a run makes. A lever that needs another is measured against a world with the other already moved."""
        x = level[:, run] - level[:, against]
        with np.errstate(divide="ignore", invalid="ignore"):
            x = np.select([kinds == "percent", kinds == "points"], [x / base * 100, x * 100], x)
        y, g = yearly(x), groups[:, run] - groups[:, against]           # averages for year 1, year 2 and so on
        short = dict(mean=y.mean(0).round(3).tolist(), error=(y.std(0, ddof=1) * root).round(3).tolist(),
                     groups=g.mean(0).round(2).tolist(), failures=int(fails[run]))
        return short, dict(effect=x.mean(0)[:, :n].T.round(2).tolist(), error=(x.std(0, ddof=1) * root)[:, :n].T.round(2).tolist(), people=packed[run] if run < len(packed) else None)
    detail, levers = {}, []
    for v in spec["levers"]:
        runs = [pack(*single[v["param"], j]) if (v["param"], j) in single else (None, None) for j in range(len(v["values"]))]
        levers.append(dict(v, runs=[r[0] for r in runs])); detail[v["param"]] = [r[1] for r in runs]
    runs = [pack(r) for r in scenes]
    scenarios = [dict(s, run=r[0]) for s, r in zip(spec["scenarios"], runs)]; detail["_scenarios"] = [r[1] for r in runs]
    # how good is adding separate effects? compare with the model on the random mixes
    find = {(v["param"], x): r for v in levers for x, r in zip(v["values"], v["runs"])}
    tests, share = [], []
    for c, r in zip(trial, tried):
        parts = [find[p, x] for p, x in c.items()]
        guess = estimate(parts, kinds)[:, :n]; model = np.array(pack(r)[0]["mean"])[:, :n]
        size = sum(np.abs(q["mean"]) + q["error"] for q in parts)[:, :n]
        tests.append(dict(set=c, guess=guess.round(3).tolist(), model=model.tolist())); share.append(np.abs(guess - model) / np.maximum(size, 1e-9))
    gap = np.abs(np.array([t["guess"] for t in tests]) - np.array([t["model"] for t in tests]))
    links = [dict(l, at=keys.index(l["key"]), calm=round(float(base[:, 12:24, keys.index(l["key"])].mean()), 4)) if l.get("key") else l for l in spec["links"]]
    main = dict(months=MONTHS, seeds=seeds, citizens=full_params(**spec["world"]).citizens, groups=[g for g in spec["groups"] if any(v["group"] == g for v in levers)],
                levers=levers, metrics=[dict(m, kind=str(kinds[j]), calm=round(float(base[:, 12:24, j].mean()), 4)) for j, m in enumerate(spec["metrics"])],
                nodes=spec["nodes"], links=links, routes=routes, route_rate=ROUTE_RATE, kinds=kinds.tolist(), scenarios=scenarios,
                mixes=dict(tests=tests, typical=np.median(gap, 0).round(2).tolist(), share=np.quantile(share, 0.9, 0).round(3).tolist()),
                groups_calm=groups[:, calm_run].mean((0, 1)).round(1).tolist(), failures_calm=int(fails[calm_run]), runs=len(plans) * seeds,
                households=dict(info=info, calm=packed[calm_run]))
    return main, detail


def estimate(parts, kinds):
    """The page's estimate for a mix is plain addition. Nothing can fall by more than 100%."""
    total = np.sum([p["mean"] for p in parts], 0)
    return np.where(np.array(kinds) == "percent", np.maximum(total, -100), total)


def trust(world, seeds):
    """Figures for "Can I trust it?": the checks against published figures on this very world, then
    three results from the first, simpler version of Eco, which the page labels as such."""
    rows, _, errors = validation.run(seeds=seeds, calm_months=CALM, ageing=AGEING, **{**FULL, **world})
    if errors: raise SystemExit("Checks failed to run:\n  " + "\n  ".join(errors))
    checks = [{k: round(float(x), 3) if k in ("eco", "margin", "low", "high") else x for k, x in r.items()} for r in rows]
    table = lambda name: list(csv.DictReader(open(f"results/{name}.csv")))
    return dict(checks=checks, guesses=table("sensitivity_summary"), sizes=table("scale_summary"), credit=json.load(open("results/credit_model.json")))


def write(main, detail, folder="web"):
    """data.js holds what every visitor needs. Each lever's monthly detail loads when it is first moved."""
    dump = lambda x: json.dumps(x, separators=(",", ":"), allow_nan=False, ensure_ascii=False)
    os.makedirs(f"{folder}/data", exist_ok=True)
    for old in glob.glob(f"{folder}/data/*.js"): os.remove(old)
    with open(f"{folder}/data.js", "w", encoding="utf-8") as f: f.write("window.ECO=" + dump(main) + ";\n")
    for k, x in detail.items():
        with open(f"{folder}/data/{k}.js", "w", encoding="utf-8") as f: f.write(f"(window.ECO_DETAIL??={{}})[{dump(k)}]=" + dump(x) + ";\n")
    return sum(os.path.getsize(p) for p in glob.glob(f"{folder}/data/*.js") + [f"{folder}/data.js"]) / 1e6


def words(spec, folder="web"):
    """Put new wording into data.js without running the model."""
    with open(f"{folder}/data.js", encoding="utf-8") as f: main = json.loads(f.read().split("=", 1)[1].rstrip().rstrip(";"))
    same = lambda old, new, name, *check: [o[name] for o in old] == [n[name] for n in new] and all(o[c] == n[c] for o, n in zip(old, new) for c in check)
    if not (same(main["levers"], spec["levers"], "param", "values", "needs", "default") and same(main["metrics"], spec["metrics"], "key")):
        raise SystemExit("More than wording changed, so run the whole build")
    main["levers"] = [dict(n, runs=o["runs"]) for o, n in zip(main["levers"], spec["levers"])]
    main["metrics"] = [dict(n, kind=o["kind"], calm=o["calm"]) for o, n in zip(main["metrics"], spec["metrics"])]
    if [o["set"] for o in main["scenarios"]] != [n["set"] for n in spec["scenarios"]]: raise SystemExit("Scenarios are in a new order, so run the whole build")
    main["scenarios"] = [dict(n, run=o["run"]) for o, n in zip(main["scenarios"], spec["scenarios"])]
    main["nodes"] = spec["nodes"]
    with open(f"{folder}/data.js", "w", encoding="utf-8") as f: f.write("window.ECO=" + json.dumps(main, separators=(",", ":"), allow_nan=False, ensure_ascii=False) + ";\n")


def cli():
    a = argparse.ArgumentParser(); a.add_argument("--seeds", type=int, default=SEEDS); a.add_argument("--check", action="store_true")
    a.add_argument("--words", action="store_true", help="only put new labels and explanations into the data files")
    a.add_argument("--keep", help="folder for finished worlds, so a stopped build can carry on"); a = a.parse_args()
    spec = load()
    if a.check: return print(len(spec["levers"]), "levers,", len(spec["metrics"]), "measures,", len(spec["scenarios"]), "scenarios: no mistakes found")
    if a.words: return words(spec)
    began = time.time(); main, detail = build(spec, a.seeds, keep=a.keep)
    main.update(trust(spec["world"], a.seeds))
    size, n = write(main, detail), len(main["metrics"])
    print(f"{main['runs']} runs in {time.time() - began:.0f} seconds, {size:.1f} MB")
    print("effect of each setting in year 2:", ", ".join(m["label"] for m in main["metrics"]))
    show = lambda name, r: print(f"  {name:28}", *(f"{q:>8.2f}" for q in r["mean"][1][:n]), f"  bank failures {r['failures']}" if r["failures"] else "")
    for v in main["levers"]:
        for x, r in zip(v["values"], v["runs"]):
            if r: show(f"{v['param']} {x:g}", r)
        if not any(abs(q) > e for r in v["runs"] if r for year in range(MONTHS // 12) for q, e in zip(r["mean"][year][:n], r["error"][year])): print(f"  ^ {v['param']} does nothing measurable")
    for s in main["scenarios"]: show(s["name"], s["run"])
    print("adding effects against the model, typical gap:", main["mixes"]["typical"][1], "\nnine in ten within this share of the parts:", main["mixes"]["share"][1])


if __name__ == "__main__": cli()
