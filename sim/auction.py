"""
The auction: which sponsored placements a page view shows, in what order, and at what price.

Ranking score:   score = bid × predicted_relevance ^ alpha
Price per click: generalized second price (GSP) — the lowest bid that would still have
                 kept the slot: next_score ÷ own_relevance ^ alpha, never above the bid.

alpha = 0 ranks by bid alone; alpha = 1 is the classic "Ad Rank" (bid × quality);
alpha > 1 weighs relevance more than money.

Outcomes are computed as expected values (click probability × price) instead of random
clicks, so two mechanisms run on the same page views are compared without sampling noise.
"""

from dataclasses import dataclass
import math
import random

from .world import AFFINITY, SLOT_CTR, Advertiser, true_ctr

MIN_PRICE = 0.05  # BOB; price when nobody is ranked below


@dataclass(frozen=True)
class Mechanism:
    name: str
    alpha: float = 1.0
    min_relevance: float = 0.0  # relevance floor: ads predicted below it are not shown


@dataclass
class Outcome:
    page_views: int = 0
    impressions: int = 0
    clicks: float = 0.0
    revenue: float = 0.0
    relevance_sum: float = 0.0
    small_clicks: float = 0.0
    advertiser_surplus: float = 0.0

    def summary(self) -> dict:
        slots = self.page_views * len(SLOT_CTR)
        return {
            "page_views": self.page_views,
            "fill_rate": self.impressions / slots,
            "clicks": self.clicks,
            "ctr": self.clicks / self.impressions if self.impressions else 0.0,
            "revenue_bob": self.revenue,
            "revenue_per_1000_views_bob": 1000 * self.revenue / self.page_views,
            "avg_cpc_bob": self.revenue / self.clicks if self.clicks else 0.0,
            "avg_relevance": self.relevance_sum / self.impressions if self.impressions else 0.0,
            "small_advertiser_click_share": self.small_clicks / self.clicks if self.clicks else 0.0,
            "advertiser_surplus_bob": self.advertiser_surplus,
        }


def predicted_relevance(ads: list[Advertiser], noise: float, seed: int = 3) -> dict:
    """The platform's estimate of each ad's relevance per segment.

    True relevance is the ad's click rate in the top slot, relative to a perfect ad.
    The estimate multiplies it by log-normal error with standard deviation `noise`
    (0 = perfect prediction). The error is fixed per ad and segment, like a model that
    is consistently wrong about some pairs, not randomly wrong on every view.
    """
    rng = random.Random(seed)
    est = {}
    for ad in ads:
        for segment in AFFINITY:
            truth = true_ctr(ad, segment, 0) / SLOT_CTR[0]
            error = math.exp(rng.gauss(0, noise) - noise**2 / 2) if noise else 1.0
            est[(ad.id, segment)] = truth * error
    return est


def rank(eligible: list[Advertiser], segment: str, relevance: dict, mech: Mechanism):
    """Return [(ad, slot, price)] for one page view."""
    scored = sorted(
        ((ad.bid * relevance[(ad.id, segment)] ** mech.alpha, ad) for ad in eligible),
        key=lambda pair: pair[0],
        reverse=True,
    )
    scored = [(s, ad) for s, ad in scored if relevance[(ad.id, segment)] >= mech.min_relevance]
    winners = []
    for slot in range(min(len(SLOT_CTR), len(scored))):
        _, ad = scored[slot]
        next_score = scored[slot + 1][0] if slot + 1 < len(scored) else 0.0
        quality = relevance[(ad.id, segment)] ** mech.alpha
        price = next_score / quality if next_score > 0 else MIN_PRICE
        winners.append((ad, slot, min(max(price, MIN_PRICE), ad.bid)))
    return winners


def run(ads: list[Advertiser], page_views: list[str], mech: Mechanism, noise: float) -> dict:
    relevance = predicted_relevance(ads, noise)
    by_segment = {s: [ad for ad in ads if s in ad.targets] for s in AFFINITY}
    out = Outcome()
    for segment in page_views:
        out.page_views += 1
        for ad, slot, price in rank(by_segment[segment], segment, relevance, mech):
            p_click = true_ctr(ad, segment, slot)
            out.impressions += 1
            out.clicks += p_click
            out.revenue += p_click * price
            out.relevance_sum += AFFINITY[segment][ad.category]
            out.advertiser_surplus += p_click * (ad.value_per_click - price)
            if ad.size == "small":
                out.small_clicks += p_click
    return {"mechanism": mech.name, "alpha": mech.alpha, "min_relevance": mech.min_relevance, "noise": noise, **out.summary()}
