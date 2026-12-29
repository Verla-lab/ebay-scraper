<h1 align="center">eBay Scraper — Auction Listings, Bids and End Times in Python</h1>

[English](../../README.md) · [简体中文](../../docs/zh-CN/README.md) · [日本語](../../docs/ja/README.md) · [Español](README.md) · [Português](../../docs/pt-BR/README.md) · [한국어](../../docs/ko/README.md)

## Introduction

Busca subastas de eBay EE. UU. por palabra clave y exporta horarios de cierre, pujas y precios de compra inmediata en CSV y JSON.

> Pruebas sintéticas y HTTP simulado. API real sin probar. No lee páginas web. No se requieren servicios de verificación ni navegador de pago. No se llama a [CapSolver](https://www.capsolver.com/?utm_source=github&utm_medium=referral&utm_campaign=ebay-scraper&utm_content=repository-readme). Confirma permisos, cuotas y costos de la API.

## Inicio rápido

Python 3.12 · Usa una carpeta nueva. Sin dependencias adicionales.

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

Camera 6 termina primero a las 13:15 UTC. Camera 1 tiene una puja de 82 USD y compra inmediata de 129 USD. Camera 2 no tiene pujas: el precio queda vacío.

La prueba parte del 29 de diciembre de 2026 a las 12:00 UTC. Tres de cuatro subastas terminan en 24 horas. En vivo se usa la hora inicial real.

~~~sh
python3 src/export.py --hours 48 --out exports/48h
python3 src/export.py --pages 1 --out exports/limited
~~~

## API autorizada y límites

Configura EBAY_ACCESS_TOKEN con un token de aplicación autorizado de producción. Usa términos sin datos personales. Hasta 25 resultados por página, entre una y tres páginas (dos por defecto) y 6, 12, 24 o 48 horas.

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

Una opción de compra puede desaparecer sin venta. Si more es true en run.json, el informe es parcial.

[eBay · Buy It Now and auctions](https://www.ebay.com/help/listings/selling-buy-now/selling-buy-now?id=4109)

## ¿Se requiere un servicio de pago?

No necesitas un plan de CAPTCHA ni navegador de pago.

Sin token, usa el primer ejemplo. Revisa permisos ante 401 o 403 y detente ante 429.

## Responsible Use

Solo datos autorizados. Sin compras ni pujas. Ante verificación, rechazo, redirección, límite o contenido inesperado se detiene sin reintentar. Protege claves y datos personales. Borra los informes privados.

## Testing

~~~sh
python3 -m unittest discover -s tests -v
python3 scripts/smoke.py
python3 scripts/check_links.py
~~~

[Engineering review](../../REVIEW.md) · [Security](../../SECURITY.md) · [Contributing](../../CONTRIBUTING.md) · [Support](../../SUPPORT.md)

## Conclusion

Ordena por cierre y compara pujas por ID. Una ausencia no indica una venta. No se probó una integración en vivo con [CapSolver](https://www.capsolver.com/?utm_source=github&utm_medium=referral&utm_campaign=ebay-scraper&utm_content=repository-readme).

## Maintainer Note

Developer sharing CapSolver integration examples.

## License

[MIT License](../../LICENSE)
