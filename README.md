<h1 align="center">eBay Scraper — Auction Listings, Bids and End Times in Python</h1>

[English](README.md) · [简体中文](docs/zh-CN/README.md) · [日本語](docs/ja/README.md) · [Español](docs/es/README.md) · [Português](docs/pt-BR/README.md) · [한국어](docs/ko/README.md)

## Introduction

Which eBay auctions end soon, and what can you buy immediately? Search US auctions by keyword with the Browse API. Export a closing schedule with bids and any separate Buy It Now offer, sorted by UTC end time.

> Synthetic demo and mocked HTTP tested. Live API not tested. No page scraping. No solver or paid browser is required. [CapSolver](https://www.capsolver.com/?utm_source=github&utm_medium=referral&utm_campaign=ebay-scraper&utm_content=repository-readme) is not called. API access is separate; confirm permissions, quotas and costs with the platform.

## Quick start

Python 3.12 · Use a fresh output folder. No packages to install.

~~~sh
python3 src/export.py --out exports/demo
~~~

[JSON input](examples/fixture.json) → [CSV](examples/report.csv) · [JSON](examples/report.json) · [Run metadata](examples/run.json)

| title | ends_utc | bids | current_bid_usd | buy_now_usd |
|---|---|---|---|---|
| Camera 6 | 2026-12-29T13:15:00+00:00 | 3 | 95.00 | — |
| Camera 1 | 2026-12-29T14:00:00+00:00 | 7 | 82.00 | 129.00 |
| Camera 2 | 2026-12-29T16:30:00+00:00 | 0 | — | 115.00 |

## Read the output

Camera 6 closes first at 13:15 UTC. Camera 1 shows a current bid of $82 and a separate $129 offer. Neither proves a sale. Camera 2 has zero bids: its current bid is blank, not $0.

The fictional clock starts at noon UTC on December 29, 2026. Three cameras close within 24 hours. A fourth closes the next day at 18:00, outside that window. Live runs use their actual start time.

~~~sh
python3 src/export.py --hours 48 --out exports/48h
python3 src/export.py --pages 1 --out exports/limited
~~~

## Authorized API & limits

Set EBAY_ACCESS_TOKEN locally to an approved production application token. Use a non-sensitive keyword. The US auction search requests up to 25 results per page, 1–3 pages (default 2), with a 6, 12, 24 or 48 hour window. A page cap limits coverage even if the time window is wider.

~~~sh
python3 src/export.py --authorized --query "camera lens" --hours 24 --pages 2 --out exports/auctions
~~~

EBAY_US · GET /buy/browse/v1/item_summary/search · AUCTION · endingSoonest

## Fields

| Input | CSV / JSON |
|---|---|
| itemId · title | item_id · title |
| itemEndDate | ends_utc |
| bidCount · currentBidPrice.value | bids · current_bid_usd |
| buyingOptions: FIXED_PRICE + price.value | buy_now_usd |

An auction can also offer a fixed price. A missing price does not mean a sale. When more is true in run.json, results are partial. An empty time window says nothing about the whole marketplace.

[eBay · Buy It Now and auctions](https://www.ebay.com/help/listings/selling-buy-now/selling-buy-now?id=4109)

## Do you need a paid service?

No paid CAPTCHA plan or browser subscription. The two modes have different requirements.

No token: run the first command. HTTP 401/403: check access with the app owner. HTTP 429: stop. For a partial or failed run, do not append guessed prices.

## Responsible Use

Use only approved data. No bids, purchases or writes. Stop on verification, denial, redirects, rate limits or unexpected content; no retries. Never share tokens or personal data. Delete private exports after review.

## Testing

~~~sh
python3 -m unittest discover -s tests -v
python3 scripts/smoke.py
python3 scripts/check_links.py
~~~

[Engineering review](REVIEW.md) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Support](SUPPORT.md)

## Conclusion

Read the closing schedule first. Compare bids by the same item ID in two complete reports, and never infer a sale from a missing row. This is not a live [CapSolver](https://www.capsolver.com/?utm_source=github&utm_medium=referral&utm_campaign=ebay-scraper&utm_content=repository-readme) integration test.

## Maintainer Note

Developer sharing CapSolver integration examples.

## License

[MIT License](LICENSE)
