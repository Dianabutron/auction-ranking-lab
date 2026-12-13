"""
Run the three experiments and write results/ (CSV) and charts/ (SVG).

Usage, from the repository root:  python -m sim.run
All results are simulated on synthetic data. They show how the mechanisms behave under
the assumptions in docs/02-model.md; they are not business results.
"""

import csv
import os

from . import charts
from .auction import Mechanism, run
from .world import make_advertisers, make_page_views

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_NOISE = 0.25   # prediction error used unless an experiment varies it
FLOOR = 0.6         # relevance floor tested in experiment 1

MECHANISMS = [
    Mechanism("Bid only", alpha=0),
    Mechanism("Ad Rank", alpha=1),
    Mechanism("Ad Rank + relevance floor", alpha=1, min_relevance=FLOOR),
]


def write_csv(name, rows):
    path = os.path.join(ROOT, "results", name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v, 4) if isinstance(v, float) else v for k, v in row.items()})


def write_chart(name, svg):
    path = os.path.join(ROOT, "charts", name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(svg)


def change(row, base, key):
    return 100 * (row[key] / base[key] - 1)


def main():
    ads = make_advertisers()
    views = make_page_views()

    # Experiment 1 — three mechanisms on the same page views.
    e1 = [run(ads, views, m, BASE_NOISE) for m in MECHANISMS]
    write_csv("01-mechanisms.csv", e1)
    base = e1[0]
    keys = [("clicks", "Clicks"), ("revenue_bob", "Platform revenue"), ("avg_relevance", "Avg relevance")]
    write_chart("01-mechanisms.svg", charts.bars_vs_baseline(
        "Simulated change against ranking by bid only. "
        + "; ".join(f"{r['mechanism']}: " + ", ".join(f"{lbl} {change(r, base, k):+.0f}%" for k, lbl in keys) for r in e1[1:]),
        [lbl for _, lbl in keys],
        [
            {"name": e1[1]["mechanism"], "color": charts.C["blue"], "values": [change(e1[1], base, k) for k, _ in keys]},
            {"name": e1[2]["mechanism"], "color": charts.C["orange"], "values": [change(e1[2], base, k) for k, _ in keys]},
        ],
        lo=-30, hi=60, step=15,
    ))

    # Experiment 2 — how much weight relevance gets: score = bid × relevance ^ alpha.
    alphas = [0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2]
    e2 = [run(ads, views, Mechanism(f"alpha {a}", alpha=a), BASE_NOISE) for a in alphas]
    write_csv("02-relevance-weight.csv", e2)
    idx = lambda key: [100 * r[key] / e2[0][key] for r in e2]  # noqa: E731
    write_chart("02-relevance-weight.svg", charts.lines(
        "Simulated clicks and platform revenue as relevance weight alpha goes from 0 to 2, indexed to bid only = 100. "
        f"At alpha 2: clicks {idx('clicks')[-1]:.0f}, revenue {idx('revenue_bob')[-1]:.0f}.",
        alphas, "Relevance weight (alpha)",
        [
            {"name": "Clicks", "color": charts.C["blue"], "values": idx("clicks")},
            {"name": "Platform revenue", "color": charts.C["orange"], "values": idx("revenue_bob")},
        ],
        lo=60, hi=150, step=15, y_fmt=lambda v: f"{v:.0f}", x_fmt=lambda x: f"{x:g}", baseline=100,
    ))

    # Experiment 3 — how good the relevance prediction has to be.
    noises = [0, 0.25, 0.5, 0.75, 1.0]
    e3 = []
    for n in noises:
        bid_only = run(ads, views, MECHANISMS[0], n)
        ad_rank = run(ads, views, MECHANISMS[1], n)
        e3.append({
            "noise": n,
            "clicks_change_pct": change(ad_rank, bid_only, "clicks"),
            "revenue_change_pct": change(ad_rank, bid_only, "revenue_bob"),
            "relevance_change_pct": change(ad_rank, bid_only, "avg_relevance"),
        })
    write_csv("03-prediction-error.csv", e3)
    write_chart("03-prediction-error.svg", charts.lines(
        "Simulated change of Ad Rank against bid only as relevance prediction error grows from 0 to 1. "
        f"With perfect prediction: clicks {e3[0]['clicks_change_pct']:+.0f}%, revenue {e3[0]['revenue_change_pct']:+.0f}%. "
        f"With error 1.0: clicks {e3[-1]['clicks_change_pct']:+.0f}%, revenue {e3[-1]['revenue_change_pct']:+.0f}%.",
        noises, "Prediction error (std. dev. of log error)",
        [
            {"name": "Clicks", "color": charts.C["blue"], "values": [r["clicks_change_pct"] for r in e3]},
            {"name": "Platform revenue", "color": charts.C["orange"], "values": [r["revenue_change_pct"] for r in e3]},
        ],
        lo=-30, hi=45, step=15, y_fmt=lambda v: f"{v:+.0f}%" if round(v) else "0%", x_fmt=lambda x: f"{x:g}", baseline=0,
    ))

    for r in e1:
        print(f"{r['mechanism']:<28} clicks {r['clicks']:8.0f}  revenue BOB {r['revenue_bob']:8.0f}  "
              f"relevance {r['avg_relevance']:.3f}  small-advertiser clicks {100 * r['small_advertiser_click_share']:4.1f}%  "
              f"fill {100 * r['fill_rate']:5.1f}%")
    print("Wrote results/ and charts/.")


if __name__ == "__main__":
    main()
