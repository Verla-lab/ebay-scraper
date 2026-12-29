<h1 align="center">eBay Scraper — Auction Listings, Bids and End Times in Python</h1>

[English](../../README.md) · [简体中文](../../docs/zh-CN/README.md) · [日本語](../../docs/ja/README.md) · [Español](../../docs/es/README.md) · [Português](../../docs/pt-BR/README.md) · [한국어](README.md)

## Introduction

미국 eBay 경매를 키워드로 검색해 마감 순서대로 입찰 수, 현재 입찰가와 즉시 구매가를 CSV와 JSON으로 내보냅니다.

> 가상 데이터와 모의 HTTP만 검증했습니다. 실제 API는 미검증이며 웹 페이지를 수집하지 않습니다. 유료 인증 서비스나 브라우저는 필요하지 않습니다. [CapSolver](https://www.capsolver.com/?utm_source=github&utm_medium=referral&utm_campaign=ebay-scraper&utm_content=repository-readme) 호출은 없습니다. API 권한, 한도 및 요금을 확인하세요.

## 빠른 시작

Python 3.12 · 새 출력 폴더를 사용하세요. 추가 패키지가 필요 없습니다.

~~~sh
python3 src/export.py --out exports/demo
~~~

[JSON input](../../examples/fixture.json) → [CSV](../../examples/report.csv) · [JSON](../../examples/report.json) · [Run metadata](../../examples/run.json)

| title | ends_utc | bids | current_bid_usd | buy_now_usd |
|---|---|---|---|---|
| Camera 6 | 2026-12-29T13:15:00+00:00 | 3 | 95.00 | — |
| Camera 1 | 2026-12-29T14:00:00+00:00 | 7 | 82.00 | 129.00 |
| Camera 2 | 2026-12-29T16:30:00+00:00 | 0 | — | 115.00 |

## 결과 해석

Camera 6이 13:15 UTC에 먼저 끝납니다. Camera 1은 입찰가 82달러, 즉시 구매가 129달러입니다. Camera 2는 입찰이 없어 금액은 빈칸입니다.

예제 기준은 2026년 12월 29일 정오 UTC입니다. 4건 중 3건이 24시간 안에 끝납니다. 실시간 조회는 실행 시작 시각 기준입니다.

~~~sh
python3 src/export.py --hours 48 --out exports/48h
python3 src/export.py --pages 1 --out exports/limited
~~~

## 승인된 API와 한도

승인된 운영 앱 토큰을 EBAY_ACCESS_TOKEN에 설정하세요. 개인정보가 없는 검색어를 쓰세요. 페이지당 최대 25개, 1~3페이지(기본 2), 6·12·24·48시간 중 선택합니다.

~~~sh
python3 src/export.py --authorized --query "camera lens" --hours 24 --pages 2 --out exports/auctions
~~~

EBAY_US · GET /buy/browse/v1/item_summary/search · AUCTION · endingSoonest

## 필드

| Input | CSV / JSON |
|---|---|
| itemId · title | item_id · title |
| itemEndDate | ends_utc |
| bidCount · currentBidPrice.value | bids · current_bid_usd |
| buyingOptions: FIXED_PRICE + price.value | buy_now_usd |

즉시 구매가가 사라져도 판매를 뜻하지 않습니다. run.json의 more가 true이면 일부 결과입니다.

[eBay · Buy It Now and auctions](https://www.ebay.com/help/listings/selling-buy-now/selling-buy-now?id=4109)

## 유료 서비스가 필요한가요?

유료 CAPTCHA 서비스나 브라우저는 필요 없습니다.

토큰이 없으면 첫 예제를 사용하세요. 401이나 403은 권한을 확인하고 429에서는 중단하세요.

## Responsible Use

승인된 데이터만 사용합니다. 입찰과 구매는 하지 않습니다. 인증, 거부, 리디렉션, 한도 초과 또는 예상 밖 응답 시 재시도 없이 중단합니다. 개인정보와 토큰을 보호하고 검토 후 삭제하세요.

## Testing

~~~sh
python3 -m unittest discover -s tests -v
python3 scripts/smoke.py
python3 scripts/check_links.py
~~~

[Engineering review](../../REVIEW.md) · [Security](../../SECURITY.md) · [Contributing](../../CONTRIBUTING.md) · [Support](../../SUPPORT.md)

## Conclusion

마감 순으로 보고 같은 ID의 입찰가를 비교하세요. 누락을 판매로 간주하지 마세요. [CapSolver](https://www.capsolver.com/?utm_source=github&utm_medium=referral&utm_campaign=ebay-scraper&utm_content=repository-readme) 실서비스 연동 검증이 아닙니다.

## Maintainer Note

Developer sharing CapSolver integration examples.

## License

[MIT License](../../LICENSE)
