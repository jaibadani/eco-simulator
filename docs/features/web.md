# Website and scenarios

**Finding: visitors can now move every lever, mix them, and compare whole scenarios. A mix that was never run is an estimate, and the page says so.**

The page is plain static files. Open `web/index.html`, or serve `web/` from any folder such as `/eco-simulator/`.

## What a visitor can do

- Move any lever. Each shows its normal setting, a plain explanation and where the number comes from.
- Start from a ready-made scenario, such as "Hard year" or "Budget cuts".
- See three networks: households around their banks, money moving between sectors, and the supply chain.
- Read each figure as an average for year 1, 2 or 3, because a drought or a crash does most of its work in year 1.
- Follow one household for 36 months beside its twin in the unchanged world.
- See each measure over time, which lever caused how much, and which income groups are hit.
- Keep up to three scenarios, compare them side by side, and copy a link to them.
- See which levers move a chosen measure most.

## How the numbers are made

One command rebuilds everything:

```bash
python -m eco.web_data              # the real build, 24 worlds
python -m eco.web_data --seeds 4    # a rough build
python -m eco.web_data --keep DIR   # saves each finished world in DIR, so a stopped build can carry on
python -m eco.web_data --check      # only check the lever lists, takes a second
```

| What is shown | Where it comes from |
| --- | --- |
| One lever at a tested setting | Model run |
| A ready-made scenario | Model run of the whole scenario |
| Any other mix | **Estimate**: the separate effects added up, marked "Estimate" and drawn dashed |
| Routes of a rate rise | Model runs with the main routes opened one at a time |
| "Can I trust it?" table | `eco.validation`, run on the same full economy |
| Credit study, guesses and world sizes | Files in `results/` from the first, simpler version of Eco. The page says so |
| Household map for a mix | Estimate, from adding each lever's changes for that household |

Every world comes from `full_world()` in `eco/full.py`, with fintech lenders switched on too. The real build is 10,632 model runs (443 scenarios in each of 24 worlds of 100,000 citizens, 36 months each). **It takes about 1 hour 50 minutes on 4 cores.** The files are 20 MB, but a visitor first downloads 1.9 MB (about 0.6 MB compressed), and each lever's monthly detail loads when it is first moved. `--words` puts new labels and explanations in without a new run.

## How good are the estimates?

The build also runs 40 random mixes of two or more levers and compares them with the page's estimate. The page shows this comparison.

In year 2 the direction of missed EMIs was right in 39 of 40 mixes, and the typical gap was 0.42 points of the percentage change (0.1 for unemployment, 0.21 for output). Nine in ten estimates for missed EMIs were within 15% of the summed size of their parts, and the page uses that share to widen the range it shows.

Adding was compared with multiplying percentage changes. Adding was closer, mainly for large shocks. Estimates are weakest near a cliff, such as a capital rule that stops most banks from lending.

## Adding levers

The controls and the build read the same lists: `web/levers.json` and every `docs/features/*.levers.json`. A new lever needs no new code. After adding one, run `--check`, then rebuild.

```json
{
  "levers": [{
    "param": "min_wage", "label": "Minimum wage", "group": "Jobs", "unit": "₹ a month",
    "scale": 1, "default": 0.0, "values": [0, 5000, 10000],
    "explain": "One or two plain sentences.", "source": "Guess", "needs": {}
  }],
  "outputs": [{"key": "gini", "label": "Income inequality", "unit": "0 to 100", "scale": 100, "good": "down"}],
  "links": [{"from": "Government", "to": "Households", "label": "Pensions"}],
  "scenarios": [{"name": "Shown name", "text": "One sentence.", "set": {"min_wage": 5000}}]
}
```

