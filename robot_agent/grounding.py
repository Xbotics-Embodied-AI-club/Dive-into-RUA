"""Small, explicit geometry examples; metres, radians, optical camera convention.
Synthetic calibration, NOT a real detector or robot calibration.
"""
import math
from dataclasses import dataclass

@dataclass(frozen=True)
class Point:
    xyz: tuple
    frame: str
    version: int
    def __post_init__(self):
        if len(self.xyz)!=3 or not all(isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) for x in self.xyz):
            raise ValueError('invalid coordinates')

def unproject(u,v,depth,fx,fy,cx,cy,version=0):
    if not all(math.isfinite(x) for x in (u,v,depth,fx,fy,cx,cy)) or min(depth,fx,fy)<=0:
        raise ValueError('invalid depth or intrinsics')
    return Point(((u-cx)*depth/fx,(v-cy)*depth/fy,depth),'camera',version)

def camera_to_base(point, yaw, translation, current_version):
    """Toy rigid transform: Rz(yaw) and translation, not real camera extrinsics."""
    if point.frame!='camera' or point.version!=current_version:
        raise ValueError('frame or version mismatch')
    if len(translation)!=3 or not all(math.isfinite(x) for x in (*translation,yaw)):
        raise ValueError('invalid transform')
    x,y,z=point.xyz; c,s=math.cos(yaw),math.sin(yaw)
    return Point((c*x-s*y+translation[0],s*x+c*y+translation[1],z+translation[2]),'base',point.version)

def planar_reachable(x,y,l1=.42,l2=.38):
    return all(math.isfinite(v) for v in (x,y,l1,l2)) and min(l1,l2)>0 and abs(l1-l2)<=math.hypot(x,y)<=l1+l2
