import argparse
import json
import unittest
from unittest.mock import patch

from src import export as app


class TestExport(unittest.TestCase):
    def setUp(self):
        self.data = app.local(app.EX / "fixture.json")

    def test_no_network(self):
        parser = argparse.ArgumentParser()
        app.configure(parser)
        args = parser.parse_args([])
        args.authorized = False
        with patch.object(app, "read_api", side_effect=AssertionError):
            self.assertEqual(app.run(args)[0], app.local(app.EX / "report.json"))

    def test_gate(self):
        parser = argparse.ArgumentParser()
        app.configure(parser)
        args = parser.parse_args(["--query", "camera & lens"])
        args.authorized = False
        with self.assertRaises(ValueError):
            app.run(args)

    def test_no_token(self):
        with (
            patch.dict(app.os.environ, {app.TOKEN_ENV_NAME: ""}),
            patch.object(
                app.http.client, "HTTPSConnection", side_effect=AssertionError
            ),
        ):
            with self.assertRaises(ValueError):
                app.read_api("/example")

    def test_stops(self):
        with (
            patch.dict(app.os.environ, {app.TOKEN_ENV_NAME: "mock"}),
            patch.object(app.http.client, "HTTPSConnection") as con,
        ):
            res = con.return_value.getresponse.return_value
            for status, mime, body in [
                (302, "text/html", b""),
                (401, "application/json", b"{}"),
                (403, "text/plain", b""),
                (429, "application/json", b"{}"),
                (200, "text/html", b"verify"),
                (200, "application/json", b'{"captcha":true}'),
                (200, "application/json", b"x" * 1000001),
            ]:
                res.status = status
                res.getheader.return_value = mime
                res.read.return_value = body
                with self.assertRaises(ValueError):
                    app.read_api("/example")
            self.assertEqual(con.call_count, 7)

    def test_transport(self):
        parser = argparse.ArgumentParser()
        app.configure(parser)
        args = parser.parse_args(["--query", "camera & lens"])
        args.authorized = True
        with (
            patch.dict(app.os.environ, {app.TOKEN_ENV_NAME: "mock"}),
            patch.object(app.http.client, "HTTPSConnection") as con,
        ):
            res = con.return_value.getresponse.return_value
            res.status = 200
            res.getheader.return_value = "application/json"
            page = self.data["pages"][0]
            page.update(total=2, limit=25, next=None)
            for entry in page["itemSummaries"]:
                entry["itemEndDate"] = (
                    app.datetime.now(app.UTC) + app.timedelta(hours=1)
                ).isoformat()
            res.read.return_value = json.dumps(page).encode()
            rows, meta = app.run(args)
            self.assertTrue(rows)
            self.assertEqual(meta["mode"], "api")
            calls = con.return_value.request.call_args_list
            self.assertEqual(calls[0].args[0], "GET")
            self.assertEqual(calls[0].kwargs["headers"]["Authorization"], "Bearer mock")
            self.assertIn("camera+%26+lens", calls[0].args[1])
            self.assertIn("buyingOptions%3A%7BAUCTION%7D", calls[0].args[1])

    def test_csv(self):
        self.assertEqual(app.cell("=2+2"), "'=2+2")

    def review(self, pages=2, hours=24):
        it = iter(self.data["pages"])
        return app.collect(
            "camera",
            lambda path: next(it),
            pages,
            app.stamp(self.data["as_of"]),
            hours,
            2,
        )

    def test_limit(self):
        self.assertTrue(self.review(1)[1]["more"])

    def test_zero(self):
        self.assertIsNone(self.review()[0][2]["current_bid_usd"])

    def test_price(self):
        self.assertEqual(self.review()[0][1]["buy_now_usd"], "129.00")

    def test_duplicate(self):
        self.data["pages"][1]["itemSummaries"][0]["itemId"] = "v1|6|0"
        with self.assertRaises(ValueError):
            self.review()

    def test_window(self):
        self.assertEqual(len(self.review(hours=48)[0]), 4)

    def test_naive(self):
        with self.assertRaises(ValueError):
            app.stamp("2026-12-29T12:00")

    def test_cutoff(self):
        self.data["pages"][0]["next"] = None
        with self.assertRaises(ValueError):
            self.review()
