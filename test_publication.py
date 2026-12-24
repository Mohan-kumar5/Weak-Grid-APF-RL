import unittest
from validate_publication import compare

class PublicationTests(unittest.TestCase):
    def test_numeric_tolerance(self):
        compare({"a":[1,2.0]},{"a":[1.0,2.000000000001]})
    def test_mismatch(self):
        with self.assertRaises(ValueError): compare({"a":1},{"a":2})
    def test_schema(self):
        with self.assertRaises(ValueError): compare({"a":1},{"b":1})
    def test_length(self):
        with self.assertRaises(ValueError): compare([1],[1,2])
if __name__=="__main__": unittest.main()

