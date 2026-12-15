# 从零构建 Robot Agent：ReAct、任务规划、失败反思与仿真实战

## 1. 实验目标

让机械臂将桌面的两个红色、两个蓝色物体分别放入同色区域。在正常场景以及第一次抓取发生人为注入滑落的场景下，对比 ReAct、Plan-and-Solve、Hybrid。用户目标固定为按颜色分拣；并非任意自然语言任务。核心学习目标是 Agent Runtime、技能调用、结构化输出、状态、任务规划、重规划及评估，而非训练 VLA 或设计抓取器。

## 2. 架构与抽象层

`Goal → Planner / ReAct → SkillExecutor → Simulator → WorldState → Evaluator → Reflection / Replanner`。

三种模式：plan 一次性生成计划，遇到失败停止；react 每一步重新选择动作；hybrid 先规划，执行中发现失败，记录反思，重新观察并基于当前状态生成剩余计划。三种模式可运行规则基线；添加 --llm 后，分别使用 API 做单步选择、计划生成或反思与重规划。规则路径不是 LLM 智能体，而是可复现的对照基线。模型输出均经过白名单与参数校验。

## 3. 环境配置

推荐 Python 3.10/3.11，二维仿真仅依赖 Python 标准库，Windows/Linux 均可运行。三维环境另装 PyBullet，GIF 回放另装 Pillow。

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python main.py --backend planar --mode hybrid --slip --out trace.json
python -m pip install Pillow
python render.py trace.json demo.gif
python evaluate.py
python -m unittest -v
```

可选三维：

```bash
python -m pip install pybullet
python main.py --backend bullet --mode hybrid --gui --slip --out bullet_trace.json
```

注意：当前交付环境无法安装 PyBullet，三维后端代码未经实际运行验证，可能需要调整 IK、工作空间和约束。使用 KUKA iiwa 机械臂、重力、碰撞几何和固定约束模拟理想抓持，颜色区域不是物理料箱。二维环境实现解析运动学、关节插值、理想抓持和人为滑落，无接触动力学、遮挡或碰撞检测。仅供仿真教学，不直接用于真机。

## 4. 连接真实 LLM

使用任何兼容 OpenAI Chat Completions 接口的服务。环境变量中的地址应包含供应商要求的 API 前缀（通常是 /v1），不要包含 /chat/completions。密钥不要写进源码。

PowerShell：

```powershell
$env:LLM_BASE_URL = 'https://YOUR-PROVIDER/v1'
$env:LLM_MODEL_ID = 'YOUR-MODEL'
$env:LLM_API_KEY = 'YOUR-KEY'
python main.py --backend planar --mode hybrid --llm --slip
```

Linux/macOS 可用 `export LLM_BASE_URL=...` 等设置变量。`--mode react --llm` 测试每步决策，`--mode plan --llm` 测试一次规划，`--mode hybrid --llm` 测试规划、反思和重规划。API 路径以 mock 模型完成接口测试；真实 API 未调用。Planner 解析失败会记录 planner_fallback 并回退规则规划；Reflection API 失败会保留规则反馈及错误类型。ReAct 连续失败三次或最多30步会停止。

## 5. 仿真、技能与世界状态

二维臂由长度 0.42m、0.38m 的两个旋转关节组成。正运动学 x=l1 cos(q1)+l2 cos(q1+q2)，y=l1 sin(q1)+l2 sin(q1+q2)。逆运动学通过余弦定理求关节角，检查可达性，插值关节目标，记录每一帧。抓取前检查距离与夹持状态；放置后检查物体是否进入正确区域，最终验证全部物体的位置及夹持状态。二维的 slow=true 仅增加插值帧，不代表模拟真实滑落概率或提高真实抓取稳定性。

仿真直接读取真实物体位置和类别（oracle state），不是视觉检测结果。下一阶段可替换为 RGB-D 目标检测、6D 位姿估计和本体状态融合。`observe()` 返回 held、objects、bins。`grasp(object_id,slow)`、`place(object_id,bin_id)`、`finish()` 为可调用技能，JSON 格式如下：

```json
{"tool":"grasp","args":{"object_id":"red_1","slow":false}}
```

SkillExecutor 在执行前校验结构、工具名、参数字段和类型。后端检查抓持状态、目标可达性、放置颜色等。返回 ok、error、state，作为下一步决策依据。finish 不能由模型单方面判定；只有全部物体进入匹配区域且手中无物体才通过。

## 6. 规划、执行、反思

Plan-and-Solve 将每个未完成物体变为 grasp → place，最后 finish。ReAct 每一步根据最新状态和最近四次记录决策。Hybrid 遇到 OBJECT_SLIPPED 后，记录错误与修正建议，显式执行 observe，再按最新状态生成剩余计划，不重复已完成的物体；可选模型分析失败并给重规划器提供建议。所有模型建议只能通过预定义工具落地。反思并不更新模型权重。

## 7. 真实运行结果

本交付的二维规则基线测试：每组20个种子，位置在标称值附近随机扰动，共120次 episode；另有3项单元测试（参数、提前 finish、错筐；模拟模型混合架构；模式故障行为）。

| 模式 | 正常成功 | 正常平均步数 | 单次滑落成功 | 故障平均步数 |
|---|---:|---:|---:|---:|
| Plan | 20/20 | 9 | 0/20 | 1 |
| ReAct | 20/20 | 9 | 20/20 | 10 |
| Hybrid | 20/20 | 9 | 20/20 | 11 |

步数包含 finish，Hybrid 包含显式 observe。此结果仅表明故障停止与恢复逻辑按设计运行，不能证明真实 LLM 或物理机器人性能，也不能证明 Hybrid 优于 ReAct。本实验的故障为一次性注入，后续重试本就可能成功。应增加持续故障、多故障、不可达物体、错误分类和视觉噪声，再比较成功率、成本、延迟、安全违规率和干预率。

## 8. 迁移到 RoboTwin 2.0 / OrcaLab

保持 RobotAgent、SkillExecutor、评估和轨迹结构，替换环境适配层（observe/grasp/place/in_bin/close）。RoboTwin 2.0 提供双臂环境、专家任务实现、策略评测和数据采集；具体方法应按所安装版本的 API 文档及任务代码适配。OrcaLab 需要实际 SDK、机器人和场景配置。本文不虚构这些接口，不声称已完成迁移。可进一步把 grasp/place 的后端替换为训练好的 VLA/RL policy，让 Agent 选择技能、跟踪技能状态和恢复失败。当前 trace.json 记录的是技能级状态与二维运动学帧，不是可直接训练 VLA 的 LeRobot 数据集；后续需记录 RGB、关节、本体状态、动作、时间戳和 episode 标签，再进行格式转换。

参考链接：[PyBullet 官方](https://github.com/bulletphysics/bullet3)、[RoboTwin 使用文档](https://robotwin-platform.github.io/doc/usage/index.html)、[SayCan](https://say-can.github.io/)、[Inner Monologue](https://innermonologue.github.io/)。

## 9. 文件说明

- `sim.py`: 二维运动学环境与可选 PyBullet 后端。
- `agent.py`: JSON校验、技能执行、模型接口、三种Agent循环。
- `main.py`: CLI入口。
- `evaluate.py`: 120次规则基线对比。
- `render.py`: 使用 trace 中的真实二维运动帧生成GIF。
- `test_agent.py`: 单元测试与 mock 模型验证。
- `trace.json`、`evaluation.txt`、`test_output.txt`: 实际运行输出。

## 源码：sim.py

```python
"""Two-link kinematic simulator; optional PyBullet 3D backend."""
import math
import random
import time

