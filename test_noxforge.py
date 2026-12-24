import io
import json
import tempfile
import threading
import unittest
from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch

import noxforge as nx


class SummaryTests(unittest.TestCase):
    def run_summary(self, report):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "run.json"
            path.write_text(json.dumps(report), encoding="utf-8")
            with (
                patch("sys.argv", ["noxforge.py", "summary", str(path)]),
                patch.object(nx, "request", side_effect=AssertionError("offline only")),
                redirect_stdout(io.StringIO()) as output,
            ):
                nx.main()
            return output.getvalue()

    def test_offline_summary_only_prints_measurements(self):
        report = {
            "protocol": 1, "model": "private", "arch": "host", "digest": "hidden",
            "profiles": [
                {"threads": 8, "samples": [{"tps": 4}, {"tps": 5}], "median_tps": 4.5},
                {"threads": 2, "samples": []},
                {"threads": "host | name", "median_tps": "private", "samples": None},
                {"threads": 1, "median_tps": 10**320},
            ],
        }
        self.assertEqual(self.run_summary(report), (
            "| Threads | Samples | Median tok/s |\n"
            "| ---: | ---: | ---: |\n"
            "| 8 | 2 | 4.50 |\n"
            "| 2 | 0 | n/a |\n"
            "| n/a | n/a | n/a |\n"
            "| 1 | n/a | n/a |\n"
        ))

    def test_invalid_report(self):
        for report in [None, {"protocol": 1}, {"protocol": 2, "profiles": [{}]},
                       {"protocol": 1, "profiles": [None]}]:
            with self.subTest(report=report), self.assertRaisesRegex(ValueError, "Protocol 1"):
                self.run_summary(report)


class Runtime(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        self.server.calls.append(data)
        results = {
            "/v1/models": {"data": [{"id": "test/model"}, {"id": "x-cloud"}]},
            "/v1/chat/completions": {"choices": [{"message": {"content": "local"}}]},
            "/api/tags": {"models": [{"name": "tiny", "digest": "mock"}]},
            "/api/version": {"version": "fixture"},
            "/api/show": {},
            "/api/chat": {"done": True, "message": {"content": "reply"},
                          "eval_count": 8, "eval_duration": 2000000000},
        }
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps(results[self.path]).encode())

    do_POST = do_GET


class Tests(unittest.TestCase):
    def setUp(self):
        server = HTTPServer(("127.0.0.1", 0), Runtime)
        server.calls = []
        self.calls = server.calls
        threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        p = patch.object(nx, "PORT", server.server_port)
        p.start()
        self.addCleanup(p.stop)

    def test_chat(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "notes.txt"
            f.write_bytes(b"sample")
            with patch("builtins.input", side_effect=["one", "two", "/quit"]):
                nx.chat("tiny", f)
        messages = self.calls[-1]["messages"]
        self.assertIn("sample", messages[0]["content"])
        self.assertEqual(messages[1]["content"], "reply")
        self.assertEqual(messages[2]["content"], "two")

    def test_bench(self):
        report = nx.bench("tiny", [2, 4], 3)
        self.assertEqual(len([c for c in self.calls if "messages" in c]), 8)
        self.assertEqual(report["profiles"][0]["median_tps"], 4)
        self.assertNotIn("reply", json.dumps(report))

    def test_unknown(self):
        with self.assertRaises(ValueError):
            nx.check("missing")

    def test_remote(self):
        with patch.object(nx, "api", side_effect=[{"models": [{"name": "x"}]},
                                                 {"remote_host": "example"}]):
            with self.assertRaises(ValueError):
                nx.check("x")

    def test_invalid_threads(self):
        with self.assertRaises(ValueError):
            nx.bench("tiny", [0], 1)

    def test_large_file(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "large"
            path.write_bytes(b"x" * 16385)
            with self.assertRaises(ValueError):
                nx.attach(path)

    def test_v1_list(self):
        self.assertEqual(nx.v1_models(nx.PORT), ["test/model"])

    def test_v1_conversation(self):
        for engine in nx.SERVERS:
            with self.subTest(engine=engine), patch("sys.argv", [
                "noxforge", "chat", "test/model", "--engine", engine,
                "--port", str(nx.PORT), "--file", "README.md"
            ]), patch("builtins.input", side_effect=["a", "b", "/quit"]):
                nx.main()
                turns = self.calls[-1]["messages"]
                self.assertIn("NoxForge", turns[0]["content"])
                self.assertEqual(turns[1]["content"], "local")
                self.assertEqual(turns[2]["content"], "b")

    def test_v1_unknown(self):
        with patch("sys.argv", ["noxforge", "chat", "missing", "--engine",
                                "lmstudio", "--port", str(nx.PORT)]):
            with self.assertRaises(ValueError):
                nx.main()
        self.assertEqual(self.calls, [{}])

    def test_catalog_offline(self):
        with patch("builtins.print") as output:
            nx.catalog("qwen")
            self.assertIn("Qwen", output.call_args.args[0])
        self.assertFalse(self.calls)
