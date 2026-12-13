# 02 — Model: the synthetic world and the auction

> Independent product exercise. Built with public and synthetic data; not affiliated with any employer.

*Case: Auction ranking lab*

Everything below is synthetic and generated from fixed seeds, so every run gives the same numbers. The values are assumptions chosen to be plausible, not measurements of any real platform. The code is in [`sim/`](../sim/).

---

## 1. The synthetic world

**Traffic.** 20,000 page views of a screen with **3 sponsored slots**. Each view belongs to one of six audience segments:

| Segment | Share of views |
|---|---|
| Young professionals | 24% |
| Students | 22% |
| Parents | 18% |
| Commuters | 14% |
| Gamers | 12% |
| Small-business owners | 10% |

**Advertisers.** 40 advertisers across eight categories (food delivery, mobile plans, fashion, personal finance, games, education, travel, home).

| | Large (11) | Small (29) |
|---|---|---|
| Average bid per click | BOB 1.89 | BOB 0.94 |
| Segments targeted | 4, chosen broadly | 1–2, the best fit for their category |
| Average creative quality | 0.93 | 0.89 |

That split is the tension the ranking has to handle: large advertisers bid twice as much but target loosely; small ones bid less but reach the people their offer fits.

**Relevance.** A table gives the fit of each category for each segment, from 0 to 1 (games for gamers: 1.0; games for small-business owners: 0.1).

**Clicks.** The chance that a person clicks an ad is:

```
CTR = slot CTR × (0.15 + 0.85 × fit) × creative quality
```

with slot CTRs of 5.0%, 3.0% and 1.8% from top to bottom for a perfectly relevant ad.

## 2. The auction

For every page view, the ads that target that segment compete:

```
score = bid × predicted relevance ^ alpha
```

- **alpha = 0** — rank by bid only.
- **alpha = 1** — Ad Rank: bid × relevance.
- **alpha between 0 and 1** — relevance counts, but less than money.

The top three scores win the slots. Each winner pays the **generalized second price (GSP)**: the lowest bid that would still have kept its position (next score ÷ own relevance ^ alpha), never more than its own bid.

**Relevance floor (optional).** Ads whose predicted relevance for the segment is below a minimum are not shown at all, even if they bid the most.

**Prediction error.** The platform never knows true relevance. Its estimate is the truth multiplied by log-normal error; the error is fixed per advertiser and segment, like a model that is consistently wrong about some pairs. The default error is 0.25 (standard deviation of the log error); experiment 3 varies it from 0 to 1.

## 3. Metrics

All metrics are **simulated**. They are expected values (click probability × price) rather than random clicks, so two mechanisms run on the same page views are compared without sampling noise.

| Metric | What it stands for |
|---|---|
| Clicks and CTR | Value for users: are the ads shown useful enough to click? |
| Platform revenue and average cost per click | Value for the platform |
| Average relevance of ads shown | Quality of the screen |
| Small advertisers' share of clicks | How open the marketplace is |
| Advertiser surplus | Value for advertisers: what clicks are worth to them minus what they paid |
| Fill rate | Share of slots filled; drops when a relevance floor leaves slots empty |

## 4. Assumptions and limits

| Assumption | Why it matters | What would change with real data |
|---|---|---|
| Advertisers keep the same bids under every rule | In reality they re-bid when prices change; long-run revenue could differ | Run each rule long enough for bids to settle, or model bidding behavior |
| Users react only to the ads in front of them | Better ads could bring users back more often; the simulation does not count that | Measure retention and return visits in an experiment |
| Relevance is a fixed table per segment and category | Real relevance varies by person and moment | Use observed click data to estimate it |
| One screen, three slots, one day of traffic | No budgets, pacing or competition between screens | Add budgets and several placements |

These limits are why the results are a way to reason about the decision, not a forecast.
