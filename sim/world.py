"""
The synthetic world: audience segments, advertisers and page views.

Everything here is generated from a fixed seed. No real platform, advertiser or user
data is used. The numbers are assumptions chosen to be plausible, not measurements;
docs/02-model.md lists each one and why it was chosen.
"""

from dataclasses import dataclass
import math
import random

SEGMENTS = {
    # name: share of page views
    "Students": 0.22,
    "Young professionals": 0.24,
    "Parents": 0.18,
    "Commuters": 0.14,
    "Gamers": 0.12,
    "Small-business owners": 0.10,
}

CATEGORIES = ["Food delivery", "Mobile plans", "Fashion", "Personal finance", "Games", "Education", "Travel", "Home"]

# How well each category fits each segment, 0 (no fit) to 1 (perfect fit).
AFFINITY = {
    "Students":              {"Food delivery": .8, "Mobile plans": .7, "Fashion": .6, "Personal finance": .2, "Games": .7, "Education": .9, "Travel": .4, "Home": .1},
    "Young professionals":   {"Food delivery": .8, "Mobile plans": .6, "Fashion": .7, "Personal finance": .7, "Games": .3, "Education": .5, "Travel": .8, "Home": .4},
    "Parents":               {"Food delivery": .6, "Mobile plans": .5, "Fashion": .4, "Personal finance": .6, "Games": .2, "Education": .7, "Travel": .5, "Home": .9},
    "Commuters":             {"Food delivery": .5, "Mobile plans": .8, "Fashion": .3, "Personal finance": .4, "Games": .6, "Education": .3, "Travel": .6, "Home": .2},
    "Gamers":                {"Food delivery": .6, "Mobile plans": .7, "Fashion": .3, "Personal finance": .2, "Games": 1.0, "Education": .2, "Travel": .2, "Home": .1},
    "Small-business owners": {"Food delivery": .4, "Mobile plans": .6, "Fashion": .2, "Personal finance": .9, "Games": .1, "Education": .6, "Travel": .4, "Home": .5},
}

# Click-through rate of a perfectly relevant ad in each slot, top to bottom.
SLOT_CTR = [0.050, 0.030, 0.018]


@dataclass(frozen=True)
class Advertiser:
    id: str
    category: str
    size: str               # "large" or "small"
    value_per_click: float  # what a click is worth to the advertiser (BOB)
    bid: float              # max cost per click it bids (BOB)
    creative_quality: float  # multiplies CTR; 1.0 is average
    targets: tuple          # segments it chooses to reach


def true_ctr(ad: Advertiser, segment: str, slot: int) -> float:
    """Probability that a user in `segment` clicks `ad` shown in `slot`."""
    fit = AFFINITY[segment][ad.category]
    return SLOT_CTR[slot] * (0.15 + 0.85 * fit) * ad.creative_quality


def make_advertisers(n: int = 40, seed: int = 7) -> list[Advertiser]:
    rng = random.Random(seed)
    ads = []
    for i in range(n):
        size = "large" if rng.random() < 0.3 else "small"
        category = CATEGORIES[i % len(CATEGORIES)]
        # Large advertisers value clicks more and bid more; that is the tension the
        # ranking has to handle.
        value = rng.lognormvariate(math.log(2.4 if size == "large" else 1.2), 0.35)
        bid = round(value * rng.uniform(0.6, 0.9), 2)
        quality = round(rng.uniform(0.6, 1.3), 2)
        # Large advertisers target broadly; small ones pick fewer, better-fitting segments.
        ranked = sorted(SEGMENTS, key=lambda s: AFFINITY[s][category], reverse=True)
        if size == "large":
            targets = tuple(rng.sample(list(SEGMENTS), 4))
        else:
            targets = tuple(ranked[: rng.choice([1, 2])])
        ads.append(Advertiser(f"A{i + 1:02d}", category, size, round(value, 2), bid, quality, targets))
    return ads


def make_page_views(n: int = 20000, seed: int = 11) -> list[str]:
    rng = random.Random(seed)
    names, weights = zip(*SEGMENTS.items())
    return rng.choices(names, weights=weights, k=n)
