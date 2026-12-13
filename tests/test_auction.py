import unittest

from sim.auction import MIN_PRICE, Mechanism, predicted_relevance, rank, run
from sim.world import SLOT_CTR, Advertiser, make_advertisers, make_page_views


def ad(id_, bid, quality=1.0, category="Games"):
    return Advertiser(id_, category, "small", value_per_click=bid * 1.2, bid=bid,
                      creative_quality=quality, targets=("Gamers",))


class RankingTest(unittest.TestCase):
    def setUp(self):
        self.ads = [ad("A", 2.0, 0.6), ad("B", 1.5, 1.2), ad("C", 1.0, 1.0), ad("D", 0.5, 1.3)]
        self.rel = predicted_relevance(self.ads, noise=0)

    def test_bid_only_ranks_by_bid_and_charges_next_bid(self):
        winners = rank(self.ads, "Gamers", self.rel, Mechanism("bid", alpha=0))
        self.assertEqual([w[0].id for w in winners], ["A", "B", "C"])
        self.assertEqual([round(w[2], 2) for w in winners], [1.5, 1.0, 0.5])

    def test_ad_rank_rewards_relevance(self):
        winners = rank(self.ads, "Gamers", self.rel, Mechanism("ad rank", alpha=1))
        self.assertEqual(winners[0][0].id, "B")  # 1.5 × 1.2 beats 2.0 × 0.6

    def test_price_never_exceeds_bid_and_never_below_minimum(self):
        for alpha in (0, 0.5, 1, 2):
            for a, _, price in rank(self.ads, "Gamers", self.rel, Mechanism("m", alpha=alpha)):
                self.assertLessEqual(price, a.bid + 1e-9)
                self.assertGreaterEqual(price, MIN_PRICE)

    def test_gsp_price_keeps_the_slot(self):
        # Paying the GSP price, the winner's score would exactly tie the next one.
        mech = Mechanism("ad rank", alpha=1)
        winners = rank(self.ads, "Gamers", self.rel, mech)
        first, second = winners[0], winners[1]
        q1 = self.rel[(first[0].id, "Gamers")]
        q2 = self.rel[(second[0].id, "Gamers")]
        self.assertAlmostEqual(first[2] * q1, second[0].bid * q2)

    def test_relevance_floor_removes_low_relevance_ads(self):
        winners = rank(self.ads, "Gamers", self.rel, Mechanism("floor", alpha=1, min_relevance=0.9))
        self.assertTrue(all(self.rel[(w[0].id, "Gamers")] >= 0.9 for w in winners))

    def test_at_most_one_ad_per_slot(self):
        winners = rank(self.ads, "Gamers", self.rel, Mechanism("m"))
        self.assertLessEqual(len(winners), len(SLOT_CTR))


class SimulationTest(unittest.TestCase):
    def test_runs_are_deterministic(self):
        ads, views = make_advertisers(), make_page_views(2000)
        self.assertEqual(run(ads, views, Mechanism("m"), 0.25), run(ads, views, Mechanism("m"), 0.25))

    def test_perfect_prediction_ad_rank_gets_more_clicks_than_bid_only(self):
        ads, views = make_advertisers(), make_page_views(2000)
        bid_only = run(ads, views, Mechanism("bid", alpha=0), 0)
        ad_rank = run(ads, views, Mechanism("ad rank", alpha=1), 0)
        self.assertGreater(ad_rank["clicks"], bid_only["clicks"])


if __name__ == "__main__":
    unittest.main()
