<h1 align="center">eBay 拍卖数据采集工具｜用 Python 导出拍品、出价和结束时间</h1>

[English](../../README.md) · [简体中文](README.md) · [日本語](../../docs/ja/README.md) · [Español](../../docs/es/README.md) · [Português](../../docs/pt-BR/README.md) · [한국어](../../docs/ko/README.md)

## Introduction

接下来哪些 eBay 拍品最先结束？哪些还可以直接买？输入关键词，通过 Browse API 查询美国站拍卖，按 UTC 结束时间排序，把出价次数、当前出价和一口价分列导出到 CSV、JSON。

> 已测试合成样本和模拟请求，未实测线上 API，不抓取网页。 本工具无需验证码求解服务或付费浏览器，不调用 [CapSolver](https://www.capsolver.com/?utm_source=github&utm_medium=referral&utm_campaign=ebay-scraper&utm_content=repository-readme)。平台 API 的权限、配额和费用需单独确认。

## 快速开始

Python 3.12 · 每次指定新的输出目录，无需安装第三方依赖。

~~~sh
python3 src/export.py --out exports/demo
~~~

[JSON input](../../examples/fixture.json) → [CSV](../../examples/report.csv) · [JSON](../../examples/report.json) · [Run metadata](../../examples/run.json)

| title | ends_utc | bids | current_bid_usd | buy_now_usd |
|---|---|---|---|---|
| Camera 6 | 2026-12-29T13:15:00+00:00 | 3 | 95.00 | — |
| Camera 1 | 2026-12-29T14:00:00+00:00 | 7 | 82.00 | 129.00 |
| Camera 2 | 2026-12-29T16:30:00+00:00 | 0 | — | 115.00 |

## 结果怎么看

Camera 6 在 13:15 最先结束。Camera 1 的当前出价是 82 美元，另有 129 美元的一口价，两者都不能当作成交价。Camera 2 还没人出价，当前出价留空，不写成零元。

演示时钟固定在 2026 年 12 月 29 日 12:00 UTC。四台相机中，三台在接下来 24 小时内结束，第四台要到次日 18:00 才结束。授权查询则使用实际运行开始时间。

~~~sh
python3 src/export.py --hours 48 --out exports/48h
python3 src/export.py --pages 1 --out exports/limited
~~~

## 授权查询和限制

将获准用于生产环境的应用令牌放在本地环境变量 EBAY_ACCESS_TOKEN。用不含个人信息的商品关键词搜索美国站拍卖。每页最多 25 条，读取 1 至 3 页，默认 2 页。时间窗可选 6、12、24 或 48 小时。扩大时间窗不会增加页数。

~~~sh
python3 src/export.py --authorized --query "camera lens" --hours 24 --pages 2 --out exports/auctions
~~~

EBAY_US · GET /buy/browse/v1/item_summary/search · AUCTION · endingSoonest

## 字段说明

| Input | CSV / JSON |
|---|---|
| itemId · title | item_id · title |
| itemEndDate | ends_utc |
| bidCount · currentBidPrice.value | bids · current_bid_usd |
| buyingOptions: FIXED_PRICE + price.value | buy_now_usd |

同一拍品可能同时提供一口价。一口价不再显示，不能证明商品已经卖掉。run.json 的 more 为 true 时，还有未读取的结果。即使筛选后是空表，也不代表整个站点没有匹配的拍品。

[eBay · Buy It Now and auctions](https://www.ebay.com/help/listings/selling-buy-now/selling-buy-now?id=4109)

## 需要付费服务吗？

不需要购买验证码服务或浏览器套餐。离线演示和授权查询的前提不同。

没有令牌时运行首条命令。401 或 403 请找应用负责人核对权限，429 则暂停。上次的输出目录不能重复使用。若数据不全或请求失败，不能据此判断商品下架。

## Responsible Use

仅使用获准的数据。不出价、不购买、不写入平台。遇到验证、拒绝、跳转、限流或异常内容即停止，不自动重试。勿分享令牌或个人资料，复核后删除非公开导出物。

## Testing

~~~sh
python3 -m unittest discover -s tests -v
python3 scripts/smoke.py
python3 scripts/check_links.py
~~~

[Engineering review](../../REVIEW.md) · [Security](../../SECURITY.md) · [Contributing](../../CONTRIBUTING.md) · [Support](../../SUPPORT.md)

## Conclusion

先按结束时间安排观察顺序，再用同一刊登编号对比两份完整报告里的出价变化。不要用记录消失推断成交。 本示例不代表 [CapSolver](https://www.capsolver.com/?utm_source=github&utm_medium=referral&utm_campaign=ebay-scraper&utm_content=repository-readme) 的线上集成测试。

## Maintainer Note

Developer sharing CapSolver integration examples.

## License

[MIT License](../../LICENSE)
