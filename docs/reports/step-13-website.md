# Step 13: the website

**Finding: the website works, and every number on it comes from the tested model.** Open `web/index.html` in a browser. It needs no installation or server.

## What it does

- Move the repo rate between 4.5% and 9.5% and watch 900 simulated households, grouped around their banks.
- Follow one household for 36 months, next to its twin in the world where nothing changed.
- See six measures over time, who falls behind, and why.
- Compare a trained credit model with a plain credit score.
- Read which checks passed, which failed and which guesses matter.

The page does not run the model. `python -m eco.web_data` runs it (24 worlds, 11 rates each, about two minutes) and saves the results in `web/data.js`.

## Is it correct?

| Check | Result |
| --- | --- |
| Missed EMIs on the page match the separate rate-rise experiment | Pass, to 0.01 points |
| No change in the rate shows no change anywhere | Pass |
| "Why" figures and credit figures match the result files | Pass |
| Sliders, tabs, play, picking a household, tapping a dot, keyboard | Pass, in Chromium |
| Desktop and phone widths, light and dark | Pass, no sideways scrolling or script errors |
| Other browsers and real phones | **Not tested** |

## Problems found on the way

- The first version showed the *percentage* rise in missed EMIs by income group. That made richer groups look worst hit, because almost none of them miss an EMI to begin with. It now shows extra households per 1,000 borrowers, and the poorer half is clearly hit hardest.
- The map is one sample of 900 households, so its counts jump around. At 6.5% it happens to show about as many households helped as hurt. The averages from 24 worlds are the result; the map is an illustration, and the page says so.