BINS = {'red': (0.46, -0.40), 'blue': (0.46, 0.40)}
OBJECTS = {'red_1': ('red', (0.38, -0.13)), 'blue_1': ('blue', (0.39, 0.13)),
           'red_2': ('red', (0.59, -0.10)), 'blue_2': ('blue', (0.59, 0.10))}

class PlanarSim:
    """Ideal grasp attachment, analytic IK, interpolated joints. Not contact physics."""
    def __init__(self, seed=0, inject_slip=False, gui=False):
        rng = random.Random(seed)
        self.objects = {k: {'color': c, 'xy': [x+rng.uniform(-.015,.015), y+rng.uniform(-.015,.015)]}
                        for k,(c,(x,y)) in OBJECTS.items()}
        self.held = None
        self.q = (0.0, 1.6)
        self.links = (.42, .38)
        self.slip = inject_slip
        self.frames = []
        self.capture('reset')

    def fk(self):
        a,b = self.q; l1,l2 = self.links
        elbow = (l1*math.cos(a), l1*math.sin(a))
        tip = (elbow[0]+l2*math.cos(a+b), elbow[1]+l2*math.sin(a+b))
        return elbow,tip

    def capture(self, event):
        elbow,tip = self.fk()
        self.frames.append({'event':event,'elbow':list(elbow),'tip':list(tip),
            'objects':{k:{'color':v['color'],'xy':list(v['xy'])} for k,v in self.objects.items()},'held':self.held})

    def move(self, xy, slow=False):
        x,y = xy; l1,l2 = self.links
        c = (x*x+y*y-l1*l1-l2*l2)/(2*l1*l2)
        if not -1 <= c <= 1: return False
        b = math.acos(c); a = math.atan2(y,x)-math.atan2(l2*math.sin(b),l1+l2*math.cos(b))
        start = self.q; n = 20 if slow else 10
        for i in range(1,n+1):
            self.q = tuple(s+(t-s)*i/n for s,t in zip(start,(a,b)))
            if self.held: self.objects[self.held]['xy'] = list(self.fk()[1])
            self.capture('move')
        return math.dist(self.fk()[1],xy) < .002

    def observe(self):
        return {'held':self.held,'objects':{k:{'color':v['color'],'xy':[round(x,4) for x in v['xy']],
            'in_bin':self.in_bin(k)} for k,v in self.objects.items()},'bins':{k:list(v) for k,v in BINS.items()}}

    def in_bin(self,k):
        return self.held != k and math.dist(self.objects[k]['xy'],BINS[self.objects[k]['color']]) < .085

    def grasp(self,k,slow=False):
        if self.held: return 'HAND_OCCUPIED'
        if k not in self.objects: return 'TARGET_NOT_FOUND'
        if self.in_bin(k): return 'ALREADY_SORTED'
        if not self.move(self.objects[k]['xy'],slow): return 'IK_FAILED'
        if math.dist(self.fk()[1],self.objects[k]['xy']) > .01: return 'NOT_ALIGNED'
        self.held = k; self.capture('grasp '+k)
        if self.slip:
            self.slip = False; self.held = None
            x,y = self.objects[k]['xy']; self.objects[k]['xy'] = [x-.03,y+.035]
            self.capture('injected slip '+k); return 'OBJECT_SLIPPED'
        return None

    def place(self,k,bin_id):
        if self.held != k: return 'NOT_HELD'
        if bin_id != self.objects[k]['color']: return 'WRONG_BIN'
        x,y = BINS[bin_id]
        if not self.move((x + (.035 if k.endswith('2') else -.035),y)): return 'IK_FAILED'
        self.held = None; self.capture('place '+k)
        return None if self.in_bin(k) else 'PLACE_FAILED'

    def close(self): pass


