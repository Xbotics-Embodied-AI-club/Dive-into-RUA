# 第06章 · 空间理解与 Grounding

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](05-observation-action.md) · [下一章](07-primitive-skill.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 06`。仅需 Python 3.10+；选修依赖另行说明。

## 6.1 什么是空间接地

“拿左边的蓝杯”是语言目标，机器人需要把对象、空间关系和具体操作位置关联起来。Grounding 不只识别物体类别，还要找到可用位置、确认坐标系、验证时效以及可达性。“左边”可能相对于相机、机器人或用户，不能默认都相同。

本章用数值演示，从合成像素和深度推到机器人基座坐标。不是训练检测器，不使用真实相机，不将合成标定误认为实机标定。

## 6.2 从像素到相机三维坐标

针孔相机内参为 fx、fy、cx、cy。若像素 (u,v) 对应沿光轴的深度 Z（米），忽略畸变时，X=(u-cx)Z/fx，Y=(v-cy)Z/fy。相机光学坐标常用 x 向右、y 向下、z 向前。深度若是沿视线的距离，不能直接套用此公式；深度单位毫米时要先转换为米。真实传感器需检查有效深度、畸变与 RGB 对齐。

例如 u=420、v=240、Z=1m、fx=fy=500、cx=320、cy=240，得到 (0.2,0,1)。中心像素投影到光轴。由像素得到的点并不等于抓取姿态，姿态还涉及物体形状、夹爪方向及碰撞约束。

## 6.3 相机到机器人基座

用刚体变换 p_base = R_base_camera p_camera + t_base_camera。R 是旋转矩阵，t 是平移向量，方向必须是从 camera 到 base。反向变换为 R 的转置乘以 (p_base - t)。本项目只实现绕 z 轴的简化旋转 Rz，真实手眼标定需要完整 SE(3) 变换与时间同步。

```python
from robot_agent.grounding import unproject,camera_to_base
p=unproject(420,240,1,500,500,320,240,version=3)
q=camera_to_base(p,0,(.1,.2,0),3)
print(q)
```

得到 base 坐标约 (0.3,0.2,1)，版本为3。若当前版本已更新为4，函数拒绝旧点。版本检查是教学时效模型；真实外参可能固定，物体/机器人状态时间戳需要另行同步，不能只靠一个整数。

```mermaid
flowchart LR
    I[RGB-D pixel] --> P[Unproject]
    P --> C[Camera frame]
    C --> T[Extrinsics]
    T --> B[Base frame]
    B --> V[Reachability and safety]
    V --> R[Skill request]
```

## 6.4 可达性不等于安全

对于两连杆平面机械臂，目标到基座距离 r 必须满足 |l1-l2| ≤ r ≤ l1+l2。l1=.42m、l2=.38m，理论半径为.04至.80m。`planar_reachable()` 实现这个条件。真实机器人还要考虑关节范围、末端姿态、奇异点、自碰撞、环境碰撞和速度/力限制。不能因为半径满足就宣布动作安全；本章公式也不用于三维点的真实抓取验收。

## 6.5 代码与实验

```bash
python -m labs.run 06
```

阅读 `robot_agent/grounding.py`：`Point` 保存坐标、frame、version；`unproject` 检查有限值和正深度；`camera_to_base` 检查 frame 和版本；`planar_reachable` 只做几何半径判断。实验会拒绝版本不匹配，并判断远点不可达。测试覆盖90°旋转和无效深度。

进一步实验：把 yaw 改为 `math.pi/2`，应得到约 (0.1,0.4,1)；把 fx 变小，横向坐标随之变大；深度为0时抛出 ValueError。将这些结果记录为表格。不要使用真实硬件执行这些合成坐标。

## 6.6 从数值工具到视觉 Agent

真实系统的 `locate_object` 应返回 object_id、bbox/mask、三维点、frame、timestamp、confidence、有效性及证据来源。LLM 可以选择观察或定位工具；标定、投影和逆运动学由确定性算法计算。对不确定目标应二次确认，而不是让模型猜坐标。读 [ROS 2 tf2 文档](https://docs.ros.org/en/rolling/Concepts/Intermediate/About-Tf2.html) 与 [OpenCV 相机标定](https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html)，了解坐标树和标定参数。

练习及答案：1. 像素坐标能否当作末端坐标？不能，单位与坐标系不同。2. 相机移动后旧点怎样处理？根据时间对齐重新转换或重新观察。3. 目标在工作空间内是否一定可抓？不一定，姿态、障碍、关节与接触条件都可能限制。4. 设计两个点分别处于工作空间内外，调用函数验证；例如(.4,.2)可达，(1,1)不可达。

**验收：** 能手算一个点，正确运行合成接地代码，解释为什么接地与控制是两个独立边界。

开源延伸：深度预测与代码求坐标见 [JustRUA](../../hands-on-rua/02-JustRUA/README.md)；3D 感知工具见 [Fast-RUA](../../hands-on-rua/03-Fast-RUA/README.md)。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](05-observation-action.md) · [下一章](07-primitive-skill.md)
