"""Numerical, physical-invariant and integration tests for analytic baseline."""
import math
import unittest
from harmonic_network import Grid, current_rms, voltage_thd, proportional, weighted_allocation
from network_sweep import generate, summarize

class NetworkTests(unittest.TestCase):
    def setUp(self):
        self.g=Grid(400,2e6,2,5,50)
        self.i={5:10+3j,7:-8j,11:4-3j}
    def test_impedance(self):
        self.assertAlmostEqual(abs(self.g.impedance(1)),400**2/(2*2e6))
        self.assertAlmostEqual(self.g.x1/self.g.r,5)
        self.assertAlmostEqual(self.g.inductance_h*2*math.pi*50,self.g.x1)
    def test_zero_budget(self):
        self.assertEqual(current_rms(weighted_allocation(self.g,self.i,0)),0)
        self.assertAlmostEqual(voltage_thd(self.g,self.i,weighted_allocation(self.g,self.i,0)),voltage_thd(self.g,self.i))
    def test_full_cancellation(self):
        plan=weighted_allocation(self.g,self.i,current_rms(self.i)+1)
        self.assertAlmostEqual(voltage_thd(self.g,self.i,plan),0)
    def test_one_harmonic(self):
        plan=weighted_allocation(self.g,{5:3+4j},2)
        self.assertAlmostEqual(plan[5].real,1.2)
        self.assertAlmostEqual(plan[5].imag,1.6)
    def test_budget_and_dominance(self):
        for budget in (0.01,1,3,8,13,15):
            flat=proportional(self.i,budget)
            opt=weighted_allocation(self.g,self.i,budget)
            self.assertLessEqual(current_rms(opt),budget+1e-10)
            self.assertLessEqual(voltage_thd(self.g,self.i,opt),voltage_thd(self.g,self.i,flat)+1e-10)
    def test_kkt(self):
        opt=weighted_allocation(self.g,self.i,6)
        lambdas=[(abs(self.g.impedance(h))**2*(abs(i)/abs(opt[h])-1)) for h,i in self.i.items()]
        self.assertAlmostEqual(max(lambdas),min(lambdas),places=10)
        self.assertAlmostEqual(current_rms(opt),6,places=9)
    def test_scr_scaling(self):
        strong=Grid(400,2e6,4,5,50)
        self.assertAlmostEqual(voltage_thd(strong,self.i),voltage_thd(self.g,self.i)/2)
    def test_frequency_parameterization(self):
        g60=Grid(400,2e6,2,5,60)
        self.assertAlmostEqual(g60.inductance_h,self.g.inductance_h*50/60)
        self.assertAlmostEqual(voltage_thd(g60,self.i),voltage_thd(self.g,self.i))
    def test_invalid(self):
        for i in ({3:1},{1:2},{5:complex(float("nan"),0)}):
            with self.assertRaises(ValueError): weighted_allocation(self.g,i,3)
        with self.assertRaises(ValueError): weighted_allocation(self.g,self.i,-1)
        with self.assertRaises(ValueError): Grid(400,2e6,0,5,50)
    def test_missing_compensation_order(self):
        with self.assertRaises(ValueError): voltage_thd(self.g,self.i,{13:3})
    def test_integration(self):
        rows=generate(); s=summarize(rows)
        self.assertEqual(len(rows),960)
        self.assertEqual(s["weighted_strictly_lower"],s["nonzero_partial_compensation_count"])
        self.assertLessEqual(s["max_weighted_compensation_budget_error"],1e-8)

if __name__=="__main__": unittest.main()

