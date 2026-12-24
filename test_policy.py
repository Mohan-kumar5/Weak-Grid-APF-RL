"""Tests for logged-policy replay and held-out outcome isolation."""
import unittest
from pathlib import Path
from offline_policy import fit, evaluate, run, measured_score, gain_tuple
from apf_benchmark import read_rows, FEATURES, key
class PolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=Path(__file__).with_name("sweep_results2.csv")
        cls.rows=read_rows(cls.data,FEATURES+("THD","Fund","DCmean","DCstd"))
    def test_fold_count_and_oracle(self):
        rows,s=run(self.data)
        self.assertEqual(len(rows),9)
        for r in rows: self.assertGreaterEqual(r["regret"],-1e-9)
    def test_outcome_not_used_for_selection(self):
        cond=key(self.rows[0])
        train=[r for r in self.rows if key(r)!=cond]
        test=[r for r in self.rows if key(r)==cond]
        pred=fit(train)
        selected=min(test,key=lambda r:(pred(r),gain_tuple(r)))
        changed=[dict(r,THD=1000-r["THD"],DCmean=0,DCstd=999) for r in test]
        changed_selection=min(changed,key=lambda r:(pred(r),gain_tuple(r)))
        self.assertEqual(gain_tuple(selected),gain_tuple(changed_selection))
    def test_penalty(self):
        good={"THD":2,"DCmean":800,"DCstd":1}
        bad=dict(good,DCmean=810)
        self.assertFalse(measured_score(good)[1])
        self.assertTrue(measured_score(bad)[1])
        self.assertGreater(measured_score(bad)[0],measured_score(good)[0])
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError): evaluate(self.rows+[self.rows[0]])
if __name__=="__main__": unittest.main()

