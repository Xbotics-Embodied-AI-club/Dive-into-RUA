"""在本目录执行：python -m unittest -v"""
import math
import unittest

from forward_kinematics import DEFAULT_LINKS, forward_kinematics
from inverse_kinematics import ik_analytic
from jacobian_and_trajectory import (
    cartesian_trajectory,
    jacobian,
    jacobian_det,
    joint_trajectory,
    manipulability,
    max_joint_step,
    static_torques,
)

L1, L2 = DEFAULT_LINKS


class TestJacobian(unittest.TestCase):
    def test_matches_finite_difference(self):
        eps = 1e-7
        for q1, q2 in [(0.3, 0.8), (-1.1, 1.4), (0.0, -0.5)]:
            j = jacobian(q1, q2)
            _, p1_plus = forward_kinematics(q1 + eps, q2)
            _, p1_minus = forward_kinematics(q1 - eps, q2)
            _, p2_plus = forward_kinematics(q1, q2 + eps)
            _, p2_minus = forward_kinematics(q1, q2 - eps)

            self.assertAlmostEqual(j[0][0], (p1_plus[0] - p1_minus[0]) / (2 * eps), places=6)
            self.assertAlmostEqual(j[1][0], (p1_plus[1] - p1_minus[1]) / (2 * eps), places=6)
            self.assertAlmostEqual(j[0][1], (p2_plus[0] - p2_minus[0]) / (2 * eps), places=6)
            self.assertAlmostEqual(j[1][1], (p2_plus[1] - p2_minus[1]) / (2 * eps), places=6)

    def test_determinant_identity_and_singularities(self):
        for q1, q2 in [(0.5, 0.0), (0.5, math.pi), (0.5, 1.2)]:
            self.assertAlmostEqual(jacobian_det(q1, q2), L1 * L2 * math.sin(q2), places=12)
        self.assertAlmostEqual(manipulability(0.3, 0.0), 0.0, places=12)
        self.assertAlmostEqual(manipulability(0.3, math.pi), 0.0, places=12)
        self.assertAlmostEqual(manipulability(0.3, math.pi / 2), L1 * L2, places=12)

    def test_virtual_work_duality(self):
        # 虚功原理：F · dx == tau · dq
        q1, q2 = 0.4, 1.1
        fx, fy = 7.5, -4.2
        tau1, tau2 = static_torques(q1, q2, fx, fy)
        dq1, dq2 = 1e-6, -2e-6
        _, p0 = forward_kinematics(q1, q2)
        _, p1 = forward_kinematics(q1 + dq1, q2 + dq2)
        work_cart = fx * (p1[0] - p0[0]) + fy * (p1[1] - p0[1])
        work_joint = tau1 * dq1 + tau2 * dq2
        self.assertAlmostEqual(work_cart, work_joint, places=10)


class TestTrajectory(unittest.TestCase):
    def test_cartesian_straight_line_stays_on_segment(self):
        p0, p1 = (0.30, 0.25), (0.50, -0.15)
        frames = cartesian_trajectory(p0, p1, steps=20, profile='cubic')
        self.assertEqual(len(frames), 21)
        self.assertLess(math.dist(frames[0]['tip'], p0), 1e-10)
        self.assertLess(math.dist(frames[-1]['tip'], p1), 1e-10)
        # 所有中间点都在直线段上（到直线的垂直距离为 0）
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        seg_len = math.hypot(dx, dy)
        for f in frames:
            cross = abs((f['tip'][0] - p0[0]) * dy - (f['tip'][1] - p0[1]) * dx)
            self.assertLess(cross / seg_len, 1e-10)

    def test_joint_trajectory_cubic_endpoints(self):
        qa = ik_analytic(0.30, 0.25)
        qb = ik_analytic(0.50, -0.15)
        frames = joint_trajectory(qa, qb, steps=16, profile='cubic')
        self.assertEqual(len(frames), 17)
        self.assertEqual(frames[0]['q'], qa)
        self.assertEqual(frames[-1]['q'], qb)
        # 三次插值首尾速度更小：首步位移小于中间步位移
        first_step = abs(frames[1]['q'][0] - frames[0]['q'][0])
        mid_step = abs(frames[9]['q'][0] - frames[8]['q'][0])
        self.assertLess(first_step, mid_step)

    def test_cartesian_near_singularity_has_larger_joint_step(self):
        # 贴近内圈奇异区做直线穿越时，笛卡尔插值的最大关节步长明显大于关节空间插值
        p0, p1 = (0.06, 0.20), (0.06, -0.20)
        qa, qb = ik_analytic(*p0), ik_analytic(*p1)
        j_max = max_joint_step(joint_trajectory(qa, qb, steps=30))
        c_max = max_joint_step(cartesian_trajectory(p0, p1, steps=30))
        self.assertGreater(c_max, j_max)


if __name__ == '__main__':
    unittest.main()
