"""Deterministic unit and integration tests; run python -m unittest -v test_apf."""
import math
import unittest
from pathlib import Path
from apf_metrics import harmonic_thd
from apf_benchmark import run, grouped_cv, unique_index

class Harmonics(unittest.TestCase):
    def wave(self, f0=50, fundamental=100, fifth=3, seventh=4, dc=12):
        fs=24000
        n=round(2*fs/f0)
        return [dc+fundamental*math.sin(2*math.pi*f0*i/fs+0.13)
               +fifth*math.sin(2*math.pi*5*f0*i/fs+0.7)
               +seventh*math.cos(2*math.pi*7*f0*i/fs) for i in range(n)],fs
    def test_known_5_percent(self):
        y,fs=self.wave()
        thd,f=harmonic_thd(y,fs)
        self.assertAlmostEqual(thd,5,places=9)
        self.assertAlmostEqual(f,100,places=8)
    def test_60_hz(self):
        y,fs=self.wave(f0=60)
        self.assertAlmostEqual(harmonic_thd(y,fs,60)[0],5,places=9)
    def test_pure_fundamental(self):
        y,fs=self.wave(fifth=0,seventh=0)
        self.assertLess(harmonic_thd(y,fs)[0],1e-8)
    def test_noncoherent_rejected(self):
        y,fs=self.wave()
        with self.assertRaises(ValueError): harmonic_thd(y[:-1],fs)
    def test_nyquist_rejected(self):
        with self.assertRaises(ValueError): harmonic_thd([1]*100,5000)
    def test_zero_and_nonfinite(self):
        for y in ([0]*960,[float("nan")]*960):
            with self.assertRaises(ValueError): harmonic_thd(y,24000)

class Benchmark(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary, cls.pairs, cls.cv=run(Path(__file__).resolve().parent)
    def test_saved_groups(self):
        self.assertEqual([self.summary["verification"][g]["n"] for g in
                          ("RL_all","RL_holdout","fixed_highKp")],[15,2,15])
        self.assertEqual(self.summary["lut"]["n"],15)
    def test_pairs(self):
        self.assertEqual(len(self.pairs),15)
        self.assertEqual(self.summary["pairing"]["rl_lower"],10)
        self.assertEqual(self.summary["pairing"]["rl_not_lower"],5)
    def test_grouped_rows(self):
        self.assertEqual(len(self.cv),189)
        self.assertEqual(len({(r["wind"],r["SCR"]) for r in self.cv}),9)
    def test_no_group_leakage(self):
        labels=[10,20,30]
        rows=[dict(wind=w,SCR=2,Kp_i=1,Ki_i=1,Kp_dc=1,Ki_dc=1,THD=y)
              for w,y in enumerate(labels,1)]
        predictions,_=grouped_cv(rows)
        self.assertEqual([r["global_mean"] for r in predictions],[25,20,15])
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError): unique_index([1,1],lambda x:x)

if __name__=="__main__": unittest.main()

