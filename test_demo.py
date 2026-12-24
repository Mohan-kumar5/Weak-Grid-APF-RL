import json
from pathlib import Path
import unittest
from harmonic_demo import run,evaluate_case
class DemoTests(unittest.TestCase):
    def setUp(self):
        self.cases=json.loads(Path(__file__).with_name("example_cases.json").read_text(encoding="utf-8-sig"))
    def test_examples(self):
        r=run(self.cases)
        self.assertEqual(len(r),3)
        for row in r:
            self.assertLessEqual(row["weighted"]["PCC_THD_pct"],row["proportional"]["PCC_THD_pct"]+1e-9)
    def test_duplicate_ids(self):
        with self.assertRaises(ValueError): run([self.cases[0],self.cases[0]])
    def test_duplicate_harmonic(self):
        c=self.cases[0]
        with self.assertRaises(ValueError): evaluate_case(dict(c,harmonics=c["harmonics"]+[c["harmonics"][0]]))
    def test_no_invalid_budget(self):
        with self.assertRaises(ValueError): evaluate_case(dict(self.cases[0],budget_A_rms=-1))
if __name__=="__main__": unittest.main()