| Field | Meaning |
| --- | --- |
| `param` | Name in `eco/params.py`. Set on a copy of the calm world, never before calibration |
| `values` | Settings to run, including the default. Or give `low` and `high` and five settings are chosen |
| `scale` | Multiplies the number for display only |
| `needs` | Another lever that must move for this one to matter. Both are run together, and the page moves both. A name that is not a lever is treated as a switch |
| `how` | `"multiply"` scales something on the world object instead of a parameter. The repo rate uses `"repo"`. `"shock"` happens once, at the start, and needs a function in `SHOCKS` in `eco/web_data.py` |
| `names` | Words for special values, such as `{"1.0": "No limit"}` |
| `clears` | Levers put back to normal when this one moves, because they conflict |
| `outputs` | Series in the monthly row. `scale` 100 is shown as a change in points, anything else as a percent change. A series that is often zero is shown in its own unit |
| `links` | Lines in a network. A `key` naming a monthly series gives the line a width and a figure |

`web/levers.json` also holds `rename` (merge group names), `same_as` (drop a lever that repeats another), `overrides` (change a field of another feature's lever), and the position of each network node. If two lists hold the same lever, the feature's text wins and the values are combined. Normal values changed by the final calibration in `eco/full.py` win over the lists. The build switches (`people`, `finance` and so on) are always on and are never shown as levers. The build stops and lists every mistake, such as an unknown parameter or a wrong default.

## Notes for the merge

- The data was built from the model at aacdb20. On top of `integration`, only `web/`, `eco/web_data.py`, `tests/test_website.py` and this file changed.
- The data in `web/data.js` and `web/data/` comes from that model, so **no rebuild is needed unless the model or a lever list changes**.
- When you copy the site to `gh-pages`, copy the `web/data/` folder too, and delete old files in it.

## What the numbers say

- **The site and `results/full_levers.csv` agree on direction and rough size, but not always within their ranges.** Of 399 matching figures (19 changes, 7 measures, 3 years), 86 differ by more than the two 95% ranges allow. About 20 would be expected. The levers themselves are identical in both programs (tested on one world), so the gap comes from the worlds: the site uses seeds 0 to 23 with fintech lenders on, the table seeds 200 to 223 without them. I reran three changes on seeds 0 to 23 without fintech, and they stayed nearer the site. So the choice of worlds matters more than fintech lenders. All effects share the same 24 calm worlds, so one unlucky draw moves many figures together. **Read the ranges as slightly too narrow.**
- Examples, year 2: repo rate at 9.5%, output -2.3% on the site and -2.2% in the table. A pension of Rs 1,000 gives +1.7% and +2.2%.
- In the unchanged worlds 7 banks fail in 72 world-years. The page shows this as a check that is not met. The financial crash scenario has 38 failures, the oil shock 16.
- A pandemic with a lockdown lowers missed EMIs in year 2 (-12%), after a rise in year 1. Dearer oil barely moves missed EMIs (-1.4% in year 2). I did not trace why.
- In a failed monsoon firms' prices fall while food gets dearer, so the page leads with consumer prices, food included.
- `pass_through` does nothing unless the repo rate moves, so the page moves both.

## Tests

`python -m pytest tests/test_website.py` checks that:

- six big changes, crashes and a bank failure included, move the world exactly as in `eco.full_experiment`;
- the routes section ends at the same total as the repo lever, and every published check is shown;
- yearly figures match the monthly detail, and each setting has a run;
- estimates are plain sums, and the range shown holds for at least 85% of figures in the test mixes;
- recording does not change the world, and moving a lever leaves the calm world alone;
- a new lever works from a list alone, and mistakes in a list stop the build.

In Chromium I checked reset, one lever, a mix, scenarios, keeping, links, search, play, tooltips, phone and desktop widths, light and dark, and opening the file from disk. There were no script errors and no sideways scrolling. **Other browsers and real phones were not tested.**

## Weak spots

- "Which levers matter most" depends on how far each lever was tested, so it is not a fair race.
- The money network is measured from outside `step()`. EMIs paid leave out households that paid one loan and missed another. Tax and support figures are the government's own.
- The error range covers chance and mixing. It does not cover wrong assumptions in the model.
