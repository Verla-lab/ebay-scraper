<h1 align="center">eBay Scraper — Auction Listings, Bids and End Times in Python</h1>

[English](../../README.md) · [简体中文](../../docs/zh-CN/README.md) · [日本語](README.md) · [Español](../../docs/es/README.md) · [Português](../../docs/pt-BR/README.md) · [한국어](../../docs/ko/README.md)

## Introduction

eBay 米国のオークションをキーワードで検索し、終了順に入札数、現在の入札額と即決価格を CSV と JSON に出力します。

> 合成データと模擬通信のみ検証済み。実 API は未検証。画面取得はしません。 有料ブラウザや認証代行は不要で、[CapSolver](https://www.capsolver.com/?utm_source=github&utm_medium=referral&utm_campaign=ebay-scraper&utm_content=repository-readme) は呼びません。API の許可、料金、上限は別途確認してください。

## 起動

Python 3.12 · 新規フォルダを指定します。追加パッケージは不要です。

~~~sh
python3 src/export.py --out exports/demo
~~~

[JSON input](../../examples/fixture.json) → [CSV](../../examples/report.csv) · [JSON](../../examples/report.json) · [Run metadata](../../examples/run.json)

| title | ends_utc | bids | current_bid_usd | buy_now_usd |
|---|---|---|---|---|
| Camera 6 | 2026-12-29T13:15:00+00:00 | 3 | 95.00 | — |
| Camera 1 | 2026-12-29T14:00:00+00:00 | 7 | 82.00 | 129.00 |
| Camera 2 | 2026-12-29T16:30:00+00:00 | 0 | — | 115.00 |

## 結果の見方

Camera 6 が13:15 UTCに最初に終了します。Camera 1 は入札82ドル、即決129ドル。Camera 2 の入札額はゼロではなく空欄です。

デモは2026年12月29日正午 UTC が基準です。24時間以内は4件中3件。実行時は開始時刻が基準です。

~~~sh
python3 src/export.py --hours 48 --out exports/48h
python3 src/export.py --pages 1 --out exports/limited
~~~

## 許可された API と制限

承認された本番アプリのトークンを EBAY_ACCESS_TOKEN に設定します。個人情報を含まない語句で検索。1ページ25件、最大3ページ、既定2ページ。期間は6、12、24、48時間です。

~~~sh
python3 src/export.py --authorized --query "camera lens" --hours 24 --pages 2 --out exports/auctions
~~~

EBAY_US · GET /buy/browse/v1/item_summary/search · AUCTION · endingSoonest

## 項目

| Input | CSV / JSON |
|---|---|
| itemId · title | item_id · title |
| itemEndDate | ends_utc |
| bidCount · currentBidPrice.value | bids · current_bid_usd |
| buyingOptions: FIXED_PRICE + price.value | buy_now_usd |

即決価格の消失は成約を意味しません。run.json の more が true なら一部の結果だけです。

[eBay · Buy It Now and auctions](https://www.ebay.com/help/listings/selling-buy-now/selling-buy-now?id=4109)

## 有料サービスは必要ですか？

有料認証やブラウザ契約は不要です。

鍵がなければ最初の例を実行します。401・403 は権限を確認し、429 は停止します。

## Responsible Use

許可済みデータのみ。入札や購入はしません。認証、拒否、転送、制限、異常時は停止し再試行しません。個人情報と鍵は共有せず、確認後に削除します。

## Testing

~~~sh
python3 -m unittest discover -s tests -v
python3 scripts/smoke.py
python3 scripts/check_links.py
~~~

[Engineering review](../../REVIEW.md) · [Security](../../SECURITY.md) · [Contributing](../../CONTRIBUTING.md) · [Support](../../SUPPORT.md)

## Conclusion

終了順に確認し、同じ商品 ID の入札額を比較します。欠落は成約ではありません。 [CapSolver](https://www.capsolver.com/?utm_source=github&utm_medium=referral&utm_campaign=ebay-scraper&utm_content=repository-readme) の実機検証ではありません。

## Maintainer Note

Developer sharing CapSolver integration examples.

## License

[MIT License](../../LICENSE)