class BulletSim:
    """3D optional backend. Uses an ideal fixed constraint, not a gripper/contact model."""
    def __init__(self, seed=0, inject_slip=False, gui=False):
        import pybullet as p
        import pybullet_data
        self.p=p; self.gui=gui; self.cid=p.connect(p.GUI if gui else p.DIRECT)
        if self.cid < 0: raise RuntimeError('Cannot connect to PyBullet')
        p.setAdditionalSearchPath(pybullet_data.getDataPath(),physicsClientId=self.cid)
        p.setGravity(0,0,-9.81,physicsClientId=self.cid)
        p.setTimeStep(1/240,physicsClientId=self.cid)
        p.loadURDF('plane.urdf',physicsClientId=self.cid)
        self.robot=p.loadURDF('kuka_iiwa/model.urdf',useFixedBase=True,physicsClientId=self.cid)
        self.ee=6; self.held=None; self.constraint=None; self.slip=inject_slip; self.frames=[]
        self.objects={}; rng=random.Random(seed)
        for k,(color,(x,y)) in OBJECTS.items():
            rgba=[.9,.12,.12,1] if color=='red' else [.12,.35,.9,1]
            shape=p.createCollisionShape(p.GEOM_BOX,halfExtents=[.023]*3,physicsClientId=self.cid)
            visual=p.createVisualShape(p.GEOM_BOX,halfExtents=[.023]*3,rgbaColor=rgba,physicsClientId=self.cid)
            body=p.createMultiBody(.06,shape,visual,[x+rng.uniform(-.015,.015),y+rng.uniform(-.015,.015),.025],physicsClientId=self.cid)
            self.objects[k]={'color':color,'body':body}
        for color,(x,y) in BINS.items():
            rgba=[1,.25,.25,.5] if color=='red' else [.25,.4,1,.5]
            visual=p.createVisualShape(p.GEOM_CYLINDER,radius=.085,length=.002,rgbaColor=rgba,physicsClientId=self.cid)
            p.createMultiBody(0,-1,visual,[x,y,.002],physicsClientId=self.cid)
        if gui: p.resetDebugVisualizerCamera(1.45,45,-45,[.35,0,.2],physicsClientId=self.cid)
        self.step(120)

    def step(self,n):
        for _ in range(n):
            self.p.stepSimulation(physicsClientId=self.cid)
            if self.gui: time.sleep(1/240)

    def pose(self,k): return self.p.getBasePositionAndOrientation(self.objects[k]['body'],physicsClientId=self.cid)
    def tip(self): return self.p.getLinkState(self.robot,self.ee,computeForwardKinematics=True,physicsClientId=self.cid)[4:6]
    def move(self,xyz,slow=False):
        p=self.p
        # Position-only IK, no collision-free trajectory guarantee.
        q=p.calculateInverseKinematics(self.robot,self.ee,xyz,maxNumIterations=200,residualThreshold=.001,physicsClientId=self.cid)
        p.setJointMotorControlArray(self.robot,list(range(7)),p.POSITION_CONTROL,targetPositions=q[:7],forces=[200]*7,physicsClientId=self.cid)
        self.step(480 if slow else 300)
        return math.dist(self.tip()[0],xyz)<.035
    def in_bin(self,k):
        pos,_=self.pose(k)
        return self.held!=k and math.dist(pos[:2],BINS[self.objects[k]['color']])<.085 and pos[2]<.09
    def observe(self):
        return {'held':self.held,'objects':{k:{'color':v['color'],'xy':[round(x,4) for x in self.pose(k)[0][:2]],'in_bin':self.in_bin(k)} for k,v in self.objects.items()},'bins':{k:list(v) for k,v in BINS.items()}}
    def grasp(self,k,slow=False):
        if self.held: return 'HAND_OCCUPIED'
        if k not in self.objects: return 'TARGET_NOT_FOUND'
        if self.in_bin(k): return 'ALREADY_SORTED'
        p=self.p; pos,orn=self.pose(k); x,y,z=pos
        if not self.move([x,y,.32],slow) or not self.move([x,y,z+.13],slow): return 'IK_FAILED'
        tip_pos,tip_orn=self.tip(); pos,orn=self.pose(k)
        if math.dist(tip_pos,pos)>.17: return 'NOT_ALIGNED'
        # Fixed constraint in end-link local frame, preserving current object pose.
        com=p.getLinkState(self.robot,self.ee,physicsClientId=self.cid); inv=p.invertTransform(com[0],com[1]); rel=p.multiplyTransforms(*inv,pos,orn)
        self.constraint=p.createConstraint(self.robot,self.ee,self.objects[k]['body'],-1,p.JOINT_FIXED,[0,0,0],rel[0],[0,0,0],parentFrameOrientation=rel[1],physicsClientId=self.cid)
        self.held=k; self.step(30)
        if self.slip:
            self.slip=False; p.removeConstraint(self.constraint,physicsClientId=self.cid); self.constraint=None; self.held=None; self.step(120); return 'OBJECT_SLIPPED'
        if not self.move([x,y,.36],slow): return 'IK_FAILED'
        return None
    def place(self,k,bin_id):
        if self.held!=k: return 'NOT_HELD'
        if bin_id!=self.objects[k]['color']: return 'WRONG_BIN'
        x,y=BINS[bin_id]; x += .035 if k.endswith('2') else -.035
        if not self.move([x,y,.36]) or not self.move([x,y,.20]): return 'IK_FAILED'
        self.p.removeConstraint(self.constraint,physicsClientId=self.cid); self.constraint=None; self.held=None
        self.step(240); return None if self.in_bin(k) else 'PLACE_FAILED'
    def close(self): self.p.disconnect(self.cid)

