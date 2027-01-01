"""Does Eco look and react like India?   python -m eco.validation

Every target has a source link and says whether Eco was built to match it:
    INPUT  the figure is typed into the model, so a match proves nothing
    TUNED  a dial was turned until it matched, so a match proves little
    TEST   nothing was fitted to it: only these rows are evidence

    python -m eco.validation                              # 12 seeds, 100,000 citizens, about a minute
    python -m eco.validation --set wage_slope=1.0         # the same checks with other parameters
    python -m eco.validation --out results/validation.csv
"""
import argparse, csv, os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, fields
import numpy as np
from .params import Params
from .full import AGEING, FULL, MONTHS
from .growth import firm_base, trend_now
from .world import World

MOSPI, RBI = "https://www.mospi.gov.in/uploads/", "https://www.rbi.org.in/scripts/"
PLFS_MONTH = MOSPI + "publications_reports/publications_reports1797330065513_2b33cfec-5b9e-4518-8091-9a50c8b04506_Monthly_Bulletin_Nov_2026.pdf"
PLFS_YEAR = MOSPI + "latestReleases/latest_release_1774607827733_3e8964a9-268b-4cc9-ad65-cfc8a9e32f08_Press_note_AR_PLFS_2025_23032025_V2.1_26032026_final.pdf"
GDP = MOSPI + "latestReleases/latest_release_1780655857536_5ac01869-ca4a-422d-b7a7-57b81da60932_Press_Note_on_GDP_Estimates_for_Q4_2025-26_and_PE_FY_2025-26_F.pdf"
AIDIS = "https://www.mospi.gov.in/sites/default/files/press_release/press_note-AIDIS-240821.pdf"
FSR = "https://indiamacroindicators.co.in/resources/blogs/india-household-debt-rbi-fsr-2026"
BANKING = "https://sahyadristartups.com/news/rbi-banking-report-2025-26/"
RATES = RBI + "FS_PressRelease.aspx?fn=2759&prid=64080"
CUTS = "https://www.business-standard.com/finance/news/deposit-lending-rates-harden-despite-rbi-s-monetary-policy-rate-pause-126060501291_1.html"
CUTS_NEW = "https://english.punjabkesari.com/business/banks-pass-on-93-bps-rate-cut-to-borrowers-against-rbis-125-bps-repo-reduction-rbi-bulletin"
INCOME = "https://price360.in/uploads/publications/pdf/sa_lx_46_151125_rajesh%20shukla_7780.pdf"
SAVING = "https://www.business-standard.com/economy/news/net-household-financial-savings-rise-to-7-of-gndi-in-fy25-rbi-report-126052901658_1.html"
CRIF = "https://www.crifscore.com/media/6802/how-india-lends-report-may-2026.pdf"
FACE = "https://faceofindia.org/wp-content/uploads/2026/09/Digital-Personal-Loans_-Q1FY26-27.pdf"
KAPUR = "https://mpra.ub.uni-muenchen.de/70631/1/WP09250612FL.pdf"
QPM = RBI + "BS_ViewBulletin.aspx/Record/BS_ViewBulletin.aspx?Id=21600"


@dataclass
class Target:
    key: str; label: str; unit: str; low: float; high: float; kind: str; source: str; note: str = ""


def near(x): return round(x * 0.9, 4), round(x * 1.1, 4)


# Ranges come from the published figures, not from Eco's: the spread between them where there are
# several, otherwise 10% either side of the one figure.
MPR = "https://www.fidcindia.org.in/wp-content/uploads/2025/04/RBI-MONETARY-POLICY-REPORT-APRIL-2025.pdf"
NIPFP = "https://nipfp.org.in/media/documents/WP_2013_125.pdf"
MULT = "https://rbi.org.in/scripts/PublicationsView.aspx?Id=15369"
NBFC = "https://thehindubusinessline.com/money-and-banking/rbi-flags-cyber-risks-as-banks-and-nbfcs-grow-more-interconnected/article71867362.ece"
NAS = "https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/feb/doc2026227806401.pdf"
DEBT = "https://www.rbi.org.in/Scripts/PublicationsView.aspx?id=24065"
CONSUMER = "https://www.mospi.gov.in/sites/default/files/press_release/HCES_Press_Note_2023-24_27122024_rev.pdf"


