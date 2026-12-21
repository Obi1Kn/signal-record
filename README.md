# What happened after the signal?

**Ten famous Bitcoin signals, checked against every time they fired since 2014, and compared with what an ordinary day would have shown.**

Live demo: https://obi1kn.github.io/signal-record/ ([العربية](https://obi1kn.github.io/signal-record/ar/))

![screenshot](docs/screenshot.png)

"RSI below 30", "extreme fear", "death cross": these get quoted every week. This project counts every past episode of each one and asks a plain question: how often was the price higher 30, 90, 180 and 365 days later, and was that any different from picking a random day in the same period?

## What the data shows (build of 2026-12-19)

129 episodes across ten signals, January 2014 to December 2026. "Higher later" means the daily close N days after the first day of the episode was above the close on that day.

| Signal | Episodes | Higher after 90 days | All days, 90 days | Higher after 1 year | All days, 1 year |
|---|---:|---:|---:|---:|---:|
| RSI below 30 | 30 | 16 of 29 (55%) | 57% | 17 of 27 (63%) | 66% |
| Extreme fear (index 10 or lower) | 12 | 8 of 11 (73%) | 54% | 3 of 9 (33%) | 64% |
| Price below realized price | 6 | 1 of 5 (20%) | 57% | 4 of 5 (80%) | 66% |
| Price below 200-week average | 8 | 7 of 7 (100%) | 57% | 6 of 6 (100%) | 69% |
| Death cross | 13 | 7 of 12 (58%) | 57% | 5 of 12 (42%) | 66% |
| RSI above 70 | 36 | 22 of 36 (61%) | 57% | 26 of 35 (74%) | 66% |
| Extreme greed (index 90 or higher) | 4 | 3 of 4 (75%) | 54% | 3 of 4 (75%) | 64% |
| MVRV above 3 | 5 | 4 of 5 (80%) | 57% | 4 of 5 (80%) | 66% |
| Mayer Multiple above 2.4 | 3 | 2 of 3 (67%) | 57% | 1 of 3 (33%) | 66% |
| Golden cross | 12 | 9 of 12 (75%) | 57% | 8 of 11 (73%) | 66% |

A few things stand out, stated as counts and nothing more:

- **RSI below 30**, the most quoted "oversold" reading, fired 30 times. Ninety days later price was higher in 55% of the cases, against 57% for all days. On this measure it looked much like an ordinary day.
- **Extreme fear** was followed by a higher price one year later in 3 of 9 cases (33%), against 64% for all days since the index began in 2018.
- **RSI above 70**, often called "overbought", was followed by a higher price one year later in 74% of cases, more often than an ordinary day.
- **Price below the 200-week average** was followed by a higher price after one year in all 6 finished cases. Six cases is a small sample, and the page marks it as such.

Most rows have fewer than 10 cases. Small samples prove little; the page draws those rows with a hollow marker. Episodes of different signals also overlap, so several rows can be describing the same market fall. The table in this README is a snapshot; the live page and `docs/data/signal-record.json` are refreshed daily.

This is descriptive history. It is not investment advice, and past results do not predict future results.

## The rules

- **Signals**: RSI(14, Wilder) below 30 or above 70; Fear & Greed Index at 10 or lower, or 90 or higher; daily close below the realized price; close above 3 times the realized price (MVRV); close below its 1,400-day (200-week) average; close above 2.4 times its 200-day average (Mayer Multiple); 50-day average crossing under or over the 200-day average. The thresholds are the commonly used ones; they were not tuned to the result.
- **Episode**: starts on the first day a condition is true after more than 30 days without it. A condition already true on the first day of the data is not counted, because its real start is unknown.
- **Period**: from 2014-01-01 (earlier prices came from a very thin market). Fear & Greed starts in February 2018. Only finished UTC days are used.
- **Horizons**: 30, 90, 180 and 365 days. An episode enters a horizon only once that many days have passed.
- **Baseline**: the same share computed over every day of the same period, so each signal is compared with an ordinary day, not with zero.

All of it is in [`signal_record/engine.py`](signal_record/engine.py), about 150 lines of standard-library Python.

## Run it yourself

Python 3.9 or newer. No dependencies.

```bash
python -m signal_record                       # fetches data, writes docs/data/signal-record.json
python -m unittest discover -s tests -v       # offline tests, no network
python -m http.server -d docs 8000            # then open http://localhost:8000
```

A run makes three HTTP requests: two to Bitview, one to alternative.me.

The GitHub Action in `.github/workflows/update.yml` runs the tests on every push and rebuilds the JSON once a day, committing it only when it changed. To publish your own copy, enable GitHub Pages from the `docs/` folder.

## Data and licences

| Data | Source | Licence |
|---|---|---|
| Daily close, realized price | [Bitview](https://bitview.space) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), commercial use allowed with credit |
| Crypto Fear & Greed Index | [alternative.me](https://alternative.me/crypto/fear-and-greed-index/) | Free to use with attribution shown next to the data |
| RSI, averages, Mayer Multiple, MVRV ratio, episodes, shares | computed here | MIT |

If you reuse the JSON, keep both credits with it. No other data source is used.

## Made by Quant

This is the open version of the [signal record page on Quant](https://quant.btcacademy.online/en/tools/signal-record?utm_source=github&utm_medium=oss&utm_campaign=signal-record), the Bitcoin data platform of BTC Academy. The engine is the same, and on the same day the two give the same counts. Quant has more on-chain and market pages built the same way: open method, credited sources, no calls to act.

## Licence

[MIT](LICENSE). Copyright (c) 2026 Obaida Kotainy / Quant by Bitcoin Academy.