```

## 源码：agent.py

```python
"""Bounded skill execution, ReAct, plan-and-solve, hybrid replanning."""
import json
import os
import urllib.request

TOOLS = {
    'observe': {},
    'grasp': {'object_id':'string','slow':'boolean'},
    'place': {'object_id':'string','bin_id':'red|blue'},
    'finish': {},
}

def done(state): return state['held'] is None and all(o['in_bin'] for o in state['objects'].values())

def validate(action, state):
    if not isinstance(action,dict) or set(action)!= {'tool','args'}: raise ValueError('Expected tool and args')
    t,a=action['tool'],action['args']
    if not isinstance(t,str) or t not in TOOLS or not isinstance(a,dict) or set(a)!=set(TOOLS[t]): raise ValueError('Invalid tool or argument keys')
    if t in ('grasp','place') and (not isinstance(a['object_id'],str) or a['object_id'] not in state['objects']): raise ValueError('Unknown object_id')
    if t=='grasp' and type(a['slow']) is not bool: raise ValueError('slow must be boolean')
    if t=='place' and a['bin_id'] not in ('red','blue'): raise ValueError('Unknown bin')
    return t,a

class SkillExecutor:
    def __init__(self,env): self.env=env
    def execute(self,action):
        state=self.env.observe()
        try: t,a=validate(action,state)
        except (ValueError,TypeError) as e: return {'ok':False,'error':'INVALID_ACTION','detail':str(e),'state':state}
        if t=='observe': error=None
        elif t=='finish': error=None if done(state) else 'GOAL_NOT_REACHED'
        elif t=='grasp': error=self.env.grasp(a['object_id'],a['slow'])
        else: error=self.env.place(a['object_id'],a['bin_id'])
        state=self.env.observe()
        if not error and t=='grasp' and state['held']!=a['object_id']: error='GRASP_NOT_VERIFIED'
        if not error and t=='place' and not state['objects'][a['object_id']]['in_bin']: error='PLACE_NOT_VERIFIED'
        return {'ok':error is None,'error':error,'state':state}

