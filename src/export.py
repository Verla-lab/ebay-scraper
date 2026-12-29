"""Read-only API client. Offline by default. Python 3.12, standard library."""

import argparse
import csv
import http.client
import json
import os
import re
from datetime import UTC, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from urllib.parse import urlencode

HOST = "api.ebay.com"
TOKEN_ENV_NAME = "EBAY_ACCESS_TOKEN"
EX = Path(__file__).resolve().parents[1] / "examples"


def ensure(ok, msg="invalid or incomplete response"):
    if not ok:
        raise ValueError(msg)


def read_api(path):
    key = os.environ.get(TOKEN_ENV_NAME, "")
    ensure(
        key
        and key.isascii()
        and key.isprintable()
        and not any(c.isspace() for c in key),
        "missing or malformed access token",
    )
    conn = http.client.HTTPSConnection(HOST, timeout=12)
    try:
        conn.request(
            "GET",
            path,
            headers={
                "Authorization": "Bearer " + key,
                "Accept": "application/json",
                "X-EBAY-C-MARKETPLACE-ID": "EBAY_US",
            },
        )
        res = conn.getresponse()
        ensure(res.status == 200, "HTTP " + str(res.status) + "; stop for review")
        ensure(
            res.getheader("Content-Type", "").split(";")[0].lower().strip()
            == "application/json",
            "unexpected response type",
        )
        body = res.read(1000001)
        ensure(len(body) <= 1000000, "response too large")
        data = json.loads(body, parse_float=Decimal)
        ensure(
            type(data) is dict
            and not any(
                k in data
                for k in ("error", "errors", "captcha", "challenge", "warnings")
            ),
            "response needs review",
        )
        return data
    finally:
        conn.close()


def money(value):
    ensure(re.fullmatch(r"[0-9]{1,10}(?:[.][0-9]{1,4})?", str(value)))
    number = Decimal(str(value))
    ensure(number > 0)
    return number


def display(value):
    return str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def title(data):
    name = data["title"]
    ensure(
        type(name) is str and name.strip() and len(name) <= 500 and name.isprintable()
    )
    return name.strip()


def cell(v):
    if (
        isinstance(v, str)
        and v.lstrip().startswith(("=", "+", "-", "@"))
        and not re.fullmatch(r"-[0-9]+[.][0-9]{2}", v)
    ):
        return "'" + v
    return v


def local(path):
    ensure(path.is_file() and path.stat().st_size < 2000000, "invalid input file")
    return json.loads(path.read_text(encoding="utf-8"))


FIELDS = "item_id title ends_utc bids current_bid_usd buy_now_usd".split()


def configure(ap):
    ap.add_argument("--query", help="US auction search")
    ap.add_argument("--pages", type=int, choices=[1, 2, 3], default=2)
    ap.add_argument("--hours", type=int, choices=[6, 12, 24, 48], default=24)


def stamp(value):
    dt = datetime.fromisoformat(value)
    ensure(dt.tzinfo is not None)
    return dt.astimezone(UTC)


def usd(obj):
    if obj is None:
        return None
    ensure(obj["currency"] == "USD")
    return display(money(obj["value"]))


def collect(q, get, pages, now, hours, limit=25):
    ensure(
        isinstance(q, str)
        and 1 <= len(q.strip()) <= 80
        and q.isprintable()
        and 1 <= pages <= 3
    )
    output = []
    seen = set()
    for page in range(pages):
        offset = page * limit
        path = "/buy/browse/v1/item_summary/search?" + urlencode(
            {
                "q": q.strip(),
                "filter": "buyingOptions:{AUCTION}",
                "sort": "endingSoonest",
                "limit": limit,
                "offset": offset,
            }
        )
        data = get(path)
        ensure(
            data["offset"] == offset
            and data["limit"] == limit
            and type(data["total"]) is int
            and data["total"] >= 0
        )
        items = data.get("itemSummaries", [])
        ensure(
            isinstance(items, list)
            and len(items) <= limit
            and (items or data["total"] == 0)
        )
        more = bool(data.get("next"))
        ensure(not more or len(items) == limit)
        ensure(more or offset + len(items) >= data["total"], "incomplete page")
        for item in items:
            key = item["itemId"]
            ensure(
                isinstance(key, str) and key.isprintable() and key and key not in seen
            )
            seen.add(key)
            options = item["buyingOptions"]
            ensure(isinstance(options, list) and "AUCTION" in options)
            end = stamp(item["itemEndDate"])
            if not now < end <= now + timedelta(hours=hours):
                continue
            bids = item.get("bidCount")
            ensure(bids is None or (type(bids) is int and bids >= 0))
            current = usd(item.get("currentBidPrice")) if bids else None
            fixed = usd(item.get("price")) if "FIXED_PRICE" in options else None
            output.append(
                dict(
                    item_id=key,
                    title=title(item),
                    ends_utc=end.isoformat(),
                    bids=bids,
                    current_bid_usd=current,
                    buy_now_usd=fixed,
                )
            )
        if not more:
            break
    output.sort(key=lambda r: r["ends_utc"])
    return output, dict(
        pages=page + 1, more=more, seen=len(seen), as_of=now.isoformat(), hours=hours
    )


def run(args):
    live = args.query is not None
    ensure(live == args.authorized)
    if live:
        rows, meta = collect(
            args.query, read_api, args.pages, datetime.now(UTC), args.hours
        )
    else:
        data = local(EX / "fixture.json")
        responses = iter(data["pages"])
        rows, meta = collect(
            "camera",
            lambda path: next(responses, None),
            args.pages,
            stamp(data["as_of"]),
            args.hours,
            2,
        )
    return rows, dict(
        meta, mode="api" if live else "demo", requests=meta["pages"] if live else 0
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument(
        "--authorized",
        action="store_true",
        help="confirm API access and data permissions",
    )
    configure(ap)
    args = ap.parse_args()
    try:
        ensure(not args.out.exists(), "choose a new output folder")
        rows, meta = run(args)
        args.out.mkdir(mode=0o700, parents=True, exist_ok=False)
        with (args.out / "report.csv").open("x", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(FIELDS)
            for row in rows:
                w.writerow([cell(row[k]) for k in FIELDS])
        for name, obj in [("report", rows), ("run", dict(meta, rows=len(rows)))]:
            (args.out / (name + ".json")).write_text(
                json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
        print(
            meta["mode"], len(rows), "rows", "partial" if meta.get("more") else "done"
        )
    except (
        OSError,
        TypeError,
        ValueError,
        ArithmeticError,
        http.client.HTTPException,
        KeyError,
        RecursionError,
        IndexError,
        AttributeError,
    ) as exc:
        detail = (
            str(exc)
            if type(exc) is ValueError
            and str(exc).startswith(("HTTP ", "choose a new", "missing or malformed"))
            else "check permission, input, coverage and destination"
        )
        ap.error("STOP: " + detail)


if __name__ == "__main__":
    main()