def third(x): return tuple(sorted((x * 2 / 3, x * 4 / 3)))      # one published model figure: a third either side


TARGETS = [
    # --- the calm world ---
    Target("unemployment", "Unemployment", "%", 4.7, 5.5, "TUNED", PLFS_MONTH, "monthly figures, May to November 2026"),
    Target("household_debt", "Household debt, share of GDP", "%", *near(45.5), "TUNED", FSR, "September 2025; press summary of the RBI report"),
    Target("bad_loans", "Bad loans, share of loans", "%", 1.5, 2.2, "TUNED", BANKING, "all bank lending; Eco counts household loans only"),
    Target("capital", "Bank capital ratio", "%", *near(17.7), "INPUT", BANKING, "March 2026"),
    Target("self_employed", "Self-employed, share of workers", "%", *near(56.2), "INPUT", PLFS_YEAR, "2025; a fixed 50% draw in world.py"),
    Target("loan_rate", "Average rate on existing bank loans", "%", *near(9.06), "TUNED", RATES, "October 2026, repo rate 5.5%"),
    Target("bank_loans", "Loans by banks and non-bank lenders, share of GDP", "%", *near(74.2), "TEST", NBFC, "Eco has one kind of big lender, so this adds non-bank lenders (16.5) to banks (63.7) and takes out what banks lend them (6.0). Step 15 compared with banks alone"),
    Target("bank_deposits", "Bank deposits, share of GDP", "%", *near(77.6), "TEST", BANKING, "Rs 268.8 lakh crore over the same GDP"),
    Target("consumption", "Household spending, share of GDP", "%", *near(56.7), "TUNED", GDP, "2025-26"),
    Target("public", "Government spending, share of GDP", "%", *near(10.7), "INPUT", GDP, "2025-26 government consumption; Eco's dial also covers public works"),
    Target("investment", "Investment and new homes, share of GDP", "%", *near(31.9), "INPUT", GDP, "2025-26 fixed investment, public works included"),
    Target("saving", "Household net financial saving, share of GDP", "%", 5.8, 7.0, "TEST", SAVING, "share of national income, 2023-24 and 2024-25; Eco has no real growth, which lowers it"),
    Target("gini", "Income inequality (Gini, 0 to 100)", "", 39.5, 52.8, "TEST", INCOME, "four surveys, 2013-14 to 2022-23"),
    Target("poorest_fifth", "Income share of the poorest fifth", "%", 3.3, 6.7, "TEST", INCOME, "same surveys"),
    Target("richest_fifth", "Income share of the richest fifth", "%", 45.7, 56.3, "TEST", INCOME, "same surveys"),
    Target("indebted", "Households with a loan", "%", 22.4, 35.0, "TUNED", AIDIS, "urban and rural figures for 2018, so old"),
    Target("late_home", "Home loans 31 to 90 days late", "%", *near(1.9), "TUNED", CRIF, "March 2026, by value"),
    Target("late_personal", "Personal loans 31 to 90 days late", "%", *near(1.6), "TUNED", CRIF, "March 2026, by value"),
    Target("late_fintech", "Fintech loans 90 to 180 days late", "%", 1.4, 2.5, "TUNED", FACE, "June 2025 to June 2026; fintech switched on"),
    # --- replay of the real rate cuts: 1.25 points between February and December 2025 ---
    Target("cut_old_loans", "Repo cut passed to existing loans in 14 months", "%", *near(71.2), "TEST", CUTS, "0.89 of 1.25 points"),
    Target("cut_new_loans", "Repo cut passed to new loans", "%", 64.0, 74.4, "TUNED", CUTS_NEW, "0.80 to 0.93 of 1.25 points"),
    # --- a one-point rate rise that fades as in the published models ---
    Target("shock_growth", "Lowest yearly growth after a 1-point rise", "points", -0.40, -0.35, "TUNED", KAPUR, "moves a little with wage_slope"),
    Target("shock_growth_when", "Quarter of lowest growth", "", 2, 4, "TEST", KAPUR),
    Target("shock_inflation", "Lowest yearly inflation after the same rise", "points", -0.25, -0.15, "TUNED", KAPUR, "the RBI's 2023 model gives -0.20 for consumer prices: " + QPM),
    Target("oil_growth", "Oil 10% dearer: growth in the first year", "points", *third(-0.15), "TEST", MPR),
    Target("oil_inflation", "Oil 10% dearer: inflation in the first year", "points", *third(0.30), "TEST", MPR, "with petrol and diesel following crude in full, as the RBI assumes; step 15 left 30% out"),
    Target("rupee_growth", "Rupee 5% weaker: growth in the first year", "points", *third(0.25), "TEST", MPR),
    Target("rupee_inflation", "Rupee 5% weaker: inflation in the first year", "points", *third(0.35), "TEST", MPR),
    Target("world_growth", "World growth 1 point lower: growth in the first year", "points", *third(-0.30), "TEST", MPR),
    Target("world_inflation", "World growth 1 point lower: inflation in the first year", "points", *third(-0.15), "TEST", MPR),
    Target("multiplier_works", "Output per rupee of public building, first year", "rupees", *third(2.45), "TEST", NIPFP, "in current rupees, as the study measures it; an RBI study finds 1.29: " + MULT),
    Target("multiplier_services", "Output per rupee of other public spending, first year", "rupees", *third(0.99), "TEST", NIPFP, "in current rupees; the RBI study finds 0.37 for all day-to-day spending"),
    Target("multiplier_transfers", "Output per rupee paid to households, first year", "rupees", *third(0.98), "TEST", NIPFP, "in current rupees, spread over everyone, because the study counts pensions, subsidies and relief together"),
    Target("wages", "Employees' pay, share of GDP", "%", *near(33.2), "TUNED", NAS, "2024-25; sets the markup"),
    Target("gov_debt", "Government debt, share of GDP", "%", *near(81.85), "INPUT", DEBT, "centre and states, 2025-26 budget estimates; fits only because the pandemic's extra deficits are typed in (eco/past.py)"),
    Target("firm_saving", "Saving by companies, share of GDP", "%", *near(10.1), "TEST", NAS, "2024-25, non-financial companies"),
    Target("home_saving", "All saving by households, share of GDP", "%", *near(21.7), "TEST", NAS, "2024-25, money and buildings"),
    Target("spending_gini", "Inequality of household spending per person (Gini, 0 to 100)", "", 23.7, 31.4, "TEST", CONSUMER, "rural 2023-24 to urban 2022-23; all India is not given"),
    Target("shock_inflation_when", "Quarter of lowest inflation", "", 5, 6, "TUNED", KAPUR),
]

