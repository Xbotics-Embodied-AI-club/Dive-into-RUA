"""在本目录执行：python -m unittest -v"""
import math
import runpy
import unittest
from pathlib import Path

from forward_kinematics import DEFAULT_LINKS, forward_kinematics
from inverse_kinematics import ik_analytic, ik_numeric_dls

ROOT = Path(__file__).resolve().parents[2]
L1, L2 = DEFAULT_LINKS


class TestAnalyticIK(unittest.TestCase):
    def test_reachable_roundtrip_both_branches(self):
        for target in [(0.45, 0.20), (-0.30, 0.40), (0.10, -0.25), (0.60, 0.00)]:
            for branch in ('down', 'up'):
                q = ik_analytic(*target, elbow=branch)
                self.assertIsNotNone(q)
                _, tip = forward_kinematics(*q)
                self.assertAlmostEqual(tip[0], target[0], places=10)
                self.assertAlmostEqual(tip[1], target[1], places=10)

    def test_two_branches_distinct_elbows(self):
        qd = ik_analytic(0.45, 0.20, elbow='down')
        qu = ik_analytic(0.45, 0.20, elbow='up')
        self.assertGreater(qd[1], 0)
        self.assertLess(qu[1], 0)
        ed, td = forward_kinematics(*qd)
        eu, tu = forward_kinematics(*qu)
        self.assertAlmostEqual(math.dist(td, tu), 0.0, places=10)
        self.assertGreater(math.dist(ed, eu), 0.1)

    def test_unreachable_targets_return_none(self):
        self.assertIsNone(ik_analytic(L1 + L2 + 0.05, 0.0))
        self.assertIsNone(ik_analytic(abs(L1 - L2) - 0.02, 0.0))

    def test_matches_planarsim_move(self):
        Sim = runpy.run_path(str(ROOT / 'extras/robot-agent-lab-github/sim.py'))['PlanarSim']
        s = Sim()
        self.assertTrue(s.move((0.45, 0.20)))
        q = ik_analytic(0.45, 0.20, elbow='down')
        self.assertAlmostEqual(s.q[0], q[0], places=10)
        self.assertAlmostEqual(s.q[1], q[1], places=10)


class TestNumericDLS(unittest.TestCase):
    def test_converges_on_reachable_target(self):
        target = (0.45, 0.20)
        q, hist, ok = ik_numeric_dls(*target, q_init=(0.0, 1.0))
        self.assertTrue(ok)
        self.assertGreater(len(hist), 1)
        _, tip = forward_kinematics(*q)
        self.assertLess(math.dist(tip, target), 1e-5)

    def test_damped_near_singularity_stays_bounded(self):
        # 目标在外边界之外，接近奇异点，阻尼求解不应产生 NaN 或发散
        q, hist, ok = ik_numeric_dls(1.20, 0.0, q_init=(0.0, 0.1), max_iters=40)
        self.assertFalse(ok)
        self.assertTrue(all(math.isfinite(v) for v in q))


if __name__ == '__main__':
    unittest.main()
