import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
from pypdf import PdfWriter

from folio import engine as e
from folio.api import app


class Library(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        env = patch.dict(os.environ, FOLIO_DB=str(Path(d.name) / "test.sqlite"))
        env.start()
        self.addCleanup(env.stop)

    def test_search(self):
        for name, s in e.DEMO.items():
            e.add(name, s.encode())
        with patch.object(e, "call", side_effect=AssertionError):
            self.assertIn(
                "15:30", e.ask("brakuje potwierdzenia FX")["sources"][0]["body"]
            )
            self.assertIn("0,25%", e.ask("Odchylenie NAV")["sources"][0]["body"])
            self.assertFalse(e.ask("pociągi")["sources"])

    def test_scope_and_repeat(self):
        self.assertTrue(e.add("a.md", b"alpha"))
        self.assertFalse(e.add("b.txt", b"alpha"))
        e.add("c.txt", b"beta")
        with e.db() as c:
            key = c.execute("SELECT id FROM docs WHERE name='c.txt'").fetchone()[0]
        self.assertFalse(e.ask("alpha", doc=key)["sources"])

    def test_limits(self):
        for name, data in [
            ("x.txt", b"x" * 2000001),
            ("a.txt", b"\xff"),
            ("x.exe", b"z"),
            ("a.md", b" "),
            ("x.txt", b"a\n" * 301),
        ]:
            with self.assertRaises(ValueError):
                e.add(name, data)

    def test_empty_pdf(self):
        writer = PdfWriter()
        writer.add_blank_page(80, 80)
        stream = io.BytesIO()
        writer.write(stream)
        with self.assertRaises(ValueError):
            e.add("blank.pdf", stream.getvalue())

    def test_dense_and_cache(self):
        e.add("one.txt", b"first\nsecond")
        inputs = []

        def mock(endpoint, **kw):
            if endpoint == "tags":
                return {
                    "models": [{"name": n, "digest": "v1"} for n in (e.CHAT, e.EMBED)]
                }
            if endpoint == "embed":
                inputs.append(len(kw["input"]))
                return {
                    "embeddings": [
                        [0, 1] if s.endswith("first") else [1, 0] for s in kw["input"]
                    ]
                }
            return {"message": {"content": "Test [1]"}}

        with patch.object(e, "call", side_effect=mock):
            for _ in range(2):
                r = e.ask("query", True)
                self.assertEqual(r["answer"], "Test [1]")
                self.assertEqual([s["body"] for s in r["sources"]], ["second"])
        self.assertEqual(inputs, [2, 1, 1])

    def test_bad_reference(self):
        e.add("one.txt", b"one")
        with (
            patch.object(e, "models", return_value={e.CHAT: "a", e.EMBED: "b"}),
            patch.object(e, "dense", return_value=[1]),
            patch.object(
                e, "call", return_value={"message": {"content": "Answer [9]"}}
            ),
        ):
            self.assertIsNone(e.ask("one", True)["answer"])

    async def test_api(self):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://127.0.0.1"
        ) as c:
            self.assertEqual((await c.get("/api/docs")).status_code, 403)
            c.headers["x-folio"] = "1"
            self.assertEqual(
                (
                    await c.get("/api/docs", headers={"Host": "external.invalid"})
                ).status_code,
                400,
            )
            self.assertTrue(
                (
                    await c.post(
                        "/api/upload", headers={"x-name": "demo.md"}, content=b"one"
                    )
                ).json()
            )
            key = (await c.get("/api/docs")).json()[0]["id"]
            with patch.object(e, "models", side_effect=httpx.ConnectError("offline")):
                self.assertEqual(
                    (
                        await c.post("/api/ask", json={"question": "one", "ai": True})
                    ).status_code,
                    503,
                )
            self.assertEqual((await c.delete("/api/docs/" + key)).json(), 1)
            self.assertEqual((await c.get("/api/docs")).json(), [])
            self.assertEqual(e.ask("one")["sources"], [])

    def test_invalid_embedding(self):
        for v in [[0, 0], [float("inf"), 1]]:
            with self.assertRaises(ValueError):
                e.unit(v)