# The published shock lasts one quarter, but the rate then follows the study's policy rule, back to normal
# in about two years. The rule reacts by 0.17 to 0.18 at once and 1.5 to 1.6 in the long run (published),
# so each quarter it keeps 1 - 0.175 / 1.55 of last quarter's gap (derived here).
RULE_NOW, RULE_LONG = 0.175, 1.55
RULE_KEEP = 1 - RULE_NOW / RULE_LONG


def next_gap(path, gap, quarter, inflation, output):
    """Repo rate gap for the next quarter. inflation and output are gaps against the twin world."""
    if path == "snap": return 0.0                            # what eco.benchmark does
    if path == "line": return 0.01 * max(0, 1 - (quarter + 1) / 8)
    return RULE_KEEP * gap + RULE_NOW * (inflation + output)


def shock(base, path="rule", quarters=10):
    """Yearly growth and yearly inflation against a twin world, points, by quarter; and the repo gap."""
    a, b, r0 = base.branch(), base.branch(), base.p.repo
    old = [(r["price"], r["output"]) for r in base.history[-12:]]
    A, B, gap, gaps = list(old), list(old), 0.01, []
    yearly = lambda R, k: np.mean([r[k] for r in R[-3:]]) / np.mean([r[k] for r in R[-15:-12]]) - 1
    growth, infl = [], []
    for q in range(quarters):
        gaps.append(100 * gap)
        for _ in range(3):
            for w, R, repo in ((a, A, r0), (b, B, r0 + gap)):
                r = w.step(repo); R.append((r["price"], r["output"]))
        level = np.mean([r[1] for r in B[-3:]]) / np.mean([r[1] for r in A[-3:]]) - 1
        infl.append(yearly(B, 0) - yearly(A, 0)); growth.append(yearly(B, 1) - yearly(A, 1))
        gap = next_gap(path, gap, q, infl[-1], level)
    return np.array(growth) * 100, np.array(infl) * 100, np.array(gaps)


