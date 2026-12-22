import unittest
import json
import threading
from urllib.request import urlopen
from urllib.error import HTTPError
from triage import Router, rows, clean, evaluate, serve


class TestRouter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = Router()

    def test_separate_sets(self):
        texts = [clean(t) for name in ("train", "eval", "challenge") for _, t in rows(name)]
        self.assertEqual(len(set(texts)), len(texts))

    def test_supported(self):
        result = self.model.predict("card charged twice")
        self.assertEqual(result["team"], "payments")
        self.assertEqual(result["evidence"][0]["team"], "payments")

    def test_review(self):
        for text in ("fax machine", "order new desk", "login and payment both fail"):
            self.assertEqual(self.model.predict(text)["team"], "review")

    def test_validation(self):
        for text in (None, "", " " * 3, "a"*2001):
            with self.assertRaises(ValueError):
                self.model.predict(text)

    def test_cleanup(self):
        self.assertEqual(clean("login person@example.org 123456 https://example.org"), "login")

    def test_threshold(self):
        self.assertGreaterEqual(evaluate(self.model, .05)["routed"], evaluate(self.model, .30)["routed"])

    def test_http(self):
        with serve(self.model, 0) as api:
            thread = threading.Thread(target=api.serve_forever, daemon=True)
            thread.start()
            try:
                url = f"http://127.0.0.1:{api.server_port}/triage"
                with urlopen(url, b'{"text":"database disk full"}', timeout=3) as response:
                    self.assertEqual(json.load(response)["team"], "storage")
                with self.assertRaises(HTTPError) as caught:
                    urlopen(url, b'{}', timeout=3)
                self.assertEqual(caught.exception.code, 400)
            finally:
                api.shutdown()
                thread.join()
