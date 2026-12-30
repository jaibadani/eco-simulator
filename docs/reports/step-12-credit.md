# Step 12: fintech lenders and a credit model

**Finding: approving the same share of applicants (about 75%), a trained model cut lenders' losses by 46% (±4) compared with a plain credit-score cut-off. Much of its power comes from seeing how much savings the applicant has.**

## What changed

Ten fintech lenders now give 12-month unsecured loans of about one and a half months' income, paid for with their own money and loans from banks. A credit bureau scores every household from its payment history. Fintech lending is off unless you ask for it, so earlier results do not change.

I trained a logistic regression on 86,184 simulated loans from eight worlds and tested it on 43,498 loans from four worlds it never saw. "Default" means missing three EMIs in a row.

![Model against score](../../results/credit_model.png)

| What the lender can see | AUC (0.5 is a coin toss, 1 is perfect) |
| --- | --- |
| Payment history only | 0.75 |
| Everything except savings | 0.84 |
| Savings only | 0.84 |
| Everything | 0.88 |

## Lending rules put back into the economy

Average over years 2 and 3, 24 paired worlds, repo rate at 5.5%. Changes are against a cut-off of 700.

| Rule | Approved | Fintech loans | Losses per rupee lent | Households missing any EMI |
| --- | --- | --- | --- | --- |
| Score of 700 or more | 71% | Baseline | 0.60% | Baseline |
| Score of 620 or more | 75% | +2.6% | 0.68% | +1.2% (±0.4) |
| Everyone who passes the basic checks | 100% | +13.4% | 1.09% | +7.9% (±0.3) |
| Trained model | 76% | +4.2% | 0.37% | -3.6% (±0.3) |

Lending to everyone nearly doubles losses and puts more households behind. It does not measurably raise output. The pattern is the same at a 9.5% repo rate. No lender failed under any rule.

## Is it correct?

| Check | Result |
| --- | --- |
| Money adds up for lenders and banks | Pass |
| Results with fintech switched off are unchanged | Pass |
| Predicted risk matches what happened, in ten risk bands | Pass: 13.6% predicted, 13.3% actual in the eighth band; 37% against 40% in the riskiest |
| Model works on worlds it never saw | Pass: AUC 0.88, and 0.87 on its training worlds |
| Loss rates match real fintech lenders | **Not checked** |

## Read this before quoting the numbers

- The borrowers are simulated by the same rules every time. Real people are far less predictable, so a real model would do worse.
- I made up the credit score's rules. It is simple, and most good payers sit at the maximum. Beating it is easier than beating a real bureau score.
- The model sees exact savings. A real lender would need the borrower's consent to see bank data.
- Losses look low partly because many households that miss three EMIs later catch up here. I have not checked how often that happens in India.
- Default was recorded while lending to everyone, which real lenders cannot do. Their data covers only people they approved.
- Interest margins, loan sizes and demand are guesses.
