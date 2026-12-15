"""Optional official MCP SDK bridge, simulation only. Local stdio default."""
from mcp.server.fastmcp import FastMCP
from .sim import PlanarSim
from .agent import SkillExecutor, action
from .workflow import Workflow
from threading import RLock
mcp=FastMCP('Robot Agent Studio',host='127.0.0.1',port=8766)
env=PlanarSim(); lock=RLock()
@mcp.tool()
def reset(seed:int=0,slip:bool=False)->dict:
    """Reset the local color-sorting simulation."""
    global env
    with lock: env=PlanarSim(seed,slip); return env.observe()
@mcp.tool()
def observe()->dict:
    """Read simulated object positions and held object."""
    with lock: return env.observe()
@mcp.tool()
def grasp(object_id:str,slow:bool=False)->dict:
    """Grasp an unsorted simulated object."""
    with lock: return SkillExecutor(env).execute(action('grasp',object_id=object_id,slow=slow))
@mcp.tool()
def place(object_id:str,bin_id:str)->dict:
    """Place the held object in its matching colored bin."""
    with lock: return SkillExecutor(env).execute(action('place',object_id=object_id,bin_id=bin_id))
@mcp.tool()
def verify()->dict:
    """Verify whether the entire sorting goal is achieved."""
    with lock: return SkillExecutor(env).execute(action('finish'))
@mcp.tool()
def run_workflow(seed:int=0,slip:bool=False)->dict:
    """Run independent bounded sorting workflow in simulation."""
    r=Workflow(seed=seed,slip=slip).run(); return {k:v for k,v in r.items() if k!='frames'}
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('--http',action='store_true'); args=p.parse_args()
    mcp.run(transport='streamable-http' if args.http else 'stdio')
