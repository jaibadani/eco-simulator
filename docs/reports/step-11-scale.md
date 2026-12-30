# Step 11: 10 million citizens

**Finding: Eco runs with 10 million citizens and gives the same answer as with 100,000.** Raising the repo rate from 5.5% to 9.5% adds 17.9% more households missing an EMI at full size, against 18.2% in the small world. In the big world that is about 17,100 extra households behind in a typical month.

![World sizes compared](../../results/scale.png)

| Citizens | Pairs of worlds | Missed EMIs | Unemployment | Investment | Output | One simulated month | Memory |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 100,000 | 24 | +18.2% | +1.67 points | -18.8% | -3.3% | 0.02 s | 0.1 GB |
| 1 million | 4 | +18.8% | +1.75 points | -18.7% | -3.4% | 0.28 s | 0.3 GB |
| 10 million | 1 | +17.9% | +1.70 points | -18.7% | -3.3% | 2.8 s | 2.1 GB |

Memory is for one process. A rate-rise experiment uses three at once. Times were measured while other jobs ran, so they are rough. The whole 10 million experiment took about 13 minutes.

## Is it correct?

| Check | Result |
| --- | --- |
| Money adds up in all 72 compared months | Pass, largest error 1 part in 10 trillion of GDP |
| Calm world at 10 million: unemployment 5.1%, debt 44.5%, bad loans 1.78% | Close to published 4.7%, 45.5%, 1.8% |
| Same answer as the small world | Pass: well inside the spread of the 24 small runs (14.9% to 22.3%) |
| Repeated at 10 million with another random seed | **Not done.** One run only |

## What this means

The big world does not make Eco more correct. It has the same rules and the same guesses, with less random noise. Many small worlds are the better use of time, because they also show how much luck matters. The number of banks stays at 20 in every size.
