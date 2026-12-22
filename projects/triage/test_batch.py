import unittest
from io import StringIO
from batch import process, Router


class BatchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = Router()

    def test_queue(self):
        output = StringIO()
        process(StringIO("id,text\n1,card charged twice\n2,\n3,order new desk"), output, self.model)
        lines = output.getvalue().splitlines()
        self.assertTrue(lines[1].startswith("2,review,"))
        self.assertTrue(lines[-1].startswith("1,payments,"))
        self.assertNotIn("charged", output.getvalue())

    def test_reject_duplicates(self):
        with self.assertRaises(ValueError):
            process(StringIO("id,text\na,hi\na,bye"), StringIO(), self.model)
