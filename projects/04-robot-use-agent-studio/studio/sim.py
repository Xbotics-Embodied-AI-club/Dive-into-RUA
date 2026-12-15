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
