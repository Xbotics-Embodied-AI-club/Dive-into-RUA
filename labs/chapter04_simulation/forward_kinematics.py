"""第04章补充实验：双连杆平面机械臂的正运动学（Forward Kinematics, FK）。

只用 Python 标准库。记号与第04章 4.4 节和 extras/robot-agent-lab-github/sim.py 保持一致：
    l1, l2  连杆长度（米）
    q1      第一关节角：连杆1 相对世界 x 轴的角度（弧度，逆时针为正）
    q2      第二关节角：连杆2 相对连杆1 延长线的角度（弧度，逆时针为正）

同一个结果用两种方法计算：
    1. 向量相加（三角函数）   forward_kinematics()
    2. 齐次变换矩阵连乘       forward_kinematics_matrix()
两者结果必须一致，测试文件中会检查。

运行（在本目录）：
    python forward_kinematics.py
    python forward_kinematics.py --q1 30 --q2 45 --deg
"""
import argparse
import math

DEFAULT_LINKS = (0.42, 0.38)  # 与 PlanarSim.links 相同


# ---------------------------------------------------------------------------
# 方法一：向量相加
# ---------------------------------------------------------------------------
def forward_kinematics(q1, q2, l1=DEFAULT_LINKS[0], l2=DEFAULT_LINKS[1]):
    """返回 (elbow, tip)，两个点都是世界坐标系下的 (x, y)。

    elbow = l1 * (cos q1, sin q1)
    tip   = elbow + l2 * (cos(q1+q2), sin(q1+q2))
    连杆2 的绝对朝向是 q1+q2，因为 q2 是相对连杆1 测量的。
    """
    elbow = (l1 * math.cos(q1), l1 * math.sin(q1))
    phi = q1 + q2  # 连杆2 在世界坐标系中的绝对角度
    tip = (elbow[0] + l2 * math.cos(phi), elbow[1] + l2 * math.sin(phi))
    return elbow, tip


# ---------------------------------------------------------------------------
# 方法二：齐次变换矩阵 (3x3，平面)
# ---------------------------------------------------------------------------
def rot(theta):
    """绕 z 轴旋转 theta 的齐次矩阵。"""
    c, s = math.cos(theta), math.sin(theta)
    return [[c, -s, 0.0],
            [s, c, 0.0],
            [0.0, 0.0, 1.0]]


def trans(x, y):
    """平移 (x, y) 的齐次矩阵。"""
    return [[1.0, 0.0, x],
            [0.0, 1.0, y],
            [0.0, 0.0, 1.0]]


def matmul(a, b):
    """3x3 矩阵乘法，手写以便看清每一项。"""
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def chain(*matrices):
    """按从左到右的顺序连乘：T = M1 · M2 · ... · Mn。"""
    result = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    for m in matrices:
        result = matmul(result, m)
    return result


def forward_kinematics_matrix(q1, q2, l1=DEFAULT_LINKS[0], l2=DEFAULT_LINKS[1]):
    """返回 (T_elbow, T_tip)：从基座坐标系到肘部 / 末端坐标系的齐次变换。

    T_elbow = Rot(q1) · Trans(l1, 0)
    T_tip   = T_elbow · Rot(q2) · Trans(l2, 0)
    矩阵最后一列的前两项就是该坐标系原点在世界中的位置；
    左上 2x2 块是该坐标系的朝向（其第一列 = (cos phi, sin phi)）。
    """
    t_elbow = chain(rot(q1), trans(l1, 0.0))
    t_tip = chain(t_elbow, rot(q2), trans(l2, 0.0))
    return t_elbow, t_tip


def position(t):
    """从齐次矩阵中取出平移部分 (x, y)。"""
    return (t[0][2], t[1][2])


# ---------------------------------------------------------------------------
# 工作空间
# ---------------------------------------------------------------------------
def tip_distance(q2, l1=DEFAULT_LINKS[0], l2=DEFAULT_LINKS[1]):
    """末端到基座的距离只取决于 q2（余弦定理）：r² = l1² + l2² + 2·l1·l2·cos q2。"""
    return math.sqrt(max(0.0, l1 * l1 + l2 * l2 + 2 * l1 * l2 * math.cos(q2)))


def reach_limits(l1=DEFAULT_LINKS[0], l2=DEFAULT_LINKS[1], q2_max=math.pi):
    """q1 可整圈转动、|q2| ≤ q2_max 时，末端到基座的距离范围 [r_min, r_max]。

    q2_max = π（无限位）时退化为三角不等式 [|l1-l2|, l1+l2]。
    """
    return tip_distance(min(abs(q2_max), math.pi), l1, l2), l1 + l2


def sample_workspace(l1=DEFAULT_LINKS[0], l2=DEFAULT_LINKS[1],
                     q1_range=(-math.pi, math.pi), q2_range=(-math.pi, math.pi), steps=24):
    """在关节角网格上采样末端位置，用于观察关节限位如何改变工作空间。"""
    points = []
    for i in range(steps + 1):
        q1 = q1_range[0] + (q1_range[1] - q1_range[0]) * i / steps
        for j in range(steps + 1):
            q2 = q2_range[0] + (q2_range[1] - q2_range[0]) * j / steps
            points.append(forward_kinematics(q1, q2, l1, l2)[1])
    return points


# ---------------------------------------------------------------------------
# 命令行演示
# ---------------------------------------------------------------------------
PRESETS = {
    '伸直 straight': (0.0, 0.0),
    '直角 right-angle': (0.0, math.pi / 2),
    '折叠 folded': (0.0, math.pi),
    '竖直 upright': (math.pi / 2, 0.0),
    'PlanarSim 初始': (0.0, 1.6),
}


def describe(q1, q2, l1, l2):
    elbow, tip = forward_kinematics(q1, q2, l1, l2)
    _, t_tip = forward_kinematics_matrix(q1, q2, l1, l2)
    tip_m = position(t_tip)
    err = math.dist(tip, tip_m)
    print(f'q1={math.degrees(q1):8.2f}°  q2={math.degrees(q2):8.2f}°  '
          f'elbow=({elbow[0]:+.4f}, {elbow[1]:+.4f})  tip=({tip[0]:+.4f}, {tip[1]:+.4f})  '
          f'|tip|={math.hypot(*tip):.4f}  两种方法差={err:.1e}')


def main(argv=None):
    p = argparse.ArgumentParser(description='双连杆正运动学')
    p.add_argument('--q1', type=float, help='第一关节角')
    p.add_argument('--q2', type=float, help='第二关节角')
    p.add_argument('--deg', action='store_true', help='q1/q2 以角度输入')
    p.add_argument('--l1', type=float, default=DEFAULT_LINKS[0])
    p.add_argument('--l2', type=float, default=DEFAULT_LINKS[1])
    args = p.parse_args(argv)
    rmin, rmax = reach_limits(args.l1, args.l2)
    print(f'l1={args.l1}  l2={args.l2}  可达半径范围 [{rmin:.3f}, {rmax:.3f}] m')
    if args.q1 is not None and args.q2 is not None:
        conv = math.radians if args.deg else float
        describe(conv(args.q1), conv(args.q2), args.l1, args.l2)
        return
    for name, (q1, q2) in PRESETS.items():
        print(f'[{name}]')
        describe(q1, q2, args.l1, args.l2)


if __name__ == '__main__':
    main()
