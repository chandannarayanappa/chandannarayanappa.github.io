import unittest
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
from demo import demo
from relay import apply, initialize, snapshot, dispatch, replay, Conflict


class TestRelay(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = tmp.name + "/db"
        initialize(self.db)
        self.item = dict(id="one", sku="cup", qty=3)

    def test_http_lost_ack(self):
        a, b = demo()
        self.assertEqual(a["inventory"], b["inventory"])
        self.assertEqual(len(b["inbox"]), 3)
        self.assertEqual([r["attempts"] for r in a["outbox"]], [2, 1, 1])
        self.assertTrue(all(r["state"] == "sent" for r in a["outbox"]))

    def test_race(self):
        with ThreadPoolExecutor(8) as pool:
            results = list(pool.map(lambda i: apply(self.db, dict(self.item, id=str(i%10))), range(50)))
        self.assertEqual(sum(r["result"] == "applied" for r in results), 10)
        self.assertEqual(snapshot(self.db)["inventory"][0]["version"], 10)

    def test_conflict(self):
        apply(self.db, self.item)
        with self.assertRaises(Conflict):
            apply(self.db, dict(self.item, qty=4))
        self.assertEqual(len(snapshot(self.db)["outbox"]), 1)

    def test_stale(self):
        apply(self.db, dict(self.item, version=2), True)
        old = dict(self.item, id="two", qty=0, version=1)
        self.assertEqual(apply(self.db, old, True)["result"], "stale")
        self.assertEqual(snapshot(self.db)["inventory"][0]["qty"], 3)

    def test_outage(self):
        apply(self.db, self.item)
        def fail(*args):
            raise ConnectionError()
        for tick in [0, 2, 6, 14, 30]:
            result = dispatch(self.db, "", lambda: tick, fail)
        self.assertEqual(result, "dead")
        self.assertEqual(replay(self.db), 1)
        self.assertEqual(dispatch(self.db, "", send=lambda *_: dict(result="applied", version=1)), "sent")

    def test_crash(self):
        apply(self.db, self.item)
        def crash(*args):
            raise SystemExit()
        with self.assertRaises(SystemExit):
            dispatch(self.db, "", lambda: 0, crash)
        self.assertEqual(dispatch(self.db, "", lambda: 9, crash), "idle")
        self.assertEqual(dispatch(self.db, "", lambda: 10, lambda *_: {}), "pending")

    def test_invalid(self):
        for qty in [-1, True, 1.2]:
            with self.assertRaises(ValueError):
                apply(self.db, dict(self.item, qty=qty))
        self.assertFalse(snapshot(self.db)["inventory"])
