import json
import unittest
from pathlib import Path
from agent import agent


class NavigatorTest(unittest.TestCase):
    def test_requests(self):
        for question, expected in json.loads(Path("cases.json").read_text(encoding="utf8")):
            with self.subTest(question=question):
                result = agent.invoke({"question": question})
                self.assertEqual(result["status"], "matched" if expected else "choose_topic")
                self.assertEqual(result["matches"] if result["cards"] else [], expected)
                self.assertTrue(all(c["url"].startswith("https://") for c in result["cards"]))

    def test_blank(self):
        with self.assertRaises(ValueError):
            agent.invoke({"question": " "})
