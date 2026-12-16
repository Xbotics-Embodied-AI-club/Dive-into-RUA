"""在本目录执行：python -m unittest -v"""
import math
import runpy
import unittest
from pathlib import Path

from forward_kinematics import (DEFAULT_LINKS, forward_kinematics, forward_kinematics_matrix,
                                position, reach_limits, sample_workspace, tip_distance)

ROOT = Path(__file__).resolve().parents[2]
L1, L2 = DEFAULT_LINKS


class TestHandCheckedPoses(unittest.TestCase):
    """这些姿态可以用纸笔算出答案。"""

    def assertPoint(self, actual, expected):
        self.assertAlmostEqual(actual[0], expected[0], places=12)
        self.assertAlmostEqual(actual[1], expected[1], places=12)

    def test_straight_along_x(self):
        elbow, tip = forward_kinematics(0, 0)
        self.assertPoint(elbow, (L1, 0))
        self.assertPoint(tip, (L1 + L2, 0))

    def test_upright(self):
        _, tip = forward_kinematics(math.pi / 2, 0)
        self.assertPoint(tip, (0, L1 + L2))

    def test_right_angle_elbow(self):
        _, tip = forward_kinematics(0, math.pi / 2)
        self.assertPoint(tip, (L1, L2))

    def test_folded(self):
        _, tip = forward_kinematics(0, math.pi)
        self.assertPoint(tip, (L1 - L2, 0))

    def test_q2_is_relative(self):
        # q1=90°, q2=-90°：连杆2 回到水平方向，说明 q2 相对连杆1 测量
        _, tip = forward_kinematics(math.pi / 2, -math.pi / 2)
        self.assertPoint(tip, (L2, L1))

    def test_custom_lengths(self):
        _, tip = forward_kinematics(math.pi, 0, 1.0, 2.0)
        self.assertPoint(tip, (-3.0, 0))


class TestProperties(unittest.TestCase):
    def grid(self):
        for i in range(-12, 13):
            for j in range(-12, 13):
                yield i * math.pi / 12, j * math.pi / 12

    def test_link_lengths_preserved(self):
        for q1, q2 in self.grid():
            elbow, tip = forward_kinematics(q1, q2)
            self.assertAlmostEqual(math.hypot(*elbow), L1, places=12)
            self.assertAlmostEqual(math.dist(elbow, tip), L2, places=12)

    def test_reach_within_limits(self):
        rmin, rmax = reach_limits()
        for q1, q2 in self.grid():
            r = math.hypot(*forward_kinematics(q1, q2)[1])
            self.assertGreaterEqual(r, rmin - 1e-12)
            self.assertLessEqual(r, rmax + 1e-12)

    def test_periodic(self):
        a = forward_kinematics(0.3, 1.1)[1]
        b = forward_kinematics(0.3 + 2 * math.pi, 1.1 - 2 * math.pi)[1]
        self.assertAlmostEqual(a[0], b[0], places=12)
        self.assertAlmostEqual(a[1], b[1], places=12)

    def test_matrix_method_matches(self):
        for q1, q2 in self.grid():
            elbow, tip = forward_kinematics(q1, q2)
            t_elbow, t_tip = forward_kinematics_matrix(q1, q2)
            self.assertLess(math.dist(elbow, position(t_elbow)), 1e-12)
            self.assertLess(math.dist(tip, position(t_tip)), 1e-12)
            # 末端坐标系朝向 = q1+q2。比较方向向量 (cos, sin)，而不是比较角度本身：
            # 角度在 ±π 处会跳变（π 与 -π 是同一个方向），直接相减会误判。
            self.assertAlmostEqual(t_tip[0][0], math.cos(q1 + q2), places=12)
            self.assertAlmostEqual(t_tip[1][0], math.sin(q1 + q2), places=12)

    def test_joint_limit_shrinks_workspace(self):
        # 限制 |q2| ≤ 90° 后末端到不了内圈：最近距离 = sqrt(l1²+l2²)
        pts = sample_workspace(q2_range=(-math.pi / 2, math.pi / 2), steps=36)
        closest = min(math.hypot(*p) for p in pts)
        self.assertAlmostEqual(closest, math.hypot(L1, L2), places=9)
        self.assertAlmostEqual(reach_limits(q2_max=math.pi / 2)[0], math.hypot(L1, L2), places=12)

    def test_no_limit_is_triangle_inequality(self):
        self.assertAlmostEqual(reach_limits()[0], abs(L1 - L2), places=12)
        self.assertAlmostEqual(reach_limits()[1], L1 + L2, places=12)

    def test_distance_depends_only_on_q2(self):
        for q1 in (-2.0, 0.0, 0.7, 3.0):
            r = math.hypot(*forward_kinematics(q1, 1.2)[1])
            self.assertAlmostEqual(r, tip_distance(1.2), places=12)


class TestMatchesExistingPlanarSim(unittest.TestCase):
    """与课程原有 PlanarSim.fk() 对照，保证新实验讲的就是原来那个模型。"""

    def test_same_as_planarsim(self):
        Sim = runpy.run_path(str(ROOT / 'extras/robot-agent-lab-github/sim.py'))['PlanarSim']
        s = Sim()
        self.assertEqual(s.links, DEFAULT_LINKS)
        for q in [(0.0, 1.6), (0.4, -0.9), (-2.0, 2.5), (math.pi, 0.0)]:
            s.q = q
            expected_elbow, expected_tip = s.fk()
            elbow, tip = forward_kinematics(*q)
            self.assertLess(math.dist(elbow, expected_elbow), 1e-12)
            self.assertLess(math.dist(tip, expected_tip), 1e-12)


if __name__ == '__main__':
    unittest.main()