def gini(x, weight):
    """0 = everyone equal, 1 = one person has everything."""
    i = np.argsort(x); x, weight = x[i], weight[i]
    people = np.r_[0, np.cumsum(weight) / weight.sum()]; money = np.r_[0, np.cumsum(x * weight) / (x * weight).sum()]
    return 1 - np.sum(np.diff(people) * (money[1:] + money[:-1]))


def share(x, weight, low, high):
    """Share of all income that goes to people between two points of the income ranking."""
    i = np.argsort(x); x, weight = x[i], weight[i]
    people = np.r_[0, np.cumsum(weight) / weight.sum()]; money = np.r_[0, np.cumsum(x * weight) / (x * weight).sum()]
    return np.interp(high, people, money) - np.interp(low, people, money)


def loan_rate(w):
    """Average yearly rate on household and firm loans still being repaid."""
    p = w.p
    firm = firm_base(p, w.repo_path[max(len(w.repo_path) - 1 - p.rate_lag, 0)]) + p.firm_margin
    paid = (w.home * w.home_rate + w.pers * w.pers_rate).sum() + w.f_loan.sum() * firm
    return paid / ((w.home + w.pers).sum() + w.f_loan.sum())


def new_loan_rates(w):
    """Average yearly rate on home loans and personal loans made in the last three months (not on restructured ones)."""
    h = (w.home_n > w.p.home_term - 3) & (w.home_miss == 0) & (w.barred == 0) & (w.home > 0)
    q = (w.pers_n > w.p.personal_term - 3) & (w.pers_miss == 0) & (w.barred == 0) & (w.pers > 0)
    return np.array([np.average(w.home_rate[h], weights=w.home[h]), np.average(w.pers_rate[q], weights=w.pers[q])])


def calm_facts(base):
    """The calm world, measured over the 24 months after calibration ends."""
    w, out = base.branch(), {}
    wealth = lambda: w.dep.sum() + w.pol.outside.sum() - (w.home + w.pers).sum()
    start = wealth()
    rows, flows, late_h, late_p = [], [], [], []
    basket = np.zeros(w.H)                                   # a year of spending: surveys ask about the whole year for big purchases
    for _ in range(24):
        r = w.step(); rows.append(r)
        if len(rows) > 12: basket += w.spent / w.trend if w.p.growth else w.spent
        level = r["price"] / (1 + w.p.markup)             # rupees per real unit
        trade = r.get("exports", 0) - r.get("imports", 0)
        flows.append((r["spending"] * level, r["public"] * r["gdp"],
                      w.p.bank_cost / 12 * w.loans().sum() + trade * r["gdp"], r["gdp"]))
        late_h.append(w.home[(w.home_miss == 2) | (w.home_miss == 3)].sum() / w.home.sum())
        late_p.append(w.pers[(w.pers_miss == 2) | (w.pers_miss == 3)].sum() / w.pers.sum())
    for k in ("unemployment", "household_debt", "bad_loans", "capital"): out[k] = np.mean([r[k] for r in rows])
    eat, gov, other, gdp = np.sum(flows, 0)          # other: bank running costs and net trade
    out.update(consumption=eat / gdp, public=gov / gdp, investment=(gdp - eat - gov - other) / gdp,
               saving=(wealth() - start) / gdp,
               late_home=np.mean(late_h), late_personal=np.mean(late_p),
               bank_loans=w.loans().sum() / (gdp / 2), bank_deposits=w.deposits().sum() / (gdp / 2),
               loan_rate=loan_rate(w), self_employed=(w.job == -2).sum() / ((w.job != -1) & (w.job != -3)).sum(),
               indebted=((w.home + w.pers) > 0).mean())
    parts = lambda k: np.mean([r.get(k, np.nan) for r in rows])
    built = (w.p.home_build and parts("share_homes")) or 0.0
    out.update(wages=parts("share_wages"), gov_debt=parts("gov_debt"), firm_saving=parts("firm_saving"),
               home_saving=out["saving"] + built, spending_gini=gini(basket / w.size, w.size))
    each = w.income / w.size                                 # per person, as in the income surveys
    out.update(gini=gini(each, w.size), poorest_fifth=share(each, w.size, 0, .2), richest_fifth=share(each, w.size, .8, 1))
    return {k: 100 * v for k, v in out.items()}


