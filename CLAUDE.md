# Context for Claude Code

This repository is a product case study for Diana Butron-Callisaya's portfolio: **Auction ranking lab**, a simulator for ranking sponsored placements by bid and relevance. It is an independent product exercise built with synthetic data.

## Rules for this repository

- **Language:** everything in the repository is in English. Explanations to Diana can be in Spanish.
- **No employer references.** Never name a current or past employer, an employer's internal product or project names, or anything that suggests this case comes from employer work. Do not call it an "ad exchange"; describe it as an auction for sponsored placements.
- **Simulated results only.** Every metric comes from the simulation and is labeled *simulated*. Never present a result as a business result or as data from a real platform.
- **Reproducible.** Results and charts are only changed by running `python -m sim.run`; never edit the CSV or SVG files by hand. If the model changes, update the numbers in `docs/03-results.md` and `README.md` to match.
- **Every document** opens with: "Independent product exercise. Built with public and synthetic data; not affiliated with any employer."
- **No dependencies.** The code uses the Python standard library only.

## Structure

- `sim/` — `world.py` (synthetic data), `auction.py` (ranking and GSP pricing), `run.py` (experiments), `charts.py` (SVG)
- `tests/` — `python -m unittest discover -s tests -t .`
- `docs/01-03` — problem, model and assumptions, results and recommendation

## Decisions already made (do not reopen without Diana)

- Pricing: generalized second price for every ranking rule, so only the ranking changes between experiments.
- Outcomes as expected values, not random clicks.
- Recommendation: alpha 0.5 at launch; no relevance floor yet.