def action(tool,**args): return {'tool':tool,'args':args}

def make_plan(state,slow_ids=()):
    plan=[]
    if state['held']:
        k=state['held']; plan.append(action('place',object_id=k,bin_id=state['objects'][k]['color']))
    for k,o in state['objects'].items():
        if not o['in_bin'] and k!=state['held']:
            plan.extend([action('grasp',object_id=k,slow=k in slow_ids),action('place',object_id=k,bin_id=o['color'])])
    return plan+[action('finish')]

class ChatModel:
    """OpenAI-compatible API via standard library; key is never written to trace."""
    def __init__(self):
        self.base=os.environ['LLM_BASE_URL'].rstrip('/')
        self.model=os.environ['LLM_MODEL_ID']; self.key=os.environ['LLM_API_KEY']
    def request(self,system,payload):
        body={'model':self.model,'messages':[{'role':'system','content':system},{'role':'user','content':json.dumps(payload)}],'temperature':0}
        req=urllib.request.Request(self.base+'/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+self.key})
        with urllib.request.urlopen(req,timeout=30) as response: raw=json.load(response)
        return json.loads(raw['choices'][0]['message']['content'])
    def choose(self,goal,state,history):
        system=('You are a robot skill selector in a simulated color sorting task. '
                'Sort all red and blue objects into matching bins. Select exactly one action. '
                'Return a JSON object with keys tool and args, no markdown. '
                'Tools and required arguments: '+json.dumps(TOOLS)+'. '
                'If holding an object, place it in the correct bin. On failure use current state, '
                'avoid repeating invalid actions. Finish only when every object is in_bin and held is null.')
        return self.request(system,{'goal':goal,'state':state,'history':history[-4:]})
    def plan(self,goal,state,history,reflections):
        return self.request('Create a remaining skill plan for color sorting. Return only {"plan": [action, ...]}. '
            'Every action has keys tool and args. Available tools: '+json.dumps(TOOLS)+'. '
            'Place held object first. For each unsorted object, grasp then place in matching bin. '
            'Use slow=true for recovered slip when relevant. End with exactly one finish.',
            {'goal':goal,'state':state,'history':history[-4:],'reflections':reflections[-3:]})['plan']
    def reflect(self,goal,state,failure):
        return self.request('Analyze a simulated robot failure based on the evidence. '
            'Return only {"diagnosis":"...", "advice":"..."}. Do not invent sensor readings or issue motor commands.',
            {'goal':goal,'state':state,'failure':failure})

class RobotAgent:
    def __init__(self,env,mode='hybrid',model=None,max_steps=30):
        self.env=env; self.executor=SkillExecutor(env); self.mode=mode; self.model=model; self.max_steps=max_steps
        self.history=[]; self.reflections=[]; self.slow_ids=set(); self.calls=0
    def build_plan(self,goal,state):
        if self.model and self.mode!='react':
            try:
                self.calls+=1
                p=self.model.plan(goal,state,self.history,self.reflections)
                if not isinstance(p,list) or not 1<=len(p)<=self.max_steps: raise ValueError('Bad plan length')
                for a in p: validate(a,state)
                if p[-1]['tool']!='finish' or any(a['tool']=='finish' for a in p[:-1]): raise ValueError('Bad finish')
                return p
            except Exception as e:
                self.history.append({'planner_fallback':type(e).__name__})
        return make_plan(state,self.slow_ids)
    def run(self,goal):
        # Fixed sort objective; rule planner does not interpret arbitrary language.
        state=self.env.observe(); plan=self.build_plan(goal,state); consecutive_fail=0
        for step in range(1,self.max_steps+1):
            if self.mode=='react':
                try:
                    if self.model:
                        self.calls+=1; a=self.model.choose(goal,state,self.history)
                    else: a=make_plan(state)[0]
                except Exception as e:
                    # Do not expose credentials or raw server payload in logs.
                    a=action('invalid_model_output'); self.history.append({'step':step,'model_error':type(e).__name__})
            else: a=plan.pop(0) if plan else action('finish')
            result=self.executor.execute(a); state=result['state']
            self.history.append({'step':step,'action':a,'result':result})
            print(f'{step:02d} {a} -> {"OK" if result["ok"] else result["error"]}')
            if isinstance(a,dict) and a.get('tool')=='finish' and result['ok']: break
            if result['ok']:
                
                if a.get('tool') != 'observe': consecutive_fail=0
                continue
            consecutive_fail+=1
            if self.mode=='plan' or consecutive_fail>=3: break
            if self.mode=='hybrid':
                err=result['error']; k=a.get('args',{}).get('object_id')
                if err=='OBJECT_SLIPPED' and k:
                    self.slow_ids.add(k)
                    advice='Re-observe, recompute pose, and retry with slow approach.'
                elif err in ('IK_FAILED','NOT_ALIGNED','PLACE_FAILED','GRASP_NOT_VERIFIED','PLACE_NOT_VERIFIED'):
                    advice='Re-observe; rebuild remaining plan from actual world state.'
                else: advice='Discard stale plan and revalidate remaining actions.'
                reflection={'step':step,'error':err,'advice':advice}
                if self.model:
                    try:
                        self.calls+=1; review=self.model.reflect(goal,state,self.history[-1])
                        if not isinstance(review,dict) or not all(isinstance(review.get(k),str) for k in ('diagnosis','advice')): raise ValueError('Bad reflection')
                        reflection['model_review']=review
                    except Exception as e: reflection['model_error']=type(e).__name__
                self.reflections.append(reflection)
                # Observation already refreshed by the executor; observe is an explicit trace step.
                plan=[action('observe')]+self.build_plan(goal,state)
        return {'success':done(self.env.observe()),'steps':sum('action' in h for h in self.history),
                'llm_calls':self.calls,'reflections':self.reflections,'history':self.history,'final_state':self.env.observe()}

```

## 源码：main.py

```python
import argparse
import json
from pathlib import Path
from sim import PlanarSim, BulletSim
from agent import RobotAgent, ChatModel

GOAL='Sort every red object into the red bin and every blue object into the blue bin.'

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--backend',choices=['planar','bullet'],default='planar')
    p.add_argument('--mode',choices=['react','plan','hybrid'],default='hybrid')
    p.add_argument('--llm',action='store_true',help='Use API for decision, planning or reflection')
    p.add_argument('--slip',action='store_true'); p.add_argument('--gui',action='store_true')
    p.add_argument('--seed',type=int,default=0); p.add_argument('--out',default='trace.json')
    a=p.parse_args()
    if a.gui and a.backend!='bullet': p.error('--gui requires --backend bullet')
    env=(PlanarSim if a.backend=='planar' else BulletSim)(a.seed,a.slip,a.gui)
    try:
        report=RobotAgent(env,a.mode,ChatModel() if a.llm else None).run(GOAL)
        report.update(backend=a.backend,mode=a.mode,seed=a.seed,inject_slip=a.slip,frames=env.frames)
        Path(a.out).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({k:report[k] for k in ('success','steps','llm_calls','reflections')},indent=2))
    finally: env.close()
