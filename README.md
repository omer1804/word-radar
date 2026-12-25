# Word Radar

A live exchange of words: https://omer1804.github.io/word-radar/

Every word people suddenly search for is shown like a stock. Its price is the number of searches, it rises or cools, and one to five bars show how much it looks like something real.

- `collector/` reads Google "Trending now" for 124 countries. Each run takes a third of them, and a new run starts every five minutes.
  - `collect.py` reads the lists and keeps every step of every search for a day, and a week of what mattered.
  - `engine.py` and `topics.json` decide which question a search belongs to.
  - `market.py` joins searches into stories, rates them and writes the board.
- The branch `live` holds the newest result: `board.json` (now), `week.json` (the rest of the week) and `c/XX.json` (one list per country).
- `site/` is the page, in six languages (`?lang=he`, `en`, `ar`, `es`, `pt`, `fr`).

The bars are not a forecast. They add up visible facts: growth, countries, size, rarity and subject. `market.record()` checks every day how words with each number of bars turned out.
