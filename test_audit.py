"""Static model provenance regression checks."""
import unittest
from pathlib import Path
from audit_models import audit

class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=Path(__file__).resolve().parent
        cls.direct=audit(p/"model_stage1.slx")
        cls.lut=audit(p/"model_lut2.slx")
        cls.noapf=audit(p/"model_noapf.slx")
    def test_direct_metadata(self):
        self.assertEqual(self.direct["saved_release"],"R2024b")
        self.assertEqual(self.direct["source"]["ShortCircuitLevel"],"Ssc")
        self.assertEqual(self.direct["source"]["Frequency"],"50")
        self.assertEqual(self.direct["pwm"]["Fc"],"10000")
    def test_harmonic_sources(self):
        self.assertEqual(len(self.direct["harmonic_expressions"]),3)
        self.assertIn("wind*",self.direct["harmonic_expressions"]["Ih_a"])
    def test_gate_baseline(self):
        self.assertTrue(self.direct["bridge_gate_connected"])
        self.assertTrue(self.lut["bridge_gate_connected"])
        self.assertFalse(self.noapf["bridge_gate_connected"])
        self.assertTrue(self.noapf["bridge_electrically_connected"])
    def test_lookup(self):
        self.assertEqual(len(self.lut["lut"]),4)
        self.assertEqual(len(self.direct["lut"]),0)
    def test_scope_mapping(self):
        self.assertEqual({x["target"] for x in self.direct["scope_edges"]},{"Scope1","Scope4"})
if __name__=="__main__": unittest.main()