def cut_facts(base):
    """Replay the 2025 rate cuts and see how much reaches borrowers."""
    w, r0 = base.branch(), base.p.repo
    w.step(r0); old, new = loan_rate(w), new_loan_rates(w)
    for month in range(15):                                  # 0 is February 2025, 14 is April 2026
        cut = 0.0025 * ((month >= 0) + (month >= 2) + 2 * (month >= 4) + (month >= 10))
        w.step(r0 - cut)
    # home and personal loans count equally, so a change in the mix does not look like a rate change
    return dict(cut_old_loans=100 * (old - loan_rate(w)) / 0.0125,
                cut_new_loans=100 * (new - new_loan_rates(w)).mean() / 0.0125)


# The RBI's oil figure assumes that petrol and diesel follow crude in full, so the check does too.
RESPONSES = {                                                # name: lever changes, size against the published shock, sign kept
    "oil": (dict(oil_price=0.3, oil_pass=1.0, fuel_reprice=1.0), 3), "rupee": (dict(rupee_shock=0.10), 2), "world": (dict(world_demand=-0.05), 5)}


def respond(base):
    """First-year effects of outside shocks and of public money. Shocks are larger than the published ones and
    divided back, because small effects drown in luck."""
    twin, out = base.branch(), {}
    a = [twin.step() for _ in range(12)]
    mean = lambda rows, k: np.mean([r[k] for r in rows])
    for name, (levers, size) in RESPONSES.items():
        w = base.branch()
        for k, v in levers.items(): setattr(w.p, k, v)
        b = [w.step() for _ in range(12)]
        out[name + "_growth"] = 100 * (mean(b, "output") / mean(a, "output") - 1) / size
        out[name + "_inflation"] = 100 * (mean(b, "cpi") / mean(a, "cpi") - 1) / size
    poor = max(base.p.transfer_reach, 1e-9) * base.H
    gift = 0.02 * base.gdp_smooth / poor / trend_now(base)
    for name, levers in (("works", dict(public_works=0.02)), ("services", dict(extra_spending=0.02)),
                         ("transfers", dict(basic_income=gift * poor / base.size.sum())),
                         ("poor", dict(transfer=base.p.transfer + gift))):
        w = base.branch()
        for k, v in levers.items(): setattr(w.p, k, v)
        b = [w.step() for _ in range(12)]
        out["real_" + name] = (mean(b, "output") / mean(a, "output") - 1) / 0.02       # steps 15 and 16 were judged on this
        money = lambda rows: np.mean([r["output"] * r["price"] for r in rows])
        out["multiplier_" + name] = (money(b) / money(a) - 1) / 0.02
    return out


def one(job):
    """All checks for one seed. A group that fails to run is reported, not hidden."""
    seed, citizens, path, calm, ageing, changes = job
    base = World(Params(citizens=citizens, seed=seed, **changes)).calibrate(calm, ageing)
    out, curves, errors = {}, None, []

    def fintech():
        w = World(Params(**{**dict(citizens=citizens, seed=seed), **changes, "fintech": True})).calibrate(calm, ageing)
        return dict(late_fintech=100 * np.mean([w.step()["fin_bad"] for _ in range(24)]))
    for group in (lambda: calm_facts(base), lambda: cut_facts(base), lambda: respond(base), fintech):
        try: out.update(group())
        except Exception as e: errors.append(f"seed {seed}: {type(e).__name__}: {e}")
    try: curves = shock(base, path)
    except Exception as e: errors.append(f"seed {seed}: rate rise: {type(e).__name__}: {e}")
    return out, curves, errors


def run(citizens=100_000, seeds=12, path="rule", workers=None, first_seed=0, calm_months=240, ageing=0, **changes):
    jobs = [(s, citizens, path, calm_months, ageing, changes) for s in range(first_seed, first_seed + seeds)]
    with ProcessPoolExecutor(workers or os.cpu_count()) as pool: done = list(pool.map(one, jobs))
    return summarise(done)


