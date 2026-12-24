# Word Radar

A world monitor built on what people suddenly search for.

- `site/` is the page. It shows a replay of 1 to 13 November 2026 until live data arrives.
- `collector/` reads Google's "Trending now" feed for 124 countries, applies the rules in `topics.json` and `engine.py`, and writes `live.json`.
- `.github/workflows/collect.yml` runs the collector about every 15 minutes and stores the result on the `live` branch.
- `.github/workflows/pages.yml` deploys the page.

## Set up

1. Create a **public** repository and push these files to `main`.
2. In **Settings > Pages**, set the source to **GitHub Actions**.
3. In **Actions**, run **Collect** once and check that its log says how many countries were read. Then run **Site**.

## Good to know

- GitHub may start scheduled runs late, and stops them after 60 days without activity in the repository.
- If Google refuses GitHub's servers, **Collect** fails with "No country could be read". It then needs to run on another machine.
- Rarity counts come from a two-year archive that leaves out non-Latin scripts, so the "rare" rule is off for those countries.

Search data: Google Trends. Yearly counts: [GoogleTrendArchive](https://huggingface.co/datasets/aurman/GoogleTrendArchive), CC BY 4.0.
