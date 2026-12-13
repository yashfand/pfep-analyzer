import sqlite3
import unittest
from pfep import analyze, metrics, PLANS


class ReadinessTests(unittest.TestCase):
    def test_duplicate_demand_and_unknown_route(self):
        self.assertEqual(metrics(analyze()), (5, 7, 1))

    def test_shared_component(self):
        self.assertEqual({r[1]: r[-1] for r in analyze() if r[0] == 'Bolt'},
                         {'Frame': 'Create plan', 'Steering': 'Ready'})

    def test_missing_bin(self):
        self.assertIn(('Light', 'Electrical', '', 'Kit', '', 'Assign bin'), analyze())

    def test_duplicate_plan_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            analyze(plans=PLANS + [PLANS[0]])

    def test_unmapped_only(self):
        self.assertEqual(metrics(analyze(routes=[])), (0, 0, 8))

    def test_fixed_plan(self):
        fixed = PLANS + [('Bolt', 'Frame', 'Kit', 'F03')]
        self.assertEqual(metrics(analyze(plans=fixed)), (6, 7, 1))
