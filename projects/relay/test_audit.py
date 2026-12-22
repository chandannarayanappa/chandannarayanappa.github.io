from io import StringIO
import unittest
from audit import read_stock, compare, audit


class StockTest(unittest.TestCase):
    def test_gaps(self):
        rows = list(compare({"a": 2, "b": 0, "d": 4}, {"a": 5, "c": 0, "d": 1}))
        self.assertEqual([r[3] for r in rows], [3, None, None, -3])
        self.assertEqual(rows[0][-1], "oversell risk")

    def test_invalid(self):
        for data in ("", "a,1\na,2", "a,-1", ",0", "a,1.5"):
            with self.assertRaises(ValueError):
                read_stock(StringIO("sku,qty\n" + data))

    def test_clean(self):
        data = "sku,qty\na,3"
        self.assertEqual(audit(StringIO(data), StringIO(data), StringIO()), 0)
