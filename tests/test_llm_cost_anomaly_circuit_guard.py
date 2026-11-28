import unittest
from llm_cost_anomaly_circuit_guard import CostAnomalyCircuitGuard


class TestLlmCostAnomalyCircuitGuard(unittest.TestCase):
    def test_trips_on_zscore_spike_and_hard_cap(self):
        g = CostAnomalyCircuitGuard(z_threshold=3.0, hard_window_cap_cents=500.0, min_samples=5)
        for i in range(8):
            r = g.record_spend(2.0 + (i % 2) * 0.3, now=100.0 + i)
            self.assertTrue(r.allowed)
        spike = g.record_spend(120.0, now=110.0)
        self.assertFalse(spike.allowed)
        self.assertTrue(spike.circuit_open)
        self.assertGreater(spike.z_score, 3.0)

        g.reset()
        cap_hit = g.record_spend(600.0, now=200.0)
        self.assertFalse(cap_hit.allowed)
        self.assertTrue(cap_hit.circuit_open)


if __name__ == "__main__":
    unittest.main()
