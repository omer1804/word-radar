# Word Radar

A world monitor built on what people suddenly search for.

- `site/` is the page. It shows a replay of 1 to 13 November 2026 until live data arrives.
- `collector/` reads Google's "Trending now" feed for 124 countries, applies the rules in `topics.json` and `engine.py`, and writes `live.json`.
- `.github/workflows/collect.yml` runs `collector/run.sh`: one polite pass over a third of the countries every five minutes, stored on the `live` branch. Each run starts the next one; GitHub's timer only restarts the chain if it breaks.
- `.github/workflows/pages.yml` deploys the page.

## Set up

1. Create a **public** repository and push these files to `main`.
2. In **Settings > Pages**, set the source to **GitHub Actions**.
3. In **Actions**, run **Collect** once and check that its log says how many countries were read. Then run **Site**.

## Good to know

- The job is free in a public repository, but it runs all day. If GitHub ever objects, start `collector/collect.py` every five minutes from a small server instead.
- GitHub stops scheduled restarts after 60 days without activity in the repository.
- Google limits how many feeds one address may read. The collector stops a pass at the first refusal, halves the next ones and waits 20 minutes if nothing could be read. Do not raise `PASS`.
- Rarity counts come from a two-year archive that leaves out non-Latin scripts, so the "rare" rule is off for those countries.

## Topics

- `topics.json` holds six subjects: business, nature, outages, emergencies, health and rumours. A topic matches the words people typed (`re`); business and emergency topics also match the headlines Google links to a search (`head`), because a person's name says nothing by itself.
- Alerts from several countries become one event only when they name the same thing or, for earthquakes, storms and power cuts, when the countries are neighbours (`link`).
- A new topic also needs `q_`, `t_` lines in every file of `site/lang/` and a place in `CAT` in `site/app.js`.
- The exchange rate beside a currency signal is read by the page from [exchange-api](https://github.com/fawazahmed0/exchange-api), once a day per date.

Search data: Google Trends. Yearly counts: [GoogleTrendArchive](https://huggingface.co/datasets/aurman/GoogleTrendArchive), CC BY 4.0.