def judge(value, margin, low, high):
    """"close" means outside the range by less than the margin of error."""
    if np.isnan(value): return "not measured"
    if low <= value <= high: return "in range"
    if low - margin <= value <= high + margin: return "close"
    if high < 0: return "too strong" if value < low else "too weak"
    return "too low" if value < low else "too high"


def summarise(done, targets=None):
    """Mean and 95% margin per target. Rate-rise peaks are read from the average curve, because the
    lowest point of each noisy run would exaggerate the effect."""
    errors = [e for d in done for e in d[2]]
    curves = np.array([d[1] for d in done if d[1] is not None])
    margin = lambda x: 1.96 * np.std(x, axis=0, ddof=1) / len(x) ** 0.5 if len(x) > 1 else np.zeros(np.shape(x)[1:])
    found = {}
    if len(curves):
        for i, name in enumerate(("shock_growth", "shock_inflation")):
            mean, m = curves[:, i].mean(0), margin(curves[:, i]); q = int(np.argmin(mean[:8]))
            found[name], found[name + "_when"] = (mean[q], float(m[q])), (q + 1, 0.0)
    rows = []
    for t in targets or TARGETS:
        x = np.array([d[0][t.key] for d in done if t.key in d[0]])
        value, m = found.get(t.key) or ((x.mean(), float(margin(x))) if len(x) else (np.nan, np.nan))
        rows.append(dict(key=t.key, label=t.label, unit=t.unit, eco=value, margin=m, low=t.low, high=t.high,
                         verdict=judge(value, m, t.low, t.high), kind=t.kind, source=t.source, note=t.note))
    return rows, curves, errors


def show(rows, curves, errors):
    print(f"{'':50}{'Eco':>8} {'':7}{'published':>16}  {'':12}")
    for r in rows:
        print(f"{r['label'][:49]:50}{r['eco']:8.2f} ±{r['margin']:<6.2f}{r['low']:8.2f}{r['high']:8.2f}  {r['verdict']:12} {r['kind']}")
    for kind in ("INPUT", "TUNED", "TEST"):
        k = [r for r in rows if r["kind"] == kind]
        print(f"{kind}: {sum(r['verdict'] == 'in range' for r in k)} of {len(k)} in range")
    if len(curves):
        for name, x in zip(("growth, points", "inflation, points", "repo gap, points"), curves.mean(0)):
            print(f"{name:18}", " ".join(f"Q{i + 1} {v:+.2f}" for i, v in enumerate(x)))
    for e in errors: print("ERROR", e)


def parse(pairs):
    """name=value from the command line, with the type of the default."""
    kinds, out = {f.name: f.default for f in fields(Params)}, {}
    for pair in pairs:
        k, v = pair.split("=", 1)
        if k not in kinds: raise SystemExit(f"no parameter called {k}")
        d = kinds[k]
        out[k] = v.lower() in ("1", "true", "yes") if isinstance(d, bool) else type(d)(v) if d is not None else v
    return out


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--citizens", type=int, default=100_000)
    a.add_argument("--seeds", type=int, default=12)
    a.add_argument("--path", choices=("rule", "line", "snap"), default="rule", help="how the rate returns after the rise")
    a.add_argument("--first-seed", type=int, default=0, help="use fresh seeds to check settings chosen on seeds 0 and up")
    a.add_argument("--calm-months", type=int, default=240, help="length of the calibration run")
    a.add_argument("--full", action="store_true", help="every feature on, calibrated as in eco/full.py")
    a.add_argument("--set", nargs="+", default=[], metavar="name=value")
    a.add_argument("--out")
    v = a.parse_args()
    base, ageing = (FULL, AGEING) if v.full else ({}, 0)
    if v.full: v.calm_months = MONTHS
    result = run(v.citizens, v.seeds, v.path, first_seed=v.first_seed, calm_months=v.calm_months, ageing=ageing, **{**base, **parse(v.set)})
    show(*result)
    if v.out:
        with open(v.out, "w", newline="") as f:
            w = csv.DictWriter(f, result[0][0].keys()); w.writeheader(); w.writerows(result[0])
