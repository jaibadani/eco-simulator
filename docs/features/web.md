# Website and scenarios

**Finding: visitors can now move every lever, mix them, and compare whole scenarios. A mix that was never run is an estimate, and the page says so.**

The page is plain static files. Open `web/index.html`, or serve `web/` from any folder such as `/eco-simulator/`.

## What a visitor can do

- Move any lever. Each shows its normal setting, a plain explanation and where the number comes from.
- Start from a ready-made scenario, such as "Hard year" or "Budget cuts".
- See three networks: households around their banks, money moving between sectors, and the supply chain (only when the firms feature is present).
- Follow one household for 36 months beside its twin in the unchanged world.
- See each measure over time, which lever caused how much, and which income groups are hit.
- Keep up to three scenarios, compare them side by side, and copy a link to them.
- See which levers move a chosen measure most.

## How the numbers are made

One command rebuilds everything:

```bash
python -m eco.web_data              # the real build, 24 worlds
python -m eco.web_data --seeds 4    # a rough build
python -m eco.web_data --check      # only check the lever lists, takes a second
```

| What is shown | Where it comes from |
| --- | --- |
| One lever at a tested setting | Model run |
| A ready-made scenario | Model run of the whole scenario |
| Any other mix | **Estimate**: the separate effects added up, marked "Estimate" and drawn dashed |
| Household map for a mix | Estimate, from adding each lever's changes for that household |

@@TIMES@@

## How good are the estimates?

The build also runs 40 random mixes of two or more levers and compares them with the page's estimate. The page shows this comparison.

@@MIX@@

Adding was compared with multiplying percentage changes. Adding was closer, mainly for large shocks. Estimates are weakest near a cliff, such as a capital rule that stops most banks from lending.

## Adding levers

The controls and the build read the same lists: `web/levers.json` and every `docs/features/*.levers.json`. A new lever needs no new code. After adding one, run `--check`, then rebuild.

```json
{
  "switch": {"people": true},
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
| `switch` | Turned on in every world, because the feature is off by default. A dictionary, or the name of one switch |
| `param` | Name in `eco/params.py`. Set on a copy of the calm world, never before calibration |
| `values` | Settings to run, including the default. Or give `low` and `high` and five settings are chosen |
| `scale` | Multiplies the number for display only |
| `needs` | Another lever that must move for this one to matter. Both are run together, and the page moves both. A name that is not a lever is treated as a switch |
| `how` | `"multiply"` scales something on the world object instead of a parameter. The repo rate uses `"repo"` |
| `names` | Words for special values, such as `{"1.0": "No limit"}` |
| `clears` | Levers put back to normal when this one moves, because they conflict |
| `outputs` | Series in the monthly row. `scale` 100 is shown as a change in points, anything else as a percent change. A series that is often zero is shown in its own unit |
| `links` | Lines in a network. A `key` naming a monthly series gives the line a width and a figure |

`web/levers.json` also holds `rename` (merge group names), `same_as` (drop a lever that repeats another), `overrides` (change a field of another feature's lever), `world_if_available` (switches used once they exist), and the position of each network node. If two lists hold the same lever, the feature's text wins and the values are combined. The build stops and lists every mistake, such as an unknown parameter or a wrong default.

## Notes for the merge

- Only `web/`, `eco/web_data.py`, `tests/test_website.py` and this file changed. No hooks in `world.py` and no new parameters.
- `web/data.js` and `web/data/` are committed because the page needs them. **They come from `main` without the other features, so rebuild them after the merge.**
- When you copy the site to `gh-pages`, copy the `web/data/` folder too, and delete old files in it.
- @@INT@@
- The scenarios Oil shock, Failed monsoon, Failed monsoon with help, Pandemic and Trade war appear only when the trade levers are present.
- `README.md` still describes the old site and gives two minutes for the rebuild.
- The rate-rise, route, sensitivity, size and credit figures are read from `results/`. Rebuild those first.

## Tests

`python -m pytest tests/test_website.py` checks that:

- repo-rate effects equal the separate rate-rise experiment to 0.01 points;
- yearly figures match the monthly detail, and each setting has a run;
- estimates are plain sums, and the range shown holds for at least 85% of figures in the test mixes;
- recording does not change the world, and moving a lever leaves the calm world alone;
- a new lever works from a list alone, and mistakes in a list stop the build.

In Chromium I checked reset, one lever, a mix, scenarios, keeping, links, search, play, tooltips, phone and desktop widths, light and dark, and opening the file from disk. There were no script errors and no sideways scrolling. **Other browsers and real phones were not tested.**

## Weak spots

- Effects are averages for year 2. A lever with a short shock shows less there than in the monthly chart.
- "Which levers matter most" depends on how far each lever was tested, so it is not a fair race.
- The money network is measured from outside `step()`. EMIs paid leave out households that paid one loan and missed another. If the government feature is present, its own tax and support figures are used.
- Sales tax does not raise prices in `main`, and a household emergency lifts output a little because the money is spent at firms. Both follow from the model and the page says so.
- The error range covers chance and mixing. It does not cover wrong assumptions in the model.