if __name__=='__main__': main()

```

## 源码：evaluate.py

```python
import contextlib
import io
from statistics import mean
from sim import PlanarSim
from agent import RobotAgent
from main import GOAL
for slip in (False,True):
    for mode in ('plan','react','hybrid'):
        rows=[]
        for seed in range(20):
            with contextlib.redirect_stdout(io.StringIO()):
                rows.append(RobotAgent(PlanarSim(seed,slip),mode).run(GOAL))
        print(f'{mode:7} slip={str(slip):5} success={sum(x["success"] for x in rows)}/20 mean_steps={mean(x["steps"] for x in rows):.1f}')

```

## 源码：render.py

```python
"""Render recorded planar simulation frames to a GIF (pip install pillow)."""
import argparse,json
from PIL import Image,ImageDraw,ImageFont
from sim import BINS

def render(report,path):
    frames=report['frames']
    if not frames: raise ValueError('No planar frames to render')
    output=[]; W,H=820,650; origin=(125,335); scale=500
    def pt(xy): return (round(origin[0]+xy[0]*scale),round(origin[1]-xy[1]*scale))
    font=ImageFont.load_default(size=17)
    title=ImageFont.load_default(size=25)
    colors={'red':'#d33b40','blue':'#246cbe'}
    for i,f in enumerate(frames):
        im=Image.new('RGB',(W,H),'#f5f7fa'); d=ImageDraw.Draw(im)
        d.text((24,16),'ROBOT AGENT / PLANAR SIMULATION',font=title,fill='#182b40')
        d.text((24,50),f"{report['mode'].upper()}  |  seed {report['seed']}  |  frame {i+1}/{len(frames)}",font=font,fill='#53667b')
        for x in range(0,8):
            xx=origin[0]+x*scale/10; d.line((xx,78,xx,591),fill='#e2e7ed')
        for y in range(-3,4):
            yy=origin[1]-y*scale/10; d.line((45,yy,790,yy),fill='#e2e7ed')
        for c,xy in BINS.items():
            x,y=pt(xy); r=.085*scale
            d.ellipse((x-r,y-r,x+r,y+r),fill='#f9dfe0' if c=='red' else '#dbeafa',outline=colors[c],width=3)
            d.text((x-37,y-r-24),c.upper()+' BIN',font=font,fill=colors[c])
        base=pt((0,0)); elbow=pt(f['elbow']); tip=pt(f['tip'])
        d.line([base,elbow,tip],fill='#354b60',width=17,joint='curve')
        for x,y in [base,elbow]: d.ellipse((x-13,y-13,x+13,y+13),fill='#778da3',outline='#243a50',width=3)
        for k,v in f['objects'].items():
            x,y=pt(v['xy']); r=12
            d.rounded_rectangle((x-r,y-r,x+r,y+r),radius=4,fill=colors[v['color']],outline='#ffffff',width=2)
            d.text((x-4,y-9),k[-1],font=font,fill='white')
        x,y=tip; d.ellipse((x-8,y-8,x+8,y+8),outline='#0b9e85',width=4)
        d.rounded_rectangle((520,91,790,290),radius=12,fill='white',outline='#d9e1ea',width=2)
        d.text((538,110),'WORLD STATE',font=font,fill='#182b40')
        for j,(c,xy) in enumerate(BINS.items()):
            count=sum(v['color']==c and k!=f['held'] and ((v['xy'][0]-xy[0])**2+(v['xy'][1]-xy[1])**2)**.5 < .085 for k,v in f['objects'].items())
            d.text((538,151+j*36),f'{c.upper()} SORTED: {count}/2',font=font,fill=colors[c])
        d.text((538,232),f"HELD: {f['held'] or '-'}",font=font,fill='#182b40')
        d.rectangle((0,600,W,H),fill='#182b40')
        d.text((24,614),f"{f['event']}   |   held: {f['held'] or '-'}",font=font,fill='white')
        output.append(im)
    durations=[70 if f['event']=='move' else 450 for f in frames]; durations[-1]=1300
    output[0].save(path,save_all=True,append_images=output[1:],duration=durations,loop=0,optimize=True)
    output[-1].save(str(path).rsplit('.',1)[0]+'_final.png')
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('trace'); p.add_argument('output'); a=p.parse_args(); render(json.load(open(a.trace,encoding='utf-8')),a.output)

