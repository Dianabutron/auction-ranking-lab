# 03 — Results: what ranking by relevance costs and buys

> Independent product exercise. Built with public and synthetic data; not affiliated with any employer.

*Case: Auction ranking lab*

**All results are simulated** on the synthetic world in [`02-model.md`](02-model.md). They show how the mechanisms behave under those assumptions; they are not business results. Raw numbers are in [`results/`](../results/); rebuild them with `python -m sim.run`.

---

## 1. Bid only versus Ad Rank

Same 20,000 page views, prediction error 0.25:

| Simulated metric | Bid only | Ad Rank | Ad Rank + relevance floor (0.6) |
|---|---|---|---|
| Clicks | 1,128 | 1,396 | 1,544 |
| Click-through rate | 1.88% | 2.33% | 2.57% |
| Platform revenue (BOB) | 2,474 | 2,200 | 2,003 |
| Average cost per click (BOB) | 2.19 | 1.58 | 1.30 |
| Average relevance of ads shown | 0.49 | 0.57 | 0.69 |
| Small advertisers' share of clicks | 0% | 12.3% | 26.8% |
| Advertiser surplus (BOB) | 1,275 | 2,010 | 2,209 |
| Slots filled | 100% | 100% | 100% |

![Simulated change against bid only](../charts/01-mechanisms.svg)

- **Ad Rank adds 24% more clicks and costs 11% of revenue.** Prices per click fall by 28%, because GSP lets a relevant ad keep its slot at a lower price.
- **Under bid only, small advertisers get no clicks at all.** With Ad Rank they get 12% of clicks; with the floor, 27%.
- **The relevance floor goes further in both directions:** 37% more clicks than bid only, 19% less revenue. With 40 advertisers there was always someone above the floor, so no slot went empty.

## 2. How much weight relevance should get

Changing alpha from 0 (bid only) to 2 (relevance counts twice):

![Simulated clicks and revenue by relevance weight](../charts/02-relevance-weight.svg)

| Relevance weight (alpha) | Clicks vs bid only | Revenue vs bid only | Small advertisers' share of clicks |
|---|---|---|---|
| 0 — bid only | — | — | 0% |
| 0.25 | +6% | −0.3% | 0% |
| **0.5** | **+22%** | **−0.4%** | **9%** |
| 0.75 | +25% | −5% | 12% |
| 1 — Ad Rank | +24% | −11% | 12% |
| 2 | +40% | −22% | 35% |

**The finding that matters:** the curve is not a straight trade. At alpha 0.5, the ranking gets **almost all of Ad Rank's click gain (+22% versus +24%) at almost no revenue cost (−0.4% versus −11%)**. Beyond that, every extra point of clicks costs revenue.

## 3. How good the relevance prediction has to be

Ad Rank compared with bid only, as the prediction error grows:

![Simulated change of Ad Rank against bid only by prediction error](../charts/03-prediction-error.svg)

| Prediction error | Clicks vs bid only | Revenue vs bid only |
|---|---|---|
| 0 — perfect | +39% | +5% |
| 0.25 | +24% | −11% |
| 0.5 | +18% | −20% |
| 1.0 | +12% | −26% |

- **With perfect prediction, Ad Rank wins on both sides:** more clicks and more revenue.
- **Revenue is what breaks first.** Errors push the wrong ads up and misprice the slots, so revenue turns negative as soon as prediction is imperfect, while the click gain shrinks but stays positive.
- **The relevance model is part of the product.** The business case for Ad Rank depends on investing in click prediction, not only on changing the ranking formula.

## 4. Recommendation

**Launch with a moderate relevance weight (alpha 0.5), not full Ad Rank, and raise it only as prediction improves.**

| Decision | Why | Trade-off accepted |
|---|---|---|
| Rank by bid × relevance^0.5 | +22% clicks and small advertisers enter the auction, at −0.4% revenue (simulated) | Less relevance than full Ad Rank; small advertisers get 9% of clicks instead of 12% |
| Do not launch the relevance floor yet | Its −19% revenue is a large cost for a benefit the simulation cannot value: user retention | Some low-fit ads keep showing |
| Tie any further increase in alpha to a measured drop in prediction error | Experiment 3: revenue only holds up when prediction is good | Slower path to the most relevant screen |
| Explain the rule to advertisers as "relevance lowers your price" | Under GSP, relevant ads pay less per click; that is the message that makes the change acceptable | More to explain than "highest bid wins" |

## 5. What the simulator cannot tell you

- **How advertisers re-bid.** If prices per click fall, some will raise bids; the revenue gap could close over time.
- **Whether better ads bring users back.** The click gain is the near-term signal; retention is the outcome that would justify a relevance floor.
- **The real prediction error.** It has to be measured on the platform's own click data before choosing alpha.

**Next step:** an A/B test on live traffic — bid only versus alpha 0.5 — measuring clicks, revenue per thousand views and, over several weeks, return visits.
