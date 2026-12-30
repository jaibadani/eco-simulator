# Rules for building features in parallel

Several branches change Eco at once. These rules let them merge without breaking each other.

## Branches and files

| Branch | Own module | Own notes |
| --- | --- | --- |
| `feature/households` | `eco/households.py` | `docs/features/households.md` |
| `feature/firms` | `eco/firms.py` | `docs/features/firms.md` |
| `feature/policy` | `eco/policy.py` | `docs/features/policy.md` |
| `feature/finance` | `eco/finance.py` | `docs/features/finance.md` |
| `feature/external` | `eco/external.py` | `docs/features/external.md` |
| `feature/validation` | `eco/validation.py` | `docs/features/validation.md` |
| `feature/web` | `web/`, `eco/web_data.py` | `docs/features/web.md` |

- Put your logic in your own module and your tests in `tests/test_<branch>.py`.
- In `eco/world.py`, add only short, marked calls (`# hook: firms`). Do not reformat, rename, move or reorder existing lines.
- In `eco/params.py`, add your parameters in one block at the end, under a heading with your branch name. Do not change existing defaults. If one should change, say so in your notes.
- Do not edit `README.md`, `results/`, `docs/reports/`, `app.py` or the `gh-pages` branch. Only `feature/web` edits `web/`. The integrator does the rest.
- Do not commit rebuilt results or data. They will all be rebuilt after the merge.

## Rules for the model

1. **Neutral by default.** With your features at their defaults, a world must give exactly the same numbers as `main`. Test this. A feature that must be on for realism gets a switch, off by default, and your notes say why to turn it on.
2. **Every rupee moves from one account to another.** Use `pay_h` and `pay_f` for payments between banks. If you add a new holder of money or debt, add it to `deposits()`, `loans()` and `audit()`. `audit()` must pass every month, also with your features at extreme settings.
3. **Do not touch the shared random draws.** Drawing from `luck` shifts everybody else's numbers. Use your own stream: `np.random.default_rng([p.seed, self.t, K])` with K = 1 households, 2 firms, 3 policy, 4 finance, 5 external.
4. **Levers can change in a running world.** A lever is a parameter read from `self.p` every month, so `w = base.branch(); w.p.gst = 0.18; w.step()` works. Anything fixed when the world is built is not a lever.
5. **All state lives on the world object**, so `branch()` copies it.
6. **Stay fast.** Use NumPy arrays, with no Python loops over people or firms. A 100,000 citizen month takes about 0.02 seconds today. Say what your feature adds.
7. **Mark every number** PUBLISHED with a source link, TUNED, or GUESS.

## What your notes must contain

- A table of levers: parameter name, plain label, unit, default, sensible low and high, what it does.
- New outputs in the monthly row: name, unit, meaning.
- Each hook in `world.py`, and what must run before and after it.
- What you tested, what direction each lever should push things, whether it does, and what is still wrong or guessed.

## Commits

Commit as `jaibadani <93388618+jaibadani@users.noreply.github.com>`. Do not add co-author lines, session links or any mention of an AI tool to commits or files.

## Order of merging

firms, households, finance, policy, external, validation, web. After the merge the calm world is recalibrated once, with everything together, and every test and experiment runs again.