```

## 源码：test_agent.py

```python
import unittest
from sim import PlanarSim
from agent import SkillExecutor, RobotAgent, action, make_plan
from main import GOAL

class MockModel:
    def plan(self,goal,state,history,reflections): return make_plan(state,('red_1',) if reflections else ())
    def choose(self,goal,state,history): return make_plan(state)[0]
    def reflect(self,goal,state,failure): return {'diagnosis':'Injected slip','advice':'Retry after observe'}

class TestAgent(unittest.TestCase):
    def test_validation(self):
        ex=SkillExecutor(PlanarSim())
        self.assertEqual(ex.execute(action('finish'))['error'],'GOAL_NOT_REACHED')
        self.assertEqual(ex.execute(action('grasp',object_id='missing',slow=False))['error'],'INVALID_ACTION')
        self.assertTrue(ex.execute(action('grasp',object_id='red_1',slow=False))['ok'])
        self.assertEqual(ex.execute(action('place',object_id='red_1',bin_id='blue'))['error'],'WRONG_BIN')
    def test_mock_hybrid(self):
        r=RobotAgent(PlanarSim(inject_slip=True),model=MockModel()).run(GOAL)
        self.assertTrue(r['success']); self.assertEqual(r['llm_calls'],3)
        self.assertIn('model_review',r['reflections'][0])
    def test_modes(self):
        for mode,success in [('plan',False),('react',True),('hybrid',True)]:
            self.assertEqual(RobotAgent(PlanarSim(inject_slip=True),mode).run(GOAL)['success'],success)

if __name__=='__main__': unittest.main()

```
