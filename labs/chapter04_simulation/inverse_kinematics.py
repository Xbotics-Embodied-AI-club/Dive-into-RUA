"""第04章补充实验（第3关）：双连杆平面机械臂逆运动学（Inverse Kinematics, IK）。

只用 Python 标准库。记号与 forward_kinematics.py / PlanarSim 保持一致。
提供两种求解方式：
    1. 解析解 ik_analytic()       余弦定理，支持 'down'（q2>=0）与 'up'（q2<=0）两支解
    2. 数值解 ik_numeric_dls()    阻尼最小二乘法（Damped Least Squares），适用于推广到多自由度

运行（在本目录）：
    python inverse_kinematics.py
"""
import math
from forward_kinematics import DEFAULT_LINKS, forward_kinematics, reach_limits


def ik_analytic(x, y, l1=DEFAULT_LINKS[0], l2=DEFAULT_LINKS[1], elbow='down'):
    """解析逆运动学：返回 (q1, q2)（弧度）；目标不可达时返回 None。

    elbow='down' 取 q2 >= 0（与 PlanarSim.move 相同分支）；
    elbow='up'   取 q2 <= 0（另一支对称解）。
    """
    r_sq = x * x + y * y
    cos_q2 = (r_sq - l1 * l1 - l2 * l2) / (2.0 * l1 * l2)
    if cos_q2 < -1.0 - 1e-12 or cos_q2 > 1.0 + 1e-12:
        return None
    cos_q2 = max(-1.0, min(1.0, cos_q2))

    q2 = math.acos(cos_q2)
    if elbow == 'up':
        q2 = -q2
    elif elbow != 'down':
        raise ValueError(f"elbow must be 'down' or 'up', got {elbow!r}")

    q1 = math.atan2(y, x) - math.atan2(l2 * math.sin(q2), l1 + l2 * math.cos(q2))
    return q1, q2


def _jacobian_2x2(q1, q2, l1, l2):
    s1, c1 = math.sin(q1), math.cos(q1)
    s12, c12 = math.sin(q1 + q2), math.cos(q1 + q2)
    return (
        (-l1 * s1 - l2 * s12, -l2 * s12),
        (l1 * c1 + l2 * c12, l2 * c12),
    )


def ik_numeric_dls(x_target, y_target, q_init=(0.2, 0.8),
                   l1=DEFAULT_LINKS[0], l2=DEFAULT_LINKS[1],
                   damping=0.05, max_iters=120, tol=1e-6):
    """阻尼最小二乘（DLS / Levenberg-Marquardt）数值逆运动学。

    公式：dq = J^T (J J^T + lambda^2 I)^(-1) e
    当接近奇异点时，阻尼项 lambda^2 I 能防止关节步长爆炸。
    返回 (q_final, history, converged)，history 记录每一步迭代的 (q1, q2, err)。
    """
    q1, q2 = q_init
    lam2 = damping * damping
    history = []

    for _ in range(max_iters):
        _, tip = forward_kinematics(q1, q2, l1, l2)
        ex = x_target - tip[0]
        ey = y_target - tip[1]
        err = math.hypot(ex, ey)
        history.append((q1, q2, err))
        if err < tol:
            return (q1, q2), history, True

        (j00, j01), (j10, j11) = _jacobian_2x2(q1, q2, l1, l2)
        # 计算 A = J J^T + lambda^2 I (2x2 对称正定矩阵)
        a00 = j00 * j00 + j01 * j01 + lam2
        a01 = j00 * j10 + j01 * j11
        a11 = j10 * j10 + j11 * j11 + lam2
        det = a00 * a11 - a01 * a01
        if abs(det) < 1e-15:
            break

        # 求 y = A^(-1) e
        y0 = (a11 * ex - a01 * ey) / det
        y1 = (-a01 * ex + a00 * ey) / det

        # dq = J^T y
        dq1 = j00 * y0 + j10 * y1
        dq2 = j01 * y0 + j11 * y1

        # 限制单步最大转角，避免大误差时剧烈震荡
        step = math.hypot(dq1, dq2)
        if step > 0.35:
            scale = 0.35 / step
            dq1 *= scale
            dq2 *= scale

        q1 += dq1
        q2 += dq2

    _, tip = forward_kinematics(q1, q2, l1, l2)
    err = math.hypot(x_target - tip[0], y_target - tip[1])
    history.append((q1, q2, err))
    return (q1, q2), history, err < tol


def main():
    rmin, rmax = reach_limits()
    print(f'可达半径范围: [{rmin:.3f}, {rmax:.3f}] m')
    for target in [(0.45, 0.20), (0.4621, 0.5771), (0.90, 0.00), (0.01, 0.00)]:
        down = ik_analytic(*target, elbow='down')
        up = ik_analytic(*target, elbow='up')
        print(f'\n目标 {target}:')
        if down is None:
            print('  解析解: 不可达（超出工作空间）')
        else:
            print(f'  elbow=down: q=({math.degrees(down[0]):.2f}°, {math.degrees(down[1]):.2f}°)')
            print(f'  elbow=up  : q=({math.degrees(up[0]):.2f}°, {math.degrees(up[1]):.2f}°)')
        q_num, hist, ok = ik_numeric_dls(*target)
        _, tip = forward_kinematics(*q_num)
        print(f'  数值 DLS  : 迭代 {len(hist)} 步, 收敛={ok}, 到达=({tip[0]:.4f}, {tip[1]:.4f})')


if __name__ == '__main__':
    main()
