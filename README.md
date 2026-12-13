# Auction ranking lab

> **Independent product exercise.** Built with public and synthetic data; not affiliated with any employer.

A simulator for a product decision every platform with sponsored placements has to make: **rank ads by bid, or by bid and relevance?** It runs a real auction (ranking plus generalized second-price pricing) on synthetic traffic and advertisers, and measures what each rule does to users, the platform and advertisers.

## The problem

When a sponsored slot goes to whoever bids the most, the platform earns the highest price per click, but users see ads that fit them loosely and small advertisers never win. Ranking by relevance fixes that, but lowers prices and depends on predicting relevance well. A product owner needs to know **how many clicks relevance adds, how much revenue it costs, and how good the prediction has to be.**

→ [`docs/01-problem.md`](docs/01-problem.md)

## Approach

| Step | What | File |
|---|---|---|
| 1. Build a synthetic world | 6 audience segments, 40 advertisers (11 large, 29 small), 20,000 page views, 3 slots | [`sim/world.py`](sim/world.py) |
| 2. Implement the auction | `score = bid × relevance ^ alpha`, GSP pricing, optional relevance floor, prediction error | [`sim/auction.py`](sim/auction.py) |
| 3. Run three experiments | Rule comparison · relevance weight from 0 to 2 · prediction error from 0 to 1 | [`sim/run.py`](sim/run.py) |
| 4. Test the mechanics | 8 unit tests: ranking, GSP prices, floor, determinism | [`tests/`](tests/) |
| 5. Write it up | Model, assumptions and limits; results and a recommendation | [`docs/`](docs/) |

## Results (simulated — not business results)

| Simulated metric | Bid only | Ad Rank | Ad Rank + relevance floor |
|---|---|---|---|
| Clicks | 1,128 | 1,396 (+24%) | 1,544 (+37%) |
| Platform revenue (BOB) | 2,474 | 2,200 (−11%) | 2,003 (−19%) |
| Small advertisers' share of clicks | 0% | 12% | 27% |

![Simulated change against bid only](charts/01-mechanisms.svg)

1. **A moderate relevance weight is the sweet spot.** At alpha 0.5, the ranking gets +22% clicks for −0.4% revenue — almost all of full Ad Rank's click gain without its revenue cost.
2. **Revenue depends on prediction quality.** With perfect relevance prediction, Ad Rank raises both clicks (+39%) and revenue (+5%). With realistic error, revenue falls first.
3. **Bid-only ranking shuts out small advertisers:** 0% of clicks, against 9–27% under the relevance rules.

**Recommendation:** launch with alpha 0.5 and raise it only as relevance prediction improves → [`docs/03-results.md`](docs/03-results.md)

## Run it

Python 3.9+ and nothing else.

```bash
python -m sim.run                                  # writes results/ and charts/
python -m unittest discover -s tests -t .          # runs the tests
```

## Repository

```
sim/       world.py (synthetic data) · auction.py (ranking and pricing) · run.py (experiments) · charts.py
tests/     unit tests for the auction
results/   CSV output of each experiment
charts/    SVG charts
docs/      01 problem · 02 model and assumptions · 03 results and recommendation
```

---

**Diana Butron-Callisaya** · Product Owner · Cochabamba, Bolivia · Available for remote work (GMT-4)
