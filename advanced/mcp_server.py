"""Optional: pip install mcp; python -m advanced.mcp_server.
Stdio-only mock tools. Every mutation passes through Gateway. Restart resets session.
"""
from mcp.server.fastmcp import FastMCP
from robot_agent.core import World,Gateway,intent
mcp=FastMCP('Dive into Embodied Agents (simulation only)')
gateway=Gateway(World('slip'))
remaining=18
finished=False
@mcp.tool()
def read_state()->dict:
    """Read current simulated robot state."""
    return gateway.world.state()
@mcp.tool()
def call_skill(skill:str,arguments:dict)->dict:
    """Request a registered simulated skill. Never controls hardware."""
    global remaining,finished
    if finished or remaining<=0: return {'ok':False,'code':'session_closed'}
    remaining-=1
    result=gateway.invoke({'skill':skill,'arguments':arguments})
    if result['code'] in ('complete','help_requested','offline','estop','collision','low_battery'): finished=True
    return result
if __name__=='__main__': mcp.run(transport='stdio')
