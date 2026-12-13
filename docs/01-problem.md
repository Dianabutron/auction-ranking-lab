# 01 — Problem: who gets the sponsored slot?

> Independent product exercise. Built with public and synthetic data; not affiliated with any employer.

*Case: Auction ranking lab*

**In one line:** when a sponsored slot goes to whoever bids the most, the platform earns the highest price per click but shows ads people do not click, and small advertisers never win. This lab measures, on synthetic data, what it costs to rank by relevance instead.

---

## 1. Context

Many consumer apps sell a few **sponsored placements** on screens people see every day — the top of a home feed, a search results page, a category list. Each time the screen loads, the app decides which advertisers fill those slots, in what order, and what each one pays.

Most platforms decide with an **auction**: advertisers say the most they would pay for a click (their bid), and a ranking rule turns bids into slots. The rule is a product decision, not a technical detail. It decides:

- **What users see.** An irrelevant ad in the top slot is a worse screen.
- **What the platform earns.** Higher prices per click, or more clicks at lower prices.
- **Who can compete.** Whether a small advertiser with a relevant offer can ever beat a large one with a bigger budget.

## 2. The problem

Ranking by bid alone is simple and easy to explain to advertisers, but it optimizes only one side. The highest bidder is often a large advertiser targeting broadly, with an ad that fits the person only loosely.

The classic alternative is **Ad Rank**: multiply the bid by the predicted relevance of the ad for that person. A relevant ad with a lower bid can then win. But it has its own costs: prices per click fall, revenue depends on how good the relevance prediction is, and the rule is harder for advertisers to understand.

A product owner choosing between them needs numbers, not slogans: **how many clicks does relevance add, how much revenue does it cost, and how good does the prediction have to be?**

## 3. Questions this lab answers

1. **Bid only versus Ad Rank:** what changes in clicks, revenue, relevance and small-advertiser reach, on the same traffic?
2. **How much weight should relevance get?** Is there a setting between "bid only" and "full Ad Rank" that keeps most of the benefit at a lower cost?
3. **How good must the relevance prediction be** before Ad Rank stops paying off?

Every answer comes from a simulation with synthetic data. The results show how the mechanisms behave under stated assumptions; they are not business results. The assumptions are in [`02-model.md`](02-model.md).
