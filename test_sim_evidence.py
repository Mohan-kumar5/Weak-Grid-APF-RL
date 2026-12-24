import unittest
from pathlib import Path
from validate_sim_results import run
class SimEvidenceTests(unittest.TestCase):
    def test_fresh_records(self):
        result=run(Path(__file__).resolve().parent)
        self.assertEqual(result["direct"]["cases"],32)
        self.assertEqual(result["direct"]["match_screen"],32)
        self.assertLess(result["direct"]["max_abs_THD_delta_percentage_points"],0.1)
        if "lut_gate_off" in result:
            self.assertEqual(result["lut_gate_off"]["simulations"],30)
        if "prospective" in result:
            self.assertEqual(result["prospective"]["simulations"],24)
if __name__=="__main__": unittest.main()

