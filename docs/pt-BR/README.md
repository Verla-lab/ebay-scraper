<h1 align="center">eBay Scraper — Auction Listings, Bids and End Times in Python</h1>

[English](../../README.md) · [简体中文](../../docs/zh-CN/README.md) · [日本語](../../docs/ja/README.md) · [Español](../../docs/es/README.md) · [Português](README.md) · [한국어](../../docs/ko/README.md)

## Introduction

Pesquise leilões do eBay dos EUA por palavra-chave e exporte horários de encerramento, lances e compra imediata em CSV e JSON.

> Dados sintéticos e HTTP simulado. API real não testada. Não lê páginas da web. Não exige verificação paga nem navegador pago. Não chama [CapSolver](https://www.capsolver.com/?utm_source=github&utm_medium=referral&utm_campaign=ebay-scraper&utm_content=repository-readme). Confirme permissões, cotas e custos da API.

## Início rápido

Python 3.12 · Use uma pasta nova. Sem dependências adicionais.

~~~sh
python3 src/export.py --out exports/demo
~~~

[JSON input](../../examples/fixture.json) → [CSV](../../examples/report.csv) · [JSON](../../examples/report.json) · [Run metadata](../../examples/run.json)

| title | ends_utc | bids | current_bid_usd | buy_now_usd |
|---|---|---|---|---|
| Camera 6 | 2026-12-29T13:15:00+00:00 | 3 | 95.00 | — |
| Camera 1 | 2026-12-29T14:00:00+00:00 | 7 | 82.00 | 129.00 |
| Camera 2 | 2026-12-29T16:30:00+00:00 | 0 | — | 115.00 |

## Resultados

Camera 6 termina primeiro às 13:15 UTC. Camera 1 tem lance de US$ 82 e compra imediata de US$ 129. Camera 2 não tem lances; o valor fica vazio.

O exemplo começa em 29 de dezembro de 2026 às 12:00 UTC. Três de quatro leilões encerram em 24 horas. A consulta usa a hora inicial real.

~~~sh
python3 src/export.py --hours 48 --out exports/48h
python3 src/export.py --pages 1 --out exports/limited
~~~

## API autorizada e limites

Configure EBAY_ACCESS_TOKEN com um token de aplicativo de produção autorizado. Não inclua dados pessoais. Até 25 itens por página, de uma a três páginas (duas por padrão), e 6, 12, 24 ou 48 horas.

~~~sh
python3 src/export.py --authorized --query "camera lens" --hours 24 --pages 2 --out exports/auctions
~~~

EBAY_US · GET /buy/browse/v1/item_summary/search · AUCTION · endingSoonest

## Campos

| Input | CSV / JSON |
|---|---|
| itemId · title | item_id · title |
| itemEndDate | ends_utc |
| bidCount · currentBidPrice.value | bids · current_bid_usd |
| buyingOptions: FIXED_PRICE + price.value | buy_now_usd |

A opção de compra pode sumir sem venda. Se more for true em run.json, os resultados são parciais.

[eBay · Buy It Now and auctions](https://www.ebay.com/help/listings/selling-buy-now/selling-buy-now?id=4109)

## É necessário pagar?

Sem plano pago de CAPTCHA ou navegador.

Sem token, use o primeiro exemplo. Confira permissões em 401 ou 403 e pare em 429.

## Responsible Use

Use apenas dados autorizados. Sem compras ou lances. Verificação, recusa, redirecionamento, limite ou conteúdo inesperado interrompem a execução sem nova tentativa. Proteja chaves e dados pessoais. Exclua relatórios privados.

## Testing

~~~sh
python3 -m unittest discover -s tests -v
python3 scripts/smoke.py
python3 scripts/check_links.py
~~~

[Engineering review](../../REVIEW.md) · [Security](../../SECURITY.md) · [Contributing](../../CONTRIBUTING.md) · [Support](../../SUPPORT.md)

## Conclusion

Compare lances pelo mesmo ID e horário de encerramento. Ausência não comprova venda. Não houve teste real de integração com [CapSolver](https://www.capsolver.com/?utm_source=github&utm_medium=referral&utm_campaign=ebay-scraper&utm_content=repository-readme).

## Maintainer Note

Developer sharing CapSolver integration examples.

## License

[MIT License](../../LICENSE)
