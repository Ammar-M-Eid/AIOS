import unittest

from gp1_demo.pressure_gate import eligible


class GateTests(unittest.TestCase):
    def test_memory_distributed_misses(self):
        a = dict(n=8, psi=0.175, missed=1, active_misses=1, high_delta=3)
        b = dict(n=8, psi=0.485, missed=2, active_misses=2, high_delta=2)
        self.assertTrue(eligible("memory", [a, b]))
        self.assertTrue(eligible("memory", [dict(a, missed=0, active_misses=0), b]))
        for failure in (
            dict(high_delta=None),
            dict(high_delta=-1),
            dict(high_delta=0),
            dict(active_misses=0),
            dict(psi=0.099),
            dict(psi=float("nan")),
        ):
            self.assertFalse(eligible("memory", [a, dict(a, **failure)]))
        self.assertFalse(eligible("memory", [a, b][:1]))
        self.assertFalse(eligible("memory", [a, None]))

    def test_application_delay_and_busy_without_pressure(self):
        w = dict(n=8, psi=4, missed=8, active_misses=0, high_delta=10)
        for r in ("cpu", "memory", "io"):
            self.assertFalse(eligible(r, [w, w]))
            self.assertFalse(eligible(r, [dict(w, psi=0, active_misses=5), w]))
            self.assertTrue(eligible(r, [dict(w, active_misses=3)] * 2))
        self.assertFalse(eligible("cpu", [dict(w, active_misses=1)] * 2))
        self.assertFalse(eligible("io", [dict(w, psi=0.2, active_misses=3)] * 2))
