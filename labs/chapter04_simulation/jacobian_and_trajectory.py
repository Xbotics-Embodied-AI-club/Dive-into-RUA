"""第04章补充实验（第4–5关）：微分运动学（雅可比矩阵、奇异点、静力矩）与轨迹插值。

只用 Python 标准库。覆盖：
    - 第4关：jacobian(), manipulability(), static_torques()
    - 第5关：joint_trajectory(), cartesian_trajectory()

运行（在本目录）：
    python jacobian_and_trajectory.py
"""
import math
from forward_kinematics import DEFAULT_LINKS, forward_kinematics
from inverse_kinematics import ik_analytic


# ---------------------------------------------------------------------------
# 第4关：雅可比矩阵、可操作性与静力矩
# ---------------------------------------------------------------------------
def jacobian(q1, q2, l1=DEFAULT_LINKS[0], l2=DEFAULT_LINKS[1]):
    """返回 2x2 雅可比矩阵 J(q)，满足 [dx/dt, dy/dt]^T = J(q) [dq1/dt, dq2/dt]^T。"""
    s1, c1 = math.sin(q1), math.cos(q1)
    s12, c12 = math.sin(q1 + q2), math.cos(q1 + q2)
    return [
        [-l1 * s1 - l2 * s12, -l2 * s12],
        [l1 * c1 + l2 * c12, l2 * c12],
    ]


def jacobian_det(q1, q2, l1=DEFAULT_LINKS[0], l2=DEFAULT_LINKS[1]):
    """J(q) 的行列式：det(J) = l1 * l2 * sin(q2)。当 q2 = 0 或 ±π 时为 0（奇异点）。"""
    j = jacobian(q1, q2, l1, l2)
    return j[0][0] * j[1][1] - j[0][1] * j[1][0]


def manipulability(q1, q2, l1=DEFAULT_LINKS[0], l2=DEFAULT_LINKS[1]):
    """Yoshikawa 可操作性指标 w = |det(J)| = l1 * l2 * |sin(q2)|。"""
    return abs(jacobian_det(q1, q2, l1, l2))


def static_torques(q1, q2, fx, fy, l1=DEFAULT_LINKS[0], l2=DEFAULT_LINKS[1]):
    """虚功原理：末端需要输出静力 F=(fx, fy) 时，关节所需力矩 tau = J(q)^T F。"""
    j = jacobian(q1, q2, l1, l2)
    tau1 = j[0][0] * fx + j[1][0] * fy
    tau2 = j[0][1] * fx + j[1][1] * fy
    return tau1, tau2


# ---------------------------------------------------------------------------
# 第5关：轨迹插值（关节空间 vs 笛卡尔直线）
# ---------------------------------------------------------------------------
def _blend(s, profile):
    if profile == 'linear':
        return s
    if profile == 'cubic':
        # 三次多项式 s(t) = 3t^2 - 2t^3，起止速度为 0，更平滑
        return 3 * s * s - 2 * s * s * s
    raise ValueError(f'Unknown profile: {profile!r}')


def joint_trajectory(q_start, q_end, steps=20, profile='linear',
                     l1=DEFAULT_LINKS[0], l2=DEFAULT_LINKS[1]):
    """关节空间插值（PlanarSim.move 的方式）：关节按比例变化，末端走弧线。"""
    frames = []
    for i in range(steps + 1):
        u = _blend(i / steps, profile)
        q1 = q_start[0] + (q_end[0] - q_start[0]) * u
        q2 = q_start[1] + (q_end[1] - q_start[1]) * u
        elbow, tip = forward_kinematics(q1, q2, l1, l2)
        frames.append({'q': (q1, q2), 'elbow': elbow, 'tip': tip})
    return frames


def cartesian_trajectory(p_start, p_end, steps=20, elbow='down', profile='linear',
                         l1=DEFAULT_LINKS[0], l2=DEFAULT_LINKS[1]):
    """笛卡尔空间直线插值：末端走直线，每步求逆解。若路径穿过奇异点附近，关节会大幅加速。"""
    frames = []
    for i in range(steps + 1):
        u = _blend(i / steps, profile)
        x = p_start[0] + (p_end[0] - p_start[0]) * u
        y = p_start[1] + (p_end[1] - p_start[1]) * u
        q = ik_analytic(x, y, l1, l2, elbow=elbow)
        if q is None:
            return None
        elbow_xy, tip = forward_kinematics(q[0], q[1], l1, l2)
        frames.append({'q': q, 'elbow': elbow_xy, 'tip': tip})
    return frames


def max_joint_step(frames):
    """统计轨迹中相邻两帧最大的关节角跳变量（弧度），用于观察奇异点附近的速度尖峰。"""
    best = 0.0
    for a, b in zip(frames, frames[1:]):
        dq1 = abs(b['q'][0] - a['q'][0])
        dq2 = abs(b['q'][1] - a['q'][1])
        best = max(best, dq1, dq2)
    return best


def main():
    print('=== 第4关：奇异点与静力矩 ===')
    for name, q in [('最佳灵巧度 q2=90°', (0.3, math.pi / 2)),
                    ('接近奇异点 q2=5°', (0.3, math.radians(5))),
                    ('奇异点 q2=0°', (0.3, 0.0))]:
        w = manipulability(*q)
        tau = static_torques(*q, fx=0.0, fy=10.0)
        print(f'{name:18s}  w=|det J|={w:.4f}  末端向上顶10N所需力矩=({tau[0]:+.2f}, {tau[1]:+.2f}) N·m')

    print('\n=== 第5关：穿过内圈盲区边缘的轨迹对比 ===')
    p_a, p_b = (0.30, 0.25), (0.30, -0.25)
    qa = ik_analytic(*p_a)
    qb = ik_analytic(*p_b)
    j_frames = joint_trajectory(qa, qb, steps=20)
    c_frames = cartesian_trajectory(p_a, p_b, steps=20)
    print(f'关节空间插值   max|dq| = {math.degrees(max_joint_step(j_frames)):6.2f}°/step')
    print(f'笛卡尔直线插值 max|dq| = {math.degrees(max_joint_step(c_frames)):6.2f}°/step')


if __name__ == '__main__':
    main()
